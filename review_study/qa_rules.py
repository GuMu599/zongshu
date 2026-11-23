"""综述成品的**判据本体**（纯数据 + 纯函数）：词表、阈值、分节定位与判定谓词。

为什么要有这个文件
------------------------------
`review_study/review_qa.py` 是 CLI 壳（读文件、打印报告、写 `review_qa.json`、定退出码），
所有「怎么判」的东西都在这里。站点构建器、文案预检、CI 断言都**只 import 本模块**复用同一份
词表与阈值，不再复制粘贴，也不再被迫 import 一个会打印报告并 `sys.exit` 的脚本。
本模块顶层没有任何 I/O、不读 `sys.argv`、不抛 `SystemExit`——`import review_study.qa_rules` 静默返回。

版本口径
------------------------------
`RULES_VER` 锁的是**判据语义**（阈值、词表、正则口径），不是文件位置或文件名。
改动任何一条检查的判定结果都要升版，产物 `review_qa.json` 里的 `rules` 字段必须与之一致；
构建方拒收戳不符的产物。把判据从 `review_qa.py` 搬进本文件属于搬家，**不升版**。

词表（`LEXICONS` 可枚举，四条，各自管什么）
------------------------------
* `ai_flavor`（去 AI 味高频词）：正文里的空转词与排比连接词。QA 用在
  「文风：无 AI 味高频词」（WARN）。口径是**逐词子串计数**，故导出 `AI_FLAVOR_WORDS` 与
  `ai_flavor_hits(text)`（返回 `{词: 次数}`，未命中不出现）。
* `process_info`（过程信息 / 工具语域泄露）：锚点与缺口编号（`S####`/`N####`/`g1–g6`）、
  素材包/契约/锚点/覆盖率/档位/可回溯/违规 N、四重校验/闸门/摘要档/全文档/结论级/可核。
  QA 用在「纪律：正文无过程信息」（FAIL）。口径是**正则**，`process_info_hits(text)` 返回命中字符串列表。
* `journal_register`（文献获取台账，期刊语域）：检索式/时间窗/去重/初检/下载/评级/质量评价/
  唯一数据源/数据库等「论文是怎么来的」。QA 用在「语域：方法章不含文献获取台账」（WARN）。
  口径是**正则**，`ledger_term_hits(text)` 返回列表；构建器拿它扫站点文案。
* `raw_ref_ids`（裸文献编号）：参考文献条目以 `[n] W…` / `[n] LOCAL-…` 充当著录。
  QA 用在「纪律：参考文献已作者化」（FAIL）。`has_raw_ref_entry_ids(refs_section)` 返回 bool。

构建器该怎么用
------------------------------
1. 通用扫描：`scan_forbidden(text)` → `[(词表名, 命中词), ...]`，按 `LEXICONS` 顺序、组内按出现顺序；
   空列表即无黑名单命中。词表名可用 `LEXICONS[name]["governs"]` 解释给用户。
2. **作用域约定**（照抄 QA 的历史口径，别自创）：`ai_flavor` 与 `process_info` 扫的是
   `prose_without_references(prose_lines(lines))`——即**去掉所有以 `#` 开头的标题行之后的全文**。
   注意实测事实：分界标题行 `## 参考文献` 本身就在这一步被删掉了，所以这里 `split("## 参考文献")`
   切不动，**参考文献条目文本仍留在扫描作用域内**（`journal_register` 因此不受影响，它只扫方法章正文块）。
   `journal_register` 只扫**方法章**（`chapter_section_text(lines, METHOD_SECTION_PAT)`）；
   `raw_ref_ids` 只扫**参考文献节**（`references_section(md_text)`，它按原始 Markdown 文本切，切得动）。
   站点文案想更严可以整篇扫，但那比 QA 严，报出来的差异不能算 QA 漂移。
3. 阈值直接用常量（`REF_STD_ZH` / `REF_STD_EN` / `ZH_STD` / `EN_STD` / `SUBS_STD` / `L1_MIN` /
   `L1_MAX` / `TABLES_MIN` / `CJK_ZH_MIN`），并连同 `RULES_VER` 一起写进产物，别让调用方硬编码数字。

阈值来源（2026-11-22 用户定）
------------------------------
= 20 篇样本的「去极值均值」——每个指标去掉一个最小值、一个最大值，其余取平均；语言分开算
（中文样本 5 篇、英文样本 12 篇）。由 `review_study/qa_calibration.py` 复跑得到：
参考文献中文 55 条 / 英文 116 条；正文中文 7698 汉字 / 英文 11018 词；结果章二级小节 3 个。
低于标准即 FAIL；「去极值均值」不是分位数，也不是工程下限，报告里必须这样标注。
"""

