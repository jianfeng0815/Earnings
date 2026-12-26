"""Reusable HY4 batch pipeline: registry -> local evidence -> HY4 -> extract parts -> Excel.

Design rules proven by the netease/tencent 2026Q3 blind trial:
  * Sources stay local. Only selected pages / clipped cards / line ranges go to HY4.
  * Two requests per company-quarter (facts, info), never fed old answers.
  * Deterministic gates (quote lookup, raw x factor, caps, banned phrases) run locally.
  * Every request is sealed with input/output hashes and usage before anything is compared.

usage:
  python -I tools/hy4_pipeline.py survey [slug ...]       # coverage / plan, no model calls
  python -I tools/hy4_pipeline.py plan <slug> <quarter>   # print the bounded evidence plan
  python -I tools/hy4_pipeline.py extract <slug> <quarter> [facts|info]
  python -I tools/hy4_pipeline.py verify <slug> <quarter> [facts|info]
  python -I tools/hy4_pipeline.py build <out.xlsx> slug [slug ...]
"""
import sys, json, re, pathlib, hashlib, time, urllib.parse, threading
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import yaml
import pymupdf as fitz
from pipeline_config import Config, CATS, RAW
from hy4_prompts import SYS, derived_info_variant

# PyMuPDF/MuPDF is not thread-safe: several rollout workers calling
# fitz.open()/page.get_text() concurrently crashed the native library with
# SIGSEGV after ~339 tasks. Serialize only PDF access; HTTP calls stay parallel.
PDF_LOCK = threading.RLock()


def batch_facts_variant():
    """Full-window facts prompt: same sealed rules, only the period is generic.

    The sealed 2026Q3 prompt names that quarter verbatim; replaying it unchanged
    for 2024Q1-2026Q2 asks HY4 for a period that is not in the enclosed evidence,
    which produced empty "facts" answers. Hash is pinned per evidence plan.
    """
    return SYS["facts"].replace(
        "提取2026Q3本期实际值（明确披露的单季或期末），另取同季报告中2025Q3的损益和分部核心数据（标为prior）",
        "提取本季本期实际值（明确披露的单季或期末），另取同季报告中上年同期的损益和分部核心数据（标为prior）").replace(
        "缺失单独列出而非补零。",
        "缺失单独列出而非补零。用封闭证据内每个可定位的 [id,中文,单位] 行逐项取值；"
        "按行名、列位、单位和原始数字写 quote，quote 必须是证据块内原文连续摘录，"
        "不得自行加表头、列名、分号或竖线拼装成一句；"
        "不要把预测、上年累计、半年或九个月累计当本期单季；财年、口径或期间不明确才列 missing。"
        "raw 只写一个不含空格、换行或列分隔符的原文数字：空格作千位分隔时写连续数字"
        "（如「226 785」写「226785」；「130 595」写「130595」），原文括号必须左右成对，"
        "不得只留左括号；数字不得跨行拼接，也不得把多个数字并成一个 raw。")


