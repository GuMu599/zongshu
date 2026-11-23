"""T5 结构化抽取：从**已核验全文**里抽「谁在什么数据上用什么方法，把哪个指标改到多少」。

用法：
    python -m litreview extract --cell 主题-无人机配送 --limit 40
    python -m litreview extracttest

产物：litreview_out/extract/extract.json（记录）+ extract_table.md（方法×数据×指标对照表）。

设计约束（对应 .qoder/skills/litreview-evidence/SKILL.md 硬规则 4/5/11/16）：
  * 只吃离线数据：rows/ 切片 + 四重校验通过的全文缓存，零网络、零花费；
  * 抽取层不产生原文之外的任何字符串：每个字段都记 `span` 内的字面子串与偏移，
    `verify_records()` 重跑 `doc.locs()` 与 `span[i:j] == t` 两条自证，另加
    「解析出的数值必须能在同一字面串里读到」——数值幻觉在这一步就被拦下；
  * 抽不出来的字段留空，不推断、不补全：宁可少一条记录，也不给下游一个假对照表。
"""

import json
import os
import re

from . import config as C
from . import evidence
from . import fetch
from . import review

FIELDS = ("metric", "value", "unit", "model", "dataset", "n", "delta")
# 抽取规则版本：判定一变就 bump。signature 里的 `impl` 是 fetch 的全文判定版本，
# 光靠它对不上「这批记录是用哪一版标号规则抽出来的」。
RULES = "2026-11-23b"

# 指标词典：中英各写一条，命中的**原文字面**才是证据，词典只决定归类
METRICS = [
    ("accuracy", r"(?i)\baccurac\w*\b|准确率|精度|正确率"),
    ("F1", r"(?i)\bF1[\-\s]?(?:score)?\b"),
    ("precision", r"(?i)\bprecision\b|精确率"),
    ("recall", r"(?i)\brecall\b|召回率"),
    ("mAP", r"(?i)\bmAP\b"),
    ("AUC", r"(?i)\bAUC\b"),
    ("RMSE", r"\bRMSEs?\b"),
    ("MAE", r"(?i)\bMAE\b"),
    ("error rate", r"(?i)error rate|错误率|误检率"),
    ("latency", r"(?i)latency|时延|延迟"),
    ("response time", r"(?i)response time|响应时间"),
    ("runtime", r"(?i)running time|computation time|求解时间|运行时间"),
    ("throughput", r"(?i)throughput|吞吐量"),
    ("cost", r"(?i)\bcost\b|成本|费用"),
    ("energy", r"(?i)energy (?:consumption|use|usage|intake|expenditure|density)|能耗"),
    ("travel distance", r"(?i)travel (?:distance|time)|total distance|总航程|行驶里程|配送距离"),
    ("delivery time", r"(?i)delivery time|配送时间|送达时间"),
    # 裸 `carbon` 会命中 aryl hydrocarbon receptor 一类受体名，生医语料里那不是碳排放
    ("emissions", r"(?i)\bemissions?\b|碳排放"),
    ("noise", r"(?i)\bnoise\b|decibel|\bdB\b|噪声"),
    ("safety", r"(?i)accident|conflict rate|事故"),
    ("acceptance", r"(?i)acceptance|acceptab\w+|满意度|接受度"),
    ("utilization", r"(?i)utilization|利用率"),
    ("BLEU", r"(?i)\bBLEU\b"),
    # 生医语料（2026-11-23 加）：量表分、菌群多样性/丰度、炎症与屏障指标、效应量。
    # 每条都要有词边界或中文全称，裸缩写（OR、CI、MD）会把连词与散文当成指标。
    ("HAMD", r"(?i)\bHAMD[\-\s]?\d*\b|\bHAM[\-\s]D\b|汉密尔顿抑郁"),
    ("BDI", r"(?i)\bBDI[\-\s]?II\b|\bBDI\b"),
    ("PHQ-9", r"(?i)\bPHQ[\-\s]?9\b"),
    ("GDS", r"(?i)geriatric depression scale|老年抑郁|\bGDS[\-\s]?(?:15|score|评分)"),
    ("SDS", r"(?i)self[\-\s]rating depression scale|抑郁自评量表|\bSDS[\-\s]?(?:score|评分)"),
    ("SAS", r"(?i)self[\-\s]rating anxiety scale|焦虑自评量表|\bSAS[\-\s]?(?:score|评分)"),
    ("MADRS", r"(?i)\bMADRS\b"),
    ("CES-D", r"(?i)\bCES[\-\s]?D\b"),
    ("depression score", r"(?i)depression score|depres\w+ (?:rating|scale) score|抑郁评分|抑郁程度评分"),
    ("effective rate", r"(?i)(?:total |clinical )?effective rate|总有效率|临床有效率"),
    ("Shannon index", r"(?i)\bShannon(?:'s)? (?:index|diversity|H\b)|Shannon 指数|多样性指数"),
    ("Chao1", r"(?i)\bChao\s?1\b"),
    ("ACE index", r"(?i)\bACE (?:index|richness)|ACE指数"),
    ("observed species", r"(?i)observed (?:species|otus|features)|OTU richness|丰富度"),
    ("Simpson index", r"(?i)\bSimpson(?:'s)? (?:index|diversity)|Simpson 指数"),
    ("relative abundance", r"(?i)relative abundance|abundance of|相对丰度|丰度"),
    ("F/B ratio", r"(?i)\bF/?B ratio\b|Firmicutes.{0,20}Bacteroidetes"),
    ("SCFA", r"(?i)\bSCFA\w*\b|short[\-\s]chain fatty acid|短链脂肪酸|丁酸|乙酸|丙酸"),
    ("BDNF", r"(?i)\bBDNF\b|脑源性神经营养因子"),
    ("cortisol", r"(?i)cortisol|皮质醇"),
    ("ACTH", r"(?i)\bACTH\b|促肾上腺皮质激素"),
    ("TNF-alpha", r"(?i)\bTNF[\-\s]?(?:alpha|α|a)\b|肿瘤坏死因子"),
    ("interleukin", r"(?i)\bIL[\-\s]?\d+[a-z]?\b|interleukin[\-\s]?\d+[a-z]?|白细胞介素[\-\s]?\d+|白介素[\-\s]?\d+"),
    ("CRP", r"(?i)\b(?:hs[\-\s]?CRP|C[\-\s]reactive protein|CRP)\b|C反应蛋白"),
    ("LPS", r"(?i)\bLPS\b|lipopolysaccharide|脂多糖"),
    ("intestinal permeability", r"(?i)intestinal permeability|gut permeability|肠黏膜通透性|肠道通透性"),
    ("D-lactate", r"(?i)\bD[\-\s]?lactic acid\b|\bD[\-\s]?lactate\b|D[\-\s]?乳酸"),
    ("DAO", r"(?i)\bDAO\b|二胺氧化酶"),
    ("body weight", r"(?i)body weight|body[\-\s]weight gain|体重"),
    ("food intake", r"(?i)food intake|feed intake|dietary intake|摄食量|进食量"),
    ("SMD", r"(?i)\bstandardi[sz]ed mean difference\b|\bSMD\b"),
    ("odds ratio", r"(?i)odds ratio|比值比"),
]
_MODEL_RE = re.compile(
    r"(?i)\b(YOLO[\w\-]*|ResNet[\w\-]*|VGG[\w\-]*|BERT|GPT[\w\-]*|Transformer\w*|LSTM|GRU|"
    r"Random Forest|XGBoost|LightGBM|SVM|k-?means|DQN|PPO|DDPG|A\*|Dijkstra|RRT\*?|"
    r"PSO|ACO|simulated annealing|tabu search|particle swarm|genetic algorithm|"
    r"reinforcement learning|deep learning|convolutional neural network\w*|graph neural network\w*|"
    r"CNNs?|RNNs?|"
    # 生医语料点名的实验与统计方法（2026-11-23 加）：只收论文会写出来的字面方法名
    r"LEfSe|PICRUSt\w*|DESeq2|ALDEx2|MaAsLin\w*|HUMAnN\d*|MetaPhlAn\w*|KEGG|COG|"
    r"qPCR|RT[\-\s]PCR|ddPCR|ELISA|Western blots?|"
    r"16S rRNA (?:sequencing|amplicon|libraries)|shotgun metagenomic\w*|metagenomic sequencing|"
    r"PERMANOVA|Mendelian randomization|network meta[\-\s]analys\w*|meta[\-\s]analys\w*|"
    r"ANCOVA|MANCOVA|mixed[\-\s](?:effects|model)\w*|logistic regression|linear regression|"
    r"structural equation model\w*)\b")
