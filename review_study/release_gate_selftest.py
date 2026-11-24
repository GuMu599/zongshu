"""release_gate 的反例自测：每条发布断言都必须真的被打红一次。

为什么要有这个文件：第七轮复评抓到「§4.4 说今日打挂过 1/4/5/6，但 5/6 的消费方代码不存在」，
即**判据写出来了却没人读**。这个脚本就是"读"的那一层——它在临时沙箱里复制一份最小发布环境，
逐项注入破坏，断言 `release_gate.py check` 既给出退出码 1、又点名**正确的那条判据**变红。

十五类判定 = 十四类注入（每类只破坏一件事，且都断言"变红的判据名"而不是只看退出码——只看退出码会掩盖串味）
+ 一类反向对照（必须保持绿，证明指纹判据钉的是内容而不是行尾）：
  1 基线必须过（退出码 0），否则后面的红都不值钱
  2 发布集改 1 个字节        → 清单字节相符
  3 QA 戳 rules 改旧版号     → QA 戳三件一起判
  4 QA 戳 sha256 改 1 位     → QA 戳三件一起判（稿子改过、戳没跟着改，正是 v3 的洞）
  5 正文注入盘符绝对路径     → 发布集形态扫描
  6 正文注入第三方模型名     → 同上（§4.4-10）
  7 web/dist 里放一份 .docx  → 同上（§4.4-9）
  8 数字偏移改 1 位          → 逐字段复算 span[i:j]==t（§4.4-3，等价于"构建器自己算偏移"）
  9 账本里清掉一条 quote     → 每条论点都带逐字引文 + claims 哈希（§八-2 的分母前提）
 10 gate_record 的 claims 哈希改 1 位 → 闸门结论自洽（§八-10③）
 11 web/dist/index.html 注入「值得注意的是」 → 词表来自可 import 的 qa_rules（§4.4-2）
    打在站点文案而不是 article.md：后者在清单里，改它会连带打红字节判据，就说不清红在哪条了。
    注意这条只在"上站文字"作用域内打红：draft/anchors 里满屏的 N0003/S0012 是 UI 把手，
    把它们算进违规会让发布闸永远红、从而诱使人把这条删掉——所以作用域写明、且基线必须绿。
 12 主题目录里放一份 review_chain.html → 交付形态（AGENTS.md 规则 1）
    第八轮复评 Z1 的对应物：11-22「HTML 下线」只删了老目录那一份，新主题目录里的 19,521 B 残留
    在仓里躺到今日，说明"禁非 Markdown 导出物"这条项目规则一直没有机器判据。现在它有了。
 13 删掉 README.md / 清单    → 前者退出码 1、后者退出码 3（区分"数据没了"与"闸坏了"）
 14 页面「打包于 …」与清单 run_at 不符 → 可复现构建（§八-10）
    第十轮冷启动实测的第五处破口：构建器原先取跑脚本那一刻的墙钟，克隆重建与作者机就差这一分钟里
    的两个字节——"换台机器重建出同一份字节"当时只在同一分钟内成立过。改成取 run_at 并给它一条判据。
 15 反向对照：发布集换成 CRLF 检出态 → 必须仍绿（第九轮真克隆测出的洞：按原始字节钉清单时，
    作者机 CRLF / 克隆态 LF 让 7 项指纹与 QA 戳当场对不上，评审在任何别的机器上都跑不通）

用法（仓库根）：
  PYTHONIOENCODING=utf-8 PYTHONPATH=. python review_study/release_gate_selftest.py
退出码：0 = 全部注入都被点名拦下；1 = 有注入没被拦下或拦错了判据；3 = 沙箱搭不起来（输入缺失）。
"""

import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile

try:  # 作为包成员被 import：`PYTHONPATH=. python review_study/release_gate_selftest.py`
    from review_study import release_gate as rg
except ImportError:  # 作为脚本直跑：`python review_study/release_gate_selftest.py`
    import release_gate as rg

THEME = os.environ.get("LR_RG_THEME", "肠道菌群抑郁")
KEEP = ("README.md", "requirements.txt")
DIRS = ("dossier-主题-", "extract-主题-", "review-主题-")
EXCLUDE = (".docx",)


