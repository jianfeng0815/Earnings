"""Refresh one semiannual company-quarter's missing numeric answers on HY4.

Unlike quarter_delivery_fix.py this does not call stage_facts again: it builds
exactly the stage_facts prompt for each missing batch, calls the gateway once,
and seals the verbatim answer plus call metadata. The separate replay step then
applies the published local checks. Batches without a metric contract or without
official (non-transcript) statement text get a locally checked empty answer, as
stage_facts itself does.
"""
import json, pathlib, sys, concurrent.futures, hashlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import quarter_delivery as Q
import hy4_pipeline as P


def seal(slug, q, i, bs):
    d = Q.d_of(slug, q) / "facts"
    dest = d / f"{i:04d}.json"
    usage = d / f"{i:04d}.usage.json"
    if dest.exists() and usage.exists():
        return (i, "already")
    ids = Q.contract_ids(slug)
    fb = Q.fact_blocks(bs[i])
    if not ids or not fb:
        Q.save(dest, {"facts": []})
        Q.save(usage, {"model": "hy4-ioa", "status": "completed",
                        "tag": f"facts:{slug}:{q}:{i}",
                        "usage": {"input_tokens": 0, "output_tokens": 0},
                        "note": "本批无指标合同/官方财务报表原文，本地核对为空答案"})
        return (i, "empty")
    contract = "\n".join(json.dumps(x, ensure_ascii=False)
                          for x in Q.load(Q.PARTS / slug / "parts/metrics.json") if not x.get("calc"))
    inp = (Q.FACTS_SYS + f"\n\n公司 {slug}；期间 {q}。指标合同 [id,label,unit,section,calc,source]：\n" + contract +
           "\n\n以下是原文块，逐块读完再作答：\n" + Q.pack(fb) +
           "\n\n本季原稿数字过少，请按合同逐行重核整批财务原文，把期间/口径明确、引文可逐字定位的当期值与上年同期值补齐全。宁缺勿错，仍不得臆造。")
    start = time.time()
    ans, raw, meta = Q.hy4(inp, Q.FACTS_SYS)
    meta = dict(meta)
    meta["tag"] = f"facts:{slug}:{q}:{i}"
    Q.save(usage, meta)
    Q.save(dest, ans)
    (d / f"{i:04d}.raw.txt").write_text(raw, encoding="utf-8")
    return (i, f"hy4:{len(ans.get('facts', []))}:{round(time.time()-start)}s")


def main():
    slug, q = sys.argv[1], sys.argv[2]
    inner = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    led, bs = Q.batches(slug, q)
    todo = [i for i in range(len(bs))
            if not (Q.d_of(slug, q) / "facts" / f"{i:04d}.json").exists()
            or not (Q.d_of(slug, q) / "facts" / f"{i:04d}.usage.json").exists()]
    print("UNIT", slug, q, "BATCHES", len(bs), "TODO", todo, flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=inner) as ex:
        for r in ex.map(lambda i: seal(slug, q, i, bs), todo):
            print("SEALED", slug, q, *r, flush=True)


if __name__ == "__main__":
    main()