_MODEL_ZH_RE = re.compile(r"(改进的?[\u4e00-\u9fffA-Za-z0-9\-]{0,12}?(?:算法|模型|网络)"
                          r"|遗传算法|粒子群[\w一-鿿]{0,4}|蚁群[\w一-鿿]{0,4}|模拟退火[\w一-鿿]{0,4}"
                          r"|强化学习|深度学习|卷积神\S{0,4}|图神\S{0,4}|启发式[\w一-鿿]{0,4}算法"
                          r"|16S rRNA|宏基因组|代谢组学|网络药理学|分子对接|酶联免疫[\w一-鿿]{0,4}"
                          r"|荧光定量[\w一-鿿]{0,3}|高效液相色谱|Meta分析|荟萃分析|随机对照[\w一-鿿]{0,3})")
# 名字表与「专名 + Dataset」都按**大小写**认专名：加上 (?i) 后 "four datasets"、
# "the same dataset" 都会被当成数据集名（实测假归因来源）。
_DATASET_RE = re.compile(
    r"([A-Z][\w\-]*(?: [A-Z][\w\-]*){0,3}\s*Dataset"
    r"|CIFAR[\s\-]?\d+|MNIST|KITTI|nuScenes|COCO|ImageNet|Waymo|Argoverse|MIMIC[\w\-]*"
    r"|GLUE|SQuAD|Cityscapes|Stanford[\w\-]*)")
_DATASET_ZH_RE = re.compile(r"([\u4e00-\u9fffA-Za-z0-9]{0,12}(?:数据集|订单数据|实测数据|仿真数据|公开数据))")
_NUM = r"(?:\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
_UNIT = (r"(%|percent(?:age points?)?|percentage points?|points?|pp\b|"
         r"mg/kg(?:/d)?|g/kg|mg/d|ng/mL|pg/mL|ug/mL|µg/mL|μg/mL|nmol/L|umol/L|μmol/L|mmol/L|"
         r"mg/L|g/L|CFU/(?:g|mL|ml)|copies/(?:g|mL|ml)|U/(?:mL|ml|g|mg)|kDa|mmHg|"
         r"km/h|m/s|km|kg|mg\b|g\b|mL\b|ml\b|kWh|Wh|MJ|"
         r"ms\b|seconds?|(?<=[\d\s])s\b|minutes?|hours?|min\b|dB\b|decibels?|CNY|USD|dollars?|"
         # 病程/随访/年龄的量纲词：收进来不是为了让它们当取值，是为了让「energy intake … aged 55 years」
         # 这种「最近的单位是岁」的候选被量纲校验判死——没有 _UNIT_OK 允许岁年做能量单位。
         r"years?|yrs?|weeks?|months?|days?|岁|个月|周(?![一二三四五六日])|"
         r"元|美元|个百分点|倍|分(?!钟)|[\$€¥＄])")