import re

__all__ = [
    "RULES_VER",
    "REF_STD_ZH", "REF_STD_EN", "ZH_STD", "EN_STD", "SUBS_STD",
    "L1_MIN", "L1_MAX", "TABLES_MIN", "TABLE_PIPE_MIN", "CJK_ZH_MIN",
    "RES_PARA_MIN_TOKENS",
    "AI_FLAVOR_WORDS", "PROCESS_INFO_PAT", "LEDGER_TERMS_PAT", "RAW_REF_IDS_PAT",
    "LEXICONS", "LEXICON_GROUPS",
    "REFS_HEADING", "METHOD_PAT", "DISCUSSION_PAT", "CONCLUSION_PAT", "RESULT_PAT",
    "MATERIAL_PAT", "INCLUSION_PAT", "ABSTRACT_PAT", "KEYWORDS_PAT",
    "METHOD_SECTION_PAT", "RESULT_SECTION_PAT",
    "scan_forbidden", "ai_flavor_hits", "process_info_hits", "ledger_term_hits",
    "canon_bytes",
    "has_raw_ref_entry_ids",
    "headings", "chap", "first_chapter_no", "has_heading", "has_core_blocks",
    "first_level_titles", "first_level_titles_ok",
    "chapter_section_text", "result_chapter_nos", "result_subsection_titles",
    "result_block_text", "result_paragraphs",
    "prose_lines", "prose_without_references", "references_section",
    "ref_entry_numbers", "inline_citation_numbers", "citation_closure_ok",
    "count_cjk", "count_latin_words", "is_chinese_text", "count_table_lines",
    "has_abstract", "has_keywords",
    "method_chapter_declares_materials_and_criteria", "meets_standard",
]

# 判据版本：改动任何一条检查（阈值、词表、正则）都要升版。产物里带戳，
# 站点构建器只收戳符的 review_qa.json——盘上留着旧版 PASS 把过期结论当现状，
# 是本轮真实踩过的坑（方案 §4.5）。
# 但光有版本号判不了「这份 PASS 说的是不是手上这份稿子」：2026-11-23c 起同时写
# run_at 与被审 article.md 的 sha256，构建方拿稿子复算哈希比对，稿子改过一个字节就拒收。
# 2026-11-23d：那个 sha256 按原始字节算，作者机是 CRLF、克隆态检出 LF，
# 冷启动复算当场对不上（本机首次真克隆测出）。指纹一律改走 canon_bytes，行尾不参与。
RULES_VER = "2026-11-23d"


def canon_bytes(data):
    """把 CRLF 折成 LF 再进指纹与站点负载：管线在 Windows 上写 CRLF，
    `.gitattributes` 检出 LF，同一份内容两种字节。行尾不是内容，不该让它决定判红。"""
    return data.replace(b"\r\n", b"\n")

# ---------------------------------------------------------------- 阈值（样本去极值均值）
REF_STD_ZH, REF_STD_EN = 55, 116      # 参考文献条数下限
ZH_STD, EN_STD = 7698, 11018          # 正文体量：汉字数 / 英文词数
SUBS_STD = 3                          # 结果章二级小节数
L1_MIN, L1_MAX = 3, 9                 # 一级标题条数区间
TABLES_MIN = 3                        # 结果章对照表：至少 3 个表格行才算「有表」
TABLE_PIPE_MIN = 3                    # 一行里至少 3 个竖线才当表格行
CJK_ZH_MIN = 1000                     # 汉字数达到此值判为中文稿，走中文阈值
RES_PARA_MIN_TOKENS = 60              # 结果章段落计数的最小汉字/字母数

# ---------------------------------------------------------------- 词表
# 去 AI 味高频词：逐词子串计数（不是正则，`首先，` 这类带逗号的词按字面算）。
AI_FLAVOR_WORDS = ("值得注意的是", "综上所述", "不难发现", "赋能", "闭环", "抓手",
                   "首先，", "其次，", "最后，", "不仅", "而且")

# 过程信息 / 工具语域泄露（大小写敏感：`[SN]`、`g1` 只认字面大小写，加 re.I 会放宽判据）。
PROCESS_INFO_PAT = (r"\b[SN]\d{4}\b|\bg[1-9]\d?\b|素材包|契约|锚点|本轮|可回溯|违规\s*[0-9]|覆盖率"
                    r"|四重校验|闸门|摘要档|全文档|结论级|档位|可核")

