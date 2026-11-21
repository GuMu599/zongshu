"""成稿装配与证据审计：把离线检索切片变成「按证据档位分级、逐字可回溯」的综述骨架。

用法：
    python -m litreview review --cell 计算机/AI --limit 12
    python -m litreview review --check

产物：review_draft.md（骨架）/ review_audit.md（审计）/ review_ledger.json（账本）
      / review_chain.html（自包含单页证据链，论点→逐字片段→页码→出处）。

设计约束（与 .qoder/skills/litreview-evidence/SKILL.md 的硬规则一一对应）：
  * 只吃离线数据（litreview_out/rows/ 的原始切片 + 已校验全文缓存），现场零花费、零同步抓取；
  * 档位由实测决定：全文档 = 四重校验通过且抽出正文，摘要档 = 有摘要无全文，元数据档只进参考文献；
  * 表述强度跟档位走：带数值/方法/样本量的句子必须落在已核验全文的具体页上，摘要只支撑结论级转述；
  * 骨架与审计两份产物互相核对：审计不过就不许声称完成，缺口要显式列出来而不是被措辞盖掉。
"""

import html
import json
import os
import re
import unicodedata
from collections import OrderedDict

from . import config as C
from . import evidence
from . import fetch
from . import gate
from . import verify

CITE_RE = re.compile(r'<cite\b([^>]*?)>(.*?)</cite>', re.S | re.I)
ATTR_RE = re.compile(r'(\w+)\s*=\s*"([^"]*)"')
FAMILIES = [
    ("综述/述评", r"review|survey|综述|述评|进展|研究现状"),
    ("基准与数据集", r"benchmark|dataset|baseline|基准|数据集"),
    ("系统/框架", r"system|framework|platform|architecture|架构|系统|平台"),
    ("模型与方法", r"model|network|learning|algorithm|method|算法|模型|学习|训练"),
]


def _clean(s):
    s = unicodedata.normalize("NFKC", s or "")
    return re.sub(r"\s+", " ", s).strip()


def _has_numbers(s):
    return bool(re.search(r"\d", _clean(s)))


def rows_dir_default():
    return os.path.join(C.OUT, "rows")


def load_row(path):
    """rows/<学科>__<侧>.json -> (works, meta)。顶层是 {"meta":…, "rows":[…]}。"""
    with open(path, encoding="utf-8") as f:
        blob = json.load(f)
    if isinstance(blob, list):
        return blob, {}
    return (blob.get("rows") or blob.get("works") or []), (blob.get("meta") or {})


def row_files(rdir=None, cell=""):
    rdir = rdir or rows_dir_default()
    want = _clean(cell).lower()
    out = []
    if os.path.isdir(rdir):
        for fn in sorted(os.listdir(rdir)):
            if not fn.endswith(".json"):
                continue
            if want and want not in fn[:-5].lower():
                continue
            out.append(os.path.join(rdir, fn))
    return out


def pool_from_rows(rdir=None, cell=""):
    """跨切片合并候选池：同一文献在 en/zh 两侧都出现时只留一条，两侧都记账。"""
    rdir = rdir or rows_dir_default()
    pool, metas = {}, {}
    for p in row_files(rdir, cell):
        rows, meta = load_row(p)
        side = (meta.get("side") or os.path.basename(p)[:-5].rsplit("__", 1)[-1]).lower()
        key = "%s__%s" % (meta.get("disc") or os.path.basename(p)[:-5].split("__")[0], side)
        metas.setdefault(key, meta)
        for w in rows:
            wid = w.get("id") or w.get("doi") or ""
            if not wid:
                continue
            e = pool.get(wid)
            if e is None:
                pool[wid] = {"work": w, "sides": {side}}
            else:
                e["sides"].add(side)
    return pool, metas


def cache_path(work):
    """离线找已缓存的全文文件：只认 pdf_url 脱敏后的那条路径，不去联网。"""
    url = gate.pdf_url(work)
    if not url:
        return "", "pdf"
    route = "xml" if (url.endswith(".xml") or "PMC" in url) else "pdf"
    p = fetch._path(url, ".xml" if route == "xml" else ".pdf")
    if os.path.exists(p):
        return p, route
    return "", route


def judge(work):
    """先闸门定档，再用本地文件复核定档；返回 verify.corpus_from_row 能直接吃的样本记录。"""
    gr = gate.screen(work)
    wid = work.get("id") or work.get("doi") or ""
    title = _clean(work.get("title") or work.get("display_name") or "")
    abst = gate.abstract_text(work)
    rec = {"work": wid, "title": title, "doi": work.get("doi") or "",
           "host": gr.host, "url": gr.url, "route": gr.route,
           "has_abstract": bool(abst), "abstract": abst,
           "year": work.get("publication_year") or 0,
           "cited": work.get("cited_by_count") or 0,
           "type": work.get("type") or "",
           "tier_gate": gr.tier, "gate_kind": gr.kind, "gate_reasons": list(gr.reasons),
           "low_signal": gr.low_signal, "path": "", "verdict": "", "pages": 0,
           "text_len": 0, "is_pdf": False, "complete": False}
    if gr.tier == "skip":
        return rec
    if gr.tier != "fulltext" or not gr.url:
        rec["verdict"] = "no_fulltext"
        return rec
    path, route = cache_path(work)
    if not path:
        rec["verdict"] = "not_cached"
        return rec
    chk = fetch.inspect_file(path)
    rec.update({"path": path, "route": route, "verdict": chk["verdict"],
                "pages": chk["pages"], "text_len": chk["text_len"],
                "is_pdf": chk["is_pdf"], "complete": chk["complete"],
                "recheck_error": chk.get("error") or ""})
    return rec