# 负号必须留在字面串里：把「−4.9%」抽成 4.9 是方向反转，比抽不到更糟。
# 排除式只挡拉丁字符：中文里「成本降低11.43%」「由12min」是数字紧贴汉字的常态，
# 写成 \w 会把整批中文数值证据误判成标识符里的数字。
_VALUE_RE = re.compile(r"(?<![A-Za-z0-9._])((?:[-−–]?\s*)?" + _NUM + r")\s*(?:" + _UNIT + r")?")
_UNIT_AFTER_RE = re.compile(r"\s*" + _UNIT)
# 货币符号常写在数字**前面**（"a total delivery cost of $232.1869"）。只抓后置单位，
# 对照表里就剩下一个无量纲裸数，读者无法判断那是美元、比例还是别的东西。
_UNIT_BEFORE_RE = re.compile(r"(?i)([€¥$＄]|CNY|USD|RMB|dollars?|元|美元)\s*$")
# 页面上大量数字根本不是测量值：表格号、公式号、算例号、章节号、比值、复合修饰语。
# 它们离指标词往往比真数值更近，不挡掉就会产出一张「cost = 1」这种假对照表。
_LABEL_BEFORE_RE = re.compile(
    r"(?i)\b(?:table|fig\.?|figure|algorithm|eq\.?|equation|formula|section|sect\.?|step|case|"
    r"constraint|function|variable|symbol|parameter|lemma|theorem|remark|appendix|chapter|page|"
    r"ref\.?|reference|node|arc|layer|phase|round|iteration|column|row|panel|variant|setting|"
    r"scenario|item|no\.)s?\s*[ (\[]*$")
# 「Constraints 12 and 13」里的 13 前面只是 and，得顺着连号看回去才知道它也是标号
_SERIES_RE = re.compile(r"(?i)\b\w+s?\s+\d[\d,]*\s*(?:and|or|,)\s*$")
# "the function labelled as 2"：这类"叫做/标为 + 数字"给的是条目编号，不是任何指标的取值
_NAMED_AS_RE = re.compile(r"(?i)\b(?:la?belle?d|denoted|named|numbered|indexed)\s+(?:as\s+|by\s+)?$")
_SECTION_NUM_RE = re.compile(r"^\d+(?:\.\d+)*[.)]\s")
# 中文正文里紧贴数字的「第/表/图/式/页/算例」同样是标号而不是量。
_LABEL_ZH_RE = re.compile(r"(?:第|如表|见表|附表|表|图|式|公式|章节|章|节|页|算例|例|步骤|习题|编号|序号)\s*$")
_LABEL_AFTER_ZH_RE = re.compile(r"^\s*(?:节|章节|章|页|小节|部分|图|表|式|公式|号|条目)")
# 章节标题以「编号 + 词」开头，且离指标词近得离谱（"2.3 性能适配与能耗协同管控技术"），
# 不挡住就会产出 energy = 2.3 这种假记录。
_HEADING_RE = re.compile(r"^\d+(?:\.\d+)*\s*(?:[\u4e00-\u9fff]{2,}|[A-Z][a-z]+\s)")
_UNIT_STEM = re.compile(r"[A-Za-z%$]+|[^\x00-\x7f]+")
# 「the results of the same dataset」里的 same dataset 不是数据集名：这类限定词打头的
# 短语写进对照表就是假归因，宁可留空。
_DATASET_STOP = {"same", "this", "that", "the", "both", "each", "other", "others", "public",
                 "real", "synthetic", "used", "proposed", "existing", "standard", "common",
                 "several", "multiple", "different", "following", "original", "entire", "our",
                 "entirely", "benchmark", "dataset", "results"}


def _named_hit(pat, text, key):
    for m in pat.finditer(text):
        i, j = ((m.start(1), m.end(1)) if m.lastindex else (m.start(), m.end()))
        if key == "dataset" and re.split(r"[\s\-]", text[i:j])[0].lower() in _DATASET_STOP:
            continue
        return m
    return None
_N_RE = re.compile(r"(?i)(?<![\d.])((?:\bN?\s*=\s*)?\d[\d,]*)\s*(?:[A-Za-z]+\s+){0,2}"
                   r"(?:samples?|instances?|orders?|routes?|records?|respondents?|trials?|flights?|"
                   r"nodes?|customers?|vehicles?|queries?|images?|papers?|models?|datasets?|"
                   r"baselines?|cities?|companies?|scenarios?|cases?|participants?|questions?|"
                   r"features?|classes?|zones?|runs?|accelerators?|generations?|"
                   r"patients?|subjects?|volunteers?|mice|rats|animals|cohorts|articles|studies|"
                   r"brains?|faecal samples?|fecal samples?|sera)\b|"
                   # 生医最标准的写法是括号里的「(n = 45)」「(N=62)」，后面不跟名词，必须单独认
                   r"(?<![\d.])([nN]\s*=\s*\d[\d,]*)|"
                   r"|(?<![\d.])(\d[\d,]*)\s*(?:(?:组|个|条|次|名|架|台|例|只|篇)[\u4e00-\u9fff]{0,4}?"
                   r"(?:算例|样本|订单|航线|实验|受访者|无人机|车辆|节点|实例|图片|场景|"
                   r"大鼠|小鼠|动物|患者|病人|受试者|被试|文献|例)"
                   # 「共 60 例。」「32 只」这种量词收尾本身就是样本量，后面没有名词可跟
                   r"|(?:例|只|名|篇)(?=[\s，。、；：）)】]|$))")
