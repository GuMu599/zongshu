"""T6 分析层：把 extract.json 的记录变成主题切面、指标组合簇、时间演进、跨篇分歧与覆盖缺口。

用法：
    python -m litreview analyze --cell 主题-无人机配送
    python -m litreview analyzetest

产物：litreview_out/analysis/analysis.json（结构化）+ analysis.md（写作要读的归纳表）。

设计约束：
  * 输入只有已落盘的 `extract.json` 和 rows/ 的 meta（意图词、年份窗口、使用者原话）——
    零网络、零花费、零重新判定；档位与数值对不对在 T5 已自证，这里不重开一套口径（否则两处真相）。
  * 「抽取层不产生原文之外的字符串」在这层继续成立：出现的每个 work/页码/数值都必须是
    extract.json 里的某条记录，`check()` 用反向索引复算，索引里查不到的就是幻觉。
  * 簇按**指标组合**归，不按意图词归：实测同一主题里 `drone`/`delivery`/`routing` 各命中 4/5 篇，
    按意图词归簇等于一簇装下全池。意图词只用来报「切面命中率」——它反过来暴露检索式里
    哪些词在正文一个字都没出现。`review.FAMILIES` 那 4 类只决定成稿骨架的章节顺序，
    不能冒充主题归纳。
"""

import json
import os
import re
from collections import OrderedDict

from . import config as C
from . import evidence
from . import extract
from . import review

RULES = "2026-11-23a"
# 意图词命中率到这个比例以上只能算背景词，拿来分面等于把整池塞进一簇。
BG_RATIO = 0.6
# 同一指标同一量纲下，跨篇数值差多少才算「分歧」；低于它按测量口径差异看待，不报。
MIN_SPREAD = 0.25
# 一簇至少要两篇文献才叫「主题簇」：只有一篇的指标组合没有可对照对象，硬规则 18 下它既不能
# 报分歧，也不该逼出契约分节——上一条中学物理教材的契约里 51 个主题簇有 47 个是单篇，
# 照着写就是一篇一段的清单。单篇证据仍然计数（coverage/singleton_works），只是不进 sections 要求。
MIN_CLUSTER_WORKS = 2
NOUNIT = "(无单位)"
NOVALUE = "(未点名指标)"
# 意图里的 slot 怎么才算被证据填上：要么某个抽取字段非空，要么 span 里出现这些字面短语。
SLOT_PROBE = {
    "number": ("field", "value"),
    "method": ("field", "model"),
    "dataset": ("field", "dataset"),
    "baseline": ("text", ("baseline", "compared with", "against the", "对照", "相比", "对比")),
    "limitation": ("text", ("limitation", "however", "future work", "不足", "局限", "有待", "尚未")),
}
_UNIT_CANON = {
    "%": "%", "percent": "%", "percentage": "%", "个百分点": "%",
    "pp": "pp", "point": "count", "points": "count",
    "ms": "ms", "毫秒": "ms", "s": "s", "sec": "s", "secs": "s", "second": "s", "seconds": "s",
    "秒": "s", "min": "min", "minute": "min", "minutes": "min", "分钟": "min",
    "h": "h", "hour": "h", "hours": "h", "小时": "h",
    "km": "km", "公里": "km", "km/h": "km/h", "m/s": "m/s",
    "kwh": "kWh", "wh": "Wh", "mj": "MJ", "db": "dB", "倍": "x",
    "元": "CNY", "cny": "CNY", "rmb": "CNY", "¥": "CNY",
    "$": "USD", "usd": "USD", "dollar": "USD", "dollars": "USD", "美元": "USD", "€": "EUR",
}


def _num(x):
    return "—" if x is None else ("%.10g" % x)


def _short(work):
    """文献在表里的简称：只取 OpenAlex id 或原串尾段，不做任何改写。"""
    s = str(work or "")
    m = re.search(r"(W\d+|DOI:.*)$", s, re.I)
    return m.group(1) if m else s[-24:]


def canon_unit(u):
    """把单位折成可比较的形态：`percent`/`%`/`个百分点` 同键，`元` 与 `$` 不同键。

    量纲不同的两个数放一起算差异，报出来的「分歧」是假的，所以宁可分桶。
    """
    t = review._clean(u or "").lower().strip(".。;；")
    return _UNIT_CANON.get(t, t or NOUNIT)