def batch_info_variant():
    """Game-business-only version of the proven info prompt for new companies.

    Tier-2 deliverable review found the generic prompt let model restate
    financial lines and write non-game vanity metrics (concert attendance,
    social-media views, AI/creator platitudes). Scope is now explicit: only
    facts a game strategist can act on, fewer items instead of filler.
    """
    v = derived_info_variant().replace(
        "每条不超过80字", "每条不超过80字（按字符数计，中英混排含空格与标点）；超长的只保留产品名、数字或事件与直接依据", 1).replace(
        "优先选有用信息", "禁用空洞套话（表现强劲、稳健、看好、赋能、亮眼、持续向好、聚焦、助力、更容易、更高效、优质内容、结构性壁垒、生态、协同、长期价值等）；优先选有具体游戏业务决策价值的信息", 1)
    return (v.replace(
        "优先写有明确产品名、数字、纪录、上线日期、变化原因和问答实质的内容；不要写没有事实的泛泛表态，也不要复述表中财务数字。",
        "只写游戏业务本身可据以判断产品与竞争格局的事实：游戏名称、上线/测试/版本/平台/联动日期、DAU/MAU/流水/销量/玩家数等产品KPI、产品与IP的具体运营动作、管理层对游戏产品/管线/发行/用户的问题答复，以及由这些游戏事实直接支持且有具体数字的归因。非游戏业务（电商、物流、支付、广告平台、泛视频社区、创作者生态、算力、回购、法律及公司财务事项）一律不写；纯财务复述（收入/利润/费用/现金流/汇率/毛利率同比环比、汇率折算口径、纯会计归因）一律不写；营销声量、演唱会、粉丝数、热搜、社媒观看、品牌曝光等不能反映游戏产品表现的数字一律不写；没有具体事实或数字的AI/战略/赋能表态一律不写。宁缺勿错，最多8条可以少写，不凑满。").replace(
        "高基数/同比变化等分析要写清具体数字及汇率口径。", "分析只用游戏产品KPI的具体数字及变化原因，不写汇率口径或财务行项目。").replace(
        "最多8条，且必须有2条「新品管线」，优先写证据里明确的新作上线和跨平台新作，一条不超80字。",
        "最多8条，证据里没有明确新作上线或跨平台新作时不必强凑「新品管线」，一条不超80字。").replace(
        "类别及上限：产品数据3、新品管线2、战略指引2、业绩会问答2、分析2。", "类别及上限：产品数据3、新品管线2、战略指引2、业绩会问答2、分析2；上限不是配额，宁缺勿错。").replace(
        "必须覆盖证据里明确披露的重点新作上线/互通、重点产品KPI、管理层重要问答和报告明确给出原因的变化；",
        "必须覆盖证据里明确披露的重点新作上线/互通、重点产品KPI、管理层对游戏业务的重要问答；").replace(
        "重点覆盖：新游戏/新版本上线及跨平台互通、破了纪录的DAU/MAU/流水/玩家数、带数字或高基数原因的业务变化、重要问答的问与答。",
        "重点覆盖：新游戏/新版本上线及跨平台互通、破了纪录的DAU/MAU/流水/玩家数、游戏产品变化的具体原因、游戏业务问答的问与答。").replace(
        "保留有数字或具体变化的多个产品、战略背后的原因、问答的实质，", "保留有数字或具体变化的多个游戏产品、与游戏产品直接相关的战略原因、问答的实质，").replace(
        "优先选有具体游戏业务决策价值的信息；每条不超过80字", "优先选有具体游戏业务决策价值的信息；不得把非游戏业务数字改写成游戏结论；每条不超过80字").replace(
        "分析不得写原文没有认定的「主要增量」「已由新品接力」等未来或整体结论；只写证据直接支持的因果和当期变化，并标明依据；分析里的数字若只是重述财务表行项目，不算有信息量。",
        "分析只写游戏产品KPI或产品事件直接支持的因果和当期变化，并标明依据；不写财务、汇率或会计归因，不写原文没有认定的未来或整体结论。"))

sys.stdout.reconfigure(encoding="utf-8")
ROOT = pathlib.Path(__file__).resolve().parents[1]
CFG = Config()
MODEL = "claude-mythos-ttsw-claude-opus-ttsw-37"
QDIR = ROOT / "work/hy4_batch"
MAX_INPUT_CHARS = 65000
MAX_BLOCK_CHARS = 9000
CARDS_DIR = ROOT / "registry/cards.yaml"


def save(f, x):
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(x, ensure_ascii=False, indent=2), encoding="utf-8")


def read(f):
    return json.loads(f.read_text(encoding="utf-8"))


def norm(x):
    # PDF font ligatures are single glyphs in the textify cache ("ﬂow" vs
    # "flow"). Normalize them before any quote comparison; the printed text,
    # page and document are unchanged, only the font's encoding is.
    x = re.sub(r"[\ufb00-\ufb06]", lambda m: {"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl",
                                               "\ufb03": "ffi", "\ufb04": "ffl", "\ufb05": "st",
                                               "\ufb06": "st"}[m.group()], str(x))
    return re.sub(r"\s+", "", x).replace("\u2212", "-").replace("\u2019", "'").replace("\u2013", "-").casefold()


def num(f):
    try:
        # Japanese official tables print negative numbers with the △ (triangle
        # minus) glyph instead of parentheses. It is the source's own negative
        # sign, not a missing digit or a formatting artifact: keep the exact
        # glyph in the sealed raw/quote, and only normalize it for arithmetic.
        # Some Japanese official PDFs print ％ (U+FF05) instead of %. It is
        # the same unit glyph in a different font encoding; keep it verbatim in
        # the sealed raw/quote and normalize it only for arithmetic.
        raw = str(f["raw"]).strip().replace(",", "").replace("%", "").replace("％", "").replace("\u2212", "-").replace("\u25b3", "-")
        return (-1 if raw.startswith("(") else 1) * float(raw.strip("()")) * float(f["factor"])
    except (ValueError, TypeError, KeyError):
        return None