_SNUM = r"(?:[-−–]?\s*)?" + _NUM
# 中文区间里数字和单位/动词之间必然夹着空格、%、连接号，漏掉这些字符会让整条
# 由…至… 句式判不出来，剩下的就只有改进前那个数字——等于把起点报成终点。
_ZGAP = r"[\w\s\.%，,、\-−–]{0,10}?"
_DELTA_RE = re.compile(r"(?i)(from\s+(" + _SNUM + r")[\w\s\.%]{0,16}?(?:to|up to|down to|→)\s*(" + _SNUM + r"))"
                       r"|((?:由|从)\s*(" + _SNUM + r")" + _ZGAP +
                       r"(?:提升|提高|增加|减少|降低|缩短|上升|下降|升|降)?\s*(?:至|到|为)\s*(" + _SNUM + r"))")
# 方向只认「紧邻指标/数值那段话里的增减动词」。improve/achieve 这类词修饰的是方法而不是
# 指标变化（"improved genetic algorithm cuts distance" 里真正说方向的是 cuts），放进词典会造反。
_DIR_UP_RE = re.compile(r"(?i)\bincreas\w*|\brises?\b|\brising\b|\brose\b|\bgrew\b|\bgrows?\b|\bgains?\b|"
                        r"提升|提高|增加|上升")
_DIR_DOWN_RE = re.compile(r"(?i)\breduc\w*|\bdecreas\w*|\bdrop\w*|\blowers?\b|\blowering\b|\bfalls?\b|\bfell\b"
                          r"|\bdeclin\w*|\bcuts?\b|\bcutting\b|\bshrink\w*|\bsav\w*|节省|降低|减少|缩短|下降")
_WINDOW = 46          # 指标词与数值允许相隔的最大字符数：再远就不是同一件事了


def _field(t, i, j, num=None):
    return {"t": t, "i": i, "j": j, "num": num}


def _mk(text, i, j, num=None):
    """按原文字面切一段，只在右端去掉空白——偏移与字面串必须自洽，否则 verify 会判违规。"""
    raw = text[i:j]
    t = raw.rstrip()
    return _field(t, i, i + len(t), num)


def _nums_of(s):
    """把字面串里的数字**全部**读出来（负号原样保留）；读不出返回空表。"""
    out = []
    for m in re.finditer(r"[-]?\s*" + _NUM, (s or "").replace("−", "-").replace("–", "-")):
        try:
            out.append(float(m.group(0).replace(",", "").replace(" ", "")))
        except ValueError:
            pass
    return out


def num_tokens(s):
    """字面串里**原文形态**的数字（带负号、带千分位，原样返回）。

    写作层要靠它做「句子里的数字能不能从锚点字面读回来」，那里要的是字面串而不是浮点：
    `1,43` 和 `1.43`、`-4.9` 和 `4.9` 在浮点上都可能撞车，字面上不是同一个数。
    """
    txt = (s or "").replace("−", "-").replace("–", "-")
    return [m.group(0).strip() for m in re.finditer(r"[-]?\s*" + _NUM, txt)]


def _num_of(s):
    v = _nums_of(s)
    return v[0] if v else None


def _labelish(text, i, j):
    """这个「数字」其实是个标号/比值/章节号，而不是测量值。"""
    before, after = text[:i], text[j:]
    # 「(n = 45)」「(N=62)」「样本量 40 例」是样本量的标准写法，不是文献编号：
    # 括号判别会把它们连同 "(24.1 pg/mL)" 一起误杀，这里先放行。
    if re.search(r"(?i)(?:[（(\[]\s*)?(?:sample sizes?|n)\s*=\s*$", before) \
            or re.search(r"样本量\s*$", before):
        return False
    in_paren = text.rfind("(", 0, i) > text.rfind(")", 0, i)
    in_brack = text.rfind("[", 0, i) > text.rfind("]", 0, i)
    # 「(25, 26)」「[40–43]」「19–33」这种紧跟一串数字的，是文献编号/页码范围而不是取值。
    # 只对**裸整数**生效：`(SMD = -0.35, 95% CI…)` 里的 -0.35 是带符号小数，不能连带被挡掉。
    bare_int = bool(re.fullmatch(r"\d{1,5}", text[i:j]))
    num_run_after = bare_int and (bool(re.match(r"\s*[,;]\s*(?:and\s+)?\d", after))
                                  or bool(re.match(r"\s*[–—-]\s*\d", after)))
    return bool(_LABEL_ZH_RE.search(before) or _LABEL_AFTER_ZH_RE.match(after)
                or (i == 0 and _HEADING_RE.match(text))
                or _LABEL_BEFORE_RE.search(before) or _SERIES_RE.search(before)
                or _NAMED_AS_RE.search(before)
                or re.search(r"\b[A-Z]\s*$", before)          # T 1、Z 2 这类符号下标
                or re.search(r"[A-Za-z]\w*-\s*$", before)     # IL-6、D-1：符号后缀不是取值
                or re.search(r"\sof\s\d+\s*$", before, re.I)  # 「19 of 28」的分母同样不是取值
                # p 值与置信区间不是指标取值：「SMD = -0.35 (95% CI: -0.58 to -0.12, p = 0.001)」里
                # 只有 -0.35 是效应量，其余三个数抓进对照表就是三条假结论。
                or re.search(r"(?i)\bp\s*[=<>]\s*$", before)
                or re.search(r"(?i)\b(?:CIs?|confidence intervals?)\s*[:=]?\s*$", before)
                or re.search(r"(?i)(?:CIs?|confidence intervals?|置信区间)[:\s][^().]{0,24}$", before)
                or before.endswith(":")
                # 括号/方括号里的裸整数且紧贴右括号：文献编号 [12]、页码 (19–33)。
                # 带小数或带单位的数值（(24.1 pg/mL)）不算，否则生医的浓度证据全被当成引文。
                or (in_paren or in_brack) and bare_int
                and (num_run_after or any(c in text[j:j + 4] for c in ")]}"))
                or re.match(r"·\s*\d", after)                 # 4·184 是欧式小数，左半截不是取值
                or before.endswith("·")                       # 右半截同样不是
                or re.match(r"\s*\(\d", after)                # 15(5) 是卷(期)
                or re.match(r"\s+of\s+\d", after, re.I)       # 19 of 28 是页码
                or after.startswith(":") or re.match(r"[-–—]\s*[A-Za-z\d]", after)
                or (not before.strip() and _SECTION_NUM_RE.match(text))
                or bool(re.search(r"\d{4}\s*[;,]\s*$", before)))   # Nat Commun. 2019;71 → 71 是卷号


