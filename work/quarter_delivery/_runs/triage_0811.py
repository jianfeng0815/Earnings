"""Local triage helper for shards 08-11 (NOT under tools/). Read-only by default."""
import sys, json, pathlib
sys.path.insert(0, 'tools')
import quarter_delivery as Q
import content_gate as G
import hy4_pipeline as P


def report(s, q):
    dd = Q.d_of(s, q)
    p = dd / 'delivery.json'
    if not p.exists():
        print('NO DELIVERY', s, q); return
    d = Q.load(p)
    print('====', s, q, 'pass', d['pass'], 'errors', len(d['errors']), 'stats', d['stats'])
    for e in d['errors']:
        print('  ERR', e[:300])
    mf = dd / 'missing_facts.json'
    if mf.exists() and Q.load(mf):
        print('  MISSING', json.dumps(Q.load(mf), ensure_ascii=False)[:1500])
    d0, bs = Q.batches(s, q)
    for i, b in enumerate(bs):
        if not Q.fact_blocks(b) and contract(s):
            fa = dd / 'facts' / f'{i:04d}.json'
            fc = dd / 'facts' / f'{i:04d}_checked.json'
            if not fa.exists() or not fc.exists():
                print('  SEAL_EMPTY', i, fa.exists(), fc.exists())
    blocks = {x['code']: x for x in d0['blocks']}
    for fp in sorted((dd / 'facts').glob('*_checked.json')):
        for f in Q.load(fp)['facts']:
            r = str(f.get('raw', '')); b = blocks.get(f.get('src'))
            if b and r not in b['text'] and '(' in r:
                print('  RAW?', fp.name, f.get('m'), f.get('period'), repr(r), f.get('factor'), '->', P.num(f), f.get('src'))
    for i, it in enumerate(Q.items(s, q), 1):
        issues = G.game_focus_issues(it['text'], it.get('type'))
        if issues: print('  ITEM', i, it['type'], len(it['text']), it['text'], issues)


def contract(s):
    return bool(Q.contract_ids(s))


def seal_empty(s, q):
    """Seal empty facts answer for batches whose sources are transcript-only."""
    dd = Q.d_of(s, q); d, bs = Q.batches(s, q); n = 0
    for i, b in enumerate(bs):
        if contract(s) and Q.fact_blocks(b): continue
        fa = dd / 'facts' / f'{i:04d}.json'
        fc = dd / 'facts' / f'{i:04d}_checked.json'
        if not fa.exists(): Q.save(fa, {'facts': []}); n += 1
        if not fc.exists(): Q.save(fc, {'facts': []}); n += 1
    print('SEALED', s, q, n)
    return n


def raw_parens(s, q):
    """Repair raw values with an unbalanced parenthesis caused by ledger truncation.

    Cases:
      (4,661,844) -> (4,661,844   when ledger line has '(4,661,844'
      (585,135 -> ... sign kept via factor when ledger lost the closing paren
    """
    dd = Q.d_of(s, q); d, bs = Q.batches(s, q)
    blocks = {x['code']: x for x in d['blocks']}
    n = 0
    for fp in sorted((dd / 'facts').glob('*_checked.json')):
        x = Q.load(fp); k = 0
        for f in x['facts']:
            r = str(f.get('raw', '')).strip(); b = blocks.get(f.get('src'))
            if not b: continue
            t = b['text']
            if r.startswith('(') and r.endswith(')') and r not in t and r[:-1] in t:
                # closing paren was invented; ledger has '(4,661,844' -> work with positive factor
                f['raw'] = r[:-1]
                k += 1
            elif r.startswith('(') and not r.endswith(')') and r in t and '(' + r.lstrip('(') + ')' not in t:
                # ledger lost the closing paren; keep the negative sign in factor
                f['factor'] = -abs(float(f.get('factor', 1)))
                k += 1
        if k: Q.save(fp, x); n += k; print('RAW_FIX', fp.name, k)
    print('RAWFIXED', s, q, n)
    return n


if __name__ == '__main__':
    cmd = sys.argv[1]
    fn = {'report': report, 'seal': seal_empty, 'raw': raw_parens}[cmd]
    if cmd == 'report':
        for a in sys.argv[2:]:
            s, q = a.split(':'); report(s, q)
    else:
        s, q = sys.argv[2].split(':'); fn(s, q)
