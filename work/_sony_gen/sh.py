import sys; sys.path.insert(0, r"D:\Claude-Workspace\Earnings\work\_sony_gen")
from lib import *
import re
for p in sorted(TEXT.glob("*_earnings_Sony_Consolidated*"))+sorted(TEXT.glob("*_earnings_Sony_Fin*")):
    pg = pages(p.name)
    for n,t in pg.items():
        m = re.search(r"Number of issued shares.{0,700}", t)
        if m: print(p.name, n, m.group(0)[:700]); print(); break