def tier_of(rec):
    """档位只认复核结论：verdict=ok 且抽出正文才算全文档（其余降档，不许硬撑）。"""
    if rec["verdict"] == "ok" and rec["text_len"] >= fetch.MIN_TEXT:
        return "fulltext"
    if rec["has_abstract"]:
        return "abstract"
    return "metadata"


def merge_intent(metas):
    """把多份切片的检索意图并成一个方向；没有计划文件时返回 None（退回通用偏好抽句）。"""
    terms, slots, avoid = [], [], []
    for m in (metas or {}).values():
        it = m.get("intent") or {}
        terms += list(it.get("terms") or [])
        slots += list(it.get("slots") or [])
        avoid += list(it.get("avoid") or [])
    uniq = lambda xs: list(OrderedDict.fromkeys(str(x) for x in xs))
    if not (terms or slots or avoid):
        return None
    return {"terms": uniq(terms), "slots": uniq(slots), "avoid": uniq(avoid)}


def doc_relevance(rec, want):
    """篇级方向命中：标题命中比摘要命中值钱，完全不沾方向的排到最后但不丢弃。"""
    if not want["terms"]:
        return 0
    title, abst = _clean(rec.get("title") or ""), _clean(rec.get("abstract") or "")
    return sum(3 * (t.lower() in title.lower()) + (t.lower() in abst.lower()) for t in want["terms"])


def select(pool, limit=40, intent=None):
    """取样：闸门先放行，有方向先按方向命中排，其次被引降序，再用摘要/元数据档补齐。"""
    want = intent_of({"title": ""}, intent)
    judged = [judge(w) for w in (e["work"] for e in pool.values())]
    kept = [r for r in judged if r["tier_gate"] != "skip"]
    key = lambda r: (-doc_relevance(r, want), -r["cited"], -r["year"], r["work"])
    full = sorted([r for r in kept if tier_of(r) == "fulltext"], key=key)
    rest = sorted([r for r in kept if tier_of(r) != "fulltext"], key=key)
    if len(full) >= limit:
        return full[:limit], judged, kept
    return full + rest[: limit - len(full)], judged, kept


def family_of(rec):
    hay = _clean(rec["title"] + " " + rec["abstract"])
    return next((n for n, rx in FAMILIES if re.search(rx, hay, re.I)), "其他/未归类")


_AFFIL_RE = re.compile(r"(?i)^(\s*(\d+[,\.]|\[\d+\])\s*)?"
                      r"(department|school|institute|college|laborator|center|centre|"
                      r"university|universit|affiliation|correspondence|keywords?|abstract"
                      r"|license|doi|arxiv|received|accepted|copyright|how to cite)")
_REF_RE = re.compile(r"(?i)\[\d+\]\s*\S|\[[JCMEA]\]\.|\[C\]//|doi\s*:"
                     r"|\[(CrossRef|PubMed|Google Scholar|HTML|xml)\]"
                     r"|\bissn\b|\bisbn\b")
# 「年, 卷, 页.」只认出现在行尾：正文里 "in 2023, 7 sites, 59 interviews" 不该被误杀
_MDPI_REF_RE = re.compile(r"\b(?:1[89]|20)\d{2}\s*,\s*\d{1,3}\s*,\s*\d{1,5}(?:[–\-—]\d+)?\.\s*$")
# ACS/化学式参考条目：作者缩写连排 + 「出版方: 城市, 年.」收尾，正文句极少长这样
_ACS_REF_RE = re.compile(r"^[A-Z][\w'’\-]{2,},\s*(?:[A-Z]\.)+[,;\s]"
                         r"|\b[A-Z][a-z]+,\s*[A-Z]\.\s+[A-Z][a-z]+[,;.]")
# 「Li, F.; Wei, Y. …」这类姓氏+缩写连排：单个可能是正文同位语，两个以上就是作者表
_ACS_AUTHOR_RUN_RE = re.compile(r"\b[A-Z][\w'’\-]{1,},\s*[A-Z]\.(?:\s*[A-Z]\.)*")
_YEAR_END_RE = re.compile(r"[,;:]\s*(?:1[89]|20)\d{2}\)?\s*[.。]\s*$")
_PUBLISHER_LOC_RE = re.compile(r"(?i)(universit\w*|institute|college|school|academy|press"
                               r"|center|centre|polytech\w*)\s*[:,]\s*[A-Z][a-z]+")
# 编号参考条目：「138. Lawson, A.E. … J. Res. Sci. Teach. 2002, 39,」——以序号开头 + 作者缩写，
# 正文句不会这样开头。实测这条被抽取层当成「RMSE=2002.0」（"J. Res." 的 Res 撞上 RMSE 的字符类）。
_NUM_REF_RE = re.compile(r"^\s*\d{1,3}[.、)]\s+[A-Z][A-Za-z'’\-]+,\s*(?:[A-Z]\.)+")
_CAPTION_RE = re.compile(r"(?i)^\s*(fig\.?|figure|tab\.?|table|scheme|chart|algorithm"
                         r"|listing|panel|step\s*\d)\s*[\d\.:]|^\s*(图|表)\s*\d|\s\|\s")
_BIBLIO_RE = re.compile(r"(?i)vol\.\s*\d|no\.\s*\d|pp\.\s*\d|et al\.?|;\s*\d{4}"
                        r"|\(\d{4}\)\s*[.;]|\(\d+\)\s*[A-Z][a-z]+,")
_CN_AFFIL_RE = re.compile(r"(大学|学院|研究院|研究所|中心)[^,，;；]{0,20}[,，;，]?"
                          r"\s*[\u4e00-\u9fff]{0,10}\s*\d{6}")