# 不带单位的四位整数是年份，不是任何指标的取值：生医语料实测产出过
# `latency = 2016`、`precision = 2014`、`energy = 2018`——全部来自参考文献行与表头年份。
# 「2016 years」同样算年份引用：四位整数紧跟年/岁，只可能是「发表于 2016 年」，不是某个指标取值 2016 年。
_YEARISH_RE = re.compile(r"^(?:19|20)\d\d$")
_YEARS_UNIT_RE = re.compile(r"(?i)^\s*(?:years?|yrs?)\.?\s*$")


def _yearish(num_txt, unit):
    unit = (unit or "").strip()
    if not bool(_YEARISH_RE.match((num_txt or "").strip())):
        return False
    return not unit or bool(_YEARS_UNIT_RE.match(unit))


# 指标 ↔ 可接受单位：数值带着**别的量纲**就不是这个指标的值。
# 「the average speed is 30 km/h, and the unit delivery cost is about」里的 30 km/h
# 离 cost 最近，但它不是成本——没有这条约束就会产出 "cost = 30 km/h" 这种假行。
_RATIO = {"%", "percent", "percentage", "point", "points", "pp", "个百分点", "倍"}
_MONEY = {"cny", "usd", "dollar", "dollars", "rmb", "元", "美元", "$", "€", "¥", "＄"}
_TIME = {"ms", "second", "seconds", "minute", "minutes", "hour", "hours", "min", "s"}
# 生医浓度与计数指标的量纲：`_UNIT_STEM` 只取单位里第一段拉丁字符，
# 所以 "ng/mL" 的词干是 "ng"、"CFU/g" 是 "cfu"、"µg/mL" 是 "µ"。
_CONC = {"ng", "pg", "ug", "µ", "μ", "nmol", "umol", "mmol", "mg", "g", "kg", "l", "ml",
         "cfu", "copies", "u", "kda", "mmhg"}
# 量表分的合法量纲只有"分/点数/百分比"：带质量或体积单位的数字不属于量表取值。
_SCORE = _RATIO | {"分"}
_UNIT_OK = {
    "accuracy": _RATIO, "F1": _RATIO, "precision": _RATIO, "recall": _RATIO,
    "mAP": _RATIO, "error rate": _RATIO,
    "latency": _TIME | _RATIO, "response time": _TIME | _RATIO, "runtime": _TIME | _RATIO,
    "delivery time": _TIME | _RATIO, "travel distance": _TIME | _RATIO | {"km"},
    "cost": _MONEY | _RATIO, "energy": _MONEY | _RATIO | {"kwh", "wh", "mj"},
    "noise": _RATIO | {"db", "decibel", "decibels"},
    "emissions": _RATIO | {"kg"}, "safety": _RATIO, "acceptance": _RATIO,
    "utilization": _RATIO,
    "HAMD": _SCORE, "BDI": _SCORE, "PHQ-9": _SCORE, "GDS": _SCORE, "SDS": _SCORE,
    "SAS": _SCORE, "MADRS": _SCORE, "CES-D": _SCORE, "depression score": _SCORE,
    "effective rate": _RATIO, "relative abundance": _RATIO | _CONC,
    "SCFA": _CONC | _RATIO, "BDNF": _CONC | _RATIO, "cortisol": _CONC | _RATIO,
    "ACTH": _CONC | _RATIO, "TNF-alpha": _CONC | _RATIO, "interleukin": _CONC | _RATIO,
    "CRP": _CONC | _RATIO, "LPS": _CONC | _RATIO, "D-lactate": _CONC | _RATIO,
    "DAO": _CONC | _RATIO, "body weight": {"kg", "g", "mg", "lb"},
    "food intake": {"g", "kg", "mg"},
    # 效应量本身无量纲：带上 % 就说明抓到的其实是「95% CI」里的置信水平，不是 SMD
    "SMD": set(), "odds ratio": set(),
}
# 量表分与生化浓度：**不带量纲的裸数不认**。这类指标在参考文献行/诊断阈值里出现的次数远多于
# 真正的取值行（"HAMD ≤ 7""BDNF = 25.1 ± 3.2" 这种没单位的写法分不清是分数还是界值），
# 按硬规则 17 宁可留空；代价是丢掉少量无单位的量表分，由 _STRICT_UNIT 的断言把这条口径钉住。
_STRICT_UNIT = {"HAMD", "BDI", "PHQ-9", "GDS", "SDS", "SAS", "MADRS", "CES-D",
                "depression score", "relative abundance", "SCFA", "BDNF", "cortisol",
                "ACTH", "TNF-alpha", "interleukin", "CRP", "LPS", "D-lactate", "DAO"}


def _unit_ok(which, unit):
    allow = _UNIT_OK.get(which)
    if allow is None:
        return True
    if not unit:
        return which not in _STRICT_UNIT
    m = _UNIT_STEM.search(unit)
    return bool(m) and m.group(0).lower() in allow


