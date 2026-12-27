import json, pathlib, sys, collections
sys.path.insert(0, 'tools')
import quarter_delivery as Q
root = pathlib.Path('work/quarter_delivery/_runs')
shards = ('04', '05', '06', '07')
for i in shards:
    us = [tuple(x) for x in json.loads((root / f'shard_{i}.json').read_text())]
    done, summary = [], []
    for line in (root / f'shard_{i}.driver.log').read_text().splitlines():
        if line.startswith('DONE '): done.append(line.split()[1:3])
        if line.startswith('SHARD_SUMMARY'): summary.append(line)
    fails = []
    for s, q in us:
        p = Q.d_of(s, q) / 'delivery.json'
        if p.exists() and not Q.load(p)['pass']:
            fails.append((s, q))
    print(f'=== shard_{i}: done {len(done)}/{len(us)}, local-fail {len(fails)}, summary {summary}')
    for s, q in fails:
        d = Q.load(Q.d_of(s, q) / 'delivery.json')
        mf = Q.load(Q.d_of(s, q) / 'missing_facts.json') if (Q.d_of(s, q) / 'missing_facts.json').exists() else {}
        print(f'  FAIL {s} {q} items={d["stats"]["items"]} facts={d["stats"]["facts"]}')
        for e in d['errors']: print('    E', e[:300])
        for k, v in mf.items():
            for x in v: print(f'    M[{k}] {x["code"]} {x["fact"][:120]} | {x["quote"][:140]}')
