"""litreview CLI。

  python -m litreview selftest              # 校验器自检：构造坏引文，必须全数检出
  python -m litreview key                   # 核对 OpenAlex key 是否激活、剩余额度
  python -m litreview sweep --only 计算机    # 单学科冒烟（检索+闸门+抽样下载+span 探针）
  python -m litreview sweep                 # 全学科扫描（逐科落盘，可断点续跑）
  python -m litreview report                # 只重画矩阵表
  python -m litreview check --cell 材料|zh   # 真语料审计：真句子零误报 + 注入坏引文全检出
  python -m litreview review --cell 计算机    # 离线装配骨架 + 引文审计（不联网）
  python -m litreview review --check         # 对已装配成稿做逐字回查
  python -m litreview review --cell X --no-local  # 不并入自备文献，只用网络切片
  python -m litreview inbox                  # 检查 litreview_inbox/ 里的自备 PDF（不联网）
  python -m litreview inboxtest              # 自备文献通道离线自检（空文件夹必须零影响）
  python -m litreview reviewtest             # review 模块离线自检（坏引文必须全数检出）
  python -m litreview analyze --cell 主题-X        # 离线分析 extract.json：簇/时间/方法×指标/冲突/缺口（不联网）
  python -m litreview dossier --cell 主题-X        # 装配写作素材包：锚点池 + 契约 + 草稿格式（不联网）
  python -m litreview dossier --draft draft.json   # 对成稿草稿做契约校验（引用结构、档位、缺口声明）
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
    ib = sub.add_parser("inbox", help="检查 litreview_inbox/ 自备文献：四重校验结论、编号与降档原因（不联网）")
    ib.add_argument("--dir", default="", help="自备文献文件夹，默认 litreview_inbox/")
    ib.add_argument("--json", action="store_true", help="输出逐文件 JSON 台账而不是 Markdown 报表")
    sub.add_parser("inboxtest", help="inbox 模块离线自检：入池、档位、逐字回溯、空文件夹零影响")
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
    rv = sub.add_parser("review", help="离线装配成稿骨架与引文一致性审计（不联网、零花费）")
    rv.add_argument("--cell", default="", help="限定切片，如 计算机/AI")
    rv.add_argument("--limit", type=int, default=40, help="成稿取多少条（全文档优先）")
    rv.add_argument("--out", default="", help="产物目录，默认 litreview_out/review/")
    rv.add_argument("--per-doc", dest="per_doc", type=int, default=3,
                    help="每篇全文最多抽几条逐字证据（方向不同抽的就不同）")
    rv.add_argument("--check", action="store_true",
                    help="只对已装配成稿做逐字回查，不重新读切片")
    rv.add_argument("--no-local", dest="local", action="store_false",
                    help="不并入 litreview_inbox/ 里的自备文献")
    sub.add_parser("extracttest", help="extract 模块离线自检：字段字面子串、数值回读、页码定位、注入违规必抓")
    ex = sub.add_parser("extract", help="离线结构化抽取：方法×数据×指标×数值×样本量（不联网、零花费）")
    ex.add_argument("--cell", default="", help="限定切片，如 主题-无人机配送")
    ex.add_argument("--limit", type=int, default=40, help="参与抽取的文献条数（全文档优先）")
    ex.add_argument("--per-doc", dest="per_doc", type=int, default=4, help="每篇最多留几条结果记录")
    ex.add_argument("--out", default="", help="产物目录，默认 litreview_out/extract/")
    ex.add_argument("--no-local", dest="local", action="store_false",
                    help="不并入 litreview_inbox/ 里的自备文献")
    ex.add_argument("--quiet", action="store_true")
    sub.add_parser("analyzetest",
                   help="analysis 模块离线自检：簇名可回读、引用查得到、冲突只在同量纲之间比")
    an = sub.add_parser("analyze",
                        help="离线分析 extract.json：主题归纳/时间演进/方法×指标对照/冲突/缺口（不联网、零花费）")
    an.add_argument("--cell", default="", help="限定切片，同时决定读哪个 rows/ 的意图与年份窗口")
    an.add_argument("--src", default="", help="extract.json 路径，默认 litreview_out/extract/extract.json")
    an.add_argument("--out", default="", help="产物目录，默认 litreview_out/analysis/")
    an.add_argument("--quiet", action="store_true")
    pl = sub.add_parser("plan", help="按研究计划联网检索新主题并预取全文（要花额度与时间，先 --dry）")
    pl.add_argument("--file", default="", help="计划 JSON，见 litreview_out/plans/*.json")
    pl.add_argument("--dry", action="store_true", help="只校验计划与预估成本，绝不发请求")
    pl.add_argument("--no-fetch", action="store_true", help="只下检索切片，不下载全文")
    pl.add_argument("--plantest", action="store_true", help="plan 模块离线自检")
    sub.add_parser("dossiertest",
                   help="dossier 层离线自检：锚点可回查、编号稳定、注入的坏草稿全被抓出")
    do = sub.add_parser("dossier",
                        help="装配写作素材包（锚点池+契约+draft 格式），或给草稿做契约校验（不联网、零花费）")
    do.add_argument("--cell", default="", help="限定切片，如 主题-无人机配送")
    do.add_argument("--out", default="", help="产物目录，默认 litreview_out/dossier[-<cell>]/")
    do.add_argument("--review-dir", dest="review_dir", default="", help="指定 review 产物目录")
    do.add_argument("--extract-src", dest="extract_src", default="", help="指定 extract.json")
    do.add_argument("--analysis-src", dest="analysis_src", default="", help="指定 analysis.json")
    do.add_argument("--draft", default="", help="草稿 draft.json：给了就只做契约校验，不重新装配")
    do.add_argument("--quiet", action="store_true")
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
    if a.cmd == "inbox":
        from . import inbox
        rows = inbox.run(a.dir or "", as_json=a.json)
        stuck = [r for r in rows if r["stage"] not in ("staged", "reused")]
        if stuck and not a.json:
            print("入缓存失败：%s" % "、".join(r["file"] for r in stuck), file=sys.stderr)
        return 1 if stuck else 0
    if a.cmd == "inboxtest":
        from . import test_inbox
        res = test_inbox.run(quiet=True)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        print("结论：%s" % ("自备文献通道自检通过：入池、档位、逐字回溯、同 DOI 与同字节去重、空文件夹零影响全部对上"
                          if not res["failed"] else "未通过 %d 项" % res["failed"]))
        return 1 if res["failed"] else 0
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
            res = review.run(cell=a.cell, limit=a.limit, out_dir=a.out, per_doc=a.per_doc,
                             local=a.local)
            bad = res["counts"]["violations"]
        print("结论：%s" % ("成稿引文全部可回溯" if not bad
                          else "有 %d 处引文对不上原文，见 review_audit.md" % len(bad)))
        return 1 if bad else 0
    if a.cmd == "extracttest":
        from . import test_extract
        res = test_extract.run(quiet=True)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        print("结论：%s" % ("extract 自检通过：字段字面可回读、记录可定位、注入的假字段全被抓出"
                          if not res["failed"] else "未通过 %d 项" % res["failed"]))
        return 1 if res["failed"] else 0
    if a.cmd == "extract":
        from . import extract
        out = extract.run(cell=a.cell, limit=a.limit, per_doc=a.per_doc,
                          out_dir=a.out, quiet=a.quiet, local=a.local)
        bad = out["problems"]
        print("结论：%s（记录 %d 条，自证问题 %d 条）" % (
            "抽取记录全部逐字可回溯" if not bad else "抽取层自证未通过",
            out["signature"]["records"], len(bad)))
        return 1 if bad else 0
    if a.cmd == "analyzetest":
        from . import test_analysis
        res = test_analysis.run(quiet=True)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        print("结论：%s" % ("analysis 自检通过：簇名来自语料、引用可回查、冲突只在同量纲之间比、缺口不靠猜"
                          if not res["failed"] else "未通过 %d 项" % res["failed"]))
        return 1 if res["failed"] else 0
    if a.cmd == "analyze":
        from . import analysis
        out = analysis.run(cell=a.cell, src=a.src, out_dir=a.out, quiet=a.quiet)
        bad = out["problems"]
        print("结论：%s（簇 %d 个、冲突 %d 组、缺口 %d 条、自证问题 %d 条）" % (
            "分析结果每条都能回查 extract.json" if not bad else "分析层自证未通过",
            out["signature"]["clusters"], len(out["analysis"]["conflicts"]),
            len(out["analysis"]["gaps"]), len(bad)))
        return 1 if bad else 0
    if a.cmd == "dossiertest":
        from . import test_dossier
        res = test_dossier.run(quiet=True)
        print(json.dumps(res, ensure_ascii=False, indent=1))
        print("结论：%s" % ("dossier 自检通过：锚点可回查、编号稳定、坏草稿全被抓出、好草稿零违规"
                          if not res["failed"] else "未通过 %d 项" % res["failed"]))
        return 1 if res["failed"] else 0
    if a.cmd == "dossier":
        from . import dossier
        if a.draft:
            rep = dossier.check(a.draft, a.out)
            bad = rep["violations"]
            print("结论：%s（句子 %d ｜ 违规 %d ｜ 报告 %s%s）" % (
                "草稿引用结构全部对得上" if not bad else "草稿有引用结构问题，见报告",
                rep["counts"]["sentences"], len(bad), rep["file"],
                (" ｜ 交付稿 %s" % rep["article"]) if rep.get("article") else ""))
            for x in bad[:10]:
                print("  - `%s` ｜ %s ｜ %s" % (x["code"], x["where"], x["detail"]))
            return 1 if bad else 0
        try:
            out = dossier.build(cell=a.cell, out_dir=a.out, review_dir=a.review_dir,
                                extract_src=a.extract_src, analysis_src=a.analysis_src,
                                quiet=a.quiet)
        except dossier.DossierError as e:
            print("素材包装配被拒绝：%s" % e, file=sys.stderr)
            return 2
        bad = out["problems"]
        s = out["signature"]
        print("结论：%s（锚点 %d 条=论点 %d+数值 %d ｜ 分节 %d ｜ 文献池 %d 篇 ｜ 装配期自证问题 %d 条）" % (
            "素材包可用" if not bad else "锚点池本身有问题，先修上游",
            s["anchors"], s["quote_anchors"], s["number_anchors"],
            s["sections"], s["works"], len(bad)))
        for p in bad[:10]:
            print("  - %s" % p)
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