def _trim(d):
    return {k: v for k, v in d.items() if k in ("work", "page", "value", "unit", "short")}


def ref(r):
    return {"work": r["work"], "short": _short(r["work"]), "page": r["page"],
            "value": r["value"], "unit": r["unit"], "n": r["n"], "year": r["year"],
            "title": r["title"][:60]}


def by_work(records):
    out = OrderedDict()
    for r in sorted(records, key=lambda x: (str(x["work"]), int(x["page"]))):
        out.setdefault(r["work"], []).append(r)
    return out


def work_text(rs):
    """一篇作品在这层可见的全部原文字面：标题 + 它自己那些 span（不含摘要，摘要属于档位判定）。"""
    return review._clean(" ".join([str(rs[0]["title"])] + [str(r["span"]) for r in rs])).lower()


def load(path=""):
    p = path or os.path.join(C.OUT, "extract", "extract.json")
    with open(p, encoding="utf-8") as f:
        blob = json.load(f)
    return blob.get("records") or [], (blob.get("signature") or {})


def meta_from_rows(rdir=None, cell=""):
    """只读 rows/ 的 meta：意图词、年份窗口和使用者原话的唯一来源，不重下、不重判。

    键必须带学科：只用 side 当键会让多个学科互相顶掉，合并出来就没方向了（实测 cell 留空时）。
    """
    metas = OrderedDict()
    since = 0
    req = ""
    for fn in review.row_files(rdir, cell):
        try:
            with open(fn, encoding="utf-8") as f:
                blob = json.load(f)
        except (ValueError, OSError):
            continue
        m = blob.get("meta") or {}
        if not m:
            continue
        base = os.path.basename(fn)[:-5]
        metas.setdefault(base if base.endswith(("_en", "_zh")) else
                         "%s__%s" % (m.get("disc") or base.split("__")[0], m.get("side") or "?"), m)
        y = int(m.get("since") or 0)
        if y:
            since = y if not since else min(since, y)
        req = req or review._clean(m.get("requirement") or "")
    return review.merge_intent(metas), since, req


def angles(records, terms):
    """意图词命中率：哪些词真是切面、哪些只是背景词、哪些在正文里根本没出现。"""
    works = by_work(records)
    texts = {w: work_text(rs) for w, rs in works.items()}
    out = []
    for t in OrderedDict.fromkeys(str(x) for x in (terms or [])):
        hit = sorted(w for w in texts if t.lower() in texts[w])
        ratio = len(hit) / float(len(texts)) if texts else 0.0
        out.append({"term": t, "works": hit, "df": len(hit),
                    "ratio": round(ratio, 3),
                    "role": ("未命中" if not hit else
                             "背景词" if ratio >= BG_RATIO else "区分词"),
                    "records": sum(len(works[w]) for w in hit)})
    return sorted(out, key=lambda a: (-a["df"], a["term"]))


def clusters(records):
    """按指标组合归簇：量同一组指标的作品是一族，写法上才能互相参照。"""
    works = by_work(records)
    groups = OrderedDict()
    for w, rs in works.items():
        key = tuple(sorted({r["metric"] or NOVALUE for r in rs}))
        g = groups.setdefault(key, {"label": "+".join(key), "metrics": list(key), "works": [],
                                    "records": 0, "years": {}, "zh": 0, "en": 0, "refs": []})
        g["works"].append(w)
        g["records"] += len(rs)
        for r in rs:
            g["years"][str(r["year"])] = g["years"].get(str(r["year"]), 0) + 1
            g["zh" if evidence.is_cjk_text(r["span"]) else "en"] += 1
            g["refs"].append(_trim(ref(r)))
    out = sorted(groups.values(), key=lambda g: (-g["records"], g["label"]))
    for g in out:
        # 单篇簇保留在产物里（覆盖度与「为什么没分节」要说得清），但不算主题簇
        g["solo"] = len(g["works"]) < MIN_CLUSTER_WORKS
    return out


