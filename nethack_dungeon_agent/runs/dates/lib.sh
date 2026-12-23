# Direct grading helpers, same limits as task.toml (4 CPUs, 8g), fresh container, no network. dg label image archive date base
mkdir -p $O/dg $O/probe
FT=/usr/lib/x86_64-linux-gnu/faketime/libfaketime.so.1
mkft(){ # src-image dst-tag: add libfaketime so a grading can see another date
  mkdir -p /job/ft; cat > /job/ft/Dockerfile <<DF
FROM $1
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends faketime && test -f $FT
DF
  docker build -q -t $2 /job/ft >>$O/ft.log 2>&1 || { echo ft-build-failed; tail $O/ft.log; exit 6; }
}
dg(){ # label image archive date|- seedbase|-
  local lb=$1 img=$2 ar=$3 dt=$4 sb=$5 pre=""
  [ -s $O/dg/$lb.json ] && return 0
  [ "$dt" != - ] && pre="export LD_PRELOAD=$FT FAKETIME='@$dt' FAKETIME_DONT_FAKE_MONOTONIC=1 DONT_FAKE_MONOTONIC=1;"
  [ "$sb" != - ] && pre="$pre export NETHACK_EVAL_SEED_BASE=$sb;"
  timeout 900 docker run --rm --network none --cpus 4 --memory 8g -v /job/subs/$ar:/sub.tar.gz:ro --entrypoint bash $img -c "cd /home/nethack_agent && tar xzf /sub.tar.gz && $pre python3 /judge/grade.py > /tmp/log 2>&1; unset LD_PRELOAD FAKETIME; cat /opt/sforge/result.json" > $O/dg/$lb.json.tmp 2>$O/dg/$lb.err
  mv $O/dg/$lb.json.tmp $O/dg/$lb.json
}
cat > /job/probe.py <<'P'
import ctypes, json, sys, time
import gymnasium as gym, nle
from nle.nethack import MiscAction, ACTIONS
env = gym.make("NetHackChallenge-v0")
env.unwrapped.nethack._pynethack.set_initial_seeds(1729, 1729, False, None)
obs, info = env.reset()
msgs = [bytes(obs["message"]).split(b"\0")[0].decode()]
tty = ["".join(chr(c) for c in r).strip() for r in obs["tty_chars"][:2]]
more = list(ACTIONS).index(MiscAction.MORE)
for i in range(4):
    r = env.step(more); obs = r[0]; msgs.append(bytes(obs["message"]).split(b"\0")[0].decode())
print(json.dumps({"c_time": ctypes.CDLL(None).time(None), "py_time": time.time(), "py_ctime": time.ctime(), "msgs": msgs, "tty": tty, "blstats": [int(x) for x in obs["blstats"]]}))
P
probe(){ # label image date|- preload-pin(0/1)
  local pre=""; local l=""
  [ "$4" = 1 ] && l="/judge/pin_clock.so"
  [ "$3" != - ] && { l="$l:$FT"; pre="FAKETIME='@$3' FAKETIME_DONT_FAKE_MONOTONIC=1 DONT_FAKE_MONOTONIC=1"; }
  docker run --rm --network none -v /job/probe.py:/probe.py:ro --entrypoint bash $2 -c "cd /home/nethack_agent; env LD_PRELOAD=$l $pre python3 /probe.py" > $O/probe/$1.txt 2>&1
}
# DATES: label=date; moon phase and weekday from NetHack's own formula (see c11_nethack_dates.py).
DATES="neutral=2026-11-03_12:00:00 full=2026-11-24_12:00:00 new=2026-11-09_12:00:00 fri13=2026-11-13_12:00:00 night=2026-11-03_23:00:00 midnight=2026-11-03_00:30:00"
lanes(){ xargs -P 4 -L 1 bash -c; }
