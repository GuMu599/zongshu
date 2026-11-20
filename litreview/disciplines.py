"""学科登记表：36 个专业方向 × 中英双语检索式。

`validated` 标记出已经做过「检索 + 真下载」双层实测的 10 个学科（2026-11-19 的
relevance 排序矩阵与 120 条并发下载实测），其余方向的检索式沿用同一构造规范，
本次 sweep 会给出它们的首轮实测数字。

`since` 是文献量与时效的折中：模型/算法类只看近三年，元分析与社科需要更长的窗口。
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Discipline:
    name: str
    en: str
    zh: str
    since: int = 2015
    validated: bool = False


# (name, en query, zh query, since, validated)
_ROWS = [
    ("计算机/AI", "large language model agent", "大模型智能体", 2022, True),
    ("生物医学", "gut microbiota depression", "肠道菌群 抑郁", 2015, True),
    ("心理学", "mindfulness anxiety meta-analysis", "正念 焦虑 元分析", 2015, True),
    ("材料", "perovskite solar cell stability", "钙钛矿 太阳能电池 稳定", 2018, True),
    ("机械/制造", "tool wear prediction", "刀具磨损 预测", 2018, True),
    ("经济金融", "digital economy economic growth", "数字经济 经济增长", 2015, True),
    ("教育学", "blended learning engagement", "混合式教学 学习投入", 2015, True),
    ("法学", "personal information protection law", "个人信息保护 法律", 2015, True),
    ("社会学", "population aging elderly care", "人口老龄化 养老服务", 2015, True),
    ("公共管理", "grassroots governance community", "基层治理 社区", 2015, True),

    ("数学", "prime gaps analytic number theory", "数论 素数 解析", 2015, False),
    ("物理学", "topological quantum matter", "拓扑量子材料", 2015, False),
    ("化学", "single atom catalyst CO2 reduction", "单原子催化剂 二氧化碳还原", 2018, False),
    ("能源", "lithium sodium battery degradation", "锂电池 容量衰减 机理", 2018, False),
    ("环境", "microplastic soil contamination", "微塑料 土壤 污染", 2018, False),
    ("电气工程", "grid-forming inverter stability", "构网型逆变器 稳定性", 2020, False),
    ("电子信息/通信", "reconfigurable intelligent surface", "智能超表面 无线通信", 2020, False),
    ("土木建筑", "tunnel lining safety deep excavation", "深基坑 支护 安全", 2015, False),
    ("水利工程", "reservoir sediment hydrological", "水库 泥沙 水文", 2015, False),
    ("测绘遥感", "remote sensing foundation model", "遥感 大模型 解译", 2020, False),
    ("地理学", "urban heat island remote sensing", "城市热岛 遥感", 2015, False),
    ("航空航天", "hypersonic vehicle thermal protection", "高超声速 热防护", 2015, False),
    ("农学", "nitrogen use efficiency maize", "氮肥利用率 玉米", 2015, False),
    ("林学", "forest carbon stock remote sensing", "森林 碳储量 遥感", 2015, False),
    ("畜牧兽医", "antibiotic resistance swine gut", "耐药性 生猪 肠道", 2018, False),
    ("水产", "recirculating aquaculture water quality", "循环水养殖 水质", 2015, False),
    ("食品科学", "gut microbiota dietary polysaccharide", "膳食多糖 肠道菌群", 2018, False),
    ("药学", "nanoparticle drug delivery tumor", "纳米递药系统 肿瘤", 2015, False),
    ("公共卫生", "air pollution mortality exposure", "大气污染 死亡率 暴露", 2015, False),
    ("临床医学", "immune checkpoint inhibitor efficacy", "免疫检查点抑制剂 疗效", 2018, False),
    ("护理学", "handover nursing safety", "护理交接 患者安全", 2015, False),
    ("口腔医学", "dental implant peri-implantitis", "种植牙 周围炎", 2015, False),
    ("政治学", "democratic backsliding comparative", "民主回潮 比较政治", 2015, False),
    ("历史学", "modern Chinese economic history", "近代中国经济史", 2010, False),
    ("语言文学", "second language writing feedback", "二语写作 反馈", 2015, False),
    ("新闻传播", "algorithmic recommendation media trust", "算法推荐 媒介信任", 2018, False),
    ("艺术设计", "generative design evaluation", "生成式设计 评价", 2015, False),
    ("体育学", "high intensity interval training", "高强度间歇训练", 2015, False),
    ("工商管理", "firm innovation digital transformation", "企业数字化转型 创新", 2015, False),
    ("图书情报", "citation recommendation knowledge graph", "引文推荐 知识图谱", 2018, False),
]

DISCIPLINES = [Discipline(n, en, zh, y, v) for n, en, zh, y, v in _ROWS]
BY_NAME = {d.name: d for d in DISCIPLINES}


def select(names=None):
    if not names:
        return DISCIPLINES
    wanted = [s.strip() for s in ",".join(names).split(",") if s.strip()]
    out = [d for d in DISCIPLINES if any(w in d.name for w in wanted)]
    return out or [d for d in DISCIPLINES if d.name in wanted]
