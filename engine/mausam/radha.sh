cd "$RIG"   # folder of the 2.5D rig
for n in ${@:-dhoop aandhi baarish kohra barf}; do for k in c n; do d=$MAUSAM/radha/$n/$k; mkdir -p $d; FRAMES=$d node anime25/render/render.mjs shots/m_${n}_$k.json /tmp/x_$n$k.mp4 --software > /tmp/radha_$n$k.log 2>&1; echo $n $k $(ls $d | wc -l); done; done