def build_sandbox(root):
    """只复制发布所需的最小环境，不碰 litreview_cache/（check 本来就不该需要它）。"""
    tmp = tempfile.mkdtemp(prefix="lr_release_gate_")
    for f in KEEP:
        if os.path.isfile(os.path.join(root, f)):
            shutil.copy(os.path.join(root, f), os.path.join(tmp, f))
    else_dirs = os.path.join(tmp, "litreview_out")
    os.makedirs(else_dirs, exist_ok=True)
    for pre in DIRS:
        src = os.path.join(root, "litreview_out", pre + THEME)
        if not os.path.isdir(src):
            continue
        dst = os.path.join(tmp, "litreview_out", pre + THEME)
        os.makedirs(dst, exist_ok=True)
        for nm in sorted(os.listdir(src)):
            if os.path.splitext(nm)[1].lower() in EXCLUDE:
                continue
            p = os.path.join(src, nm)
            if os.path.isfile(p):
                shutil.copy(p, os.path.join(dst, nm))
    src_m = os.path.join(root, "web", "build_manifest.json")
    if os.path.isfile(src_m):
        os.makedirs(os.path.join(tmp, "web"), exist_ok=True)
        shutil.copy(src_m, src_m.replace(root, tmp))
    # 作者机上 dist 在盘上就一起带进沙箱：基线因此能判满 13 项（含"打包时刻取自清单 run_at"）。
    # 干净克隆里没有它（dist 不入库），那条自动作「不适用」，基线照样绿——两者都是真的跑出来的状态。
    src_d = os.path.join(root, "web", "dist")
    if os.path.isdir(src_d):
        shutil.copytree(src_d, os.path.join(tmp, "web", "dist"))
    return tmp


def run_check(tmp):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = rg.main(["check", "--theme", THEME, "--root", tmp])
    return code, buf.getvalue()


def patch_json(path, mutate):
    obj = json.load(open(path, encoding="utf-8"))
    mutate(obj)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False)


def append_text(path, text):
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(text)


