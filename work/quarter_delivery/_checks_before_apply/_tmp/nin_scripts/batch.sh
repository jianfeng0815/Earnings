cd /d/Claude-Workspace/Earnings
n=0
while read fn p; do n=$((n+1)); python -I work/checks/_tmp/nin_scripts/comp.py "b$(printf %02d $n)" "$fn:$p" 2>&1 | grep -v deprec | sed "s/^/$fn $p /"; done < work/checks/_tmp/nin_scripts/pages.txt
