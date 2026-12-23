cp -r base new; ( cd new && git apply /job/pr.patch ) || { echo patch-failed; exit 3; }
TDN=/job/new/edgebench/tasks/$T
bj new; IMGNEW=$(tag new); echo "new $IMGNEW $(docker image inspect $IMGNEW --format '{{.Id}}')" >>$O/tags.txt
S=/job/subs
for p in 1 2; do
  for a in agent10 agent1 agent33 agent40 greedy invalid; do
    grade old-$a-p$p $IMGOLD $TD $S/$a.tar.gz 100; grade new-$a-p$p $IMGNEW $TDN $S/$a.tar.gz 150
  done
  grade old-starter-p$p $IMGOLD $TD empty 30; grade new-starter-p$p $IMGNEW $TDN empty 30
done