def _eff_unit(text, m):
    """这条候选数字**自带**的量纲：后置单位优先，没有就看紧邻的前置单位（"$232.19"）。"""
    if m.group(2):
        return m.group(2)
    mm = _UNIT_BEFORE_RE.search(text[max(0, m.start(1) - 10):m.start(1)])
    return mm.group(1) if mm else ""


def _pre_unit(text, i, which):
    """数字**前面**的单位（"$232.1869"）；命不中或量纲不配就返回 None。"""
    base = max(0, i - 10)
    m = _UNIT_BEFORE_RE.search(text[base:i])
    if not m or not _unit_ok(which, m.group(1)):
        return None
    return _mk(text, base + m.start(1), base + m.end(1))


def _num_txt(x):
    """照原样把数字写回表格：`%g` 只给 6 位有效数字，会把 232.1869 报成 232.187。"""
    return "%.10g" % x


def _delta_txt(rec):
    d = rec.get("delta")
    if isinstance(d, list) and len(d) == 2 and all(isinstance(x, float) for x in d):
        return "%s→%s" % (_num_txt(d[0]), _num_txt(d[1]))
    return ""


def extract_line(text):
    """返回 {字段: _field(...)}；只认原文字面，命不中就留空。

    偏移量是 span 内的偏移，因此偏移本身就能被 `verify_records` 复算——
    抽取层任何"改写"都会当场对不上。
    """
    out = {}
    # 一句里点到两个指标时（"Noise reaches 62 dB while acceptance is 71 percent"），
    # 按**句子先提到哪个**定锚，而不是按词典顺序：结果句的语序是「指标 → 动词 → 数值」。
    hits = [(m.start(), name, m) for name, pat in _METRIC_RES for m in [pat.search(text)] if m]
    if hits:
        _, name, m = min(hits, key=lambda x: x[0])
        out["metric"] = _mk(text, m.start(), m.end())
        out["metric"]["which"] = name
    anchor = out["metric"]["j"] if "metric" in out else 0
    lo = max(0, (out["metric"]["i"] if "metric" in out else 0) - _WINDOW)
    hi = min(len(text), anchor + _WINDOW)
    # 同一窗口里常有多个数字（"benchmark 42 models on 9 datasets … accuracy of 81.7 percent"）：
    # 优先取指标词之后的、再按离指标词的远近排。选错数字等于给下游一个假对照表。
    # 窗口只管**数字起点**：单位常正好跨过右界（"…91.4 percent"），整段裁掉会把单位丢了。
    best = None
    which = out["metric"].get("which", "") if "metric" in out else ""
    cands = [(0 if m.start(1) >= anchor else 1, abs(m.start(1) - anchor), m)
             for m in _VALUE_RE.finditer(text, lo, min(len(text), hi + 16))
             if m.group(1) and m.start(1) < hi and not _labelish(text, m.start(1), m.end(1))
             # 裸 0/1 且不带单位：是开关或编号，不是测量值（"when the speed is 0" 不是结果）
             and m.group(1).strip() not in ("0", "1")
             # 「16S rRNA」「5-HT」这类数字紧贴拉丁字母是符号名，不是任何指标的取值；
             # 带空格（"12 h"）或带单位（"24.5 mg"）的照旧放行。
             and not (not m.group(2)
                      and re.match(r"[A-Za-z]", text[m.end(1):m.end(1) + 1] or ""))
             and not _yearish(m.group(1), _eff_unit(text, m))
             and _unit_ok(which, _eff_unit(text, m))]
    if cands:
        best = min(cands, key=lambda x: (x[0], x[1]))[2]
        out["value"] = _mk(text, best.start(1), best.end(1), _num_of(best.group(1)))
        if best.group(2):
            out["unit"] = _mk(text, best.start(2), best.end(2))
        else:
            pu = _pre_unit(text, best.start(1), which)
            if pu:
                out["unit"] = pu
    for key, res in (("model", (_MODEL_RE, _MODEL_ZH_RE)),
                     ("dataset", (_DATASET_RE, _DATASET_ZH_RE))):
        for pat in res:
            m = _named_hit(pat, text, key)
            if m:
                i, j = ((m.start(1), m.end(1)) if m.lastindex else (m.start(), m.end()))
                out[key] = _mk(text, i, j)
                break
    # 一行里常有几个量词短语（"benchmark 42 models on 9 datasets"）：取离指标最近的那个，
    # 那才是这个数值所依据的样本，而不是行首顺位第一个。
    nc = []
    for m in _N_RE.finditer(text):
        gi = next((g for g in (1, 2, 3) if m.group(g)), None)
        if gi is None:
            continue
        i, j = m.start(gi), m.end(gi)
        if gi == 2:                      # 「(n = 45)」只把 45 当字段，字面串里不带 n =
            d = re.search(r"\d[\d,]*", m.group(2))
            i, j = m.start(2) + d.start(), m.start(2) + d.end()
        if not _labelish(text, i, j):
            nc.append((abs(i - anchor), text[i:j], i, j))
    if nc:
        _, lit, i, j = min(nc, key=lambda x: x[0])
        out["n"] = _mk(text, i, j, _num_of(lit))
    md = None
    for c in _DELTA_RE.finditer(text):
        # 「from 2015 to 2020」两端都是年份：那是观察期，不是指标的变化区间
        _a = c.group(2) or c.group(5)
        _b = c.group(3) or c.group(6)
        if _a and _b and _YEARISH_RE.match(_a.strip()) and _YEARISH_RE.match(_b.strip()):
            continue
        # 一行里可能有两个 from…to：「no-entry zones increases from 1 to 3, the total
        # cost decreases from 2826.41 to …」把实验规模的区间配给成本数值就是假数据，
        # 只有**包住所选数值**的那个区间才算这条记录的变化区间。
        if "value" in out and not (c.start() <= out["value"]["i"] and out["value"]["j"] <= c.end()):
            continue
        md = c
        break
    if md:
        g1 = 2 if md.group(2) else 5
        g2 = 3 if md.group(2) else 6
        out["delta"] = _mk(text, md.start(), md.end(), [_num_of(md.group(g1)), _num_of(md.group(g2))])
        v = out.get("value")
        # from→to 句里紧邻指标的数字是**改进前**。把它当结果写进对照表等于把起点报成终点，
        # 所以取区间右端；单位也跟着换成右端那个数字的单位，读不回就留空。
        if v and out["delta"]["i"] <= v["i"] and v["j"] <= out["delta"]["j"]:
            out["value"] = _mk(text, md.start(g2), md.end(g2), _num_of(md.group(g2)))
            mu = _UNIT_AFTER_RE.match(text, md.end(g2))
            if mu and _unit_ok(which, mu.group(1)):
                out["unit"] = _mk(text, mu.start(1), mu.end(1))
            else:
                out.pop("unit", None)
                pu = _pre_unit(text, md.start(g2), which)
                if pu:
                    out["unit"] = pu
    # 方向只在「指标—数值」这一小段里判，且只认增减动词本身
    if "value" in out:
        a = max(0, min(anchor, out["value"]["i"]) - 30)
        b = min(len(text), max(anchor, out["value"]["j"]) + 10)
        cands = [(abs(m.start() - anchor), m, "up") for m in _DIR_UP_RE.finditer(text, a, b)] + \
                [(abs(m.start() - anchor), m, "down") for m in _DIR_DOWN_RE.finditer(text, a, b)]
        if cands:
            d, m, tag = min(cands, key=lambda x: x[0])
            out["dir"] = _mk(text, m.start(), m.end())
            out["dir"]["which"] = tag
    return out