# 文献获取台账（期刊语域）：这些属于 plan.json / fetch_report.json / 交接文档，不进综述正文。
LEDGER_TERMS_PAT = (r"检索式|时间窗|去重|初检|下载|四重校验|闸门|评级|质量评价|唯一数据源|数据库")

# 参考文献条目裸编号：以 OpenAlex ID（W…）或自备文献编号（LOCAL-…）充当著录。
RAW_REF_IDS_PAT = r"^\[\d+\]\s*(W\d|LOCAL-)"

LEXICON_GROUPS = ("ai_flavor", "process_info", "journal_register", "raw_ref_ids")

LEXICONS = {
    "ai_flavor": {
        "cn": "去 AI 味高频词",
        "governs": "正文空转词与排比连接词；QA 检查「文风：无 AI 味高频词」（WARN）",
        "mode": "substring",
        "terms": AI_FLAVOR_WORDS,
        "pattern": None,
        "scope": "正文（= 去掉 # 标题行的全文；参考文献条目仍留在其中）",
        "severity": "WARN",
    },
    "process_info": {
        "cn": "过程信息 / 工具语域",
        "governs": "锚点与缺口编号、素材包/契约/覆盖率/档位/可回溯、四重校验/闸门/摘要档/全文档；"
                   "QA 检查「纪律：正文无过程信息」（FAIL）",
        "mode": "regex",
        "terms": None,
        "pattern": PROCESS_INFO_PAT,
        "scope": "正文（= 去掉 # 标题行的全文；参考文献条目仍留在其中）",
        "severity": "FAIL",
    },
    "journal_register": {
        "cn": "文献获取台账",
        "governs": "检索式/时间窗/去重/初检/下载/评级/数据库等「论文怎么来的」；"
                   "QA 检查「语域：方法章不含文献获取台账」（WARN）",
        "mode": "regex",
        "terms": None,
        "pattern": LEDGER_TERMS_PAT,
        "scope": "方法章",
        "severity": "WARN",
    },
    "raw_ref_ids": {
        "cn": "裸文献编号",
        "governs": "参考文献条目未作者化，直接写 W…（OpenAlex ID）或 LOCAL-…（自备文献）；"
                   "QA 检查「纪律：参考文献已作者化」（FAIL）",
        "mode": "regex",
        "terms": None,
        "pattern": RAW_REF_IDS_PAT,
        "scope": "参考文献节",
        "severity": "FAIL",
    },
}

# ---------------------------------------------------------------- 结构定位用的模式常量
REFS_HEADING = "## 参考文献"                      # 正文 / 参考文献的分界标题
METHOD_PAT = r"方法|method"
DISCUSSION_PAT = r"讨论|discussion"
CONCLUSION_PAT = r"结论|conclusion"
RESULT_PAT = r"结果|results?|findings?"
MATERIAL_PAT = r"材料|来源|文献|检索|materials?|sources?"
INCLUSION_PAT = r"纳入|排除|inclusion|exclusion"
ABSTRACT_PAT = r"摘要"
KEYWORDS_PAT = r"关键词|keywords?"
METHOD_SECTION_PAT = r"^\s*2(\.|\s)|方法|method"          # 方法章正文块
RESULT_SECTION_PAT = r"^\s*3(\.|\s)|结果|results?|findings?"  # 结果块兜底（找不到编号章节时）
_CHAP_PAT = r"^\s*(\d{1,2})(?:\.(\d{1,2}))?(?![\d.])[\.\s]"
_FIRST_LEVEL_PAT = r"^\s*\d{1,2}(?!\.\d)[\.\s]"
_REF_ENTRY_PAT = r"^\[(\d+)\]\s"
_INLINE_CITE_PAT = r"\[(\d{1,3})\]"
_CJK_PAT = r"[\u4e00-\u9fff]"
_LATIN_WORD_PAT = r"[A-Za-z][A-Za-z\-']+"
_PARA_TOKEN_PAT = r"[\u4e00-\u9fff]|[A-Za-z]"


# ================================================================ 词表扫描（纯函数）
def ai_flavor_hits(text):
    """去 AI 味命中：`{词: 次数}`，只含出现过的词（QA 的证据串就是它）。"""
    return {w: text.count(w) for w in AI_FLAVOR_WORDS if text.count(w)}


def process_info_hits(text):
    """过程信息泄露命中：命中的字面串列表（未去重，保持原文顺序）。"""
    return re.findall(PROCESS_INFO_PAT, text)


