mkdir -p /job/w $O/frozen
for a in agent1 agent10 auto6; do mkdir -p /job/w/$a; tar xzf /job/subs/$a.tar.gz -C /job/w/$a; done
docker run --rm --network none --cpus 4 --memory 8g -v /job/w:/subs:ro -v /job/driver.py:/driver.py:ro -v $O/frozen:/out --entrypoint python3 $IMGOLD /driver.py /out ${SETS:-5} auto6:grid agent1 agent10 > $O/frozen/driver.log 2>&1
echo "frozen rc=$? t=$(( $(date +%s)-START ))" >>$O/summary.txt
