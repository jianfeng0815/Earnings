"""Refresh all IGG semiannual quarters' missing numeric answers in parallel."""
import sys, pathlib, concurrent.futures
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import quarter_delivery as Q
import igg_facts_refresh as R

QS = ['2024Q2', '2024Q4', '2025Q2', '2025Q4', '2026Q2']


def unit(q):
    led, bs = Q.batches('igg', q)
    d = Q.d_of('igg', q) / 'facts'
    todo = [i for i in range(len(bs)) if not (d / f'{i:04d}.json').exists()
            or not (d / f'{i:04d}.usage.json').exists()]
    print('UNIT igg', q, 'BATCHES', len(bs), 'TODO', todo, flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        out = list(ex.map(lambda i: R.seal('igg', q, i, bs), todo))
    print('DONE igg', q, out, flush=True)
    return q, out


if __name__ == '__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        for r in ex.map(unit, QS):
            print('UNIT_DONE', r[0], flush=True)