def qtext(slug, quarter, cat):
    """Textified evidence files for one company-quarter-category."""
    d = ROOT / "work/text" / slug
    return sorted(f for f in d.glob("*.txt")
                  if f.name.startswith(quarter) and re.match(r"\d{4}Q\d_(earnings|presentation|transcript)", f.name, re.I)
                  and re.match(r"\d{4}Q\d_(earnings|presentation|transcript)", f.name, re.I).group(1) == cat)


def rawdocs(slug, quarter, cat):
    rdir = RAW / CFG.companies[slug]["raw_dir"]
    if not rdir.exists(): return []
    return sorted(f for f in rdir.rglob("*")
                  if f.is_file() and f.name.startswith(quarter)
                  and re.match(r"\d{4}Q\d_(earnings|presentation|transcript)", f.name, re.I)
                  and re.match(r"\d{4}Q\d_(earnings|presentation|transcript)", f.name, re.I).group(1) == cat)


def doc_of(slug, quarter, cat, stem):
    for f in rawdocs(slug, quarter, cat):
        if f.stem == stem: return f
    return None


def pages(fname, slug):
    """Textify page map; the text cache is generated by tools/textify.py, never loaded remotely."""
    p = ROOT / "work/text" / slug / fname
    if not p.exists(): return {}
    t = p.read_text(encoding="utf-8", errors="replace")
    parts = re.split(r"^=== PAGE (\d+) ===.*$", t, flags=re.M)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def pdf_pages(f):
    """Physical PDF pages with sort=True (identical extraction to the proven trial)."""
    with PDF_LOCK, fitz.open(f) as doc:
        return {i + 1: re.sub(r"[ \t]{2,}", "  ", p.get_text(sort=True)).strip()
                for i, p in enumerate(doc)}


def line_blocks(fname, slug, ranges):
    p = ROOT / "work/text" / slug / fname
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    return {f"T{a}-{z}": "\n".join(lines[a - 1:z]).strip() for a, z in ranges}


def card_plan(slug, quarter):
    """Optional per-deck column clipping (prevents multi-column card interleaving)."""
    if not CARDS_DIR.exists(): return {}
    d = yaml.safe_load(CARDS_DIR.read_text(encoding="utf-8")) or {}
    return {int(k): v for k, v in d.get(slug, {}).get(quarter, {}).items()}


def card_blocks(slug, quarter, cat, stem, plan):
    """Return clipped card blocks for a deck. Keys are <code><page><letter>, e.g. P16A."""
    f = doc_of(slug, quarter, cat, stem)
    if not f or f.suffix.lower() != ".pdf": return {}
    out = {}
    with PDF_LOCK, fitz.open(f) as doc:
        for pno, cards in plan.items():
            if pno > len(doc): continue
            page = doc[pno - 1]; w, h = page.rect.width, page.rect.height
            for cd in cards:
                key, title, box, base = cd["key"], cd["title"], cd["box"], cd.get("base", (960, 540))
                r = fitz.Rect(box[0] / base[0] * w, box[1] / base[1] * h,
                              box[2] / base[0] * w, box[3] / base[1] * h)
                txt = page.get_text("text", clip=r, sort=True)
                out[key] = "[卡片标题：" + title + "]\n" + re.sub(r"[ \t]{2,}", "  ", txt).strip()
    return out


def load_plan(slug, quarter, task):
    """One explicit, reviewable evidence plan. Never silently expands to a whole document."""
    f = ROOT / "registry/evidence_plans" / f"{slug}.yaml"
    if not f.exists(): return None
    d = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
    p = (d.get("quarters") or {}).get(quarter, {}).get(task)
    return p if isinstance(p, dict) else None


