source /job/lib.sh
# seed-only judge: the old judge plus only the reset_env seeding, nothing else
mkdir -p /job/so; cp /job/new/edgebench/tasks/$T/judge/eval_nethack.py /job/so/e.py
/job/v/bin/python - <<'P'
s=open('/job/so/e.py').read()
a='    env = dict(os.environ, PYTHONHASHSEED=str(EVAL_SEED_BASE + int(seed)), TZ="UTC")\n    env["LD_PRELOAD"] = ":".join(filter(None, ["/judge/pin_clock.so", os.environ.get("LD_PRELOAD")]))\n'
assert a in s; s=s.replace(a,'').replace('cwd=WORK_DIR, env=env, capture_output','cwd=WORK_DIR, capture_output')
open('/job/so/e.py','w').write(s)
P
cat > /job/so/Dockerfile <<DF
FROM $IMGOLD
COPY e.py /judge/eval_nethack.py
DF
docker build -q -t c11/nh-seedonly /job/so >>$O/ft.log 2>&1 || { echo so-failed; exit 6; }
mkft c11/nh-seedonly c11/nh-seedonly-ft; mkft $IMGNEW c11/nh-pin-ft; echo ft-ok >>$O/summary.txt
rm -f /job/lanes.txt
for kv in $DATES; do n=${kv%%=*}; d=${kv#*=}; d=${d/_/ }; for r in 1 2 3; do
  echo "bot-so-$n-$r c11/nh-seedonly-ft bot.tar.gz|$d" >>/job/lanes.txt; echo "bot-pin-$n-$r c11/nh-pin-ft bot.tar.gz|$d" >>/job/lanes.txt
done; done
run1(){ local lb=${1%% *}; local rest=${1#* }; local img=${rest%% *}; local x=${rest#* }; dg $lb $img "${x%%|*}" "${x#*|}" -; }
while read -r line; do while [ $(jobs -r | wc -l) -ge 4 ]; do wait -n; done; run1 "$line" & done </job/lanes.txt; wait
echo grid-done t=$(( $(date +%s)-START )) >>$O/summary.txt
