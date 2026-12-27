"""Read-only diagnostic for one delivery unit (triage agent helper)."""
import sys, json, pathlib
sys.path.insert(0, 'tools')
import quarter_delivery as Q

s, q = sys.argv[1], sys.argv[2]
R = pathlib.Path('work/quarter_delivery')
d0 = Q.d_of(s, q)
d = json.loads((d0 / 'delivery.json').read_text(encoding='utf-8'))
print('===', s, q, 'pass', d['pass'], 'errors', len(d['errors']),
      'items', d['stats']['items'], 'facts', d['stats']['facts'],
      'cands', d['stats']['candidates'], 'batches', d['stats']['batches'])
for e in d['errors']:
    print(' ', e)
mf = json.loads((d0 / 'missing_facts.json').read_text(encoding='utf-8'))
if mf:
    print('MISSING', json.dumps(mf, ensure_ascii=False)[:3000])
its = json.loads((d0 / 'items.json').read_text(encoding='utf-8'))['items'] if (d0 / 'items.json').exists() else []
for i, x in enumerate(its, 1):
    print(' item', i, x['type'], '|', x['text'])
ld, bs = Q.batches(s, q)
print('contract', bool(Q.contract_ids(s)), 'batches', len(bs))
for i, b in enumerate(bs):
    f = d0 / 'facts' / f'{i:04d}.json'
    fc = d0 / 'facts' / f'{i:04d}_checked.json'
    print('  ', i, 'fb', len(Q.fact_blocks(b)), 'answer', f.exists(), 'checked', fc.exists())
print('facts files', sorted(p.name for p in (d0 / 'facts').glob('[0-9]*.json')))
