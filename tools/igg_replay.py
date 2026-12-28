"""Seal the IGG refresh answers through the published local checks, then verify/apply."""
import sys, json, pathlib, concurrent.futures, re
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import quarter_delivery as Q
import hy4_pipeline as P

QS = ['2024Q2', '2024Q4', '2025Q2', '2025Q4', '2026Q2']


def parse(t):
    t = t[t.find('{'):t.rfind('}') + 1]
    return json.loads(re.sub(r'\\(?!["\\/bfnrtu])', '', t))


def batch(s, q, i, bs):
    d = Q.d_of(s, q) / 'facts'
    dest = d / f'{i:04d}.json'
    checked = d / f'{i:04d}_checked.json'
    ans = parse(dest.read_text(encoding='utf-8'))
    ids = Q.contract_ids(s)
    fb = Q.fact_blocks(bs[i])
    lu = {b['code']: b for b in fb}
    ok = []
    for f in ans.get('facts', []):
        if str(f.get('m')) not in ids or str(f.get('period')) not in ('current', 'prior'):
            continue
        b = lu.get(str(f.get('src', '')))
        qt = str(f.get('quote', ''))
        raw = str(f.get('raw', '')).strip()
        if not b or not qt or P.num(f) is None:
            continue
        if re.search(r'[\s|;]', raw.replace(',', '')) and not re.fullmatch(r'[\d,.\-%()△−]+', raw):
            continue
        if not Q.quote_in(qt, b):
            continue
        f.update({'file': b['file'], 'page': b.get('page', 0)})
        ok.append(f)
    Q.save(checked, {'facts': ok})
    return len(ans.get('facts', [])), len(ok)


def unit(q):
    led, bs = Q.batches('igg', q)
    rows = [batch('igg', q, i, bs) for i in range(len(bs))]
    r = Q.stage_verify('igg', q)
    if r['pass']:
        Q.apply('igg', q)
    fs, cf = Q.all_facts('igg', q)
    return {'slug': 'igg', 'quarter': q, 'batches': len(bs),
            'answer': sum(x[0] for x in rows), 'checked': sum(x[1] for x in rows),
            'facts': len(fs), 'conflicts': len(cf), 'pass': r['pass'], 'errors': len(r['errors'])}


if __name__ == '__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        rows = list(ex.map(unit, QS))
    for r in rows: print('IGG_RESULT', r, flush=True)
    Q.save(Q.OUT / '_runs' / 'results_igg_replay.json', rows)