def timeline(records, since=0):
    """年份 × 指标 × 量纲的取值区间：极值必须带锚点，不然「逐年上升」这种话没法核。"""
    years = OrderedDict()
    for r in sorted(records, key=lambda x: (int(x["year"] or 0), str(x["work"]), int(x["page"]))):
        y = int(r["year"] or 0)
        if not y:
            continue
        g = years.setdefault(str(y), {"year": y, "works": set(), "records": 0,
                                      "zh": 0, "up": 0, "down": 0, "metrics": {}})
        g["works"].add(r["work"])
        g["records"] += 1
        g["zh"] += evidence.is_cjk_text(r["span"])
        if r["dir"] in ("up", "down"):
            g[r["dir"]] += 1
        cell = g["metrics"].setdefault(r["metric"] or NOVALUE, {}).setdefault(
            canon_unit(r["unit"]), {"n": 0, "unit": r["unit"], "min": None, "max": None,
                                    "min_ref": None, "max_ref": None})
        cell["n"] += 1
        if r["value"] is not None:
            if cell["min"] is None or r["value"] < cell["min"]:
                cell["min"], cell["min_ref"] = r["value"], _trim(ref(r))
            if cell["max"] is None or r["value"] > cell["max"]:
                cell["max"], cell["max_ref"] = r["value"], _trim(ref(r))
    rows = []
    for k in sorted(years):
        g = years[k]
        g["works"] = sorted(g["works"])
        rows.append(g)
    ys = [g["year"] for g in rows]
    empty = []
    if ys:
        # 下界用检索窗口而不是"最早有记录的年份"：since=2023 却一条 2023 的数值都没有，
        # 这正是写作时要显式承认的缺口，把它藏进 lo=min(ys) 等于替语料圆场。
        lo = int(since) if since else min(ys)
        empty = [y for y in range(lo, max(ys) + 1) if str(y) not in years]
    return rows, empty


def method_matrix(records):
    """方法 × 指标对照。方法名只认论文自己点名的（`model` 字段），没点名就按文献成行并标明。

    拿主题名顶替方法名会让读者以为那篇论文写了方法——这是假归因，比空着更糟。
    """
    rows = OrderedDict()
    for r in sorted(records, key=lambda x: (str(x["work"]), int(x["page"]))):
        named = bool(r["model"])
        key = (r["model"] if named else _short(r["work"]), named)
        g = rows.setdefault(key, {"method": key[0], "named": named,
                                  "works": [], "cells": {}})
        if r["work"] not in g["works"]:
            g["works"].append(r["work"])
        g["cells"].setdefault(r["metric"] or NOVALUE, []).append(_trim(ref(r)))
    return sorted(rows.values(),
                  key=lambda x: (-sum(len(v) for v in x["cells"].values()), x["named"], x["method"]))


def conflicts(records):
    """跨篇数值分歧与方向相反：只在「同指标 + 同量纲 + 不同文献」之间比，并标出可比条件。

    数据集/方法名没对上时不算真冲突，报成「口径未对齐」——把两篇不同算例的数当成同一件事
    的两种结论，是综述里比数值错误更常见的错。没带单位的记录不参与比大小。
    """
    groups = OrderedDict()
    for r in sorted(records, key=lambda x: (str(x["metric"]), canon_unit(x["unit"]), str(x["work"]))):
        if r["value"] is None:
            continue
        groups.setdefault((r["metric"] or NOVALUE, canon_unit(r["unit"])), []).append(r)
    out = []
    for (metric, unit), rs in groups.items():
        if unit == NOUNIT:
            continue
        extremes = {}
        for w, sub in by_work(rs).items():
            vals = [x for x in sub if x["value"] is not None]
            extremes[w] = (min(vals, key=lambda x: x["value"]), max(vals, key=lambda x: x["value"]))
        best = None
        for w1 in extremes:
            for w2 in extremes:
                if w1 >= w2:
                    continue
                for a, b in ((extremes[w1][0], extremes[w2][1]), (extremes[w2][0], extremes[w1][1])):
                    if a["value"] == b["value"] or min(abs(a["value"]), abs(b["value"])) < 1e-12:
                        continue
                    spread = abs(b["value"] - a["value"]) / min(abs(a["value"]), abs(b["value"]))
                    lo, hi = (a, b) if a["value"] <= b["value"] else (b, a)
                    if spread >= MIN_SPREAD and (best is None or spread > best[0]):
                        best = (spread, lo, hi)
        dirs = {}
        for r in rs:
            if r["dir"] in ("up", "down"):
                dirs.setdefault(r["dir"], set()).add(r["work"])
        up, down = dirs.get("up", set()), dirs.get("down", set())
        # 同一篇自己既有升又有降，那是它报告了两种情形，不是跨篇矛盾
        opposed = bool(up and down and (up - down) and (down - up))
        same_ds = {r["dataset"] for r in rs if r["dataset"]}
        same_md = {r["model"] for r in rs if r["model"]}
        if len(same_ds) == 1 and len({r["work"] for r in rs if r["dataset"]}) > 1:
            cond = "同数据集"
        elif len(same_md) == 1 and len({r["work"] for r in rs if r["model"]}) > 1:
            cond = "同方法"
        else:
            cond = "口径未对齐（数据集/方法未点名或不同）"
        kind = []
        if opposed:
            kind.append("方向相反")
        if best:
            kind.append("数值分歧")
        if not kind:
            continue
        row = {"metric": metric, "unit": unit, "kind": "+".join(kind), "cond": cond,
               "spread": round(best[0], 4) if best else None, "records": len(rs),
               "works": sorted(extremes)}
        row["low"] = _trim(ref(best[1])) if best else None
        row["high"] = _trim(ref(best[2])) if best else None
        out.append(row)
    return sorted(out, key=lambda x: (x["metric"], x["unit"]))