_METRIC_RES = [(n, re.compile(p)) for n, p in METRICS]


def is_result(fields):
    """一条记录值不值得留：必须**点名指标**且给出该指标的数值。

    只有方法名或只有数据集的句子是背景介绍；只有「从 10 到 50」这类区间而没有指标的句子
    多半在描述实验规模而不是结果——这两种进对照表都会污染统计，所以一律不留。
    """
    return "value" in fields and "metric" in fields


def score(rec, want=None):
    s = sum(1 for k in FIELDS if k in rec["fields"])
    if want:
        low = rec["span"].lower()
        s += 3 * sum(1 for t in want.get("terms", []) if t.lower() in low)
    return s


def records_from_doc(work, doc, intent=None, per_doc=4, year=0, title=""):
    """扫一篇全文的全部正文行，产出结构化记录（同篇内按 span 去重、按信息量截断）。"""
    want = review.intent_of({"title": title, "abstract": ""}, intent) if intent else None
    recs, seen = [], set()
    for pg, line in evidence.body_lines(doc.pages):
        t = review._clean(line)
        if len(t) < review.sent_min_len(t) or review._junk_line(t):
            continue
        sent, spg = review.as_sentence(doc, pg, t)
        sent = review._clean(sent)
        spg = spg or pg
        if not sent or review._junk_line(sent) or _key(sent) in seen:
            continue
        fields = extract_line(sent)
        if not is_result(fields):
            continue
        rec = {"work": work, "page": spg, "span": sent, "fields": fields,
               "metric": fields["metric"].get("which", "") if "metric" in fields else "",
               "value": fields["value"]["num"] if "value" in fields else None,
               "unit": fields["unit"]["t"] if "unit" in fields else "",
               "model": fields["model"]["t"] if "model" in fields else "",
               "dataset": fields["dataset"]["t"] if "dataset" in fields else "",
               "n": fields["n"]["num"] if "n" in fields else None,
               "delta": fields["delta"]["num"] if "delta" in fields else None,
               "dir": fields["dir"].get("which", "") if "dir" in fields else "",
               "year": year, "title": title}
        rec["score"] = score(rec, want)
        seen.add(_key(sent))
        recs.append(rec)
    recs.sort(key=lambda r: -r["score"])
    return recs[:max(1, per_doc)]


def _key(s):
    return re.sub(r"[^0-9A-Za-z\u4e00-\u9fff]", "", s or "")[:80].lower()


def verify_records(records, docs):
    """抽取层自证：span 可逐字定位到该页；每个字段是 span 的字面子串；数值来自同一字面串。"""
    problems = []
    for r in records:
        doc = docs.get(r["work"])
        if doc is None:
            problems.append("%s 全文未装载" % r["work"])
            continue
        hits, how = doc.locs(r["span"])
        if not hits:
            problems.append("%s 第 %d 页的片段无法逐字定位（%s）" % (r["work"], r["page"], r["span"][:40]))
        elif r["page"] not in hits:
            problems.append("%s 声称第 %d 页，实际命中 %s" % (r["work"], r["page"], hits[:4]))
        for k, f in r["fields"].items():
            if r["span"][f["i"]:f["j"]] != f["t"]:
                problems.append("%s 字段 %s 不是 span 的字面子串（%s）" % (r["work"], k, f["t"][:30]))
            declared = f.get("num")
            if declared is not None:
                want = declared if isinstance(declared, list) else [declared]
                have = _nums_of(f["t"])
                for x in want:
                    if isinstance(x, float) and not any(abs(x - y) < 1e-9 for y in have):
                        problems.append("%s 字段 %s 的数值 %s 读不回字面串 %s"
                                        % (r["work"], k, x, f["t"]))
        for k in ("model", "dataset", "unit"):
            v = r.get(k)
            if v and v not in r["span"]:
                problems.append("%s 字段 %s 的字面串在 span 里找不到" % (r["work"], k))
    return problems