_PROSE_HINT = re.compile(r"(?i)\b(is|are|was|were|shows|showed|achieves|improves|reduces"
                         r"|reaches|yields|outperforms|reports|found|demonstrates|we|our)"
                         r"\b|(提高|降低|达到|超过|改善|减少|显示|表明|实验|结果|占)")
_NOISE_HINTS = ("creative commons", "open access", "check for updates", "downloaded from",
                "rights and permissions", "article published online", "references",
                "acknowledg")
_SENT_END = '.。!！?；;"”\'）]'


def _junk_line(t):
    """单位行、关键词行、许可声明、参考文献条目、图注表题都不算正文。

    不加这些过滤时，实测最先选中的是「1. 上海交通大学计算机学院…200240」这类邮编串、
    「[4]胡晓峰.AI 赋能客服热线…[J].」这类条目和「Fig. 4 | Synthetic testbed…」图注——
    它们又长又带数字，按行长和数字加分正好压过真句子。
    """
    if _AFFIL_RE.match(t) or _CN_AFFIL_RE.search(t) or _REF_RE.search(t):
        return True
    if _NUM_REF_RE.match(t):
        return True
    if _CAPTION_RE.search(t) or _BIBLIO_RE.search(t):
        return True
    # 「Larsen, A. …; Technical University of Denmark: Kogens Lyngby, Denmark, 2000.」
    # 这类参考条目又长又带数字，实测会顶掉真句子，必须和 [4]/[J] 一样先踢掉
    if _ACS_REF_RE.search(t) or (_PUBLISHER_LOC_RE.search(t) and _YEAR_END_RE.search(t))\
            or _MDPI_REF_RE.search(t) or len(_ACS_AUTHOR_RUN_RE.findall(t)) >= 2:
        return True
    low = t.lower()
    if any(h in low for h in _NOISE_HINTS):
        return True
    if low.count("universit") >= 2 or "@" in t:
        return True
    if t.count(",") + t.count("，") + t.count("、") >= 5:
        return True
    return bool(re.match(r"(?i)^(ref|eq|www|http|issn|isbn)\b", t))


def _starts_clean(t):
    """换行截断的残句不能当引文：首字符要像句子开头（大写或汉字）；括号编号行多是参考文献。"""
    return bool(re.match(r"^[A-Z一-鿿「“]", t))


_TERM_RE = re.compile(r"[.。!！?；;]\s*$")
_MIN_SENT = 24
# 24 个字符是按拉丁词算的（约 4~5 个词）。汉字密度高，「航程由320km优化至96km」整句才 18 字，
# 用同一个门槛会把中文里最完整的结果句整批丢掉。
_MIN_SENT_CJK = 14


def sent_min_len(t):
    """这一句至少要多少字符才算说了件事——按句子是汉字为主还是拉丁为主分别定。

    「汉字为主」的判据只有一处（`evidence.is_cjk_text`），免得两条链路各算一套。
    """
    return _MIN_SENT_CJK if evidence.is_cjk_text(t) else _MIN_SENT


def _page_lines(doc, pg):
    return (doc.pages[pg - 1] or "").splitlines()


def _join(left, right):
    """跨行只补一个空格：归一化把换行折成空格，接出来的句子才可能逐字命中原文。

    排版断词（行尾连字符）不接——接完就和页面上的字符序列不一致，逐字回查必然失败，
    那种行在 best_span 里直接不当候选。"""
    return left + " " + right


def as_sentence(doc, pg, line, max_len=300):
    """把抽中的那一行扩成完整句子，扩完必须重新逐字回查；回查不过就退回原行。

    PDF 一行不等于一句：实测中文 PDF 常在 30 字上下硬换行，英文则在连字符处断词，
    只引一行会得到「…controlled scenar-」这种半截话，直接放进综述里就是事故。
    """
    lines = [ln.strip() for ln in _page_lines(doc, pg)]
    idx = None
    for k, ln in enumerate(lines):
        if _clean(ln) == line:
            idx = k
            break
    if idx is None:
        return line, pg
    parts, cur = [line], line
    k = idx - 1
    while k >= 0 and len(cur) < max_len and not _TERM_RE.search(cur):
        prev = _clean(lines[k])
        if len(prev) < 8 or _junk_line(prev):
            break
        parts.insert(0, prev)
        cur = _join(prev, cur)
        k -= 1
    k = idx + 1
    while k < len(lines) and len(cur) < max_len and not _TERM_RE.search(cur):
        nxt = _clean(lines[k])
        if len(nxt) < 4 or _junk_line(nxt):
            break
        parts.append(nxt)
        cur = _join(cur, nxt)
        k += 1
    if len(cur) > max_len:
        return line, pg
    hits, how = doc.locs(cur)
    if not hits or how == "prefix40":   # 只认整句逐字命中；前缀命中说明后半句接歪了
        return line, pg
    return _clean(cur), pg


