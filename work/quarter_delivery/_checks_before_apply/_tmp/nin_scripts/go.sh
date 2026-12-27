cd /d/Claude-Workspace/Earnings
python -I work/checks/_tmp/nin_scripts/annot.py "$@" 2>/dev/null | grep -v deprec
python -I work/checks/_tmp/nin_scripts/nin_show.py "$1" "$2" | cut -d"|" -f1