def render_table(records, meta):
    """方法 × 数据 × 指标 × 数值 的对照表；T6 的冲突检测与缺口分析都从这里读。"""
    L = ["", "=" * 96, "结构化结果抽取  %s" % meta, "=" * 96,
         "| 指标 | 记录数 | 文献数 | 数值（含单位） | 样本量 | 方法 | 数据 |",
         "| --- | --- | --- | --- | --- | --- | --- |"]
    by = {}
    for r in records:
        by.setdefault(r["metric"] or "(未点名指标)", []).append(r)
    for k in sorted(by, key=lambda x: -len(by[x])):
        rs = by[k]
        vals = "、".join(sorted({("%s%s" % (_num_txt(r["value"]),
                                            " " + r["unit"] if r["unit"] else ""))
                                for r in rs if r["value"] is not None})[:6]) or "-"
        ns = "、".join(sorted({_num_txt(r["n"]) for r in rs if r["n"]})[:4]) or "-"
        mods = "、".join(sorted({r["model"] for r in rs if r["model"]})[:3]) or "-"
        dss = "、".join(sorted({r["dataset"] for r in rs if r["dataset"]})[:3]) or "-"
        L.append("| %s | %d | %d | %s | %s | %s | %s |" %
                 (k, len(rs), len({r["work"] for r in rs}), vals, ns, mods, dss))
    L.append("")
    L.append("明细（每条都能回到该篇该页逐字核对）：")
    for r in records[:200]:
        # 改进前数值和方向词是两种强弱不同的证据，不能挤在同一格让人误读成数值。
        chg = _delta_txt(r) or (r["dir"] and "仅方向词：%s" % r["dir"] or "-")
        L.append("- `%s` 第 %d 页 ｜ %s = %s%s ｜ 方法 %s ｜ 数据 %s ｜ 样本 %s ｜ 变化 %s ｜ %s" %
                 (r["work"], r["page"], r["metric"] or "数值",
                  "" if r["value"] is None else _num_txt(r["value"]),
                  r["unit"] and " " + r["unit"] or "",
                  r["model"] or "-", r["dataset"] or "-", "—" if r["n"] is None else _num_txt(r["n"]),
                  chg, r["title"][:44]))
    L.append("")
    L.append("口径：字段全部是页面原文的字面子串（偏移随记录落盘）；抽不出的字段留空，不推断。")
    return "\n".join(L)


def run(cell="", limit=40, per_doc=4, out_dir="", rdir=None, quiet=False, local=True):
    rdir = rdir or review.rows_dir_default()
    out_dir = out_dir or os.path.join(C.OUT, "extract")
    os.makedirs(out_dir, exist_ok=True)
    pool, metas, _lr = review.build_pool(rdir, cell, local)
    intent = review.merge_intent(metas)
    records, _judged, _kept = review.select(pool, limit, intent)
    docs = {r["work"]: evidence.load({"path": r["path"], "route": r["route"]}, r["title"])
            for r in records if review.tier_of(r) == "fulltext"}
    out = []
    for r in records:
        if review.tier_of(r) != "fulltext":
            continue
        out.extend(records_from_doc(r["work"], docs[r["work"]], intent, per_doc,
                                    r["year"], r["title"]))
    problems = verify_records(out, docs)
    sig = {"cell": cell, "impl": fetch.IMPL, "rules": RULES, "limit": limit, "per_doc": per_doc,
           "pool": len(pool), "fulltext": len(docs), "records": len(out),
           "with_metric": sum(1 for x in out if x["metric"]),
           "with_model": sum(1 for x in out if x["model"]),
           "with_dataset": sum(1 for x in out if x["dataset"]),
           "with_n": sum(1 for x in out if x["n"]),
           "with_delta": sum(1 for x in out if x["delta"]),
           "problems": len(problems),
           "intent_terms": len((intent or {}).get("terms", []))}
    files = {"json": os.path.join(out_dir, "extract.json"),
             "table": os.path.join(out_dir, "extract_table.md")}
    with open(files["json"], "w", encoding="utf-8") as f:
        json.dump({"signature": sig, "records": out, "problems": problems}, f,
                  ensure_ascii=False, indent=1)
    with open(files["table"], "w", encoding="utf-8") as f:
        f.write(render_table(out, json.dumps(sig, ensure_ascii=False)))
    if not quiet:
        print(render_table(out, json.dumps(sig, ensure_ascii=False)))
        if problems:
            print("\n抽取层自证未通过 %d 条：" % len(problems))
            for p in problems[:20]:
                print("  - %s" % p)
        print("产物：")
        for k, v in files.items():
            print("  %s -> %s" % (k, v))
    return {"signature": sig, "records": out, "problems": problems, "files": files}


def selftest():
    """离线自检：不读真实缓存，用内存文档证明「字段是字面子串 + 数值读得回 + 定位得到页」。"""
    doc = evidence.Doc([
        "Journal Header Vol 12 No 3. Copyright notice and licensing text for the paper.",
        "We benchmark 42 models on 9 datasets and report an average accuracy of 81.7 percent.",
        "The improved genetic algorithm cuts total travel distance by 14.2% on 8 instances.",
        "本文提出一种改进遗传算法，在 8 组配送算例上将总航程缩短 14.2%。",
        "Latency falls from 320 ms to 96 ms once the dispatcher is cached on 12 routes.",
        "Fig. 2: a map of the study area with the roads and the weather stations.",
    ], "pdf", "", "Extract Doc")
    recs = records_from_doc("W9", doc, None, per_doc=9, year=2025, title="Extract Doc")
    return recs, verify_records(recs, {"W9": doc})