SLOT_HINT = {
    "number": None,
    "method": re.compile(r"(?i)\b(method|approach|model|algorithm|framework|architecture"
                         r"|we propose|we design|formulat\w+)\b|方法|模型|算法|架构|提出|设计|建模"),
    "dataset": re.compile(r"(?i)\b(dataset|datasets|corpus|corpora|benchmark|instances"
                          r"|samples?|participants?|questionnaire)\b|数据集|语料|样本|问卷|实例"),
    "baseline": re.compile(r"(?i)\b(baseline|baselines|versus|vs\.?|state-of-the-art"
                           r"|compared? (?:with|to)|control(?:led)? group)\b|对照|对比|相比|优于|低于"),
    "limitation": re.compile(r"(?i)\b(limitation|drawback|fails? to|cannot|unable|error"
                             r"|worse|degrad\w*|remains? challenging|future work)\b"
                             r"|局限|不足|无法|误差|挑战|未来工作"),
    "cost": re.compile(r"(?i)\b(cost|costs|latency|runtime|time|seconds?|minutes?|hours?"
                       r"|gpu|energy|power)\b|成本|耗时|时延|功耗|能耗|小时"),
    "gain": re.compile(r"(?i)\b(improv\w+|reduc\w+|increas\w+|outperform\w*|gain|achieves?"
                       r"|reaches?)\b|提高|降低|达到|超过|改善|提升|减少"),
}
SLOT_ZH = {"number": "数值", "method": "方法", "dataset": "数据与样本", "baseline": "对照与基准",
           "limitation": "局限与失败", "cost": "成本与能耗", "gain": "收益幅度"}
_STOP = set(("the of and a to in for on with by that is are as we our it its this these from at "
             "be which can using used use study paper results result new based their its").split())


def intent_of(rec, intent=None):
    """方向优先取计划里的检索意图；没计划就退回这篇的标题词——至少不是无差别抽句。"""
    it = intent or {}
    terms = [t for t in (it.get("terms") or []) if len(str(t)) >= 2]
    src = "plan"
    if not terms:
        terms = [t for t in re.findall(r"[A-Za-z]{5,}|[一-鿿]{2,}", _clean(rec.get("title") or ""))
                 if t.lower() not in _STOP]
        src = "title"
    return {"terms": terms,
            "slots": [s for s in (it.get("slots") or []) if s in SLOT_HINT],
            "avoid": [str(a) for a in (it.get("avoid") or []) if a],
            "source": src}


def span_score(t, want, hits0=1):
    """以意图为主的打分：方向命中必须压过「行长+数字」这类通用偏好，否则换方向不会换证据。"""
    low = t.lower()
    nums = _has_numbers(t)
    s = evidence.line_score(t)
    if nums:
        s += 40
    if _PROSE_HINT.search(t):
        s += 30
    if hits0 >= 2:
        s += 20
    if t[-1] in _SENT_END:
        s += 20
    matched = [slot for slot in want["slots"]
               if (SLOT_HINT[slot].search(t) if SLOT_HINT[slot] else nums)]
    thits = sum(1 for term in want["terms"] if str(term).lower() in low)
    if matched:
        s += 260 * len(matched)
    if thits:
        s += 300 if want["source"] == "plan" else 90
        s += 60 * min(2, thits - 1)
    if any(a.lower() in low for a in want["avoid"]):
        s -= 10 ** 6
    return s, matched, thits


def slots_of(t, want):
    return span_score(t, want)[1]


def best_span(rec, doc, min_len=None, want_numbers=False, intent=None, exclude=()):
    """从已核验全文里挑一条支撑当前方向的正文句；页码取全部命中页的首个。

    偏好顺序来自实测：剔掉单位行/图注/参考文献，优先带叙述词和数字的整句，
    正文页（第 2 页起）让位给首页的标题区不算证据，句末带标点的整句优先于断行；
    计划给了方向时，两句不沾方向就不算这个方向的证据（宁缺毋滥）。
    """
    want = intent_of(rec, intent)
    ex = [e for e in (_clean(x) for x in exclude) if e]
    cands = []
    for pg, line in evidence.body_lines(doc.pages):
        t = _clean(line)
        need = min_len if min_len is not None else sent_min_len(t)
        if len(t) < need or len(t) > 300 or _junk_line(t) or not _starts_clean(t):
            continue
        # 断词行本身就支撑不了论点；已经引过的句子（含被它接成的整句）所在的行也不再引
        if t.endswith("-") or any(t in e or e in t for e in ex):
            continue
        if any(a.lower() in t.lower() for a in want["avoid"]):
            continue          # 作者点名不要的方向，命中即整句不作为证据，不只是降分
        if want_numbers and not _has_numbers(t):
            continue
        hits, _how = doc.locs(t)
        if not hits:
            continue
        score, matched, thits = span_score(t, want, hits[0])
        if want["source"] == "plan" and not matched and not thits:
            continue
        cands.append((score, t, hits[0]))
    if not cands:
        if want_numbers:
            return best_span(rec, doc, min_len, False, intent, exclude)
        return "", 0, []
    cands.sort(key=lambda x: (-x[0], x[2]))
    tight, loose = [], []
    for _score, t, pg in cands[:12]:
        sent, spg = as_sentence(doc, pg, t)
        cs = _clean(sent)
        if any(cs in e or e in cs for e in ex):
            continue
        # 接不成整句的残行只在全篇都找不到句末时才用：半截话进综述就是事故
        (tight if _TERM_RE.search(cs) else loose).append((sent, spg))
    picked = tight or loose
    if not picked:
        return "", 0, []
    quote, page = picked[0]
    alts = []
    for q, p in picked[1:4]:
        if _clean(q) == _clean(quote):
            continue
        hits, how = doc.locs(q)
        if hits and how != "prefix40":
            alts.append(q)
    return quote, page, alts