def gaps(records, intent, since, ang, clusters, tl_empty, req=""):
    """缺口只报能由数据算出来的那几种：槽位有没有被填、指标是不是孤证、切面词命中没有、年份空窗、中文占比。"""
    g = []
    text = " ".join(str(r["span"]) for r in records).lower()
    for slot in (intent or {}).get("slots", []):
        probe = SLOT_PROBE.get(slot)
        if not probe:
            g.append({"gap": "方向要求里的 `%s` 没有探测口径，无法判定有没有证据" % slot,
                      "kind": "槽位", "close": "在 analysis.SLOT_PROBE 里给它定一个字段或字面短语判据"})
            continue
        if probe[0] == "field":
            n = sum(1 for r in records if r.get(probe[1]) not in (None, "", 0))
        else:
            n = sum(1 for ph in probe[1] if ph in text)
        g.append({"gap": "`%s`：%s" % (slot, "有 %d 处证据" % n if n else "0 处证据（成稿只能写成『未见报告』）"),
                  "kind": "槽位", "n": n,
                  "close": "" if n else "扩大 --limit / 换检索式，或在正文里显式承认这个维度缺数据"})
    for m in sorted({r["metric"] for r in records if r["metric"]}):
        ws = {r["work"] for r in records if r["metric"] == m}
        if len(ws) < 2:
            r = next(x for x in records if x["metric"] == m)
            g.append({"gap": "指标 `%s` 只有 1 篇全文数值支撑（%s 第 %d 页）"
                            % (m, r["work"], r["page"]),
                      "kind": "孤证", "close": "综述里这条只能写成个案，不能写成『研究表明』"})
    dead = [a["term"] for a in ang if a["role"] == "未命中"]
    nworks = len({r["work"] for r in records})
    # 没有任何数值记录时，「切面词 0 命中」是把分母当成了 0 篇文献：这不是语料没提到这些词，
    # 而是根本没有可核对的记录。此时不产出切面禁令，只在语言缺口里说明「无记录」。
    if nworks:
        if dead:
            g.append({"gap": "检索意图里 %d 个词在 %d 篇有数值记录的文献（标题+片段）里一次都没出现：%s"
                           % (len(dead), nworks, "、".join(dead)),
                      "kind": "切面", "terms": dead,
                      "close": "这些词只存在于检索式而不存在于证据句；成稿不要按它们分节"})
        bg = [a["term"] for a in ang if a["role"] == "背景词"]
        if bg:
            g.append({"gap": "%d 个意图词在 %d 篇有数值记录的文献里命中率≥%d%%，只能当背景词：%s"
                           % (len(bg), nworks, int(BG_RATIO * 100), "、".join(bg)),
                      "kind": "切面", "terms": bg, "close": "分面改用指标组合簇，别用这些词"})
    unnamed = sum(1 for r in records if not r["model"])
    if unnamed:
        g.append({"gap": "%d/%d 条记录没有论文点名的方法名，方法×指标只能按文献列"
                        % (unnamed, len(records)),
                  "kind": "方法", "close": "要写方法对照就得回全文点名方法的句子，或降档为『未点名方法』"})
    zh = sum(1 for r in records if evidence.is_cjk_text(r["span"]))
    if records:
        g.append({"gap": "中文侧数值记录 %d/%d 条" % (zh, len(records)), "kind": "语言",
                  "n": zh, "min_n": 2,
                  "close": "" if zh >= 2 else "中文全文多为首页摘要+标题串，需更多中文全文或降档为摘要级表述"})
    else:
        g.append({"gap": "中文侧数值记录 0 条（本轮没有任何数值记录，无法按语言分侧）", "kind": "语言",
                  "n": 0, "min_n": 2,
                  "close": "先确认抽取是否漏掉结果句；仍为 0 就按摘要级述评写，并在正文声明无数值证据"})
    for y in tl_empty:
        g.append({"gap": "%d 年没有任何全文数值记录（检索窗口 since=%s）" % (y, since or "未声明"),
                  "kind": "时间", "close": "按年切检索式，或承认这一年没有可核验的量化结果"})
    for name, pat in extract.METRICS:
        mt = re.search(pat, req or "", re.I)
        if mt and not any(r["metric"] == name for r in records):
            g.append({"gap": "要求里点到指标 `%s`（原话写作「%s」），但全文数值里没有它的记录"
                            % (name, mt.group(0)),
                      "kind": "指标", "close": "先分清是检索式没捞到还是词典没命中，再决定降档还是补检索"})
    # 编号与「写作必须承认」的标记都给结构化：写作层不许再去匹配上面那些中文句子的措辞。
    for i, x in enumerate(g, 1):
        x["id"] = "g%d" % i
        n = x.get("n")
        x["must_state"] = (n < x.get("min_n", 1)) if n is not None \
            else x["kind"] in ("孤证", "方法", "时间", "指标")
    return g