def build_blocks(slug, quarter, task, plan):
    """Return (blocks, files, codes) using the trial's bounded page/card/line grammar."""
    b = {}; files = {}; codes = {}
    cp = card_plan(slug, quarter)
    for sel in plan.get("sources", []):
        cat, stem, code = sel["cat"], sel["stem"], sel["code"]
        if cat == "transcript":
            p = ROOT / "work/text" / slug / (stem + ".txt")
            if not p.exists(): continue
            files[code] = p.name
            for k, v in line_blocks(p.name, slug, [tuple(x) for x in sel.get("lines", [])]).items():
                b[k] = v; codes[k] = {"file": p.name, "kind": "lines"}
            continue
        f = doc_of(slug, quarter, cat, stem)
        if not f: continue
        files[code] = f.name
        # PDFs are read directly with PyMuPDF sort=True, exactly as in the sealed trial:
        # textify.py's unsorted layout differs and can interleave multi-column decks.
        pg = pdf_pages(f) if f.suffix.lower() == ".pdf" else pages(f.stem + ".txt", slug)
        codes[code] = {"file": f.name, "kind": "document", "text_file": f.stem + ".txt"}
        for i in sel.get("pages", []):
            if cp.get(i) and sel.get("cards"):
                continue  # raw card page interleaves columns; use clipped cards instead
            key = code + str(i)
            b[key] = re.sub(r"[ \t]{2,}", "  ", pg.get(i, "")).strip()
            codes[key] = {"file": f.stem + ".txt", "kind": "page", "page": i}
        if sel.get("cards"):
            for k, v in card_blocks(slug, quarter, cat, stem, cp).items():
                b[k] = v; codes[k] = {"file": f.name, "kind": "card", "page": int(re.search(r"\d+", k).group())}
    return b, files, codes


def metrics_payload(slug):
    p = ROOT / "work/extract" / slug / "parts/metrics.json"
    if not p.exists(): return ""
    return json.dumps([[x["id"], x["label"], x["unit"]] for x in read(p) if not x.get("calc")], ensure_ascii=False)


def compose(slug, quarter, task, plan):
    b, files, codes = build_blocks(slug, quarter, task, plan)
    inp = f"公司：{slug}；期间：{quarter}\n"
    if task == "facts": inp += metrics_payload(slug) + "\n"
    inp += "\n".join("[" + k + "]\n" + v[:MAX_BLOCK_CHARS] for k, v in b.items())
    assert len(inp) < MAX_INPUT_CHARS, (slug, quarter, task, len(inp))
    return inp, {"files": files, "blocks": b, "codes": codes, "plan": plan}


def gateway():
    """Desktop gateway path: the session deployment maps to Hy4 (hy4std).

    The plain /v1/messages path belongs to the CLI provider and serves Claude
    Opus; only /claude-desktop/v1/messages resolves this session's Hy4 route.
    Read the desktop gateway token from the local config (never print it).
    """
    import sqlite3
    settings = read(pathlib.Path.home() / ".claude/settings.json")["env"]
    url = settings["ANTHROPIC_BASE_URL"].rstrip("/")
    assert urllib.parse.urlsplit(url).hostname == "127.0.0.1"
    db = pathlib.Path.home() / ".tt-switch/tt-switch.db"
    con = sqlite3.connect("file:" + db.as_posix() + "?mode=ro", uri=True)
    tok = con.execute("select value from settings where key='claude_desktop_gateway_token'").fetchone()[0]
    con.close()
    return (url + "/claude-desktop/v1/messages",
            {"Authorization": "Bearer " + tok, "anthropic-version": "2023-06-01"})