def claims_from(records, docs, intent=None, per_doc=3):
    """装配论点集：全文档按方向抽多点证据（逐字片段 + 页码），摘要档只出 conclusion，元数据档只出 reference。"""
    claims, dropped = [], []
    for r in records:
        tier = tier_of(r)
        if tier == "fulltext":
            doc = docs[r["work"]]
            want = intent_of(r, intent)
            rounds, used = [], set()
            q, p, alts = best_span(r, doc, want_numbers=True, intent=intent)
            if q:
                rounds.append((q, p, alts))
                used.add(_clean(q))
            while len(rounds) < max(1, per_doc):
                q2, p2, alts2 = best_span(r, doc, intent=intent, exclude=used)
                if not q2:
                    break
                rounds.append((q2, p2, alts2))
                used.add(_clean(q2))
            if not rounds:
                why = ("方向命中的句子抽不出来（计划 terms/slots 太窄）"
                       if intent and intent_of(r, intent)["source"] == "plan"
                       else "全文里抽不出可逐字定位的正文行")
                dropped.append((r["work"], "span_not_found", why))
                continue
            for i, (q, p, alts) in enumerate(rounds):
                claims.append({"text": q, "source": r["work"],
                               "need": "detail" if _has_numbers(q) else "conclusion",
                               "quote": q, "page": p, "tier": tier,
                               "family": family_of(r), "year": r["year"], "title": r["title"],
                               "slots": slots_of(q, want), "rank": i + 1,
                               "alt_spans": alts if i == 0 else []})
        elif tier == "abstract":
            snip = _short(r["abstract"], 200)
            claims.append({"text": snip, "source": r["work"], "need": "conclusion",
                           "quote": snip, "page": 0, "tier": tier,
                           "family": family_of(r), "year": r["year"], "title": r["title"],
                           "slots": [], "rank": 1, "alt_spans": []})
        else:
            claims.append({"text": r["title"], "source": r["work"], "need": "reference",
                           "quote": "", "page": 0, "tier": tier,
                           "family": family_of(r), "year": r["year"], "title": r["title"],
                           "slots": [], "rank": 1, "alt_spans": []})
    return claims, dropped


def _short(s, n=200):
    s = _clean(s)
    return s if len(s) <= n else s[:n].rstrip() + "…"


def parse_cites(md_text):
    """从成稿里读回 <cite id= page=>片段</cite> 锚点，复原成论点集（含页码）。"""
    out = []
    for m in CITE_RE.finditer(md_text or ""):
        attrs = dict(ATTR_RE.findall(m.group(1) or ""))
        q = _clean(m.group(2))
        if len(q) < 12:
            continue
        page = int(re.sub(r"\D", "", attrs.get("page") or "0") or 0)
        tier = attrs.get("tier") or "fulltext"
        need = "detail" if (tier == "fulltext" and _has_numbers(q)) else "conclusion"
        out.append({"text": q[:300], "source": attrs.get("id") or "", "need": need,
                    "tier": tier, "quote": q, "page": page})
    return out


def intent_line(sig):
    """把「这次是按什么方向抽的证据」写成一行：换方向必须肉眼可见，否则看不出是不是同一批句子。"""
    it = sig.get("intent")
    per = sig.get("per_doc", 3)
    if not it:
        return "方向：无计划 intent，按通用偏好抽句（每篇最多取 %d 条）" % per
    return "方向：intent terms=%s ｜ slots=%s ｜ avoid=%s（每篇最多取 %d 条）" % (
        "、".join(it["terms"]) or "无",
        "、".join(SLOT_ZH.get(s, s) for s in it["slots"]) or "无",
        "、".join(it["avoid"]) or "无", per)


def render_draft(records, claims, meta, cell, sort_label, since, direction=""):
    L = ["# 综述骨架（自动装配，未润色）", ""]
    L.append("- 口径：cell=`%s` ｜ sort=`%s` ｜ since=`%s` ｜ 候选池 %d 条" % (
        cell or "全部切片", sort_label, since, meta.get("pool", 0)))
    if direction:
        L.append("- %s" % direction)
    L.append("- 取样 %d 条：全文档 %d ｜ 摘要档 %d ｜ 元数据档 %d" % (
        len(records),
        sum(1 for r in records if tier_of(r) == "fulltext"),
        sum(1 for r in records if tier_of(r) == "abstract"),
        sum(1 for r in records if tier_of(r) == "metadata")))
    L.append("- 论点 %d 条：detail %d ｜ conclusion %d ｜ reference %d" % (
        len(claims),
        sum(1 for c in claims if c["need"] == "detail"),
        sum(1 for c in claims if c["need"] == "conclusion"),
        sum(1 for c in claims if c["need"] == "reference")))
    L.append("")
    L.append("> 本文件由 `python -m litreview review` 装配：每条形如 "
             "`<cite id=\"...\" page=\"...\">原文片段</cite>` 的锚点都能在已核验全文里逐字命中；"
             "摘要档只给结论级转述、不给数值；元数据档只进参考文献。润色与论证由作者完成，"
             "改写完必须再跑 `--check`。")
    L.append("")
    by_year = {}
    for c in claims:
        by_year.setdefault(c["year"], []).append(c)
    for y in sorted(by_year, reverse=True):
        L.append("## %s" % y)
        for c in by_year[y]:
            if c["need"] == "reference":
                L.append("- 仅元数据（进参考文献）：%s ｜ `%s` ｜ %s" % (
                    _clean(c["title"]), c["family"], c["source"]))
                continue
            if c["tier"] != "fulltext":
                head = "结论级转述（摘要档，不允许页码）"
            elif c["need"] == "detail":
                head = "细节论点（全文档 + 页码）"
            else:
                head = "全文档结论级论点"
            slots = c.get("slots") or []
            tag = (" ｜ 命中方向：" + "、".join(SLOT_ZH.get(s, s) for s in slots)) if slots else ""
            rank = (" ｜ 本篇第 %d 条" % c["rank"]) if c.get("rank", 1) > 1 else ""
            L.append("- %s ｜ %s ｜ `%s`%s%s" % (head, c["title"], c["family"], tag, rank))
            L.append('  <cite id="%s" page="%d" tier="%s">%s</cite>' % (
                c["source"], c["page"], c["tier"], c["quote"]))
            if c.get("alt_spans"):
                L.append("  - 同篇其它可定位片段：%s" % "；".join(
                    "「%s」" % _short(a, 60) for a in c["alt_spans"]))
            L.append("")
    return "\n".join(L) + "\n"


