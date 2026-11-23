"""成稿后处理：插入对照表 + 把编号式的参考文献换成 GB/T 7714 式条目。

用法：
    python review_study/postprocess_article.py <article.md> --table table1.md [--refs]
                                              [--local-meta litreview_out/review-*/local_meta.json]

为什么要这一步：`dossier` 渲染只保证结构与引用关系，表格与参考文献元数据不在 draft.json 里；
但成品要能被读者读懂、被 QA 判为合格，所以由这个脚本补齐，且每次重渲后可重复执行。

两类编号两种来路，绝不混用：`W*` 是 OpenAlex id，联网按 id 批量补著录；`LOCAL-*` 是使用者
自备文献的内容编号，**不在任何数据库里**，只能离线读 review 写的 `local_meta.json`。缺项按
GB/T 7714 省略对应著录项，不编造作者、刊名或访问路径（本地文件没有公开访问路径）。
"""

import json
import os
import re
import sys

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from litreview import config as C  # noqa: E402

ART = sys.argv[1]
TABLE = sys.argv[sys.argv.index("--table") + 1] if "--table" in sys.argv else ""
LOCAL_ARG = sys.argv[sys.argv.index("--local-meta") + 1] if "--local-meta" in sys.argv else ""
DO_REFS = "--refs" in sys.argv

txt = open(ART, encoding="utf-8").read()


def load_local_meta():
    """找 local_meta.json：显式路径 > 成稿同目录 > 上一级 > litreview_out/ 各产物目录。"""
    d = os.path.dirname(os.path.abspath(ART))
    cand = [LOCAL_ARG, os.path.join(d, "local_meta.json"),
            os.path.join(os.path.dirname(d), "local_meta.json")]
    if os.path.isdir(C.OUT):
        cand += [os.path.join(C.OUT, n, "local_meta.json") for n in sorted(os.listdir(C.OUT))]
    for p in cand:
        if p and os.path.isfile(p):
            try:
                rows = json.load(open(p, encoding="utf-8"))
            except (OSError, ValueError) as e:
                sys.exit("local_meta.json 读不出（%s）：%s" % (p, e))
            return {r.get("work"): r for r in rows if r.get("work")}, p
    sys.exit("参考文献里有 LOCAL-* 编号，但没找到 local_meta.json："
             "用 --local-meta 指向 review 产物目录里的那份，别把裸编号留在成品里。")


def fmt_local(r):
    """自备文献条：只写确实有的著录项。"""
    names = [str(n) for n in (r.get("authors") or []) if str(n).strip()]
    if names:
        s = ", ".join(names[:3]) + (", et al" if len(names) > 3 else "")
        # 缩写式作者名本身以句点结尾（"Li, W."），再补句点就成了 "Li, W.."
        lead = s + ("" if s.endswith(".") else ".") + " "
    else:
        lead = ""
    title = (r.get("title") or "").strip().rstrip(".")
    kind = "[J]" if (r.get("journal") or "").strip() else "[EB/OL]"
    out = lead + title + kind
    venue = (r.get("journal") or "").strip()
    if venue:
        out += ". " + venue
        if r.get("year"):
            out += ", " + str(r["year"])
    else:
        out += (". " + str(r["year"])) if r.get("year") else ""
    vol, iss, pp = str(r.get("volume") or ""), str(r.get("issue") or ""), str(r.get("pages") or "")
    if vol or pp:
        out += (", " + vol) + ("(%s)" % iss if iss else "") + (": " + pp if pp else "")
    doi = (r.get("doi") or "").replace("https://doi.org/", "").strip()
    return out + (". DOI: " + doi if doi else "")


if TABLE and os.path.isfile(TABLE):
    table = open(TABLE, encoding="utf-8").read().strip()
    if "| 研究 |" not in txt:                     # 已插过就不重复
        m = re.search(r"表\s*1", txt)
        if m:
            j = txt.find("\n\n", m.end())
            txt = txt[:j + 2] + table + "\n\n" + txt[j + 2:]
            print("table inserted")

if DO_REFS and "## 参考文献" in txt:
    head, sep, refs = txt.partition("## 参考文献")
    # 一行里可能出现两个编号（条目既无 DOI 也无主机时，渲染会把原始 id 兜底打印），
    # 不去重就会多出一条文献并把后面的编号整体错开一位。
    ids = list(dict.fromkeys(re.findall(r"W\d{6,}|LOCAL-[0-9a-f]{8}", refs)))
    if not ids:
        print("refs already formatted; skip")
    else:
        wids = [i for i in ids if i.startswith("W")]
        local, local_src = {}, ""
        if len(wids) != len(ids):
            local, local_src = load_local_meta()
        works = {}
        if wids:                   # 纯自备文献的成稿不联网：没有要查的 id 就不该发请求
            params = {"filter": "openalex_id:" + "|".join(wids), "per-page": "200",
                      "select": "id,title,publication_year,authorships,primary_location,biblio,doi,type"}
            if C.MAILTO:
                params["mailto"] = C.MAILTO
            if C.API_KEY:
                params["api_key"] = C.API_KEY
            r = requests.get("https://api.openalex.org/works", params=params, timeout=(15, 90))
            r.raise_for_status()
            works = {w["id"].split("/")[-1]: w for w in r.json().get("results") or []}

        def authors(w):
            names = [a.get("author", {}).get("display_name", "") for a in w.get("authorships") or []]
            names = [n for n in names if n]
            if not names:
                return "佚名"
            # 著者串后面紧跟的 "%s. " 会补一个句点，这里再写 "et al." 就成了双句点。
            return ", ".join(names[:3]) + (", et al" if len(names) > 3 else "")

        def fmt(wid, w):
            b = w.get("biblio") or {}
            loc = w.get("primary_location") or {}
            venue = (loc.get("source") or {}).get("display_name") or \
                ((loc.get("landing_page_url") or "").split("/")[2] if loc.get("landing_page_url") else "")
            vol, iss = b.get("volume") or "", b.get("issue") or ""
            fp, lp = b.get("first_page") or "", b.get("last_page") or ""
            pages = "%s-%s" % (fp, lp) if fp and lp and lp != fp else fp
            tail = (", " + vol if vol else "") + ("(%s)" % iss if iss else "") + (": " + pages if pages else "")
            kind = "[J]" if (w.get("type") or "") == "article" else "[EB/OL]"
            doi = (w.get("doi") or "").replace("https://doi.org/", "")
            return "%s. %s%s. %s%s%s" % (authors(w), (w.get("title") or "").rstrip("."), kind,
                                         venue, tail, (". DOI: " + doi) if doi else "")

        def entry(i, wid):
            if wid.startswith("LOCAL-"):
                return "[%d] %s" % (i, fmt_local(local[wid]) if wid in local else wid)
            return "[%d] %s" % (i, fmt(wid, works[wid]) if wid in works else wid)

        lines = ["", ""] + [entry(i, wid) for i, wid in enumerate(ids, 1)] + [""]
        txt = head + sep.rstrip() + "\n" + "\n".join(lines)
        print("refs formatted", len(ids), "（联网 %d、自备 %d%s）" % (
            len(wids), len(ids) - len(wids), "，来路 " + local_src if local_src else ""))

open(ART, "w", encoding="utf-8").write(txt)
print("written", ART)