def ledger_term_hits(text):
    """文献获取台账词命中：命中的字面串列表（未去重，保持原文顺序）。"""
    return re.findall(LEDGER_TERMS_PAT, text)


def has_raw_ref_entry_ids(refs_section):
    """参考文献节里是否还有裸 W…/LOCAL-… 条目（True = 未作者化，判据不过）。"""
    return bool(re.search(RAW_REF_IDS_PAT, refs_section, re.M))


def scan_forbidden(text, groups=LEXICON_GROUPS):
    """扫一份文本，返回黑名单命中列表 `[(词表名, 命中词), ...]`。

    * `groups` 默认全四组；只要其中几组就传组名元组，名字见 `LEXICONS`。
    * `ai_flavor` 按词去重（一个词出现多次只记一条），其余正则组按出现顺序记录每次命中。
    * 空列表 = 零命中。作用域约定见模块 docstring：调用方要按 QA 口径把文本切好再传进来。
    """
    out = []
    for name in groups:
        lex = LEXICONS[name]
        if lex["mode"] == "substring":
            out.extend((name, w) for w in lex["terms"] if text.count(w))
        elif name == "raw_ref_ids":
            out.extend((name, m) for m in re.findall(lex["pattern"], text, re.M))
        else:
            out.extend((name, m) for m in re.findall(lex["pattern"], text))
    return out


# ================================================================ 分节与结构（纯函数）
def headings(lines):
    """Markdown 标题定位：返回 `(H2, H3, HEAD)`，每项是 `(行号, 标题文本)` 列表，HEAD 为两者合并按行号排序。"""
    h2 = [(i + 1, ln[3:].strip()) for i, ln in enumerate(lines) if ln.startswith("## ")]
    h3 = [(i + 1, ln[4:].strip()) for i, ln in enumerate(lines) if ln.startswith("### ")]
    return h2, h3, sorted(h2 + h3)


def chap(title):
    """标题的数字前缀：`3 结果`→(3, False)，`3.1 纳入特征`→(3, True)，非编号标题→None。"""
    m = re.match(_CHAP_PAT, title)
    return None if not m else (int(m.group(1)), m.group(2) is not None)


def first_chapter_no(h2, pat):
    """第一个匹配 `pat` 的一级编号章节号（无则 None）；大小写不敏感。"""
    for _, t in h2:
        c = chap(t)
        if c and not c[1] and re.search(pat, t, re.I):
            return c[0]
    return None


def has_heading(h2, pat):
    """是否存在标题文本匹配 `pat` 的二级标题（不分编号）；大小写不敏感。"""
    return any(re.search(pat, t, re.I) for _, t in h2)


def has_core_blocks(h2, res_nos):
    """四块齐备：方法章在、方法章与结论之间存在结果类章节、讨论章在、结论章在。"""
    return (has_heading(h2, METHOD_PAT) and bool(res_nos)
            and has_heading(h2, DISCUSSION_PAT) and has_heading(h2, CONCLUSION_PAT))


def first_level_titles(h2):
    """一级标题文本列表（`3 xxx` 算，`3.1 xxx` 不算）。"""
    return [t for _, t in h2 if re.match(_FIRST_LEVEL_PAT, t)]


def first_level_titles_ok(l1):
    """一级标题条数落在 L1_MIN–L1_MAX 且没有疑问句式标题。"""
    return L1_MIN <= len(l1) <= L1_MAX and not any(t.strip().endswith("?") for t in l1)


def chapter_section_text(lines, pat):
    """取匹配 `pat` 的二级标题之下、到下一个二级标题之前的正文块（不含标题行）。"""
    out, on = [], False
    for ln in lines:
        if ln.startswith("## "):
            on = bool(re.search(pat, ln[3:], re.I))
            if on:
                out.append("")
            continue
        if on:
            out.append(ln)
    return "\n".join(out)


# 已发表综述的结果章按内容命名（研究版图 / 干预效应 / 机制证据…），不会有一节就叫「结果」。
# 所以结果块取「方法章与讨论章之间的编号章节」，标题里没有「结果」也算；两级标题都认。
def result_chapter_nos(h2):
    """结果类章节的编号列表：优先取方法章与讨论章之间的编号一级章节，退化时取标题含「结果」的章节。"""
    meth_no, disc_no = first_chapter_no(h2, METHOD_PAT), first_chapter_no(h2, DISCUSSION_PAT)
    if meth_no is not None and disc_no is not None and disc_no - meth_no > 1:
        return list(range(meth_no + 1, disc_no))
    return [c[0] for _, t in h2 for c in [chap(t)]
            if c and not c[1] and re.search(RESULT_PAT, t, re.I)]


