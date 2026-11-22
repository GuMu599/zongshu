"""成稿后处理：插入对照表 + 把 OpenAlex 编号的参考文献换成 GB/T 7714 式条目。

用法：
    python review_study/postprocess_article.py <article.md> --table table1.md [--refs]

为什么要这一步：`dossier` 渲染只保证结构与引用关系，表格与参考文献元数据不在 draft.json 里；
但成品要能被读者读懂、被 QA 判为合格，所以由这个脚本补齐，且每次重渲后可重复执行。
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
DO_REFS = "--refs" in sys.argv

txt = open(ART, encoding="utf-8").read()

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
    ids = re.findall(r"W\d{6,}", refs)
    if not ids:
        print("refs already formatted; skip")
    else:
        params = {"filter": "openalex_id:" + "|".join(ids), "per-page": "200",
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
            return ", ".join(names[:3]) + (", et al." if len(names) > 3 else "")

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

        lines = ["", ""] + ["[%d] %s" % (i, fmt(wid, works[wid]) if wid in works else wid)
                            for i, wid in enumerate(ids, 1)] + [""]
        txt = head + sep.rstrip() + "\n" + "\n".join(lines)
        print("refs formatted", len(ids))

open(ART, "w", encoding="utf-8").write(txt)
print("written", ART)