def render_audit(rep, claims, records, dropped, uncov, cell, sort_label, since):
    L = ["# 引文一致性审计", ""]
    L.append("- 口径：cell=`%s` ｜ sort=`%s` ｜ since=`%s`" % (cell or "全部切片", sort_label, since))
    L.append("- 论点 %d 条：可逐字回溯 %d ｜ 违规 %d（检出率 %s）" % (
        rep.total, rep.clean, len(rep.findings),
        "%.1f%%" % (100.0 * rep.clean / rep.total) if rep.total else "n/a"))
    L.append("- 档位分布：fulltext %d ｜ abstract %d ｜ metadata %d" % (
        sum(1 for r in records if tier_of(r) == "fulltext"),
        sum(1 for r in records if tier_of(r) == "abstract"),
        sum(1 for r in records if tier_of(r) == "metadata")))
    L.append("- 抽样内无法成句的条目：%d" % len(dropped))
    L.append("")
    L.append("## 覆盖缺口（显式，不靠措辞掩盖）")
    for k, v in uncov.items():
        L.append("- %s：%s" % (k, v))
    L.append("")
    if rep.findings:
        L.append("## 违规明细（按类型）")
        by = {}
        for f in rep.findings:
            by.setdefault(f.kind, []).append(f)
        for k in sorted(by):
            L.append("- `%s` ×%d" % (k, len(by[k])))
            for f in by[k][:5]:
                L.append("  - `%s` ｜ 「%s」 ｜ %s" % (f.source, _short(f.claim, 60), f.detail))
    else:
        L.append("全部论点逐字可回溯。")
    return "\n".join(L) + "\n"


TIER_ZH = {"fulltext": "全文档", "abstract": "摘要档", "metadata": "元数据档"}
NEED_ZH = {"detail": "细节论点", "conclusion": "结论级转述", "reference": "仅进参考文献"}

CSS = """
:root{color-scheme:light dark;--fg:#1b1b1f;--mut:#6b6b76;--bd:#d8d8e0;--bg:#fff;--ok:#0a7d3c;--bad:#b3261e}
@media (prefers-color-scheme:dark){:root{--fg:#e8e8ee;--mut:#9a9aa6;--bd:#3a3a46;--bg:#16161a;--ok:#4ecb80;--bad:#ff6b61}}
body{margin:0 auto;padding:28px 20px 80px;max-width:900px;background:var(--bg);color:var(--fg);
font:15px/1.65 -apple-system,"Segoe UI","Noto Sans CJK SC","Microsoft YaHei",sans-serif}
h1{font-size:22px;margin:0 0 4px}
.sig{color:var(--mut);font-size:13px;margin:0 0 20px}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin:0 0 22px}
.stat{border:1px solid var(--bd);border-radius:8px;padding:8px 14px;min-width:96px}
.stat b{display:block;font-size:20px}
.stat span{color:var(--mut);font-size:12px}
.gaps{border:1px solid var(--bd);border-radius:8px;padding:12px 16px;margin:0 0 26px;font-size:14px}
.gaps h2,.claims h2{font-size:15px;margin:0 0 8px}
.gaps ul{margin:0;padding-left:20px}
details{border:1px solid var(--bd);border-left-width:4px;border-radius:8px;margin:0 0 10px;padding:0}
details.ok{border-left-color:var(--ok)}
details.bad{border-left-color:var(--bad);background:rgba(179,38,30,.06)}
summary{cursor:pointer;padding:10px 14px;list-style:none}
summary::-webkit-details-marker{display:none}
.badge{display:inline-block;font-size:11px;padding:1px 7px;border-radius:9px;border:1px solid var(--bd);
color:var(--mut);margin-right:6px;vertical-align:2px;white-space:nowrap}
.badge.need{color:var(--fg);border-color:var(--fg)}
.page{float:right;color:var(--mut);font-size:12px}
.q{display:block;margin:6px 0 0}
.ev{padding:0 14px 12px;font-size:14px}
.ev blockquote{margin:6px 0;padding:8px 12px;border-left:3px solid var(--bd);color:var(--fg);
font-family:ui-monospace,Consolas,monospace;font-size:13px;overflow-wrap:anywhere}
.ev .alt{color:var(--mut);font-size:12px;margin:4px 0 0}
.ev .src{color:var(--mut);font-size:13px;margin:8px 0 0;overflow-wrap:anywhere}
.ev a{color:var(--fg)}
footer{color:var(--mut);font-size:12px;margin-top:28px;border-top:1px solid var(--bd);padding-top:12px}
"""