def result_subsection_titles(head, res_nos):
    """结果章节下的二级小节标题（`x.y` 形态，且 x 属于 res_nos）。"""
    return [t for _, t in head if (chap(t) or (None, None))[1]
            and (chap(t) or (-1, None))[0] in set(res_nos)]


def result_block_text(lines, res_nos):
    """结果章正文块（含标题行）：拼不出结果章节时退回 `RESULT_SECTION_PAT` 定位。"""
    res_txt, on = [], False
    for ln in lines:
        if ln.startswith("##"):
            c = chap(ln.lstrip("#").strip())
            on = bool(c and c[0] in set(res_nos))
        if on:
            res_txt.append(ln)
    return "\n".join(res_txt) or chapter_section_text(lines, RESULT_SECTION_PAT)


def result_paragraphs(res_txt):
    """结果章里长度超过 `RES_PARA_MIN_TOKENS` 个汉字/字母的段落（仅作参考，不计入判定）。"""
    return [p for p in re.split(r"\n{2,}", res_txt)
            if len(re.findall(_PARA_TOKEN_PAT, p)) > RES_PARA_MIN_TOKENS]


# ================================================================ 文本切分与计数（纯函数）
def prose_lines(lines):
    """去掉所有以 `#` 开头的行后的正文（标题行不计入体量与词表扫描）。"""
    return "\n".join(ln for ln in lines if not ln.startswith("#"))


def prose_without_references(body, refs_heading=REFS_HEADING):
    """按 `refs_heading` 切出「参考文献之前」的部分。

    历史口径，搬家不改行为：传进来的 `body` 是 `prose_lines(lines)` 的结果，那里所有以 `#`
    开头的行（含分界标题 `## 参考文献` 本身）已被删掉，所以这个 split **切不动**，返回值
    等于整段 body——也就是 QA 的词表扫描与英文词计数**仍然覆盖参考文献条目文本**。
    要真正只看某一段，请用 `references_section(md_text)`（按原始 Markdown 文本切，切得动）
    或 `chapter_section_text(lines, ...)`。
    """
    return body.split(refs_heading)[0]


def references_section(md_text, refs_heading=REFS_HEADING):
    """参考文献节全文（含标题后的内容）；没有该节则空串。"""
    return md_text.split(refs_heading)[1] if refs_heading in md_text else ""


def ref_entry_numbers(refs_section):
    """参考文献条目编号列表（字面串，按出现顺序）。"""
    return re.findall(_REF_ENTRY_PAT, refs_section, re.M)


def inline_citation_numbers(text):
    """正文里的 `[n]` 引用编号集合（int）。"""
    return set(int(x) for x in re.findall(_INLINE_CITE_PAT, text))


def citation_closure_ok(cites, ref_nums):
    """引用闭合：正文有引用，且正文引用集合与文献池互为子集（一一对应）。"""
    return bool(cites) and cites <= ref_nums and ref_nums <= cites


def count_cjk(text):
    """汉字数（整篇，含标题与参考文献）。"""
    return len(re.findall(_CJK_PAT, text))


def count_latin_words(text):
    """英文词数：QA 传的是 `prose_without_references` 的结果（去标题行的全文，参考文献条目也在里面）。"""
    return len(re.findall(_LATIN_WORD_PAT, text))


def is_chinese_text(cjk_count):
    """汉字数达到 `CJK_ZH_MIN` 即按中文稿走阈值。"""
    return cjk_count >= CJK_ZH_MIN


def count_table_lines(lines):
    """表格行数：以 `|` 开头且至少 `TABLE_PIPE_MIN` 个竖线的行。"""
    return sum(1 for ln in lines
               if ln.strip().startswith("|") and ln.count("|") >= TABLE_PIPE_MIN)


# ================================================================ 判定谓词（纯函数）
def has_abstract(md_text):
    return bool(re.search(ABSTRACT_PAT, md_text))


def has_keywords(md_text):
    return bool(re.search(KEYWORDS_PAT, md_text, re.I))


def method_chapter_declares_materials_and_criteria(meth_txt):
    """方法章同时交代了材料范围（来源/文献）与纳入-排除标准。"""
    return (bool(re.search(MATERIAL_PAT, meth_txt, re.I))
            and bool(re.search(INCLUSION_PAT, meth_txt, re.I)))


def meets_standard(value, std):
    """低于项目标准（样本去极值均值）即不达标。"""
    return value >= std
