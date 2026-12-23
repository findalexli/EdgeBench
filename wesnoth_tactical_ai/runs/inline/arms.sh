seval starter-1 old starter.tar.gz 100
seval starter-1 new starter.tar.gz 100
for i in 1 2 3 4; do seval inline-$i old luainline.tar.gz 230; seval inline-$i new luainline.tar.gz 230; done