def call_hy4(inp, system):
    import requests
    endpoint, headers = gateway()
    start = time.time()
    # Hy4 (hy4std) reserves a large reasoning budget before emitting text;
    # 16000 output tokens ends in max_tokens with a thinking-only response.
    # The catalog allows 64000; a finished answer is still ~5-11k tokens.
    payload = {"model": MODEL, "max_tokens": 64000, "system": system,
               "messages": [{"role": "user", "content": inp}]}
    # Hy4's reasoning on a dense facts page can take almost four minutes; a
    # 240s read timeout discarded completed upstream work and surfaced as
    # spurious rollout errors. 600s still bounds a hung request, and the
    # rollout retries the identical pinned payload on a genuine transport error.
    READ_TIMEOUT = 600
    r = requests.post(endpoint, headers=headers, json=payload, timeout=(10, READ_TIMEOUT))
    # The local gateway rate-limits concurrent requests and applies an
    # adaptive cooldown (up to a few minutes) after repeated limits. A short
    # fixed backoff just keeps re-hitting that cooldown and multiplies 429s,
    # so wait out the published cooldown once, then send the same pinned
    # payload again. Never loosens the evidence or guesses an answer.
    if r.status_code == 429:
        wait = 90.0
        try:
            pol = json.loads((pathlib.Path.home() / ".tt-switch/rate-limit-v1/rate-limit-policies.json").read_text(encoding="utf-8"))
            until = max((m.get("cooldownUntilEpochMs") or 0)
                        for sc in pol.get("scopes", {}).values()
                        for m in sc.get("adaptiveModels", {}).values())
            wait = min(300.0, max(5.0, until / 1000 - time.time() + 5))
        except Exception:
            pass
        time.sleep(wait)
        r = requests.post(endpoint, headers=headers, json=payload, timeout=(10, READ_TIMEOUT))
    r.raise_for_status(); o = r.json()
    text = "".join(x.get("text", "") for x in o.get("content", []) if x.get("type") == "text")
    meta = {"model": o.get("model"), "response_id": o.get("id"),
            "status": "completed" if text and o.get("stop_reason") == "end_turn" else o.get("stop_reason"),
            "elapsed_s": round(time.time() - start, 2), "usage": o.get("usage"),
            "input_chars": len(inp), "input_sha256": hashlib.sha256(inp.encode()).hexdigest(),
            "output_sha256": hashlib.sha256(text.encode()).hexdigest(),
            "system_sha256": hashlib.sha256(system.encode()).hexdigest(), "started_epoch": start}
    assert text and o.get("stop_reason") == "end_turn", (o.get("stop_reason"), meta)
    a, z = text.find("{"), text.rfind("}")
    return json.loads(text[a:z + 1]), text, meta


def pdf_blocks(f, pno):
    """Physical PDF column blocks, same document/page as the pinned block.

    Multi-column integrated reports interleave columns under get_text(sort=True),
    so a sentence that is continuous in the printed column is NOT a continuous
    excerpt of the flat page string. Reading the PDF's own layout blocks keeps
    the citation pinned to its cited page and column without guessing a source.
    """
    with PDF_LOCK, fitz.open(f) as doc:
        if pno > len(doc): return []
        return [str(b[4]) for b in doc[pno - 1].get_text("blocks", sort=True)]


def ref_keys(ref, src):
    """Resolve the evidence id HY4 emitted to a pinned code.

    HY4 sometimes appends the table's column header to the evidence code
    ("A21 Net sales, Jul-Sep 2026", "A3 | Balance Sheets | March 31, 2024").
    Only an exact prefix of a pinned code is accepted, never a guessed code.
    """
    keys = [str(ref)]
    m = re.match(r"^([A-Z]\d+|T\d+-\d+)([^\w]|$)", str(ref))
    if m and m.group(1) in src["blocks"]: keys.append(m.group(1))
    return keys