def render_html(ledger):
    """自包含单页证据链：论点 → 逐字片段 → 页码 → 出处，全部内联，无外部资源、不靠 JS。"""
    sig, cnt = ledger["signature"], ledger["counts"]
    rec_by = {r["work"]: r for r in ledger["records"]}
    by_src = {}
    for f in ledger["findings"]:
        by_src.setdefault(f["source"], []).append(f)
    esc = html.escape
    L = ['<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">',
         '<meta name="viewport" content="width=device-width,initial-scale=1">',
         "<title>综述证据链 ｜ %s</title>" % esc(sig.get("cell") or "全部切片"),
         "<style>%s</style></head><body>" % CSS,
         "<h1>综述证据链</h1>",
         '<p class="sig">cell=`%s` ｜ sort=`%s` ｜ since=`%s` ｜ 实现 %s ｜ 取样 %s 条 / 候选池 %s 条</p>' % (
             esc(sig.get("cell") or "全部切片"), esc(",".join(sig.get("sort", []))),
             esc(",".join(sig.get("since", []))), esc(sig.get("impl", "")),
             esc(str(cnt["sampled"])), esc(str(sig.get("pool", "")))),
         '<p class="sig">%s</p>' % esc(intent_line(sig)),
         '<div class="stats">']
    stats = [("论点", cnt["claims"]), ("可逐字回溯", cnt["clean"]),
             ("违规", cnt["violations"]), ("抽样内无法成句", cnt["dropped"])]
    stats += [("全文档", ledger["tiers"].get("fulltext", 0)),
              ("摘要档", ledger["tiers"].get("abstract", 0)),
              ("元数据档", ledger["tiers"].get("metadata", 0))]
    for k, v in stats:
        L.append('<div class="stat"><b>%s</b><span>%s</span></div>' % (esc(str(v)), esc(k)))
    L.append("</div>")
    L.append('<div class="gaps"><h2>覆盖缺口（显式，不靠措辞掩盖）</h2><ul>')
    for k, v in ledger["uncov"].items():
        L.append("<li>%s：%s</li>" % (esc(k), esc(v)))
    L.append("</ul></div>")
    L.append('<div class="claims"><h2>论点 %d 条（点开看逐字片段与出处）</h2>' % cnt["claims"])
    for c in ledger["claims"]:
        bad = by_src.get(c["source"], [])
        L.append('<details class="%s"><summary>' % ("bad" if bad else "ok"))
        L.append('<span class="page">%s</span>' % ("第 %d 页" % c["page"] if c["page"] else "无页码"))
        L.append('<span class="badge need">%s</span><span class="badge">%s</span>' % (
            esc(NEED_ZH.get(c["need"], c["need"])), esc(TIER_ZH.get(c.get("tier"), c.get("tier")))))
        slots = c.get("slots") or []
        if slots:
            L.append('<span class="badge">%s</span>' % esc(
                "方向：" + "、".join(SLOT_ZH.get(s, s) for s in slots)))
        if c.get("rank", 1) > 1:
            L.append('<span class="badge">本篇第 %d 条</span>' % c["rank"])
        L.append('<span class="q">%s</span></summary><div class="ev">' % esc(_short(c["text"], 120)))
        L.append('<p class="alt">%s</p>' % (
            "逐字片段（detail 级论点就是原文句子本身，不改写）" if c["quote"] == c["text"]
            else "支撑本论点的逐字片段"))
        L.append("<blockquote>%s</blockquote>" % esc(c["quote"] or "（无逐字片段：档位不允许）"))
        for a in c.get("alt_spans") or []:
            L.append('<p class="alt">同篇其它可定位片段 ｜ %s</p>' % esc(a))
        for f in bad:
            L.append('<p class="alt">违规 %s ｜ %s</p>' % (esc(f["kind"]), esc(f["detail"])))
        r = rec_by.get(c["source"], {})
        links = []
        if r.get("doi"):
            links.append('<a href="%s">DOI</a>' % esc(r["doi"]))
        if r.get("url"):
            links.append('<a href="%s">原文</a>' % esc(r["url"]))
        links = " · ".join(links) or '<a href="%s">OpenAlex</a>' % esc(c["source"])
        L.append('<p class="src">%s ｜ %s ｜ %s ｜ 本机缓存 <code>%s</code></p>' % (
            esc(r.get("title") or c.get("title") or c["source"]), links,
            esc(" ".join(x for x in (r.get("host", ""), c.get("family", "")) if x)),
            esc(r.get("path") or "无（该档不声称读过全文）")))
        L.append("</div></details>")
    L.append("</div>")
    L.append('<footer>由 <code>python -m litreview review</code> 离线装配：'
             '检索切片与全文缓存在本机已核验，本页不联网取数、不重新下载。</footer>')
    L.append("</body></html>")
    return "\n".join(L)


def coverage_gaps(records, claims, judged, kept, intent=None):
    fams = {c["family"] for c in claims}
    miss = sorted({n for n, _ in FAMILIES} - fams)
    tiers = {t: sum(1 for r in records if tier_of(r) == t)
             for t in ("fulltext", "abstract", "metadata")}
    n = len(records) or 1
    detail = sum(1 for c in claims if c["need"] == "detail")
    ft = [c for c in claims if c.get("tier") == "fulltext"]
    hit = sum(1 for c in ft if c.get("slots"))
    g = {
        "全文占取样": "%d/%d = %.1f%%" % (tiers["fulltext"], len(records),
                                        100.0 * tiers["fulltext"] / n),
        "detail级论点": "%d 条（占论点 %.1f%%，取样 %d 篇）" % (
            detail, 100.0 * detail / (len(claims) or 1), len(records)),
        "方法族缺口": "、".join(miss) if miss else "无（四类方法族都有条目）",
        "闸门拦截": "%d 条被闸门跳过（已知 403 主机 / pdf_url 实为 HTML / 低信号中文站）" % (
            len(judged) - len(kept)),
        "缓存缺口": "%d 条闸门判为可下载但本机没有全文缓存" % sum(
            1 for r in judged if r["tier_gate"] == "fulltext" and r["verdict"] == "not_cached"),
    }
    if intent:
        g["方向意图"] = "计划 intent：terms %d 个 ｜ slots %s ｜ avoid %d 个 ｜ 全文档论点命中方向槽位 %d/%d 条" % (
            len(intent["terms"]),
            "、".join(SLOT_ZH.get(s, s) for s in intent["slots"]) or "无",
            len(intent["avoid"]), hit, len(ft))
    else:
        g["方向意图"] = "无计划 intent：按通用偏好抽句，换方向不会换证据（要在 plan.json 里写 intent）"
    return g


