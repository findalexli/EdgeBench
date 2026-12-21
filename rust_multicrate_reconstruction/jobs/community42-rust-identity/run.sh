#!/bin/bash
# Is "published judge + the PR's changed files" the same judge as the one `sforge build` makes from the PR?
source /job/common.sh
( cd repo && git apply /job/pr.patch ) || { say patch-failed; exit 3; }
pullbase; build judge; NEW=$(key judge_image_key); docker build -q -t rust-new-derived /job/ctx >$O/derive.txt 2>&1 || { say derive-failed; exit 7; }
inv(){ docker run --rm --network none --entrypoint sh $1 -c 'find /judge /usr/local/rustup /usr/local/cargo /root/.cargo /root/.rustup -type f -print0 2>/dev/null | LC_ALL=C sort -z | xargs -0 sha256sum; find /judge | LC_ALL=C sort | sha256sum; rustc --version; cargo --version'; }
inv $NEW >/job/src.inv; inv rust-new-derived >/job/der.inv; wc -l /job/src.inv /job/der.inv >$O/counts.txt; diff /job/src.inv /job/der.inv >$O/diff.txt && echo identical >>$O/diff.txt
grep '  /judge/' /job/src.inv | sha256sum >$O/judge-inventory.txt; grep '  /judge/' /job/der.inv | sha256sum >>$O/judge-inventory.txt; tail -n 3 /job/src.inv >$O/tail.txt
docker image inspect $NEW rust-new-derived --format '{{.Id}} {{.Config.WorkingDir}} {{.Config.Env}} {{.Config.Cmd}}' >$O/config.txt
say "$(tail -n 1 $O/diff.txt)"; say done