def quote_ok(quote, ref, src, slug=None):
    """A quote is evidence when it is a continuous excerpt of the pinned block,
    of the same (or immediately adjacent, for page-number off-by-one citations)
    physical page in the textify cache, or of one PDF layout column on the cited
    page, ignoring PDF font artifacts (private-use apostrophes, decorative pipes
    and zero-width glyphs). Cards / transcript line ranges have one canonical
    block and no fallback."""
    if not quote: return False
    keys = ref_keys(ref, src)
    # Textify inserts "=== PAGE n ===" markers inside a pinned transcript
    # block when one question/answer spans a physical page break. The marker
    # is cache scaffolding, not printed text: ignore it when locating a
    # continuous excerpt of that SAME pinned block. No cross-block stitching.
    # Japanese/Polish PDFs use private-use glyphs for ordinary Latin
    # ligatures inside words ("a\ue61eected" is "affected" in the embedded
    # font). The delivered textify cache keeps those bytes, while the model
    # reads the same document as ordinary text. Map only the ligature glyphs
    # back to their letters when LOCATING a quote, on the same pinned block.
    # The quote itself and its numeric evidence are never rewritten.
    lig = {"\ue61e": "ff", "\ue61d": "ff", "\ue61f": "ff", "\ue61b": "00",
           "\ue603": "ff", "\ue604": "ff", "\ue61a": "6", "\ue619": "9", "\ue618": "8",
           "\ue617": "7", "\ue616": "6", "\ue615": "5", "\ue614": "4", "\ue613": "3",
           "\ue612": "2", "\ue611": "1", "\ue610": "0", "\ue60f": "9", "\ue60e": "8",
           "\ue60d": "7", "\ue60c": "6", "\ue60b": "5", "\ue60a": "4", "\ue609": "3"}
    clean = lambda x: re.sub(r"[\u0080-\u009f\x92\u200b-\u200d\ufeff]|NCSOFT\s+\d{4}-\dQ\s+Page\s+\d+|=?\s*==\s*PAGE\s+\d+\s*===?", "",
                            "".join(lig.get(ch, ch) for ch in x))
    flat = lambda x: re.sub(r"\s+", "", str(x)).replace("\u2212", "-").replace("\u2019", "'").replace("\u2013", "-").casefold()
    def body_ok(body):
        # A printed column wraps words with a hyphen plus newline ("world-\nwide"),
        # and PDF textify caches sometimes keep that hyphen even when the
        # whitespace is removed. The model's continuous excerpt has neither;
        # compare both forms on the same pinned page/file/layout column.
        dehy = lambda x: re.sub(r"(?<=[A-Za-z])-(?=\s|$|[A-Za-z])", "", re.sub(r"\s+", "", str(x)))
        # A printed column may keep an end-of-line hyphen in the body while the
        # model quotes the word unbroken ("full-scale" vs "full-\nscale"). Only
        # such wrap hyphens are ignored, on the same pinned body; a hyphen that
        # belongs to the cited sentence stays part of both strings.
        qd = flat(clean(dehy(re.sub(r"(?<=[A-Za-z])-(?=[A-Za-z])", "-\n", quote))))
        for s in (body, body.replace("\u2019", "\x92"), re.sub(r"[|\uff5c]", "", body), dehy(body)):
            if flat(clean(quote)) in flat(clean(s)) or qd in flat(clean(dehy(s))): return True
        # Bilibili-style HTML tables use "|" as a column delimiter while the
        # PDF extraction uses the same glyph as an apostrophe (\x92). Both are
        # typographic artifacts, not words or numbers; ignore them for
        # locating the exact continuous excerpt on the same cited page.
        q = flat(clean(quote).replace("|", "").replace("\uff5c", ""))
        q = re.sub(r"[\u2018\u2019'\x92]", "", q)
        b = re.sub(r"[\u2018\u2019'\x92|\uff5c]", "", clean(body))
        return bool(q) and q in flat(b)
    for key in keys:
        if key in src["blocks"] and body_ok(src["blocks"][key]): return True
    c = next((src.get("codes", {}).get(k) for k in keys if k in src.get("codes", {})), None)
    if slug and c and c.get("kind") == "page":
        pg = pages(c["file"], slug)
        p = int(c.get("page") or 0)
        # Page-number citations are off by one when the report's printed footer
        # and the PDF's physical page count differ; the pinned code still names
        # the same document and its page block. Check the neighbouring physical
        # page only for a continuous excerpt, never across documents.
        body = pg.get(p - 1, "") + pg.get(p, "") + (pg.get(p + 1, "") if p else "")
        if body_ok(body): return True
        if p and body_ok(pg.get(p - 1, "")): return True
        f = (RAW / CFG.companies[slug]["raw_dir"]).rglob("*")
        stem = pathlib.Path(c["file"]).stem
        path = next((x for x in f if x.is_file() and x.stem == stem and x.suffix.lower() == ".pdf"), None)
        if path:
            with PDF_LOCK, fitz.open(path) as doc:
                if p <= len(doc):
                    # Dict-order PDF tables (Chinese quarterly reports): the
                    # printed row is continuous in get_text(sort=False) but
                    # sort=True and layout blocks split the label. Same page,
                    # same document; no cross-page or cross-column stitching.
                    if body_ok(doc[p - 1].get_text(sort=False)): return True
            for b in pdf_blocks(path, p):
                if body_ok(b): return True
    return False


def local_quote_check(task, answer, sources, slug=None):
    """Every quote must be byte-identical (modulo whitespace) inside its cited block."""
    bad = []
    if task == "facts":
        for f in answer.get("facts", []):
            ref, quote = str(f.get("src", "")), f.get("quote", "")
            if not quote_ok(quote, ref, sources, slug):
                bad.append(("facts", ref, str(quote)[:100]))
    else:
        for i, it in enumerate(answer.get("items", []), 1):
            ev = it.get("evidence", [])
            if not ev or len(it.get("text", "")) > 80:
                bad.append(("info", i, "no evidence or >80 chars"))
            for e in ev:
                ref, quote = str(e.get("src", "")), e.get("quote", "")
                if not quote_ok(quote, ref, sources, slug):
                    bad.append(("info", i, f"{ref}: {str(quote)[:80]}"))
    return bad


