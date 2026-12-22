P=${PY:-python3}; mkdir -p /tmp/l
for n in $@; do rm -rf parat/$n/fr; $P hawa.py $n draw 0 240 1 > /tmp/l/$n.log 2>&1; done
