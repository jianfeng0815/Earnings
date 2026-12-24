import re, pathlib, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(r"D:\Claude-Workspace\Earnings")
TEXT = ROOT/"work"/"text"/"sony"
_c = {}
def pages(fname):
    if fname not in _c:
        t = (TEXT/fname).read_text(encoding="utf-8")
        parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
        d = {}
        for i in range(1, len(parts)-1, 2):
            d[int(parts[i])] = re.sub(r"\s+", " ", parts[i+1])
        _c[fname] = d
    return _c[fname]
def fname(q, kind):
    for p in TEXT.glob(f"{q}_*"):
        if kind in p.name and "_2" not in p.name: return p.name
NUM = re.compile(r"^\(?-?[\d,]+(\.\d+)?%?\)?$|^-$|^N/A$")
def row(f, page, label, nth=0, maxn=40):
    """return (tokens_after_label list, matchstart, text)"""
    t = pages(f)[page]
    ms = list(re.finditer(label, t))
    if len(ms) <= nth: return None
    m = ms[nth]
    toks = t[m.end():].split(" ")
    out = []; pos = m.end()
    # track char offsets
    res = []
    idx = m.end()
    for tk in t[m.end():].split(" "):
        if tk == "": idx += 1; continue
        if NUM.match(tk):
            res.append((tk, idx)); idx += len(tk)+1
            if len(res) >= maxn: break
        else:
            if res: break
            # allow footnote-ish tokens before numbers? stop
            break
    return res, m.start(), t
def quote(f, page, label, nth, k, res=None):
    r = row(f, page, label, nth)
    toks, st, t = r
    tk, idx = toks[k]
    return t[st: idx+len(tk)], tk
