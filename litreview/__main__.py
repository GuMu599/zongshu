"""litreview CLI。

  python -m litreview selftest              # 校验器自检：构造坏引文，必须全数检出
  python -m litreview key                   # 核对 OpenAlex key 是否激活、剩余额度
  python -m litreview sweep --only 计算机    # 单学科冒烟（检索+闸门+抽样下载+span 探针）
  python -m litreview sweep                 # 全学科扫描（逐科落盘，可断点续跑）
  python -m litreview report                # 只重画矩阵表
  python -m litreview check --cell 材料|zh   # 真语料审计：真句子零误报 + 注入坏引文全检出
  python -m litreview review --cell 计算机    # 离线装配骨架 + 引文审计 + 单页证据链（不联网）
  python -m litreview review --check         # 对已装配成稿做逐字回查
  python -m litreview reviewtest             # review 模块离线自检（坏引文必须全数检出）
  python -m litreview audit [--full]        # 把任务书每条硬性要求跑成磁盘证据检查（只读复算）
"""

import argparse
import json
import sys

from . import config as C
from . import disciplines as D
from . import search
from . import sweep
from . import verify


def _args():
    ap = argparse.ArgumentParser(prog="litreview", description="跨学科文献证据管线")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("selftest")
    sub.add_parser("fetchtest", help="离线自证四重校验与四类失败互不合并（文件侧含真页栅格化扫描件）")
    sub.add_parser("key")
    sub.add_parser("report")
    p = sub.add_parser("sweep")
    p.add_argument("--only", nargs="*", default=None, help="学科名子串，如 计算机 材料")
    p.add_argument("--per-page", type=int, default=100)
    p.add_argument("--hosts", type=int, default=4, help="每学科每侧抽样几个主机")
    p.add_argument("--per-host", type=int, default=2, help="每个主机抽几条下载")
    p.add_argument("--deadline", type=float, default=300, help="单条下载预算秒")
    p.add_argument("--workers", type=int, default=8)
    p.add_argument("--sort", default="relevance_score:desc",
                   help="relevance_score:desc（真实检索切片）或 cited_by_count:desc（头部，会虚高）")
    p.add_argument("--span-probes", type=int, default=2, help="每科真取几句原文回查定位")
    p.add_argument("--year", type=int, default=2026)
    p.add_argument("--force", action="store_true", help="忽略已落盘结果重跑")
    p.add_argument("--from-rows", action="store_true",
                   help="复用 rows/ 里首次落盘的检索切片做离线复判（零检索花费，也避免检索排序抖动）")
    p.add_argument("--quiet", action="store_true")
    c = sub.add_parser("check")
    au = sub.add_parser("audit", help="把任务书每条硬性要求跑成磁盘证据检查（只读、不联网）")
    au.add_argument("--full", action="store_true", help="额外要求 30+ 学科中英双列全部落盘")
    c.add_argument("--cell", default="计算机/AI|en", help="学科|侧，如 材料|zh")
    c.add_argument("--k", type=int, default=6, help="从真全文里取几句做基线")
    c.add_argument("--live", action="store_true", help="忽略已落盘结果，现跑一科")
    sub.add_parser("reviewtest", help="review 模块离线自检：档位、抽句、坏引文注入、端到端产物")
    rv = sub.add_parser("review", help="离线装配成稿骨架、引文一致性审计与单页证据链（不联网、零花费）")
    rv.add_argument("--cell", default="", help="限定切片，如 计算机/AI")
    rv.add_argument("--limit", type=int, default=40, help="成稿取多少条（全文档优先）")
    rv.add_argument("--out", default="", help="产物目录，默认 litreview_out/review/")
    rv.add_argument("--check", action="store_true",
                    help="只对已装配成稿做逐字回查，不重新读切片")
    pl = sub.add_parser("plan", help="按研究计划联网检索新主题并预取全文（要花额度与时间，先 --dry）")
    pl.add_argument("--file", default="", help="计划 JSON，见 litreview_out/plans/*.json")
    pl.add_argument("--dry", action="store_true", help="只校验计划与预估成本，绝不发请求")
    pl.add_argument("--no-fetch", action="store_true", help="只下检索切片，不下载全文")
    pl.add_argument("--plantest", action="store_true", help="plan 模块离线自检")
    return ap