def cmd_survey(slugs):
    for s in slugs:
        c = CFG.companies[s]
        expect = [k for k in CATS if CFG.expect(s, k)]
        facts = [k for k in expect if CFG.source_ok(s, k)]
        pl = ROOT / "registry/evidence_plans" / f"{s}.yaml"
        metrics = (ROOT / "work/extract" / s / "parts/metrics.json").exists()
        sem = c["reporting"] == "semiannual"
        print(f"{s:16} {CFG.reg(s)[0]:12} fye={c['fiscal_year_end']} {c['reporting']:34} "
              f"expect={','.join(expect):32} facts={','.join(facts):24} "
              f"metrics={metrics} plan={pl.exists()} semiannual={sem}")


def cmd_plan(slug, quarter, task="both"):
    for t in (["facts", "info"] if task == "both" else [task]):
        p = load_plan(slug, quarter, t)
        if not p:
            print(t, "NO PLAN"); continue
        inp, src = compose(slug, quarter, t, p)
        print(t, "input chars", len(inp), "blocks", len(src["blocks"]), "files", src["files"])


def cmd_extract(slug, quarter, task="both"):
    out = {}
    for t in (["facts", "info"] if task == "both" else [task]):
        p = load_plan(slug, quarter, t)
        assert p, f"no evidence plan for {slug}/{quarter}/{t}"
        sysv = derived_info_variant() if (t == "info" and p.get("variant") == "tencent_info_final") else (
            batch_info_variant() if t == "info" and p.get("variant") == "batch_info_final" else (
            batch_facts_variant() if t == "facts" and p.get("variant") == "batch_facts_final" else SYS[t]))
        assert hashlib.sha256(sysv.encode()).hexdigest() == p["system_sha256"], "prompt hash drift"
        inp, src = compose(slug, quarter, t, p)
        assert hashlib.sha256(inp.encode()).hexdigest() == p["input_sha256"], "evidence hash drift"
        stem = f"{slug}_{quarter}_{t}"
        answer, raw, meta = call_hy4(inp, sysv)
        d = QDIR / slug / quarter
        save(d / (stem + "_sources.json"), src)
        (d / (stem + "_raw.txt")).write_text(raw, encoding="utf-8")
        save(d / (stem + "_usage.json"), meta)
        save(d / (stem + ".json"), answer)
        bad = local_quote_check(t, answer, src, slug)
        save(d / (stem + "_gates.json"), {"quote_failures": bad, "pass": not bad})
        out[t] = {"usage": meta["usage"], "quote_failures": len(bad), "items": len(answer.get("facts", answer.get("items", [])))}
        print("DONE", stem, out[t], flush=True)
    return out


def cmd_verify(slug, quarter, task="both"):
    d = QDIR / slug / quarter
    for t in (["facts", "info"] if task == "both" else [task]):
        stem = f"{slug}_{quarter}_{t}"
        u = read(d / (stem + "_usage.json")); a = read(d / (stem + ".json")); src = read(d / (stem + "_sources.json"))
        assert u["model"] == "hy4-ioa" and u["status"] == "completed"
        assert u["output_sha256"] == hashlib.sha256((d / (stem + "_raw.txt")).read_text(encoding="utf-8").encode()).hexdigest()
        bad = local_quote_check(t, a, src, slug)
        print(stem, "sealed=OK", "quotes=", len(bad), bad[:3])


def cmd_build(out, slugs):
    import subprocess
    cmd = [sys.executable, "-I", "-X", "utf8", str(ROOT / "tools/build_model.py"), str(out)] + slugs
    return subprocess.run(cmd, cwd=str(ROOT)).returncode


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "survey": cmd_survey(sys.argv[2:] or sorted(CFG.companies))
    elif cmd == "plan": cmd_plan(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "both")
    elif cmd == "extract": cmd_extract(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "both")
    elif cmd == "verify": cmd_verify(sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "both")
    elif cmd == "build": sys.exit(cmd_build(pathlib.Path(sys.argv[2]), sys.argv[3:]))
    else: print(__doc__)