def check(res, records):
    """分析层自证：所有引用必须能在 extract.json 里查到，统计量必须能重算回来。"""
    idx = {(r["work"], int(r["page"]), r["value"]) for r in records}
    works = by_work(records)
    metrics_of = {w: {r["metric"] or NOVALUE for r in rs} for w, rs in works.items()}
    problems = []

    def _refs(where, rows):
        for x in rows:
            if x is None:
                continue
            if (x["work"], int(x["page"]), x["value"]) not in idx:
                problems.append("%s 的引用 %s 第 %s 页 %s 查不到" % (where, x["work"], x["page"], x["value"]))

    if res["signature"]["records"] != len(records):
        problems.append("记录数与 signature 不一致")
    seen = set()
    for c in res["clusters"] + res.get("singleton_clusters", []):
        if sum(len(works[w]) for w in c["works"]) != c["records"]:
            problems.append("簇 %s 的记录数与成员文献对不上" % c["label"])
        if set(c["label"].split("+")) != set(c["metrics"]):
            problems.append("簇名 %s 与它的指标集不一致" % c["label"])
        for w in c["works"]:
            if w not in works:
                problems.append("簇 %s 引了不存在的文献 %s" % (c["label"], w))
            elif metrics_of[w] != set(c["metrics"]):
                problems.append("簇 %s 里的 %s 实际量的不是这组指标" % (c["label"], _short(w)))
            seen.add(w)
        _refs("簇 %s" % c["label"], c["refs"])
    if seen != set(works):
        problems.append("有文献没被任何簇收到")
    for a in res["angles"]:
        hit = sorted(w for w in works if a["term"].lower() in work_text(works[w]))
        if a["df"] != len(hit) or a["works"] != hit:
            problems.append("切面词 %s 的命中文献复算不成（%d）" % (a["term"], a["df"]))
        role = "未命中" if not hit else (
            "背景词" if len(hit) / float(len(works)) >= BG_RATIO else "区分词")
        if a["role"] != role:
            problems.append("切面词 %s 的角色标错了" % a["term"])
    for row in res["timeline"]:
        for metric, m in row["metrics"].items():
            for unit, cell in m.items():
                _refs("时间线 %d 年 %s/%s" % (row["year"], metric, unit),
                      [cell["min_ref"], cell["max_ref"]])
    for row in res["matrix"]:
        _refs("对照表 %s" % row["method"], [x for v in row["cells"].values() for x in v])
        if row["named"]:
            if not any(r["model"] == row["method"] for r in records):
                problems.append("对照表里 %s 不是任何一条记录点名的方法" % row["method"])
        elif not any(r["work"] == row["method"] or _short(r["work"]) == row["method"]
                     for r in records):
            problems.append("对照表里出现来路不明的行标 %s" % row["method"])
    for k in res["conflicts"]:
        if len(k["works"]) < 2:
            problems.append("冲突 %s 只有 1 篇文献" % k["metric"])
        for side in ("low", "high"):
            x = k.get(side)
            if x is None:
                continue
            _refs("冲突 %s 的 %s" % (k["metric"], side), [x])
            if x["work"] not in k["works"]:
                problems.append("冲突 %s 的 %s 不在它的文献列表里" % (k["metric"], side))
        if k["unit"] == NOUNIT:
            problems.append("没带单位的指标 %s 不该进分歧比较" % k["metric"])
    for g in res["gaps"]:
        for w, pg in re.findall(r"(W\d+[0-9]*) 第 (\d+) 页", g["gap"]):
            if not any(str(r["work"]).endswith(w) and int(r["page"]) == int(pg) for r in records):
                problems.append("缺口描述里的锚点 %s 第 %s 页查不到" % (w, pg))
    return problems


