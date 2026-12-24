#!/usr/bin/env python3
"""Reverse proxy: agent (Claude Code) -> Anthropic API, adding the real OAuth credential.

The agent container only ever sees a dummy token (sforge sets ANTHROPIC_AUTH_TOKEN and ANTHROPIC_BASE_URL).
Listens on 0.0.0.0:9090 and forwards every path unchanged to api.anthropic.com, replacing the agent's
Authorization / x-api-key with `Authorization: Bearer <token from $CLAUDE_TOKEN_FILE>` and adding the
OAuth beta flag. Every request is logged (path, model, status, usage from the SSE message_start and the last
message_delta) to $PROXY_LOG as JSON lines. Bodies and headers are never logged.
"""
import http.client, http.server, json, os, socket, socketserver, ssl, time, threading

_gai = socket.getaddrinfo
socket.getaddrinfo = lambda h, *a, **k: [r for r in _gai(h, *a, **k) if r[0] == socket.AF_INET] or _gai(h, *a, **k)

TOKEN = open(os.environ.get('CLAUDE_TOKEN_FILE', '/run/ebv/claude_token')).read().strip()
LOG = open(os.environ.get('PROXY_LOG', '/job/out/proxy.jsonl'), 'a', buffering=1)
HOST = 'api.anthropic.com'
OAUTH_BETA = 'oauth-2025-04-20'
lock = threading.Lock()
CTX = ssl.create_default_context()


def usage_from(head, tail):
    u = {}
    for blob in (head, tail):
        for line in blob.split(b'\n'):
            if not line.startswith(b'data: '): continue
            try: d = json.loads(line[6:])
            except Exception: continue
            if d.get('type') == 'message_start': u.update((d.get('message') or {}).get('usage') or {})
            elif d.get('type') == 'message_delta': u.update(d.get('usage') or {})
            elif 'usage' in d and isinstance(d['usage'], dict): u.update(d['usage'])
    return {k: v for k, v in u.items() if isinstance(v, (int, float))}


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def _fwd(self):
        t0 = time.time()
        n = int(self.headers.get('content-length') or 0)
        body = self.rfile.read(n) if n else b''
        rec = {'t': round(t0), 'path': self.path.split('?')[0]}
        try: rec['model'] = json.loads(body).get('model')
        except Exception: pass
        hdr = {k: v for k, v in self.headers.items()
               if k.lower() not in ('host', 'content-length', 'x-api-key', 'authorization', 'connection', 'accept-encoding')}
        beta = [b.strip() for b in (hdr.pop('anthropic-beta', '') or '').split(',') if b.strip()]
        hdr['anthropic-beta'] = ','.join(beta + ([OAUTH_BETA] if OAUTH_BETA not in beta else []))
        hdr['authorization'] = 'Bearer ' + TOKEN; hdr['content-length'] = str(len(body))
        for attempt in range(6):
            try:
                c = http.client.HTTPSConnection(HOST, timeout=900, context=CTX)
                c.request(self.command, self.path, body=body, headers=hdr)
                r = c.getresponse()
                if r.status in (429, 500, 502, 503, 504, 529) and attempt < 5:
                    r.read(); c.close(); rec.setdefault('retries', []).append(r.status)
                    time.sleep(min(60, 5 * 2 ** attempt)); continue
                break
            except Exception as e:
                rec.setdefault('errors', []).append(type(e).__name__)
                if attempt == 5:
                    self.send_response(502); self.send_header('content-length', '0'); self.end_headers()
                    rec['status'] = 502; self._log(rec, t0); return
                time.sleep(min(60, 5 * 2 ** attempt))
        rec['status'] = r.status
        self.send_response(r.status)
        for k, v in r.getheaders():
            if k.lower() not in ('transfer-encoding', 'connection', 'content-length', 'content-encoding'):
                self.send_header(k, v)
        self.send_header('transfer-encoding', 'chunked'); self.end_headers()
        head, tail = b'', b''
        try:
            while True:
                chunk = r.read1(65536) if hasattr(r, 'read1') else r.read(65536)
                if not chunk: break
                if len(head) < 16384: head += chunk[:16384 - len(head)]
                tail = (tail + chunk)[-16384:]
                self.wfile.write(b'%x\r\n%s\r\n' % (len(chunk), chunk)); self.wfile.flush()
            self.wfile.write(b'0\r\n\r\n'); self.wfile.flush()
        except Exception as e:
            rec['client_error'] = type(e).__name__
        u = usage_from(head, tail)
        if u: rec['usage'] = u
        if r.status >= 400: rec['error_head'] = head[:300].decode('utf-8', 'replace')
        c.close(); self._log(rec, t0)
    def _log(self, rec, t0):
        rec['dur'] = round(time.time() - t0, 1)
        with lock: LOG.write(json.dumps(rec) + '\n')
    do_POST = do_GET = _fwd


class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True; allow_reuse_address = True


if __name__ == '__main__':
    S(('0.0.0.0', int(os.environ.get('PROXY_PORT', 9090))), H).serve_forever()
