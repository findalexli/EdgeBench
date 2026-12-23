for a in bot nodown starter; do
  for i in 1 2 3; do
    seval $a-$i old $a.tar.gz 90
    seval $a-$i new $a.tar.gz 90
  done
done
