import json,sys
sys.stdout.reconfigure(encoding="utf-8")
P="D:/Claude-Workspace/Earnings/work/extract/37/parts/info_2024Q4.json"
items=json.load(open(P,encoding="utf-8"))
items=[it for it in items if not it["text"].startswith("年报储备表较半年报新列入")]
for it in items:
    if it["text"].startswith("H1口径收入增量"):
        it["text"]="收入增量来自《寻道大千》《霸业》《灵魂序章》等（H1口径），其买量加大与运营超3年老游戏流水回落（1-9月口径）压住利润"
        print(len(it["text"]),it["text"])
open(P,"w",encoding="utf-8").write(json.dumps(items,ensure_ascii=False,indent=1)+"\n")
print(len(items))
