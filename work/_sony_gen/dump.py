import sys; sys.path.insert(0, r"D:\Claude-Workspace\Earnings\work\_sony_gen")
from lib import *
q, kind, pg = sys.argv[1], sys.argv[2], int(sys.argv[3])
a = int(sys.argv[4]) if len(sys.argv)>4 else 0
b = int(sys.argv[5]) if len(sys.argv)>5 else 4000
f = fname(q, kind)
print(f); print(pages(f)[pg][a:b])
