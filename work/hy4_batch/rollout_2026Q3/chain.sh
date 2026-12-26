#!/bin/sh
set -e
MARK="C:/Users/richardjfhe/AppData/Local/Temp/claude/ecc5c13aaef4719f/37574d06-c31f-47bb-b92e-7e7b3ef1d9c3/tasks/bg5x4dm14.output"
until [ -s "$MARK" ]; do sleep 10; done
sleep 5
Q=2026Q3
for c in extract verify parts report; do
  echo "=== $c ==="
  python -I -X utf8 tools/hy4_batch.py $c $Q
done