def render(res):
    sig = res["signature"]
    L = ["", "=" * 96, "证据分析  %s" % json.dumps(sig, ensure_ascii=False), "=" * 96]
    L.append("主题切面（意图词在可见原文里的命中率；背景词不能拿来分节）")
    L.append("| 意图词 | 角色 | 命中文献 | 命中率 | 相关记录 |")
    L.append("| --- | --- | --- | --- | --- |")
    for a in res["angles"]:
        L.append("| %s | %s | %s | %.0f%% | %d |" % (
            a["term"], a["role"], "、".join(_short(w) for w in a["works"][:6]) or "-",
            a["ratio"] * 100, a["records"]))
    L.append("")
    L.append("指标组合簇（同组指标的作品才能互相参照；簇名直接由记录里的指标名拼成）")
    L.append("| 簇 | 文献数 | 记录数 | 年份 | 中文侧 |")
    L.append("| --- | --- | --- | --- | --- |")
    for c in res["clusters"]:
        L.append("| %s | %d | %d | %s | %d |" % (
            c["label"], len(c["works"]), c["records"], "、".join(sorted(c["years"])), c["zh"]))
    if res.get("singleton_clusters"):
        L.append("| （单篇指标组合，不成簇）| %d 组 | %d | — | %d |" % (
            len(res["singleton_clusters"]),
            sum(c["records"] for c in res["singleton_clusters"]),
            sum(c["zh"] for c in res["singleton_clusters"])))
    L.append("")
    L.append("时间演进（极值带页码锚点）")
    for row in res["timeline"]:
        parts = []
        for metric, byunit in sorted(row["metrics"].items()):
            for unit, cell in sorted(byunit.items()):
                if cell["min"] is None:
                    continue
                parts.append("%s %s：%s~%s（%s 第 %d 页 ｜ %s 第 %d 页）" % (
                    metric, unit, _num(cell["min"]), _num(cell["max"]),
                    cell["min_ref"]["short"], cell["min_ref"]["page"],
                    cell["max_ref"]["short"], cell["max_ref"]["page"]))
        L.append("- %d ｜ 文献 %d ｜ 记录 %d ｜ 中文 %d ｜ 增 %d / 减 %d ｜ %s" % (
            row["year"], len(row["works"]), row["records"], row["zh"], row["up"], row["down"],
            "；".join(parts) or "无数值"))
    if res["timeline_empty_years"]:
        L.append("- 检索窗口内空年：%s" % "、".join(str(y) for y in res["timeline_empty_years"]))
    L.append("")
    L.append("方法与指标对照（`来源` 标明方法名是论文点名，还是方法未点名只能按文献列）")
    for row in res["matrix"][:40]:
        cells = "、".join("%s=%s" % (k, "/".join(_num(x["value"]) for x in v[:4]))
                          for k, v in sorted(row["cells"].items()))
        L.append("- %s（%s）｜ %s" % (row["method"], "论文点名" if row["named"] else "方法未点名，按文献列",
                                      cells))
    L.append("")
    L.append("跨篇分歧（同指标同量纲、不同文献之间才比；可比条件不成立时不要当矛盾写）")
    if not res["conflicts"]:
        L.append("- 没有达到 %d%% 差异或方向相反的指标组。" % int(MIN_SPREAD * 100))
    for k in res["conflicts"]:
        L.append("- %s ｜ %s ｜ %s ｜ 差异 %s ｜ 可比条件：%s ｜ %s~%s（%s 第 %d 页 ↔ %s 第 %d 页）｜ 文献 %s" % (
            k["metric"], k["unit"], k["kind"],
            "—" if k["spread"] is None else "%.0f%%" % (k["spread"] * 100), k["cond"],
            _num(k["low"]["value"]) if k["low"] else "—",
            _num(k["high"]["value"]) if k["high"] else "—",
            k["low"]["short"] if k["low"] else "—", k["low"]["page"] if k["low"] else "—",
            k["high"]["short"] if k["high"] else "—", k["high"]["page"] if k["high"] else "—",
            "、".join(_short(w) for w in k["works"])))
    L.append("")
    L.append("覆盖缺口")
    for g in res["gaps"]:
        L.append("- [%s] %s%s" % (g["kind"], g["gap"], " ｜ 修法：" + g["close"] if g["close"] else ""))
    L.append("")
    L.append("口径：本表全部来自 extract.json 的记录，没有任何一条重新判定档位或补数；"
             "引用可逐条回原页核对，`check()` 未通过时不得据以成稿。")
    return "\n".join(L)