def main():
    root = os.path.abspath(os.getcwd())
    if not os.path.isfile(rg.ledger_path(root, THEME)):
        print("输入缺失：本仓没有主题「%s」的账本，沙箱搭不起来。" % THEME)
        return 3
    pristine = build_sandbox(root)
    if not os.path.isfile(rg.manifest_path(pristine)):
        print("输入缺失：沙箱里没有 build_manifest.json，请先跑 `release_gate.py manifest`。")
        return 3

    cases = []
    code, _ = run_check(pristine)
    cases.append(("基线（未注入）", 0, None, code))

    def inject(name, want_code, want_label, mutate):
        tmp = os.path.join(tempfile.mkdtemp(prefix="lr_rg_case_"), "site")
        shutil.copytree(pristine, tmp)
        mutate(tmp)
        c, out = run_check(tmp)
        hit = (want_label is None) or (("[FAIL]" in out) and (want_label in out))
        cases.append((name, want_code, want_label, c, hit, out))
        shutil.rmtree(os.path.dirname(tmp), ignore_errors=True)

    rel_dossier = os.path.join("litreview_out", "dossier-主题-" + THEME)

    def to_crlf(t):
        """反向对照：发布集检出态从 LF 换成 CRLF，内容一个字没变，指纹必须照样成立。
        第九轮冷启动实测：按原始字节钉清单时，这一换就红 7 项——评审在别的机器上必然撞上。
        作者机上这些文件本来就是 CRLF，所以先归一再换，否则造出 \r\r\n 就成了真改动。"""
        for n in ("article.md", "draft.json", "anchors.json"):
            p = os.path.join(t, rel_dossier, n)
            with open(p, "rb") as fh:
                blob = fh.read()
            with open(p, "wb") as fh:
                fh.write(blob.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))

    inject("发布集改 1 个字节", 1, "清单里每个输入字节复算相符",
           lambda t: append_text(os.path.join(t, rel_dossier, "draft.json"), " "))
    inject("发布集改写成 CRLF（反向对照：必须仍绿）", 0, None, to_crlf)
    inject("QA 戳 rules 改旧版号", 1, "QA 戳三件一起判",
           lambda t: patch_json(os.path.join(t, rel_dossier, "review_qa.json"),
                                lambda o: o.__setitem__("rules", "2026-11-23a")))
    inject("QA 戳 sha256 改 1 位", 1, "QA 戳三件一起判",
           lambda t: patch_json(os.path.join(t, rel_dossier, "review_qa.json"),
                                lambda o: o.__setitem__("sha256", o["sha256"][:-1] +
                                                        ("0" if o["sha256"][-1] != "0" else "1"))))
    inject("正文注入盘符绝对路径", 1, "发布集与站点目录不含",
           lambda t: append_text(os.path.join(t, rel_dossier, "article.md"), "\n见 E:\\x\\y 目录\n"))
    inject("正文注入第三方模型名", 1, "发布集与站点目录不含",
           lambda t: append_text(os.path.join(t, rel_dossier, "article.md"), "\n本段由 Claude 抽取。\n"))
    inject("站点目录放一份 .docx", 1, "发布集与站点目录不含",
           lambda t: (os.makedirs(os.path.join(t, "web", "dist"), exist_ok=True),
                      open(os.path.join(t, "web", "dist", "成品.docx"), "wb").write(b"PK\x03\x04")))

    def wrong_stamp(t):
        """页面里的「打包于 …」被改成与清单 run_at 不同的值。
        第十轮冷启动实测：构建器原先取跑脚本那一刻的墙钟，克隆重建与作者机就只差这一分钟里的
        两个字节——「换台机器重建出同一份字节」当时只在同一分钟内成立过。"""
        d = os.path.join(t, "web", "dist")
        os.makedirs(d, exist_ok=True)
        p = os.path.join(d, "index.html")
        old = open(p, encoding="utf-8").read() if os.path.isfile(p) else "<!doctype html><html><body>"
        text = re.sub(r"打包于 \d{4}-\d\d-\d\d \d\d:\d\d", "打包于 1970-01-01 00:00", old)
        if text == old:  # 干净克隆里没有 dist：造一条带错时刻的页面，本条照样得红
            text += "<span>发布集 7 件字节校验通过 · 数据随文件打包于 1970-01-01 00:00</span>"
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
    inject("页面打包时刻与清单 run_at 不符", 1, "打包时刻取自清单 run_at", wrong_stamp)

    def bump_offset(t):
        def m(o):
            for rec in o["records"]:
                for k, v in (rec.get("fields") or {}).items():
                    if isinstance(v, dict) and "j" in v:
                        v["j"] += 1
                        return
        patch_json(os.path.join(t, "litreview_out", "extract-主题-" + THEME, "extract.json"), m)
    inject("数字偏移改 1 位（构建器自算偏移的等价破坏）", 1, "每个数字的偏移逐字段复算", bump_offset)

    def kill_quote(t):
        def m(o):
            for c in o["claims"]:
                if c.get("quote"):
                    c["quote"] = ""
                    break
        patch_json(os.path.join(t, "litreview_out", "review-主题-" + THEME, "review_ledger.json"), m)
    inject("账本清掉一条 quote", 1, "每条论点都带逐字引文", kill_quote)

    def tamper_record(t):
        patch_json(os.path.join(t, rel_dossier, "gate_record.json"),
                   lambda o: o.__setitem__("claims_sha256", o["claims_sha256"][:-1] +
                                           ("0" if o["claims_sha256"][-1] != "0" else "1")))
    inject("闸门结论的 claims 哈希改 1 位", 1, "闸门结论自洽", tamper_record)

    def inject_lexterm(t):
        d = os.path.join(t, "web", "dist")
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8") as fh:
            fh.write("<!doctype html><html><body><p>值得注意的是，本节给出对照。</p></body></html>\n")
    inject("站点文案注入投稿黑名单词", 1, "投稿黑名单词表来自可 import 的 qa_rules", inject_lexterm)

    def inject_deliverable(t):
        d = os.path.join(t, "litreview_out", "review-主题-" + THEME)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "review_chain.html"), "w", encoding="utf-8") as fh:
            fh.write("<!doctype html><html><body>证据链图（第八轮 Z1 的那份残留形态）</body></html>\n")
    inject("主题目录留一份 HTML 交付物", 1, "交付形态：仓内除最终文章 Word 与 web/ 例外", inject_deliverable)

    def stray_abs(t):
        """账本必须记每份 PDF 落在哪，但只许记被排除的取证目录；把一条指到用户主目录，
        就等于把"这台机器上还有个工作文件"写进评审会读的版本库产物里。"""
        p = os.path.join(t, "litreview_out", "review-主题-" + THEME, "review_ledger.json")
        bs = chr(92)
        bad = "C:" + bs + "Users" + bs + "someone" + bs + "Desktop" + bs + "x.pdf"
        patch_json(p, lambda o: o["records"][0].__setitem__("path", bad))
    inject("账本取证路径改指用户主目录", 1, "构建输入件里的绝对路径只指向取证目录", stray_abs)

    inject("删掉 README.md", 1, "仓库根有 README.md",
           lambda t: os.remove(os.path.join(t, "README.md")))
    inject("删掉 build_manifest.json", 3, None,
           lambda t: os.remove(os.path.join(t, "web", "build_manifest.json")))

    print("沙箱 %s　主题「%s」" % (pristine, THEME))
    bad = 0
    for case in cases:
        name, want_code, want_label = case[0], case[1], case[2]
        got_code = case[3]
        got_label = case[4] if len(case) > 4 else True
        ok = (got_code == want_code) and bool(got_label)
        bad += 0 if ok else 1
        print("  %s %-24s 期望退出码 %d / 实际 %d　%s%s"
              % ("[绿灯]" if ok else "[打空]", name, want_code, got_code,
                 "点名判据：%s" % want_label if want_label else "（只判退出码）",
                 "" if ok else "　← 这条注入没被拦下或拦错了判据"))
    for c in cases:
        if len(c) > 5 and c[3] != c[1]:
            print("---- %s 的实际输出 ----\n%s" % (c[0], c[5]))
    shutil.rmtree(pristine, ignore_errors=True)
    if bad:
        print("发布闸有 %d 类注入打不红：判据形同虚设，不许发布。" % bad)
        return 1
    red = sum(1 for c in cases[1:] if c[1] != 0)
    green = sum(1 for c in cases[1:] if c[1] == 0)
    print("PASS：%d 类注入全部按预期打红、%d 类反向对照全部保持绿（基线仍为绿），断言不是恒真式。"
          % (red, green))
    return 0


if __name__ == "__main__":
    sys.exit(main())