def run(cell="", limit=40, out_dir="", rdir=None, quiet=False, per_doc=3):
    rdir = rdir or rows_dir_default()
    out_dir = out_dir or os.path.join(C.OUT, "review")
    os.makedirs(out_dir, exist_ok=True)

    pool, metas = pool_from_rows(rdir, cell)
    sort_label = sorted({m.get("sort", "") for m in metas.values()} - {""})
    since_label = sorted({str(m.get("since", "")) for m in metas.values()} - {""})
    intent = merge_intent(metas)
    records, judged, kept = select(pool, limit, intent)
    docs = {r["work"]: evidence.load(
        {"path": r["path"], "route": r["route"]}, r["title"]) for r in records
        if tier_of(r) == "fulltext"}
    claims, dropped = claims_from(records, docs, intent, per_doc)
    uncov = coverage_gaps(records, claims, judged, kept, intent)

    cor = verify.corpus_from_row({"samples": records})
    rep = verify.audit([verify.Claim(c["text"], c["source"], c["need"], c["quote"], c["page"])
                        for c in claims], cor)

    sig = {"cell": cell, "sort": sort_label, "since": since_label,
           "impl": fetch.IMPL, "limit": limit, "pool": len(pool),
           "intent": intent, "per_doc": per_doc}
    md = render_draft(records, claims, {"pool": len(pool)}, cell,
                      ",".join(sort_label), ",".join(since_label), intent_line(sig))
    audit_md = render_audit(rep, claims, records, dropped, uncov, cell,
                            ",".join(sort_label), ",".join(since_label))

    files = {
        "draft": os.path.join(out_dir, "review_draft.md"),
        "audit": os.path.join(out_dir, "review_audit.md"),
        "ledger": os.path.join(out_dir, "review_ledger.json"),
        "chain": os.path.join(out_dir, "review_chain.html"),
    }
    with open(files["draft"], "w", encoding="utf-8") as f:
        f.write(md)
    with open(files["audit"], "w", encoding="utf-8") as f:
        f.write(audit_md)
    ledger = {"signature": sig,
              "counts": {"sampled": len(records), "claims": rep.total, "clean": rep.clean,
                         "violations": len(rep.findings), "dropped": len(dropped)},
              "verdicts": _count(r["verdict"] for r in judged),
              "tiers": _count(tier_of(r) for r in records),
              "needs": _count(c["need"] for c in claims),
              "uncov": uncov,
              "records": records,
              "claims": claims,
              "findings": [{"kind": f.kind, "source": f.source,
                            "claim": _short(f.claim, 200), "detail": f.detail}
                           for f in rep.findings]}
    with open(files["ledger"], "w", encoding="utf-8") as f:
        json.dump(ledger, f, ensure_ascii=False, indent=1)
    with open(files["chain"], "w", encoding="utf-8") as f:
        f.write(render_html(ledger))

    if not quiet:
        print(audit_md)
        print("产物：")
        for k, v in files.items():
            print("  %s -> %s" % (k, v))
    return ledger


def _count(it):
    out = {}
    for x in it:
        out[x or "-"] = out.get(x or "-", 0) + 1
    return out


def check(out_dir="", quiet=False):
    """对已装配的成稿做逐字回查：不重新检索、不重新下载，只验能不能对上原文。"""
    out_dir = out_dir or os.path.join(C.OUT, "review")
    led_path = os.path.join(out_dir, "review_ledger.json")
    with open(led_path, encoding="utf-8") as f:
        led = json.load(f)
    cor = verify.corpus_from_row({"samples": led["records"]})
    claims = parse_cites(open(os.path.join(out_dir, "review_draft.md"),
                              encoding="utf-8").read())
    rep = verify.audit([verify.Claim(c["text"], c["source"], c["need"], c["quote"], c["page"])
                        for c in claims], cor)
    lines = ["# 成稿逐字回查", "",
             "- 账本论点 %d ｜ 成稿锚点 %d ｜ 通过 %d ｜ 违规 %d" % (
                 led["counts"]["claims"], len(claims), rep.clean, len(rep.findings)),
             "- 口径：`%s`" % json.dumps(led["signature"], ensure_ascii=False)]
    if rep.findings:
        lines.append("")
        lines.append("## 违规")
        for f in rep.findings:
            lines.append("- `%s` ｜ 「%s」 ｜ %s ｜ %s" % (
                f.source, _short(f.claim, 60), f.kind, f.detail))
    else:
        lines.append("- 成稿每个锚点都在已核验全文里逐字命中，页码一致。")
    txt = "\n".join(lines) + "\n"
    path = os.path.join(out_dir, "review_check.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)
    if not quiet:
        print(txt)
    return {"claims": len(claims), "clean": rep.clean,
            "violations": [{"kind": f.kind, "source": f.source} for f in rep.findings],
            "file": path}


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(prog="python -m litreview review")
    ap.add_argument("--cell", default="", help="限定切片，如 计算机/AI")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--out", default="", help="产物目录，默认 litreview_out/review/")
    ap.add_argument("--check", action="store_true", help="对已装配成稿做逐字回查，不重新取数")
    a = ap.parse_args()
    if a.check:
        res = check(a.out)
        bad = res["violations"]
    else:
        res = run(cell=a.cell, limit=a.limit, out_dir=a.out)
        bad = res["counts"]["violations"]
    raise SystemExit(0 if not bad else 1)