def run(cell="", src="", out_dir="", rdir=None, limit_refs=200, quiet=False):
    records, sig = load(src)
    intent, since, req = meta_from_rows(rdir, cell)
    terms = (intent or {}).get("terms", [])
    ang = angles(records, terms)
    cls = clusters(records)
    # 契约分节只认多篇簇：单篇指标组合没有对照对象，硬规则 18 下不能逼作者为它写一节
    theme = [c for c in cls if not c["solo"]]
    solo = [c for c in cls if c["solo"]]
    tl, tl_empty = timeline(records, since)
    res = {"angles": ang, "clusters": theme, "singleton_clusters": solo,
           "timeline": tl, "timeline_empty_years": tl_empty,
           "matrix": method_matrix(records), "conflicts": conflicts(records),
           "gaps": gaps(records, intent, since, ang, cls, tl_empty, req),
           "signature": {"cell": cell, "rules": RULES, "bg_ratio": BG_RATIO,
                         "min_spread": MIN_SPREAD, "min_cluster_works": MIN_CLUSTER_WORKS,
                         "records": len(records), "works": len(by_work(records)),
                         "clusters": len(theme), "singleton_clusters": len(solo),
                         "angles": len(ang),
                         "intent_terms": len(terms), "since": since, "extract": sig}}
    problems = check(res, records)
    res["signature"]["problems"] = len(problems)
    out_dir = out_dir or os.path.join(C.OUT, "analysis")
    os.makedirs(out_dir, exist_ok=True)
    files = {"json": os.path.join(out_dir, "analysis.json"),
             "md": os.path.join(out_dir, "analysis.md")}
    slim = json.loads(json.dumps(res, ensure_ascii=False))
    for c in slim["clusters"]:
        c["refs"] = c["refs"][:limit_refs]
    for c in slim.get("singleton_clusters", []):
        c["refs"] = c["refs"][:limit_refs]
    with open(files["json"], "w", encoding="utf-8") as f:
        json.dump({"signature": slim["signature"], "analysis": slim, "problems": problems}, f,
                  ensure_ascii=False, indent=1)
    with open(files["md"], "w", encoding="utf-8") as f:
        f.write(render(res))
    if not quiet:
        print(render(res))
        if problems:
            print("\n分析层自证未通过 %d 条：" % len(problems))
            for p in problems[:20]:
                print("  - %s" % p)
        print("产物：")
        for k, v in files.items():
            print("  %s -> %s" % (k, v))
    return {"signature": res["signature"], "analysis": res, "problems": problems, "files": files}
