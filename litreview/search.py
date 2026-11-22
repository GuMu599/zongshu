"""OpenAlex 检索层：带 key+mailto、记账、按排序口径取一批 work。

三条实测约束写死在这里：
  * 无 key 时 search= 类查询会被按 IP 限流（交替 429/503），批量必须用已激活 key；
  * 401/403 是确定性失败，绝不重试（曾经因为重试未激活 key 白烧 14 分钟）；
  * 每个数字都要能回溯排序口径——sort 会改变结论约 2 倍，必须随结果一起落盘。
"""

import time

import requests

from . import config as C

API = "https://api.openalex.org/works"
SELECT = ("id,doi,title,publication_year,cited_by_count,type,language,"
          "open_access,best_oa_location,primary_location,abstract_inverted_index")


class SearchError(Exception):
    pass


def _scrub(s):
    """错误信息里不许带凭证：requests 的异常会把完整 URL（含 `api_key=`/`mailto=`）打出来。

    实测踩过：代理 403 时 ProxyError 的消息里带着 key，日志一存就等于把 key 写进磁盘。
    """
    out = str(s)
    needles = []
    if C.API_KEY:
        needles.append(C.API_KEY)
    if C.MAILTO:
        needles.append(C.MAILTO)
        needles.append(C.MAILTO.replace("@", "%40"))
    for n in needles:
        if n:
            out = out.replace(n, "***")
    return out


def _params(query, side, disc, per_page, sort, since, oa_only, extra_filter=""):
    filters = [f"from_publication_date:{since or disc.since}-01-01"]
    if oa_only:
        filters.append("open_access.is_oa:true")
    if extra_filter:
        filters.append(extra_filter.strip())
    p = {
        "search": query,
        "filter": ",".join(filters),
        "per-page": str(min(per_page, 200)),
        "sort": sort,
        "select": SELECT,
    }
    if C.MAILTO:
        p["mailto"] = C.MAILTO
    if C.API_KEY:
        p["api_key"] = C.API_KEY
    return p


def works(query, budget=None, side="", disc=None, per_page=100,
          sort="relevance_score:desc", since=None, oa_only=False, extra_filter=""):
    """返回 (rows, meta)。meta 含排序口径、样本量、缓存命中与额度轨迹。

    `extra_filter` 是原样拼进 OpenAlex `filter=` 的附加条件（如 `type:review`），
    由 plan 的计划文件声明——检索层的语义仍不在这里猜。
    """
    budget = budget or C.BUDGET
    p = _params(query, side, disc or _DummyDisc(), per_page, sort, since, oa_only, extra_filter)
    last_err = ""
    for i in range(budget.max_retries):
        budget.wait_pacing()
        C.LAST["requests"] += 1
        try:
            r = requests.get(API, params=p, headers=C.UA, timeout=(15, 90))
        except Exception as e:
            last_err = _scrub("%s: %s" % (type(e).__name__, e))
            time.sleep(min(5 * (i + 1), budget.backoff_cap))
            continue
        hdr = r.headers
        if hdr.get("X-RateLimit-Remaining-USD"):
            C.LAST["usd"] = float(hdr["X-RateLimit-Remaining-USD"])
        if hdr.get("X-RateLimit-Cost-USD"):
            C.LAST["spend_usd"] += float(hdr["X-RateLimit-Cost-USD"])
        if r.status_code in (401, 403):
            raise SearchError(_scrub("auth %s %s（确定性失败，不重试）" % (r.status_code, r.text[:120])))
        if r.status_code == 200:
            rows = (r.json() or {}).get("results") or []
            return rows, {
                "query": query, "side": side, "sort": sort, "per_page": per_page,
                "since": since or (disc.since if disc else 2015), "oa_only": oa_only,
                "n_returned": len(rows), "usd_left": C.LAST["usd"],
                "spend_usd": C.LAST["spend_usd"], "attempts": i + 1,
                "keyed": bool(C.API_KEY),
            }
        last_err = "HTTP %s" % r.status_code
        if r.status_code in (429, 500, 502, 503, 504):
            wait = float(hdr.get("Retry-After") or 0) or min(5 * (i + 1), budget.backoff_cap)
            if C.LAST["usd"] is not None and C.LAST["usd"] < budget.floor_usd:
                raise SearchError("额度见底 $%.4f，熔断停止（%s）" % (C.LAST["usd"], last_err))
            time.sleep(min(wait, budget.backoff_cap))
            continue
        raise SearchError(_scrub("%s %s" % (r.status_code, r.text[:200])))
    raise SearchError(_scrub("重试 %s 次仍失败：%s" % (budget.max_retries, last_err)))


class _DummyDisc:
    since = 2015
