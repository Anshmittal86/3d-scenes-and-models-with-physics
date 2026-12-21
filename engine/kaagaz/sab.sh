# SETS="deewar bord" PY=<bpy venv python> bash sab.sh 1920 1080 40
for n in $SETS; do echo == $n; ${PY:-python3} set_$n.py $1 $2 $3 2>&1 | grep -E " sec |Error|error|line [0-9]+"; done