def cmd_key():
    print("API_KEY=%s MAILTO=%s" % ("已配置" if C.API_KEY else "缺失", C.MAILTO or "缺失"))
    import requests
    p = {"per-page": "1", "filter": "type:article"}
    if C.MAILTO:
        p["mailto"] = C.MAILTO
    if C.API_KEY:
        p["api_key"] = C.API_KEY
    r = requests.get(search.API, params=p, headers=C.UA, timeout=(15, 60))
    print("HTTP", r.status_code)
    for h in ("X-RateLimit-Limit-USD", "X-RateLimit-Remaining-USD", "X-RateLimit-Limit"):
        print("  %s: %s" % (h, r.headers.get(h)))
    if r.status_code != 200:
        print("  响应:", r.text[:200])
        return 1
    return 0


def main(argv=None):
    ap = _args()
    a = ap.parse_args(argv)
    if a.cmd == "selftest":
        rep = verify.selftest()
        print(json.dumps(rep, ensure_ascii=False, indent=1))
        bad = rep["missed"] or rep["false_positives"]
        print("结论：%s" % ("通过：构造的坏引文全部检出，好引文无误报" if not bad else "未通过 %s" % bad))
        return 1 if bad else 0
    if a.cmd == "key":
        return cmd_key()
    if a.cmd == "fetchtest":
        from . import fetchtest
        ok, text, _n, _bad = fetchtest.run()
        print(text)
        return 0 if ok else 1
    if a.cmd == "report":
        print(sweep.render(sweep.load_state(), "已落盘口径见各行 signature"))
        return 0
    if a.cmd == "audit":
        from . import audit
        ok, text = audit.run(full=a.full)
        print(text)
        return 0 if ok else 1
    if a.cmd == "check":
        name, _, side = a.cell.partition("|")
        side = (side or "en").strip()
        row = sweep.load_state().get(a.cell)
        if a.live or not row or not row.get("samples"):
            print("现场跑一科取语料（%s|%s，下载多命中缓存）…" % (name, side))
            row = sweep.cell_row(name, side)
        res = verify.realtest(row, k=a.k)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        ok = not res["missed"] and not res["false_positives"] and res["good_claims"] >= 2
        print("结论：%s" % ("真语料上注入的坏引文全部检出，真实片段零误报" if ok
                          else "未通过：漏报 %s，误报 %s" % (res["missed"], res["false_positives"])))
        return 0 if ok else 1
    if a.cmd == "plan":
        from . import plan
        if a.plantest:
            from . import test_plan
            res = test_plan.run(quiet=True)
            print(json.dumps(res, ensure_ascii=False, indent=1))
            print("结论：%s" % ("plan 自检通过：校验、预估、续跑、熔断、切片同构全部对上"
                              if not res["failed"] else "未通过 %d 项" % res["failed"]))
            return 1 if res["failed"] else 0
        try:
            if not a.file:
                raise plan.PlanError("要执行必须给 --file <计划.json>（--plantest 跑离线自检）")
            out = plan.run(a.file, dry=a.dry, do_grab=not a.no_fetch)
        except plan.PlanError as e:
            print("计划被拒绝：%s" % e, file=sys.stderr)
            return 1
        f = out.get("fetch") or {}
        got = lambda k: f.get(k, "—")
        print("结论：%s｜检索 %d 条 ｜ 去重后 %s 篇 ｜ 闸门放行可下载 %s 篇 ｜ 已核验可用全文 %s 篇 ｜ 花费 $%.4f" % (
            "仅预估（未联网）" if a.dry else "已执行",
            sum(m.get("n_returned", 0) for m in out.get("metas", [])),
            got("pool"), got("gate_pdf_candidates"), got("usable_fulltext"),
            float(f.get("spend_usd") or 0.0)))
        return 0
    if a.cmd == "reviewtest":
        from . import test_review
        res = test_review.run(quiet=True)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        print("结论：%s" % ("review 自检通过：档位、抽句、注入的坏引文全部对上"
                          if not res["failed"] else "未通过 %d 项" % res["failed"]))
        return 1 if res["failed"] else 0
    if a.cmd == "review":
        from . import review
        if a.check:
            res = review.check(a.out)
            bad = res["violations"]
        else:
            res = review.run(cell=a.cell, limit=a.limit, out_dir=a.out)
            bad = res["counts"]["violations"]
        print("结论：%s" % ("成稿引文全部可回溯" if not bad
                          else "有 %d 处引文对不上原文，见 review_audit.md" % len(bad)))
        return 1 if bad else 0
    if a.cmd == "sweep":
        discs = D.select(a.only)
        if not discs:
            print("没有匹配的学科", file=sys.stderr)
            return 2
        st = sweep.run(discs, a)
        print(sweep.render(st, sweep.signature(a)))
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
