# 综述骨架（自动装配，未润色）

- 口径：cell=`主题-肠道菌群抑郁` ｜ sort=`relevance_score:desc` ｜ since=`2015` ｜ 候选池 1030 条
- 方向：intent terms=gut microbiota、microbiome、microbiota、depression、depressive、probiotic、randomized、diversity、fecal microbiota transplantation、inflammation、肠道菌群、肠道微生物、抑郁、益生菌、菌群多样性、脑肠轴、粪菌移植 ｜ slots=数值、方法、数据与样本、对照与基准、局限与失败、收益幅度 ｜ avoid=健康科普与保健品宣传、与抑郁结局无关的纯菌种分类学研究、动物行为学以外的机制综述堆砌（每篇最多取 2 条）
- 取样 100 条：全文档 70 ｜ 摘要档 30 ｜ 元数据档 0
- 论点 170 条：detail 116 ｜ conclusion 54 ｜ reference 0

> 本文件由 `python -m litreview review` 装配：每条形如 `<cite id="..." page="...">原文片段</cite>` 的锚点都能在已核验全文里逐字命中；摘要档只给结论级转述、不给数值；元数据档只进参考文献。润色与论证由作者完成，改写完必须再跑 `--check`。

## 2026
- 细节论点（全文档 + 页码） ｜ Efficacy effects of fecal microbiota transplantation on depressive symptoms: a meta-analysis based on randomized controlled trials ｜ `基准与数据集` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7126026947" page="14" tier="fulltext">D) patients with anxiety and depression behaviors. Microb Cell Fact. (2021) 20:233.</cite>
  - 同篇其它可定位片段：「The PRISMA 2020 statement: an updated guideline for reportin…」

- 全文档结论级论点 ｜ Efficacy effects of fecal microbiota transplantation on depressive symptoms: a meta-analysis based on randomized controlled trials ｜ `基准与数据集` ｜ 命中方向：对照与基准 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7126026947" page="9" tier="fulltext">Forest plot of the association between fecal microbiota transplantation and Depression Scale scores compared to placebo.</cite>

- 细节论点（全文档 + 页码） ｜ The Role of Gut Microbiota in the Development of Depression: A Review ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7162852078" page="8" tier="fulltext">Disorder and Sleep Quality. Front Psychiatry 2021;12:645045.</cite>

- 细节论点（全文档 + 页码） ｜ The Role of Gut Microbiota in the Development of Depression: A Review ｜ `综述/述评` ｜ 命中方向：数值、方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7162852078" page="5" tier="fulltext">In general, FMT seems to be a promising approach, but more research is needed to define its role in the treatment of depression clearly. The main findings regarding the role of gut microbiota in depression are summarized in Table 1.</cite>

- 细节论点（全文档 + 页码） ｜ Do probiotics modulate dietary intake? Pilot data from a randomized controlled sub-study of the ProBioHRV clinical trial in patients with depression and healthy controls ｜ `基准与数据集` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7165690020" page="19" tier="fulltext">Chandrasekaran P, Weiskirchen S, Weiskirchen R. Effects of probiotics on gut Microbiota: An overview. Int J Mol Sci. 2024;25(11):6022. https://doi.</cite>
  - 同篇其它可定位片段：「Limbana T, Khan F, Eskander N. Gut microbiome and depression…」；「Liu B-N, Liu X-T, Liang Z-H, Wang J-H. Gut microbiota in obe…」；「Torres-Fuentes C, Schellekens H, Dinan TG, Cryan JF. The mic…」

- 细节论点（全文档 + 页码） ｜ Do probiotics modulate dietary intake? Pilot data from a randomized controlled sub-study of the ProBioHRV clinical trial in patients with depression and healthy controls ｜ `基准与数据集` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7165690020" page="16" tier="fulltext">Limbana T, Khan F, Eskander N. Gut microbiome and depression: How microbes affect the way we think. Cureus. 2020;12(8):e9966.</cite>

- 细节论点（全文档 + 页码） ｜ Electroacupuncture improves depression with constipation by balancing gut microbiota in WKY rats ｜ `模型与方法` ｜ 命中方向：数值、方法
  <cite id="https://openalex.org/W7125912790" page="16" tier="fulltext">Wistar Kyoto rat: a model of depression traits. Curr. Neuropharmacol. 21, 1884–1905.</cite>
  - 同篇其它可定位片段：「HT receptors in a rat model of depression. Brain Res. Bull.…」；「This yielded a minimum sample size of 15 animals per group.」；「Concentration of IL-1β in the colon. (F) Concentration of IL…」

- 细节论点（全文档 + 页码） ｜ Electroacupuncture improves depression with constipation by balancing gut microbiota in WKY rats ｜ `模型与方法` ｜ 命中方向：数值、方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7125912790" page="16" tier="fulltext">HT receptors in a rat model of depression. Brain Res. Bull. 139, 256–262.</cite>

- 细节论点（全文档 + 页码） ｜ The role of gut microbiota in the pathogenesis of depression ｜ `系统/框架` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7133221719" page="7" tier="fulltext">Next-Generation Probiotics for the Brain. Curr Microbiol 2021;</cite>
  - 同篇其它可定位片段：「Microbiome in Health and Disease. Front Nutr 2022; 9:718710.」；「For example, serotonin (5-hydroxytryptamine, 5-HT) plays a k…」；「Bifidobacterium longum R0175) in rats and human subjects.」

- 细节论点（全文档 + 页码） ｜ The role of gut microbiota in the pathogenesis of depression ｜ `系统/框架` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7133221719" page="7" tier="fulltext">Microbiome in Health and Disease. Front Nutr 2022; 9:718710.</cite>

- 细节论点（全文档 + 页码） ｜ Advances in the Study of Mechanisms Underlying the Role of Gut Microbiota in Depressive Disorders ｜ `其他/未归类` ｜ 命中方向：数值、对照与基准
  <cite id="https://openalex.org/W7203602469" page="7" tier="fulltext">贝克抑郁量表评分显著下降(−5.7 vs.</cite>
  - 同篇其它可定位片段：「相关性。与抑郁障碍相关的炎症因子,如ILs、IFN、TNF 等可以刺激肠道影响肠道菌群,肠道菌群反过 来通过NLRP3…」

- 全文档结论级论点 ｜ Advances in the Study of Mechanisms Underlying the Role of Gut Microbiota in Depressive Disorders ｜ `其他/未归类` ｜ 命中方向：收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7203602469" page="6" tier="fulltext">病(Inflammatory Bowel Disease, IBD)与精神疾病共病的治疗策略,建议将压力管理作为IBD 护理的重点。 综上所述,肠道菌群可能通过改善中枢及外周神经系统炎症、降低炎症因子水平、调节神经元的结 构和功能、调节迷走神经功能、调节多种神经递质及神经营养因子、降低HPA 轴激活程度降低炎症反应、 修复肠道通透性减少有害物质入血等多种途径改善抑郁情绪。但对于肠道菌群的研究结果大多来源于基 础实验或动物实验,临床试验数据较少,对于肠道菌群的治疗效果也褒贬不一,仍需进一步深入探索。</cite>

- 细节论点（全文档 + 页码） ｜ Research progress and controversies in the treatment of functional constipation-related depression with probiotics and prebiotics: a narrative review ｜ `综述/述评` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W7128812587" page="11" tier="fulltext">Clinical Relevance: MCID generally refers to a clinically meaningful improvement, such as an increase of ≥1 CSBM/week for constipation outcomes.</cite>
  - 同篇其它可定位片段：「syndrome—clinical evaluation of drugs for treatment. Silver…」

- 细节论点（全文档 + 页码） ｜ Research progress and controversies in the treatment of functional constipation-related depression with probiotics and prebiotics: a narrative review ｜ `综述/述评` ｜ 命中方向：数值、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7128812587" page="7" tier="fulltext">Functional constipation. MCID interpretation (dual outcomes): For constipation, the MCID is ≥ 1 CSBM/week when CSBM is reported; for depressive symptoms, a ≥3-point reduction in</cite>

- 细节论点（全文档 + 页码） ｜ The Effect of Probiotics Supplementation on Mental Health Outcomes Among Children and Adolescents: A Systematic Review and Meta-Analysis of randomized controlled trials ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7134933782" page="36" tier="fulltext">Systematic Reviews; RCT: Randomized Controlled Trial(s); RoB 2: Cochrane Risk of Bias 2 tool;</cite>

- 细节论点（全文档 + 页码） ｜ The Effect of Probiotics Supplementation on Mental Health Outcomes Among Children and Adolescents: A Systematic Review and Meta-Analysis of randomized controlled trials ｜ `综述/述评` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7134933782" page="23" tier="fulltext">Indirectness (-1 level): Some interventions were adjunctive rather than standalone probiotics, and</cite>

- 细节论点（全文档 + 页码） ｜ Efficacy of probiotic intervention in unmedicated depression: a systematic review and meta-analysis ｜ `综述/述评` ｜ 命中方向：数值、数据与样本
  <cite id="https://openalex.org/W7118700676" page="5" tier="fulltext">Characteristics of included studies. ßN = number of participants; SD = standard deviation; Assessment scales include BDI, PHQ-9, HAMD, MADRS, DASS-D.</cite>
  - 同篇其它可定位片段：「Chen Zhiguo and Liu Ting* The 82nd Army Group Hospital of th…」

- 细节论点（全文档 + 页码） ｜ Efficacy of probiotic intervention in unmedicated depression: a systematic review and meta-analysis ｜ `综述/述评` ｜ 命中方向：数值、对照与基准 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7118700676" page="7" tier="fulltext">Forest plot of the effect of probiotic monotherapy versus placebo on depressive symptoms across six RCTs. SMD, standardized mean difference; CI, confidence interval; I2, measure of heterogeneity.</cite>

- 细节论点（全文档 + 页码） ｜ 肠道菌群与 2 型糖尿病的研究进展 ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7156025971" page="1" tier="fulltext">摘 要:2型糖尿病(Type 2 Diabetes Mellitus, T2DM)是一种复杂的代谢性疾病,传统上认为其发病与胰岛素抵 抗和β细胞功能受损有关。近年来,大量证据表明,肠道菌群(Gut Microbiota)作为人体的“第二基因组”,其结构 紊乱(生态失调,Dysbiosis)与T2DM的发生发展密切相关。本综述旨在探讨肠道菌群影响T2DM的潜在机制,包括 短链脂肪酸(SCFAs)的产生、胆汁酸代谢、内毒素血症及免疫调节等,并展望基于肠道菌群调控的新型治疗策略, 为T2DM的个体化综合管理提供新视角。</cite>

- 全文档结论级论点 ｜ 肠道菌群与 2 型糖尿病的研究进展 ｜ `综述/述评` ｜ 命中方向：收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7156025971" page="1" tier="fulltext">诱因,通过调控肠道菌群改善糖代谢紊乱成为研究热点。</cite>

- 细节论点（全文档 + 页码） ｜ Association between heart disease, depressive symptoms, and digestive diseases among middle-aged and older Chinese adults ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7161979883" page="3" tier="fulltext">Depressive Symptoms (depression_bin_lag1).</cite>
  - 同篇其它可定位片段：「Accordingly, in this study, participants with a total score…」；「Study (CHARLS) were analyzed. The 2011 survey served as the…」

- 细节论点（全文档 + 页码） ｜ Association between heart disease, depressive symptoms, and digestive diseases among middle-aged and older Chinese adults ｜ `模型与方法` ｜ 命中方向：数值、数据与样本 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7161979883" page="10" tier="fulltext">Accordingly, in this study, participants with a total score of ≥10 were classified as having depressive symptoms, while those scoring <10 were categorized as non- depressed.</cite>

- 细节论点（全文档 + 页码） ｜ Research progresses on molecular mechanisms and analytical technologies of depression ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7130727902" page="8" tier="fulltext">康受试者在自然刺激下的血氧水平依赖信号(BOLD) 变化(网络版附图9), 结果显示, 抑郁症患者感知处理 缺陷主要集中在高阶认知加工区域, 如背外侧前额叶 皮层和岛叶.</cite>
  - 同篇其它可定位片段：「剂对利血平诱导的抑郁小鼠干预效果(网络版附图8).」；「的功能连接, 但HbO 2浓度的变化对抑郁症状并不敏感.」；「达到93%, 显示出卓越的诊断潜力和实际应用前景.」

- 细节论点（全文档 + 页码） ｜ Research progresses on molecular mechanisms and analytical technologies of depression ｜ `综述/述评` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7130727902" page="7" tier="fulltext">剂对利血平诱导的抑郁小鼠干预效果(网络版附图8).</cite>

- 细节论点（全文档 + 页码） ｜ Research Progress on Urinary Biomarkers for Autism Spectrum Disorders ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7165768318" page="28" tier="fulltext">Insights Into Neuroinflammation in Autism Spectrum Disorder. Front Psychiatry, 2022, 13: 780747.</cite>
  - 同篇其它可定位片段：「治疗可有效调节肠道菌群平衡[78, 142]。」；「Shaw W. Increased urinary excretion of a 3-(3-hydroxyphenyl)…」；「2.2.5 其他代谢通路的异常 除上述代谢途径外,尿液代谢组学 研究还揭示了其他系统层面的代谢紊 乱,为理解该疾病的复杂…」

- 全文档结论级论点 ｜ Research Progress on Urinary Biomarkers for Autism Spectrum Disorders ｜ `综述/述评` ｜ 命中方向：对照与基准 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7165768318" page="21" tier="fulltext">注:HC: 健康对照;TD: 典型发育;EEG: 脑电图;DA: 多巴胺;NE: 去甲肾上腺素;FMT: 粪菌移植;</cite>

- 细节论点（全文档 + 页码） ｜ Mechanisms of 5-hydroxytryptamine receptor-TRP channel interactions in chronic visceral pain ｜ `综述/述评` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W7167829677" page="2" tier="fulltext">为神经调节剂(阿米替林、去甲替林、丙咪嗪和地昔 帕明),通过调节体内5-HT的释放改善内脏痛和中 枢性疼痛,除镇痛外还具有抗胆碱能作用。以上提 示5-HT相关机制在内脏痛治疗中显示出潜在的应 用价值,为后续深入挖掘其作用靶点与干预策略提 供了重要研究方向。</cite>
  - 同篇其它可定位片段：「在内脏痛的发生与发展过程中发挥关键作用。基于 现有证据,本文提出如下机制模型(图1):肠道及脑 组织中释放的5-HT可直…」；「ST25 and ST37 improves the pain threshold of chronic viscera…」；「摘 要:慢性内脏痛是胃肠道疾病的重要表征,长期的疼痛伴随患者出现焦虑、抑郁等心理问题,目前仍缺乏有效 的治疗手段。五羟色…」

- 细节论点（全文档 + 页码） ｜ Mechanisms of 5-hydroxytryptamine receptor-TRP channel interactions in chronic visceral pain ｜ `综述/述评` ｜ 命中方向：数值、方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7167829677" page="6" tier="fulltext">在内脏痛的发生与发展过程中发挥关键作用。基于 现有证据,本文提出如下机制模型(图1):肠道及脑 组织中释放的5-HT可直接或间接激活传入神经元, 并与TRP通道协同作用,共同调节神经元兴奋性,进 而影响疼痛信号的传递,参与慢性内脏痛的调控。</cite>

- 细节论点（全文档 + 页码） ｜ 外泌体介导脑微环境重塑在卒中后情绪障碍中的作用机制研究进展 ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7207547413" page="1" tier="fulltext">要:卒中后抑郁与焦虑是卒中后高发神经精神并发症,可延缓神经康复,增加复发及死亡风险。该病临床漏诊 率较高,缺乏早期特异性标志物,传统药物起效慢且不良反应明显。外泌体作为一类直径30~150 nm 的细胞外囊泡, 稳定性强,可穿透血脑屏障,携带多种蛋白质及微小RNA 介导细胞间通讯,参与卒中后脑微环境重塑与情绪调控。</cite>

- 全文档结论级论点 ｜ 外泌体介导脑微环境重塑在卒中后情绪障碍中的作用机制研究进展 ｜ `综述/述评` ｜ 命中方向：局限与失败、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7207547413" page="6" tier="fulltext">注不足,进一步降低了研究的精准性。</cite>

- 细节论点（全文档 + 页码） ｜ 中医药治疗脓毒症心肌病的研究进展 ｜ `综述/述评` ｜ 命中方向：数值、方法、收益幅度
  <cite id="https://openalex.org/W7164738107" page="2" tier="fulltext">病位在心,与其他脏腑紧密相关。王今达教授根 据脓毒症病情进展及症状的严重程度,结合中医 “异病同治”的原则提出了“三证三法”理论。将脓 毒症分为热、瘀、虚三证,再次基础上,结合临 床发展了“腑气不通证”以及对应的“下法”。苏懿[2] 等在临床观察研究中运用“四证四法”治疗SIC 可 降低该病的发生率,在减轻炎症反应以及心肌损 伤方面效果显著。</cite>
  - 同篇其它可定位片段：「等实验研究证明葛根素可通过调节泛素特异性蛋 白酶25/NF-κB 通路减轻脓毒症引起的心肌炎症 反应与氧化应激,在改善L…」；「信号保护脓毒症诱导的H9c2 心肌细胞损伤 [J/OL].」；「大鼠模型实验研究表明使用茯苓四逆汤温阳利水 能使心肌细胞TNF-α、IL-6 水平明显下降,心肌 组织NF-κB 的蛋白…」

- 全文档结论级论点 ｜ 中医药治疗脓毒症心肌病的研究进展 ｜ `综述/述评` ｜ 命中方向：收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7164738107" page="4" tier="fulltext">能兴奋垂体-肾上腺皮质系统,提高应激反应能力。</cite>

- 细节论点（全文档 + 页码） ｜ 犀角地黄汤治疗脓毒症的研究进展 ｜ `综述/述评` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W7207560711" page="3" tier="fulltext">皮素-1(ET-1)水平,减轻血管痉挛,维持血管内 皮屏障完整性,减少液体外渗及组织水肿。秦峰 等在大鼠实验中发现,犀角地黄汤可下调 Caspase-3 表达,显著抑制细胞凋亡,从而产生内 皮保护作用[34-35]。由此可见,该方不仅可调节凝血 紊乱,也能改善脓毒症相关微循环障碍,为器官 功能保护奠定基础。</cite>

- 全文档结论级论点 ｜ 犀角地黄汤治疗脓毒症的研究进展 ｜ `综述/述评` ｜ 命中方向：局限与失败、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7207560711" page="3" tier="fulltext">抗原呈递能力降低,进而导致T 细胞活化不足;</cite>

- 细节论点（全文档 + 页码） ｜ 中医药干预急性脑梗死的现代研究进展及机制探析 ｜ `综述/述评` ｜ 命中方向：数值、方法、局限与失败
  <cite id="https://openalex.org/W7207582377" page="5" tier="fulltext">难的固有局限;4部分研究的随机化方法、分配</cite>
  - 同篇其它可定位片段：「普遍存在以下不足:1多数RCT 样本量偏小,多」；「待提高;5随访时间多在3-6 个月,远期疗效数据」；「期调理,急性期高级别循证证据仍有待补充。 5.2 中药注射剂 中药注射剂因起效迅速,在ACI 急性期静脉 给药中应用较广…」

- 全文档结论级论点 ｜ 中医药干预急性脑梗死的现代研究进展及机制探析 ｜ `综述/述评` ｜ 命中方向：方法、对照与基准、局限与失败 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7207582377" page="4" tier="fulltext">临盲法实施困难的固有局限,假针刺对照的设计 尚无统一标准,部分研究的假针刺方案可能未能 完全控制期望效应,影响结果的可信度。</cite>

- 细节论点（全文档 + 页码） ｜ The Latest Progress of Traditional Chinese Medicine in the Treatment of Leukorrheal Diseases ｜ `综述/述评` ｜ 命中方向：数值、对照与基准、局限与失败、收益幅度
  <cite id="https://openalex.org/W7202387729" page="1" tier="fulltext">肾三脏功能失调与任、带二脉失固为发病根本。近年来中医治疗采用中药口服、中药制剂外用、针灸、 艾灸、中药联合中药熏洗/针灸/穴位埋线/中药灌肠等内外联合方案论治带下病,多靶点改善阴道微生 态、下调促炎因子、提升机体局部与全身免疫,复发率显著低于单纯西药治疗。本文综述了近5年来带下 病中医治疗的最新进展,总结现有研究不足并展望今后研究方向,为临床辨证施治提供参考依据。</cite>
  - 同篇其它可定位片段：「服28 天,可有效改善外阴瘙痒、白带增多呈豆腐渣样等临床症状、恢复阴道微生态平衡,降低复发率。」；「评价客观性与可信度;2) 依托细胞、动物模型实验,聚焦阴道菌群调控、病原体抑制、黏膜修复核心环 节,深入探究中医药干预的…」；「餐后温服)治疗湿热型带下病,7 d 为1 个疗程,共2 个疗程。能够有效改善患者阴道清洁度,提高生活 质量,降低复发率,…」

- 细节论点（全文档 + 页码） ｜ The Latest Progress of Traditional Chinese Medicine in the Treatment of Leukorrheal Diseases ｜ `综述/述评` ｜ 命中方向：数值、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7202387729" page="5" tier="fulltext">服28 天,可有效改善外阴瘙痒、白带增多呈豆腐渣样等临床症状、恢复阴道微生态平衡,降低复发率。</cite>

- 细节论点（全文档 + 页码） ｜ Mechanisms of Perimenopausal Emotional Disorders Based on the Brain-Gut Axis ｜ `其他/未归类` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W7222932929" page="6" tier="fulltext">平,降低血清IL-1β、IL-18、TNF-α 等促炎因子水平。综上,可知逍遥散可能以肠道菌群调节为上游环 节,通过影响炎症因子、HPA 轴及中枢神经递质调节脑肠轴来缓解围绝经期妇女焦虑、抑郁等异常情绪。</cite>
  - 同篇其它可定位片段：「Associated Gut Microbiota Induces Neurobehavioural Changes i…」；「钟瑶, 梁文娜. 基于“脑肠轴”理论从肝论治围绝经期综合征[J/OL]. 实用中医内科杂志, 2026: 1-8.」；「AS-IV可以改善小鼠被破坏的大脑神经元、细胞结构,减缓胶质细胞的增生,显著缓解神经炎症,提高小 鼠脑组织中5-HT、D…」

- 全文档结论级论点 ｜ Mechanisms of Perimenopausal Emotional Disorders Based on the Brain-Gut Axis ｜ `其他/未归类` ｜ 命中方向：收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7222932929" page="5" tier="fulltext">精亏虚,至HPA 轴功能亢进,肠道菌群多样性降低,促炎菌如大肠杆菌丰度增加,而益生菌如双歧杆菌 数量减少。肠道菌群也可通过HPA 轴逆向影响脑的结构功能,致焦虑、抑郁等情绪障碍。</cite>

- 结论级转述（摘要档，不允许页码） ｜ Research Advances in Modulation of Psychological Stress and Related Anxiety and Depression by Probiotics and Postbiotics(益生菌和后生元调控心理应激及相关焦虑抑郁的研究进展) ｜ `综述/述评`
  <cite id="https://openalex.org/W7225862288" page="0" tier="abstract">Neuroendocrine homeostatic imbalance induced by psychological stress is closely associated with gut microbiota dysbiosis, which consequently increases the susceptibility to mental disorders such as an…</cite>

- 结论级转述（摘要档，不允许页码） ｜ ROLE OF GUT MICROBIOTA IN DEPRESSION: MOLECULAR INSIGHTS AND CLINICAL PERSPECTIVE ｜ `综述/述评`
  <cite id="https://openalex.org/W7211894618" page="0" tier="abstract">The relationship between the gut microbiome and mental health, particularly depression, has gained significant attention. This review explores the connection between microbial metabolites, dysbiosis,…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Diet and gut microbiota during depression and stress ｜ `综述/述评`
  <cite id="https://openalex.org/W7126059258" page="0" tier="abstract">The interaction between the gut microbiota and the central nervous system has been recognized as a significant mechanism in the pathophysiology of depression and stress; research identifying specific…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Gut Microbiota and Depression: Mechanistic Links Within the Gut–Brain Axis — A Narrative Review ｜ `综述/述评`
  <cite id="https://openalex.org/W7160209618" page="0" tier="abstract">Introduction Depression affects over 280 million people worldwide and remains insufficiently responsive to standard pharmacological treatment in approximately 30 to 40 percent of patients. Increasing…</cite>

- 结论级转述（摘要档，不允许页码） ｜ The Role of Gut Microbiota-Targeted Interventions in the Treatment of Depression ｜ `综述/述评`
  <cite id="https://openalex.org/W7128925992" page="0" tier="abstract">Aim: This review summarizes current evidence on the role of gut microbiota modulation using probiotics, prebiotics, and synbiotics in the treatment of depression, with particular emphasis on clinical…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Role of Gut Microbiota in Anxiety and Depression: A Microbiological and Psychological Analysis ｜ `系统/框架`
  <cite id="https://openalex.org/W7160174795" page="0" tier="abstract">Anxiety and depression are among the most common mental health problems worldwide, affecting people’s daily lives, relationships, and overall well-being. Traditionally, these conditions have been expl…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Efficacy of Probiotic Supplementation with Lactobacillus and Bifidobacterium in Major Depressive Disorder: A Meta-analysis of Randomized Controlled Trials ｜ `综述/述评`
  <cite id="https://openalex.org/W7172005554" page="0" tier="abstract">Introduction Major depressive disorder (MDD) is a leading cause of global disability, often resistant to standard treatments. Increasing evidence implicates the gut–brain axis in its pathophysiology.…</cite>

## 2025
- 细节论点（全文档 + 页码） ｜ Gut microbiota variations in depression and anxiety: a systematic review ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4410005089" page="14" tier="fulltext">Microbiome. Neurobiol Stress. 2017;7:124–36.</cite>
  - 同篇其它可定位片段：「Notes CCDCMD-3: Chinese Classification and Diagnostic Criter…」；「This study is funded by Shandong provincial Natural Science…」；「Enteric delivery of regenerating family member 3 alpha alter…」

- 细节论点（全文档 + 页码） ｜ Gut microbiota variations in depression and anxiety: a systematic review ｜ `综述/述评` ｜ 命中方向：数值、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4410005089" page="12" tier="fulltext">Reduced anti-inflammatory gut microbiota are associated with depression and anhedonia. J Affect Disord. 2020;266:394–401.</cite>

- 细节论点（全文档 + 页码） ｜ Multi-omics approach identifies gut microbiota variations associated with depression ｜ `其他/未归类` ｜ 命中方向：数值、数据与样本
  <cite id="https://openalex.org/W4409870790" page="8" tier="fulltext">For the assessment of within-sample diversity (alpha diversity), Chao1,</cite>
  - 同篇其它可定位片段：「Depressive Disorder and healthy controls22,23. In our cohort…」；「For MaAsLin2, a linear model was fitted to CLR-transformed a…」；「Stool samples collection, DNA extraction, 16S rRNA gene」

- 全文档结论级论点 ｜ Multi-omics approach identifies gut microbiota variations associated with depression ｜ `其他/未归类` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4409870790" page="9" tier="fulltext">Depressive Disorder (Depression) https://www.who.int/news-room/ fact-sheets/detail/depression.</cite>

- 细节论点（全文档 + 页码） ｜ Mechanism of Microbiota-Gut-Brain in Perimenopausal Depression: An Inflammatory Perspective ｜ `综述/述评` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W4413991844" page="15" tier="fulltext">JI (2006) An obesity-associated gut microbiome with increased capacity for energy harvest. Nature 444(7122), 1027–1031.</cite>
  - 同篇其它可定位片段：「Iwanami A, Kishimoto T (2020) Gut microbiota and major depre…」；「Cowan CSM (2021) The gut microbiota in anxiety and depressio…」；「Y, Yu H (2023) Fecal microbiota transplantation enhances cel…」

- 细节论点（全文档 + 页码） ｜ Mechanism of Microbiota-Gut-Brain in Perimenopausal Depression: An Inflammatory Perspective ｜ `综述/述评` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4413991844" page="16" tier="fulltext">Iwanami A, Kishimoto T (2020) Gut microbiota and major depressive disorder: A systematic review and meta-analysis. Journal of Affective Disorders 266, 1–13.</cite>

- 细节论点（全文档 + 页码） ｜ Distribution Characteristics of Intestinal Microbiota in Patients with Depression and Heart Failure ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4410324889" page="3" tier="fulltext">学监测(如中心静脉导管、肺动脉漂浮导管)等;NYHA 分级为II-IV级;年龄18 岁至80 岁。排除标准: (1) 合并严重脑血管疾病。(2) 糖尿病、恶性肿瘤、凝血功能障碍、肝肾功能不全。(3) 消化道手术史及器 质性病变,近期(1 个月以内)患有炎症性肠病等。(4) 1 个月以内使用任何影响肠道菌群及血脂的药物。(5) 存在精神和沟通障碍。</cite>
  - 同篇其它可定位片段：「低心脏纤维化,抑制心肌肥厚,从而改善心力衰竭。Eggerthella 浓度升高(图4)有助于区别不同心力衰竭 患者的程度…」；「治疗心力衰竭合并抑郁状态的新思路。 2. 资料与方法 2.1. 研究对象 取2024 年1 月至2025 年1 月巴彦淖…」；「状定义为:PHQ-9 最终评分 ≥ 5 分。 2.3. 粪便样本及检测处理 在排便后立即用无菌粪便收集管收集新鲜粪便标…」

- 细节论点（全文档 + 页码） ｜ Distribution Characteristics of Intestinal Microbiota in Patients with Depression and Heart Failure ｜ `模型与方法` ｜ 命中方向：数值、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4410324889" page="6" tier="fulltext">低心脏纤维化,抑制心肌肥厚,从而改善心力衰竭。Eggerthella 浓度升高(图4)有助于区别不同心力衰竭 患者的程度。</cite>

- 细节论点（全文档 + 页码） ｜ Exploring the Effect and Mechanism of Chinese Traditional Exercises on Depression Based on Gut Microbiota ｜ `综述/述评` ｜ 命中方向：数值、数据与样本、收益幅度
  <cite id="https://openalex.org/W4410527352" page="5" tier="fulltext">中国传统功法干预策略目前主要聚焦于临床上对抑郁症患者负面情绪以及身体功能方面。在机制方 面以肠道菌群的多样性以及相对丰度改变为主。但是仍存在以下问题:(1) 细胞、分子水平上的治疗机制 探索研究还有所欠缺。(2) 临床研究尚无统一的疗效评判标准,更多的是依靠患者的主观感受及医生的主 观判断,较为客观的诊断标准有待进一步完善。(3) 传统功法治疗抑郁症的文献,治疗时间短,样本量少, 且多为联合治疗,单纯应用该方治疗抑郁症的疗效还需要进一步的验证。(4) 传统功法八段锦,太极拳, 六字诀,五禽戏,易筋经都可以改善抑郁症患者的负面情绪,但并没有明确得出哪一种功法的疗效最好。</cite>
  - 同篇其它可定位片段：「邱添莹. 健身气功∙五禽戏结合药物治疗轻中度抑郁症的研究[D]: [硕士学位论文]. 南京: 南京中医药大学, 2011…」

- 全文档结论级论点 ｜ Exploring the Effect and Mechanism of Chinese Traditional Exercises on Depression Based on Gut Microbiota ｜ `综述/述评` ｜ 命中方向：收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4410527352" page="1" tier="fulltext">抑郁症是临床常见的精神障碍疾病,药物治疗不良反应多,患者耐受度和依从性均差。中国传统运动功 法通过调理脏腑、强筋壮骨,改善患者的焦虑抑郁心理状态,具有独特的作用和疗效。肠道菌群失调以 及“肠漏”的发生可导致抑郁症,研究表明传统功法可通过调节肠道菌群存在比例及其代谢产物来改善 抑郁症。本文主要就八段锦、太极拳、五禽戏等传统运动功法治疗抑郁症现状及其基于肠道菌群治疗抑 郁症的机制进行综述,为临床提供新的思路与依据。</cite>

- 细节论点（全文档 + 页码） ｜ Identification of sow infanticide-associated gut microbiota and exploration of its potential mechanisms ｜ `系统/框架` ｜ 命中方向：数值、数据与样本
  <cite id="https://openalex.org/W4415412498" page="2" tier="fulltext">在母猪分娩后24 h内从肛门收集粪便样本, 所有 粪便样本装入EP管后立即浸入液氮中, 运输到实验室 后存放在−80°C冰柜中. 同时, 从耳缘静脉采集血液样 本, 并在4°C下以8000×g离心10 min以获取血清. 总计 从72头杀婴行为母猪(PI)和69头正常母猪(PN)中采集 到139份粪便样本和126份血液样本, 两母猪群体中采 集的各类样本如表1. 所有母猪的胎次、品种和样本 信息见网络版附表1.</cite>

- 细节论点（全文档 + 页码） ｜ Identification of sow infanticide-associated gut microbiota and exploration of its potential mechanisms ｜ `系统/框架` ｜ 命中方向：数值、数据与样本 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4415412498" page="2" tier="fulltext">便样本和126份血清样本, 以研究肠道微生物群对母猪</cite>

- 细节论点（全文档 + 页码） ｜ SSRIs联合益生菌治疗抑郁症患者的临床疗效分析 ｜ `其他/未归类` ｜ 命中方向：数值、数据与样本
  <cite id="https://openalex.org/W4415384166" page="2" tier="fulltext">准化的随访问卷。问卷内容包括患者本周益生菌服用情 况(是否漏服、错服)、胃肠道反应(如腹胀、腹泻、 腹痛等)、情绪状态变化等。对于电话随访中出现疑问 或异常情况的患者,及时安排提前复诊。每4周的医院 复诊,除采用汉密尔顿抑郁量表(HAMD-17)进行抑郁 症状评分、采集空腹静脉血测定血清白细胞介素-6(IL- 6)、肿瘤坏死因子-α(TNF-α)水平外,增加面对面的 心理访谈环节,由专业精神科医生与患者沟通,深入了 解患者心理状态变化及社会功能恢复情况。</cite>

- 细节论点（全文档 + 页码） ｜ SSRIs联合益生菌治疗抑郁症患者的临床疗效分析 ｜ `其他/未归类` ｜ 命中方向：数值、方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4415384166" page="1" tier="fulltext">摘Ȟ要:目的:探究选择性5-羟色胺再摄取抑制剂(SSRIs)联合益生菌治疗抑郁症的临床效果。方法:选取</cite>

- 细节论点（全文档 + 页码） ｜ Polyphenol intake and depressive symptoms in young adults: evidence from a population-based longitudinal study ｜ `基准与数据集` ｜ 命中方向：数值、数据与样本
  <cite id="https://openalex.org/W7117314075" page="4" tier="fulltext">or unemployed). Lifestyle- and health-related factors included physical activity (measured via the International Physical Activity Questionnaire(53) and expressed as physical activity equivalents(54) (continuous)), alcohol intake (standard drinks consumed per d;</cite>

- 细节论点（全文档 + 页码） ｜ Polyphenol intake and depressive symptoms in young adults: evidence from a population-based longitudinal study ｜ `基准与数据集` ｜ 命中方向：数值、数据与样本、对照与基准 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7117314075" page="1" tier="fulltext">Raine Study Generation 2 participants (52·7 % female; baseline mean age (SD): 20 (0·5)) at the</cite>

- 细节论点（全文档 + 页码） ｜ Professor Sun Yuanzheng’s Clinical Experience in Treating Perimenopausal Depression with Acupuncture under the Guidance of the Theory of Brain-Intestinal Axis: “The Form and Spirit Are in Harmony” ｜ `系统/框架` ｜ 命中方向：数值、方法、收益幅度
  <cite id="https://openalex.org/W4411101964" page="4" tier="fulltext">阴交、太冲、神门穴进行电针治疗,治疗后大鼠血清中5-羟色胺(5-HT)水平显著提高,提出针灸通过调 节肠道菌群,促进短链脂肪酸(SCFAs)的分泌,进而影响5-HT 的合成,改善抑郁症状。基于此,本文通 过研究孙远征教授多年的临床实践和经验,靶向微生物群调节神经内分泌系统,将PMD 与肠脑相连接, 应用形神同调法针刺,即采取调神与和调形双重方式进行干预。</cite>
  - 同篇其它可定位片段：「Murine Model of Perimenopausal Depression. Psychopharmacolog…」；「穴不变,继续针刺1 疗程。 2023 年11 月17 日三诊。患者自觉入睡困难潮热汗出症状基本消失,Kupperman…」

- 细节论点（全文档 + 页码） ｜ Professor Sun Yuanzheng’s Clinical Experience in Treating Perimenopausal Depression with Acupuncture under the Guidance of the Theory of Brain-Intestinal Axis: “The Form and Spirit Are in Harmony” ｜ `系统/框架` ｜ 命中方向：数值、方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4411101964" page="6" tier="fulltext">Murine Model of Perimenopausal Depression. Psychopharmacology, 239, 2421-2443.</cite>

- 细节论点（全文档 + 页码） ｜ 从“肝主疏泄”探讨中医调节肠–肝轴干预炎症的作用机制 ｜ `模型与方法` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W7220495710" page="6" tier="fulltext">表达增加约 2 倍),并改善肠道菌群;</cite>
  - 同篇其它可定位片段：「肝郁日久伤脾,脾虚失运则屏障功能下降。 白术、茯苓、陈皮、甘草等健脾药可升清降浊, 增强肠屏障修复与菌群稳态。研究发现,…」；「表达(在 Caco-2 细胞中提高约 1.5–2.0 倍;」；「程度)中,小鼠的不动时间较对照组下降了 38%;」

- 细节论点（全文档 + 页码） ｜ 从“肝主疏泄”探讨中医调节肠–肝轴干预炎症的作用机制 ｜ `模型与方法` ｜ 命中方向：数值、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7220495710" page="5" tier="fulltext">肝郁日久伤脾,脾虚失运则屏障功能下降。 白术、茯苓、陈皮、甘草等健脾药可升清降浊, 增强肠屏障修复与菌群稳态。研究发现,健脾 药通过提高肠道能量供给与改善局部免疫微环境, 从而上调紧密连接蛋白 ZO-1 和 Occludin 的 表达(在 Caco-2 细胞中提高约 1.5–2.0 倍; 在小鼠结肠组织中提高约 1.6 倍,p<0.05), 进一步改善菌群稳态,如增加乳酸杆菌丰度 2.3 倍、 恢复 Firmicutes/Bacteroidetes 比值至接近 正常水平。同时可使血清 LPS 水平下降约 25–40%,从而抑制炎症反应,减轻肝炎进展。</cite>

- 细节论点（全文档 + 页码） ｜ 中药对消化道病理的影响及研究进展 ｜ `综述/述评` ｜ 命中方向：数值、对照与基准、收益幅度
  <cite id="https://openalex.org/W7220615057" page="2" tier="fulltext">试验组的治疗有效率(96.77%)显著高于对照组 (77.42%,p<0.05),且不良反应发生率(3.23%) 明显低于对照组(19.35%,p<0.05),在改善呕吐、 恶心、腹胀及胃痛等症状方面优于单用西药。</cite>
  - 同篇其它可定位片段：「胞凋亡是维持机体稳态的重要机制,但在缺血、 缺氧、肿瘤治疗(放疗、化疗)、神经退行性疾病 等病理过程中,异常凋亡可能导致…」；「结肠炎(UC)患者的肠道组织中 NF-κB 信号 通路异常活化,导致促炎因子如 TNF-α、IL-6、 IL-1β 等大…」；「3.2.1 清除自由基: 3.2.1 清除自由基: 中医药可通过多种方式调节氧化应激,如 枸杞子、红景天苷、当归多糖等具…」

- 全文档结论级论点 ｜ 中药对消化道病理的影响及研究进展 ｜ `综述/述评` ｜ 命中方向：收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7220615057" page="8" tier="fulltext">指导下,抑郁症与胃肠疾病被视为互为因果、共病 共治的典型病理状态。中药以整体调节、辨证 施治为核心,能够通过调节 HPA 轴、自主神经 系统、神经递质与肠道菌群等多条通路实现脑肠 双向干预,如逍遥散、半夏厚朴汤、归脾汤等可 同时改善抑郁情绪与胃肠功能失调。西药则以靶 向机制快速起效为特点,如 SSRIs 和 PPI 等 虽见效迅速,但存在胃肠副作用或神经系统 影响。临床研究表明,中西药联用在改善胃肠 疾病合并抑郁症状方面具有协同增效、降低副 作用、提升生活质量等优势。</cite>

- 细节论点（全文档 + 页码） ｜ 连翘及其相关方剂治疗急性化脓性扁桃体炎的研究进展 ｜ `综述/述评` ｜ 命中方向：数值、对照与基准
  <cite id="https://openalex.org/W7117385189" page="5" tier="fulltext">点刺放血治疗急性化脓性扁桃体炎患者30例,并与 阿莫西林克拉维酸钾颗粒30例做对照。结果治疗组 总有效率为96.70%,对照组为90.0%,表明凉膈散 加减配合少商、商阳点刺放血治疗急性化脓性扁桃 体炎临床疗效显著。</cite>
  - 同篇其它可定位片段：「通过大量基础及药理研究表明,连翘作为“疮 家圣药”,该药的活性成分具有抗炎、抗菌、抗病 毒、解热、免疫调节的多重药理作用…」；「然而,当前相关研究仍存在不足,如不同连翘 相关的方剂辨证适用边界不明确、作用机制研究多 集中于单味药或单一组分、缺乏多中…」

- 细节论点（全文档 + 页码） ｜ 连翘及其相关方剂治疗急性化脓性扁桃体炎的研究进展 ｜ `综述/述评` ｜ 命中方向：数值、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7117385189" page="6" tier="fulltext">通过大量基础及药理研究表明,连翘作为“疮 家圣药”,该药的活性成分具有抗炎、抗菌、抗病 毒、解热、免疫调节的多重药理作用,可降低IL-6 和TNF-α等促炎因子。而在以连翘为主要药物治疗 AST的相关方剂中,银翘散有着辛凉解表、清疏上 焦,在该疾病卫分证阶段起到重要作用;普济消毒 饮在AST的治疗中,针对热毒炽盛上犯咽喉的重症, 该方清热解毒、疏散头面风热,连翘更是凭借其清 宣疏散之性,引药上行,起到了重要作用。而凉膈 散秉承“以泻代清”,清上泄下、通腹邪热,对于 治疗AST中上中焦郁热及肺胃热盛的证型疗效显著。</cite>

- 细节论点（全文档 + 页码） ｜ 呼吸道疾病高发期优化护理微信群的构建 ｜ `其他/未归类` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4411099240" page="2" tier="fulltext">国际护理与健康·2025 第6卷 第2期 微信工作小组。由护士长担任群主,组织分类,医生辅 助配合工作。分别成立心理护理小组、医护指导小组、 日常护理维护小组。每组有4名人员组成,其中两名医护 为固定组员,两名替补医护,以防发生感染后替补,这 样每组有2个梯队人员组成,24小时轮岗,与正常值班交 叉日期进行,以防正常值班与微信值班发生重合,确保 24小时微信有值班应答。</cite>
  - 同篇其它可定位片段：「2025 第6卷 第2期·国际护理与健康 戎BA.5.13株医院感染暴发调查与应急处置.中华医院感染 杂志,2022…」；「无痛胃肠镜检查中的应用效果.中华全科医学,2021,19 (4):698-699.」

- 全文档结论级论点 ｜ 呼吸道疾病高发期优化护理微信群的构建 ｜ `其他/未归类` ｜ 命中方向：方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4411099240" page="1" tier="fulltext">摘 要:为更好地落实疗养护理服务工作,本研究结合我中心上呼吸道感染感染指南及疗养新规,制定了构建优 化疗养护理微信群方法,显著优化了特殊时期的疗养沟通,极大地促进了各项疗养工作的有序开展,既能保障了其他 人员安全,又高效解决了部分疗养员疗养期间呼吸道感染及感染扩散问题。</cite>

- 细节论点（全文档 + 页码） ｜ 鸡大肠杆菌病的诊断与抗菌药物治疗策略 ｜ `系统/框架` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4415383846" page="2" tier="fulltext">脂上形成灰白色、圆形等中等大小菌落(直径1-3mm);</cite>
  - 同篇其它可定位片段：「严重者可适当延长至7天左右。但要注意避免长期用药, 以免产生耐药性和药物蓄积中毒。」；「死,管腔有管型,影响排泄;气囊壁增厚,大量纤维素 性渗出物和炎性细胞浸润,破坏其结构和功能。 2.3 实验室诊断 2.3…」；「两端钝圆,无芽孢,大小约0.4-0.7μm×1-3μm。」

- 全文档结论级论点 ｜ 鸡大肠杆菌病的诊断与抗菌药物治疗策略 ｜ `系统/框架` ｜ 命中方向：方法、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4415383846" page="1" tier="fulltext">摘Ȟ要:鸡大肠杆菌病作为养鸡业中极为常见且危害深远的禽类疾病,由致病性大肠杆菌引发,给全球养鸡产业 带来了巨大的经济损失。本文系统且深入地阐述了鸡大肠杆菌病的诊断方法,涵盖临床诊断、病理学诊断以及实验室 诊断等多个层面,并着重探讨了抗菌药物治疗该病的全面策略,包括药物选择原则、常用药物种类、用药方案制定以 及耐药性防控等关键内容。旨在为养鸡从业者提供科学、准确且实用的诊断与治疗依据,有效降低鸡大肠杆菌病对养 鸡业的负面影响,推动养鸡业的健康、可持续发展。</cite>

- 结论级转述（摘要档，不允许页码） ｜ Effects of Probiotic Supplementation on Depressive Symptoms, Sleep Quality, and Modulation of Gut Microbiota and Inflammatory Biomarkers: A Randomized Controlled Trial ｜ `模型与方法`
  <cite id="https://openalex.org/W4412728174" page="0" tier="abstract">Background: More than merely determining our sleep pattern, our body’s internal clock also improves the quality of our sleep, alleviates the symptoms of depression, and maintains the balance of our gu…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Plateau Environment, Gut Microbiota, and Depression: A Possible Concealed Connection? ｜ `系统/框架`
  <cite id="https://openalex.org/W4411687435" page="0" tier="abstract">Plateau environments present unique mental health challenges owing to stressors including hypoxia, low temperatures, and intense ultraviolet (UV) radiation. These factors induce structural and functio…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Symptomatologic outcomes of gut microbiota modifiers (probiotics, prebiotics and synbiotics) in cancer care: A scoping review of randomized controlled trials ｜ `综述/述评`
  <cite id="https://openalex.org/W4410595720" page="0" tier="abstract">BACKGROUND: Microbiota modifiers offer potential benefits for improving the wide spectrum of symptoms and clinical outcomes in individuals with cancer. However, there is a lack of comprehensive litera…</cite>

- 结论级转述（摘要档，不允许页码） ｜ The Link Between Gut Microbiota and Depression: Exploring the Correlation ｜ `综述/述评`
  <cite id="https://openalex.org/W4407109087" page="0" tier="abstract">Introduction: Depression represents a significant global health challenge, affecting approximately 4.4% of the global population and ranking as the leading cause of disability worldwide. Despite advan…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Clinical efficacy of fecal microbiota transplantation in alleviating depressive symptoms: a meta-analysis of randomized trials ｜ `综述/述评`
  <cite id="https://openalex.org/W4414863552" page="0" tier="abstract">Background: Depressive symptoms are common in neuropsychiatric disorders, significantly affecting quality of life and posing challenges to treatment. While pharmacological and psychological therapies…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Effects of Probiotics as Adjunctive Therapy to Fluoxetine on Depression Severity and Serum Brain‐Derived Neurotrophic Factor, Cortisol, and Adrenocorticotropic Hormone in Patients With Major Depressive Disorder: A Randomized, Double‐Blind, Placebo‐Controlled Trial ｜ `基准与数据集`
  <cite id="https://openalex.org/W4409126177" page="0" tier="abstract">Probiotics may improve mood, but their role as adjunctive therapy for major depressive disorder (MDD) is not well understood. This study examines the effects of probiotics on depression severity, brai…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Gut microbiota, nutrients, and depression ｜ `系统/框架`
  <cite id="https://openalex.org/W4415214655" page="0" tier="abstract">In the post-COVID-19 era, depression incidence has risen sharply, and a healthy diet is confirmed to lower this risk. However, two critical gaps remain: it is unclear whether nutrients alleviate depre…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Gut microbiota: A bridge between depression and cardiovascular disease-A narrative review ｜ `综述/述评`
  <cite id="https://openalex.org/W4408392967" page="0" tier="abstract">Background Depression and cardiovascular disease (CVD) exhibit a bidirectional relationship, with individuals suffering from either condition facing elevated risks of comorbidity and mortality. Emergi…</cite>

- 结论级转述（摘要档，不允许页码） ｜ ORAL MICROBIOME AND DEPRESSION: EXPLORING THE LINK BETWEEN BUCCAL MICROBIAL DIVERSITY AND DEPRESSIVE DISORDERS ｜ `综述/述评`
  <cite id="https://openalex.org/W4412621055" page="0" tier="abstract">Objective: The objective of this narrative literature review article is to address the possible correlation between the microbiome and depressive disorders. Methodology: During the construction of thi…</cite>

- 结论级转述（摘要档，不允许页码） ｜ THE ROLE OF GUT MICROBIOTA IN THE PATHOGENESIS OF DEPRESSION - CURRENT STATE OF KNOWLEDGE ｜ `系统/框架`
  <cite id="https://openalex.org/W4414000009" page="0" tier="abstract">In recent years, there has been growing interest in the role of the gut microbiome in modulating brain function and its potential impact on mental disorders, including depression. The gut-brain axis,…</cite>

## 2024
- 细节论点（全文档 + 页码） ｜ Immunoregulatory role of the gut microbiota in inflammatory depression ｜ `模型与方法` ｜ 命中方向：数值、对照与基准、收益幅度
  <cite id="https://openalex.org/W4394576779" page="5" tier="fulltext">The inflammatory factors and permeability biomarkers of intestinal mucosa in inflammatory depression Compared with the non-inflammatory depression group (n = 3), the inflammatory group showed increased inflammatory factors: TLR-4,</cite>
  - 同篇其它可定位片段：「SCFAs synthesized by the gut microbiota46. SCFAs are neuroac…」；「Depression and anxiety severity were evaluated using HAMD-17…」；「TLR4s are known to cause inflammation by triggering the inna…」

- 细节论点（全文档 + 页码） ｜ Immunoregulatory role of the gut microbiota in inflammatory depression ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4394576779" page="10" tier="fulltext">SCFAs synthesized by the gut microbiota46. SCFAs are neuroactive</cite>

- 细节论点（全文档 + 页码） ｜ Human Gut Microbiota for Diagnosis and Treatment of Depression ｜ `综述/述评` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W4399055080" page="31" tier="fulltext">Probiotic Bifidobacterium longum NCC3001 Reduces Depression Scores and Alters Brain Activity: A Pilot Study in Patients With Irritable Bowel Syndrome. Gastroenterology 2017, 153, 448–459.e8.</cite>
  - 同篇其它可定位片段：「Epworth Sleepiness Scale (mESS), Montgomery–Åsberg Depressio…」；「D.R.J. Dietary patterns are associated with plasma F2-isopro…」；「Identification of metabolic signatures linked to anti-inflam…」

- 细节论点（全文档 + 页码） ｜ Human Gut Microbiota for Diagnosis and Treatment of Depression ｜ `综述/述评` ｜ 命中方向：数值、数据与样本 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4399055080" page="18" tier="fulltext">Epworth Sleepiness Scale (mESS), Montgomery–Åsberg Depression Rating Scale (MADRS), Outcome Questionnaire 45 (OQ45), quality of life (QoL), Patient Health Questionnaire-9 (PHQ-9), Quick Inventory of Depressive Symptoms (QIDS-SR16), Verbal Learning Memory Test (VLMT).</cite>

- 细节论点（全文档 + 页码） ｜ Adjuvant administration of probiotic effects on sexual function in depressant women undergoing SSRIs treatment: a double-blinded randomized controlled trial ｜ `其他/未归类` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W4390813584" page="10" tier="fulltext">Probiotic Lactobacillus plantarum 299v decreases kynurenine concentra‐ tion and improves cognitive functions in patients with major depression: a double-blind, randomized, placebo controlled study. Psychoneuroen‐ docrinology. 2019;100:213–22. https://​doi.​org/​10.​1016/j.​psyne​uen.​2018.​ 10.​010.</cite>
  - 同篇其它可定位片段：「Larson questionnaire which consists of 25 questions.」；「Questionnaire in Couples. J Kerman Univ Med Sci. 2016;23(3):…」；「Index (FSFI): validation of the Iranian version. Payesh. 200…」

- 全文档结论级论点 ｜ Adjuvant administration of probiotic effects on sexual function in depressant women undergoing SSRIs treatment: a double-blinded randomized controlled trial ｜ `其他/未归类` ｜ 命中方向：收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4390813584" page="2" tier="fulltext">Conclusions The results of the present study show that taking probiotics for eight weeks may improve the severity of depressive disorder, sexual function and sexual satisfaction in depressed women treated with SSRIs.</cite>

- 结论级转述（摘要档，不允许页码） ｜ Disruption of the gut microbiota-inflammation-brain axis in unmedicated bipolar disorder II depression ｜ `其他/未归类`
  <cite id="https://openalex.org/W4405533600" page="0" tier="abstract">The relationships of the gut microbiota-inflammation-brain axis in depressive bipolar disorder (BD) remains under-elaborated. Sixty-five unmedicated depressive patients with BD II and 58 controls (HCs…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Probiotics as adjuvant therapy with selective serotonin reuptake inhibitors vs placebo to treat major depressive disorder: a meta-analysis of randomized controlled trials ｜ `综述/述评`
  <cite id="https://openalex.org/W7217199306" page="0" tier="abstract">Introduction: Despite improvement in antidepressant treatment, half of the major depressive disorder (MDD) patients fail to achieve remission. Increasing evidence suggests the role of modulating the m…</cite>

## 2023
- 细节论点（全文档 + 页码） ｜ Gut Microbiota in Anxiety and Depression: Unveiling the Relationships and Management Options ｜ `系统/框架` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4363672783" page="24" tier="fulltext">Gut Microbiome and Inflammatory Bowel Disease on the Risks of Depression. Brain Behav. Immun. Health 2022, 26, 100557.</cite>

- 全文档结论级论点 ｜ Gut Microbiota in Anxiety and Depression: Unveiling the Relationships and Management Options ｜ `系统/框架` ｜ 命中方向：收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4363672783" page="22" tier="fulltext">Prebiotic Intake in Mice Reduces Anxiety and Alters Brain Gene Expression and the Fecal Microbiome in Offspring. Brain Behav.</cite>

- 细节论点（全文档 + 页码） ｜ Prebiotic and Probiotic Modulation of the Microbiota–Gut–Brain Axis in Depression ｜ `综述/述评` ｜ 命中方向：数值、方法
  <cite id="https://openalex.org/W4365516745" page="25" tier="fulltext">Assessment of psychotropic-like properties of a probiotic formulation (Lactobacillus helveticus R0052 and Bifidobacterium longum</cite>
  - 同篇其它可定位片段：「Lactobacillus rhamnosus (JB-1) reduced anxiety and depressiv…」；「R0052 and Bifidobacterium longum R0175 reduced anxiety and d…」；「Questionnaire [PHQ]9 score 5–19), a four-week treatment with…」

- 细节论点（全文档 + 页码） ｜ Prebiotic and Probiotic Modulation of the Microbiota–Gut–Brain Axis in Depression ｜ `综述/述评` ｜ 命中方向：数值、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4365516745" page="4" tier="fulltext">Lactobacillus rhamnosus (JB-1) reduced anxiety and depressive-like behaviour in the elevated</cite>

- 细节论点（全文档 + 页码） ｜ The relationship between sleep, gut microbiota, and metabolome in patients with depression and anxiety: A secondary analysis of the observational study ｜ `基准与数据集` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4390037728" page="15" tier="fulltext">Changes in gut microbiota composition and their associations with cortisol, melatonin and interleukin-6 in patients with chronic insomnia. Bulletin of the RSMU. 2021; 2: 19–26.</cite>
  - 同篇其它可定位片段：「Hamilton M. A rating scale for depression. J Neurol Neurosur…」；「Insomnia in Depressive Disorders: The CRESCEND Study. Psychi…」；「Sleep Quality and Depression Severity. J Affect Disord. 2020…」

- 细节论点（全文档 + 页码） ｜ The relationship between sleep, gut microbiota, and metabolome in patients with depression and anxiety: A secondary analysis of the observational study ｜ `基准与数据集` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4390037728" page="14" tier="fulltext">Hamilton M. A rating scale for depression. J Neurol Neurosurg Psychiatry. 1960; 23: 56–62. https://doi.</cite>

- 细节论点（全文档 + 页码） ｜ Effect of prebiotics, probiotics, synbiotics on depression: results from a meta-analysis ｜ `其他/未归类` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4382630770" page="4" tier="fulltext">Edinburgh Postnatal Depression Scale (EPDS) (n = 1).</cite>
  - 同篇其它可定位片段：「Supplementary Figure 3. Funnel plot that examined publicatio…」；「TNF-α. Supplementary Figure 2. Risk of bias graph assessed b…」

- 细节论点（全文档 + 页码） ｜ Effect of prebiotics, probiotics, synbiotics on depression: results from a meta-analysis ｜ `其他/未归类` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4382630770" page="13" tier="fulltext">Supplementary Figure 3. Funnel plot that examined publication bias.</cite>

- 细节论点（全文档 + 页码） ｜ The microbiota-gut-brain axis in stress and depression ｜ `模型与方法` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W4365515987" page="7" tier="fulltext">Antidepressant-like effect of sodium butyrate is associated with an increase in TET1 and in 5-hydroxymethylation levels in the Bdnf gene. Int. J. Neuropsychopharmacol.</cite>
  - 同篇其它可定位片段：「PUBLISHED 14 April 2023 CITATION Tan H-E (2023) The microbio…」；「Bohannan, 2019). While being cognizant that these labels are…」；「New York, United States: John Wiley & Sons, Ltd, 1–8.」

- 细节论点（全文档 + 页码） ｜ The microbiota-gut-brain axis in stress and depression ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4365515987" page="1" tier="fulltext">PUBLISHED 14 April 2023 CITATION Tan H-E (2023) The microbiota-gut-brain axis in stress and depression.</cite>

- 细节论点（全文档 + 页码） ｜ The effect of synbiotic supplementation on hypothyroidism: A randomized double-blind placebo controlled clinical trial ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4319295139" page="9" tier="fulltext">TSH and greater T4 levels in athletes in the probiotic group after 30 days of supplementation.</cite>
  - 同篇其它可定位片段：「Data represented for 26 participants in the synbiotic and 25…」

- 细节论点（全文档 + 页码） ｜ The effect of synbiotic supplementation on hypothyroidism: A randomized double-blind placebo controlled clinical trial ｜ `模型与方法` ｜ 命中方向：数值、数据与样本 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4319295139" page="9" tier="fulltext">Data represented for 26 participants in the synbiotic and 25 participants in the placebo group. p-values  0.05 (significance level) are shown.</cite>

- 细节论点（全文档 + 页码） ｜ Patterns of smartphone usage associated with depressive symptoms in nursing students ｜ `模型与方法` ｜ 命中方向：数值、数据与样本
  <cite id="https://openalex.org/W4385552600" page="3" tier="fulltext">10.3389/fpsyt.2023.1136126 2.3. Measures 2.3.1. Depressive symptoms The Patient Health Questionnaire-9 (PHQ-9) is a self-assessed instrument used for detecting depressive symptoms and evaluating the severity of depressive symptoms in a primary care setting (26).</cite>
  - 同篇其它可定位片段：「Facebook: where is psychiatry in the digital age? Lancet Psy…」；「Australian adults with type 2 diabetes, with and without per…」；「Reliability and validity of the Chinese version of IPAQ (sho…」

- 细节论点（全文档 + 页码） ｜ Patterns of smartphone usage associated with depressive symptoms in nursing students ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4385552600" page="8" tier="fulltext">Facebook: where is psychiatry in the digital age? Lancet Psychiat. 3, 1087–1090.</cite>

- 细节论点（全文档 + 页码） ｜ Fermented dairy foods consumption and depressive symptoms: A meta-analysis of cohort studies ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4319294194" page="5" tier="fulltext">Depression Scale; DSMMD, the Diagnostic and Statistical Manual of Mental Disorders; DASS 21, depression, anxiety, and stress scale 21.</cite>
  - 同篇其它可定位片段：「A promising therapy way for treating depressive disorder. Ph…」；「Out of a total of 721 abstracts were screened, 10 were retri…」；「Combining searches resulted in 719 abstracts (Fig 1). An add…」

- 细节论点（全文档 + 页码） ｜ Fermented dairy foods consumption and depressive symptoms: A meta-analysis of cohort studies ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4319294194" page="9" tier="fulltext">A promising therapy way for treating depressive disorder. Pharmacological research. 2021;</cite>

- 细节论点（全文档 + 页码） ｜ Combined healthy lifestyles and risk of depressive symptoms: a cross-sectional study in China ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4361985516" page="6" tier="fulltext">Depressive symptoms were measured using Self-Rating Depression Scale [20, 21]. The scale consists of</cite>
  - 同篇其它可定位片段：「ML, Maes M (2013) So depression is an inflammatory disease,…」；「Each additional healthy lifestyle factor was associated with…」；「Bes-Rastrollo M (2019) Lifestyles and the risk of depression…」

- 全文档结论级论点 ｜ Combined healthy lifestyles and risk of depressive symptoms: a cross-sectional study in China ｜ `模型与方法` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4361985516" page="17" tier="fulltext">Associations between the alternative versions of healthy lifestyle score and depressive symptoms.</cite>

- 结论级转述（摘要档，不允许页码） ｜ The role of the gut microbiota in depression and the mechanisms underlying the antidepressant properties of probiotics ｜ `综述/述评`
  <cite id="https://openalex.org/W7135603397" page="0" tier="abstract">Major Depressive Disorder (MDD) is a common and debilitating condition; however, many people with MDD do not respond fully to current treatments. Research over recent years has recognised the role of…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Gut-brain axis in depression: Crosstalk between neuroinflammation and gut microbiota ｜ `模型与方法`
  <cite id="https://openalex.org/W4317435571" page="0" tier="abstract">Depression is the most common mental disorder and the leading cause of disability and suicide worldwide. Recently, during the COVID-19 pandemic, there has been a dramatic increase in the number of pat…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Microbiome and tryptophan metabolomics analysis in adolescent depression: roles of the gut microbiota in the regulation of tryptophan-derived neurotransmitters and behaviors in human and mice ｜ `模型与方法`
  <cite id="https://openalex.org/W4382631241" page="0" tier="abstract">BACKGROUND: Adolescent depression is becoming one of the major public health concerns, because of its increased prevalence and risk of significant functional impairment and suicidality. Clinical depre…</cite>

- 结论级转述（摘要档，不允许页码） ｜ The regulatory role of gut microbiota in inflammation in depression and anxiety ｜ `综述/述评`
  <cite id="https://openalex.org/W4388952435" page="0" tier="abstract">Numerous studies have identified the important role of the gut microbiota in maintaining of the CNS normal functioning and in the pathogenesis of mental disorders as one of the systems regulating the…</cite>

## 2022
- 细节论点（全文档 + 页码） ｜ Tryptophan metabolites in depression: Modulation by gut microbiota ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4296527701" page="16" tier="fulltext">Hydroxytryptophan for depression. Cochrane Database Syst. Rev. 2002:CD003198.</cite>
  - 同篇其它可定位片段：「Indoleamine 2,3-dioxygenase-2; a new enzyme in the kynurenin…」；「acetylserotonin O-methyltransferase (ASMT) (Klein, 2007). It…」；「Effect of serotonin (5-hydroxytryptamine) on the growth and…」

- 全文档结论级论点 ｜ Tryptophan metabolites in depression: Modulation by gut microbiota ｜ `综述/述评` ｜ 命中方向：收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4296527701" page="6" tier="fulltext">QUIN is associated with depression. On the other hand, increased KYNA levels could be related to reduction of depressive symptoms.</cite>

- 细节论点（全文档 + 页码） ｜ The Microbiota–Gut–Brain Axis in Depression: The Potential Pathophysiological Mechanisms and Microbiota Combined Antidepression Effect ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4280555744" page="14" tier="fulltext">Transferring the blues: Depression-associated gut microbiota induces neurobehavioural changes in the rat. J. Psychiatr Res. 2016,</cite>
  - 同篇其它可定位片段：「Microbiota modulate behavioral and physiological abnormaliti…」；「Microbiota Transplantation in Irritable Bowel Syndrome: A Sy…」；「L. helveticus and B. longum for 30 days showed that the inta…」

- 全文档结论级论点 ｜ The Microbiota–Gut–Brain Axis in Depression: The Potential Pathophysiological Mechanisms and Microbiota Combined Antidepression Effect ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4280555744" page="12" tier="fulltext">The First Microbial Colonizers of the Human Gut: Composition, Activities, and Health Implications of the Infant Gut Microbiota.</cite>

- 细节论点（全文档 + 页码） ｜ Pro-inflammatory diet and depressive symptoms in the healthcare setting ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4213156489" page="7" tier="fulltext">Prog Neuro-Psychopharmacol Biol Psychiatry. 2021;107:110247.</cite>

- 细节论点（全文档 + 页码） ｜ Pro-inflammatory diet and depressive symptoms in the healthcare setting ｜ `模型与方法` ｜ 命中方向：数值、对照与基准 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4213156489" page="6" tier="fulltext">Khan A, Brown WA. Antidepressants versus placebo in major depression: an overview. World psychiatry : official journal of the World Psychiatric Association (WPA). 2015;14(3):294–300. https://​doi.​org/​10.​1002/​wps.​ 20241.</cite>

- 细节论点（全文档 + 页码） ｜ 叶松从肝脾论治溃疡性结肠炎经验 ｜ `系统/框架` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W4323530183" page="2" tier="fulltext">草6g。嘱患者忌肥甘厚腻辛辣之品,可适度运动,参加 社会活动以条畅情志。 二诊:患者诉服药7剂后血便已停止,但大便有黏 液,每日1次,基本成形,仍时有口苦,守上方加茵陈。 三诊,患者诉服药期间有2-3次血便,每次大便均有黏 液,时有口苦,肠鸣频作,守上方去茵陈,加生甘草。 四诊,患者诉服药期间血便次数减少,大便1-2日1 次,仍有黏液,无腹痛,伴有肠鸣。上方去煨诃子,芡 实,五倍子,加入藿香15g,佩兰10g,大黄炭10g。</cite>
  - 同篇其它可定位片段：「液,每日1次,基本成形,仍时有口苦,守上方加茵陈。」；「草6g。嘱患者忌肥甘厚腻辛辣之品,可适度运动,参加 社会活动以条畅情志。」；「草6g。嘱患者忌肥甘厚腻辛辣之品,可适度运动,参加 社会活动以条畅情志。 二诊:患者诉服药7剂后血便已停止,但大便有黏…」

- 全文档结论级论点 ｜ 叶松从肝脾论治溃疡性结肠炎经验 ｜ `系统/框架` ｜ 命中方向：方法、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4323530183" page="2" tier="fulltext">证。叶师临床多见此类溃疡性结肠炎活动期伴见不良情 绪的患者,认为泄痢日久,责之于肝,本质为肝郁脾 虚,木郁克土或土虚木乘,而从症状上分析病机侧重湿 热为患。叶师认为这类病人其本责之肝脾气血失调,功 能紊乱,肝郁则疏泄失权,脾运失健,酿生痰饮水湿, 长期病情可发展为气滞血瘀,肠络无气血之濡养,遂坏 死成疡。张仲景在《金匮要略》中提出“见肝之病,知 肝传脾,当先实脾”的著名论断,说明了肝脾之间的病 理关系,基于“既病先防,未病防变”的思想应肝脾同 治。故导师结合前人经验,制定经验方清肠汤配合痛泻 要方加减,在临床上起到了良好的疗效,可减少或延迟 激素等药物的应用,与长期的治疗目标相一致。</cite>

- 结论级转述（摘要档，不允许页码） ｜ A Reciprocal Link Between Gut Microbiota, Inflammation and Depression: A Place for Probiotics? ｜ `综述/述评`
  <cite id="https://openalex.org/W4224309511" page="0" tier="abstract">Depression is a severe mental disorder that places a significant economic burden on public health. The reciprocal link between the trillions of bacteria in the gut, the microbiota, and depression is a…</cite>

## 2021
- 细节论点（全文档 + 页码） ｜ Buspirone alleviates anxiety, depression, and colitis; and modulates gut microbiota in mice ｜ `其他/未归类` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W3136018806" page="3" tier="fulltext">LDT task and increased the immobility time in the TST and FST, resulting in anxiety/depression (Fig. 3A–D,</cite>
  - 同篇其它可定位片段：「IL-6 levels in the blood, resulting in anxiety/depression th…」；「Bacteroidetes and Verrucomicrobiota populations (Fig. 2I,J,…」；「Figs. S8, S9). FBi transplantation reduced IS-induced Helico…」

- 细节论点（全文档 + 页码） ｜ Buspirone alleviates anxiety, depression, and colitis; and modulates gut microbiota in mice ｜ `其他/未归类` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W3136018806" page="9" tier="fulltext">IL-6 levels in the blood, resulting in anxiety/depression through the regulation of neuroinflammation. Their</cite>

- 细节论点（全文档 + 页码） ｜ Brain Neurotransmitter Modulation by Gut Microbiota in Anxiety and Depression ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W3135461818" page="5" tier="fulltext">Remission and relapse in a longitudinal cohort study. Behav. Res. Ther. 94, 1–8.</cite>
  - 同篇其它可定位片段：「L. plantarum PS128 tested in parallel showed no effect on be…」；「which brain neurotransmitters are part of the pathophysiolog…」

- 全文档结论级论点 ｜ Brain Neurotransmitter Modulation by Gut Microbiota in Anxiety and Depression ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W3135461818" page="5" tier="fulltext">How durable is the effect of low intensity CBT for depression and anxiety?</cite>

- 细节论点（全文档 + 页码） ｜ Mechanisms linking gut microbiota to depression ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W3200911177" page="1" tier="fulltext">N-acetylcysteine 1200 mg and Cognitive Behavioural Therapy.</cite>
  - 同篇其它可定位片段：「R. Durval3 1Unidade Partilhada, Centro Hospitalar Psiquiátri…」；「R. Durval3 1Unidade Partilhada, Centro Hospitalar Psiquiátri…」

- 细节论点（全文档 + 页码） ｜ Mechanisms linking gut microbiota to depression ｜ `综述/述评` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W3200911177" page="1" tier="fulltext">R. Durval3 1Unidade Partilhada, Centro Hospitalar Psiquiátrico de Lisboa, Lisboa, Portugal; 2Serviço De Psiquiatria, Hospital de Santarém, Santarém, Portugal and 3Centro Hospitalar Psiquiátrico De Lisboa, Centro Hospitalar Psiquiátrico de Lisboa, Lisbon, Portugal *Corresponding author.</cite>

- 结论级转述（摘要档，不允许页码） ｜ Probiotics, Prebiotics and Postbiotics on Mitigation of Depression Symptoms: Modulation of the Brain–Gut–Microbiome Axis ｜ `综述/述评`
  <cite id="https://openalex.org/W3182386283" page="0" tier="abstract">The brain-gut-microbiome axis is a bidirectional communication pathway between the gut microbiota and the central nervous system. The growing interest in the gut microbiota and mechanisms of its inter…</cite>

- 结论级转述（摘要档，不允许页码） ｜ The effect of interventions targeting gut microbiota on depressive symptoms: a systematic review and meta-analysis ｜ `综述/述评`
  <cite id="https://openalex.org/W4200399725" page="0" tier="abstract">BACKGROUND: Despite their popularity, the efficacy of interventions targeting gut microbiota to improve depressive symptoms is unknown. Our objective is to summarize the effect of microbiome-targeting…</cite>

## 2020
- 细节论点（全文档 + 页码） ｜ Altered Composition of Gut Microbiota in Depression: A Systematic Review ｜ `综述/述评` ｜ 命中方向：数值
  <cite id="https://openalex.org/W3033937336" page="3" tier="fulltext">June 2019. All study designs from any country were included.</cite>
  - 同篇其它可定位片段：「Bacteroidetes has also been associated with obesity (25).」；「Gastroenterol: Q Publ Hellenic Soc Gastroenterol (2015) 28(2…」；「NR016928 (PI: XC) and American Nurses Foundation (PI: ZB).」

- 细节论点（全文档 + 页码） ｜ Altered Composition of Gut Microbiota in Depression: A Systematic Review ｜ `综述/述评` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W3033937336" page="9" tier="fulltext">Metagenomic analysis of the human distal gut microbiome. science (2006) 312</cite>

- 细节论点（全文档 + 页码） ｜ Disturbance in human gut microbiota networks by parasites and its implications in the incidence of depression ｜ `系统/框架` ｜ 命中方向：数值
  <cite id="https://openalex.org/W3009679031" page="5" tier="fulltext">The interaction of parasites with microbiota is an open hot field of study18 with complex interplays that reflects</cite>
  - 同篇其它可定位片段：「Maximal Clique Centrality (MCC) algorithm implemented in cyt…」；「Maximal Clique Centrality (MCC) algorithm implemented in cyt…」；「GEDEVO77 is a method for global topological graph alignment…」

- 细节论点（全文档 + 页码） ｜ Disturbance in human gut microbiota networks by parasites and its implications in the incidence of depression ｜ `系统/框架` ｜ 命中方向：数值、方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W3009679031" page="6" tier="fulltext">Maximal Clique Centrality (MCC) algorithm implemented in cytoHubba package49. Inside the boxes are the</cite>

- 细节论点（全文档 + 页码） ｜ Altered gut microbiota due to daily intake of flavonoid-rich orange juice regulate depressive symptoms ｜ `系统/框架` ｜ 命中方向：数值
  <cite id="https://openalex.org/W3119750767" page="16" tier="fulltext">Microbiota and Major Depression. Frontiers in psychiatry 2019, 10:34-34.</cite>
  - 同篇其它可定位片段：「Double-Blind Randomized Controlled Clinical Trial. Iranian j…」；「Supplementary Figure 2. Relative abundance in the Depression…」；「Supplementary Figure 1. Relative abundance in the Depression…」

- 细节论点（全文档 + 页码） ｜ Altered gut microbiota due to daily intake of flavonoid-rich orange juice regulate depressive symptoms ｜ `系统/框架` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W3119750767" page="15" tier="fulltext">Double-Blind Randomized Controlled Clinical Trial. Iranian journal of medical sciences 2016, 41:S4-S4.</cite>

- 细节论点（全文档 + 页码） ｜ Dietary fibre intake and its associations with depressive symptoms in a prospective adolescent cohort ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W3083403891" page="11" tier="fulltext">Lyte M (2011) Probiotics function mechanistically as delivery vehicles for neuroactive compounds: microbial endocrinology in the design and use of probiotics. Bioessays 33, 574–581.</cite>
  - 同篇其它可定位片段：「Oishi J, Doi H & Kawakami N (2009) Nutrition and depressive…」；「Cummings JH (1981) Short chain fatty acids in the human colo…」；「Inventory for Youth (BDI-Y) at the 14- and 17-year follow-up…」

- 细节论点（全文档 + 页码） ｜ Dietary fibre intake and its associations with depressive symptoms in a prospective adolescent cohort ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W3083403891" page="9" tier="fulltext">Oishi J, Doi H & Kawakami N (2009) Nutrition and depressive symptoms in community-dwelling elderly persons in Japan.</cite>

- 细节论点（全文档 + 页码） ｜ A cross-sectional study of gastrointestinal symptoms, depressive symptoms and trait anxiety in young adults ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W3098109128" page="10" tier="fulltext">Asberg depression rating scale. J Affect Disord. 2011;135(1–3):148–53.</cite>
  - 同篇其它可定位片段：「Participant characteristics are summarised in Table 1.」；「Fichna J, Storr MA. Brain-gut interactions in IBS. Front Pha…」；「Functional bowel disorders. Gastroenterology. 2006;130(5):14…」

- 细节论点（全文档 + 页码） ｜ A cross-sectional study of gastrointestinal symptoms, depressive symptoms and trait anxiety in young adults ｜ `模型与方法` ｜ 命中方向：数值、数据与样本 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W3098109128" page="4" tier="fulltext">Participant characteristics are summarised in Table 1.</cite>

- 细节论点（全文档 + 页码） ｜ Does food intake mediate the association between mindful eating and change in depressive symptoms? ｜ `基准与数据集` ｜ 命中方向：数值
  <cite id="https://openalex.org/W3002136943" page="9" tier="fulltext">World Health Organization (2018) Depression factsheet.</cite>
  - 同篇其它可定位片段：「Radloff LS (1977) The CES-D scale: a self-report depression…」；「LASA physical activity questionnaire with a 7-day diary and…」；「Imai K, Keele L & Tingley D (2010) A general approach to cau…」

- 细节论点（全文档 + 页码） ｜ Does food intake mediate the association between mindful eating and change in depressive symptoms? ｜ `基准与数据集` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W3002136943" page="10" tier="fulltext">Radloff LS (1977) The CES-D scale: a self-report depression scale for research in the general population. Appl Psychol Meas 1, 385–401.</cite>

- 结论级转述（摘要档，不允许页码） ｜ Probiotic Supplementation Improves Cognitive Function and Mood with Changes in Gut Microbiota in Community-Dwelling Older Adults: A Randomized, Double-Blind, Placebo-Controlled, Multicenter Trial ｜ `模型与方法`
  <cite id="https://openalex.org/W3017160392" page="0" tier="abstract">Probiotics have been proposed to ameliorate cognitive impairment and depressive disorder via the gut-brain axis in patients and experimental animal models. However, the beneficial role of probiotics i…</cite>

- 结论级转述（摘要档，不允许页码） ｜ PROVIT: Supplementary Probiotic Treatment and Vitamin B7 in Depression—A Randomized Controlled Trial ｜ `其他/未归类`
  <cite id="https://openalex.org/W3096396220" page="0" tier="abstract">Gut microbiota are suspected to affect brain functions and behavior as well as lowering inflammation status. Therefore, an effect on depression has already been suggested by recent research. The aim o…</cite>

## 2019
- 细节论点（全文档 + 页码） ｜ Systematic Review of Gut Microbiota and Major Depression ｜ `综述/述评` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W2912729292" page="16" tier="fulltext">Probiotic Bifidobacterium longum NCC3001 reduces depression scores and alters brain activity: a pilot study in patients with irritable bowel syndrome.</cite>
  - 同篇其它可定位片段：「Bacteroidetes locus dedicated to fungal 1,6-beta-glucan degr…」；「Only taxa whose differences reached statistical significance…」

- 细节论点（全文档 + 页码） ｜ Systematic Review of Gut Microbiota and Major Depression ｜ `综述/述评` ｜ 命中方向：数值、局限与失败 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W2912729292" page="15" tier="fulltext">Bacteroidetes locus dedicated to fungal 1,6-beta-glucan degradation: unique substrate conformation drives specificity of the key endo-1,6-beta-glucanase.</cite>

- 细节论点（全文档 + 页码） ｜ Short-term probiotic augmentation in depression treatment: study protocol for a randomised controlled trial ｜ `基准与数据集` ｜ 命中方向：数值、方法
  <cite id="https://openalex.org/W4230029957" page="12" tier="fulltext">Assessment of psychotropic-like properties of a probiotic formulation (Lactobacillus helveticus R0052 and Bifidobacterium longum R0175) in rats and human subjects. Br J Nutr 2011, 105(5):755-764.</cite>
  - 同篇其它可定位片段：「When should a trial of fluoxetine for major depression be de…」；「Neurodevelopment, and Depression. Front Psychiatry 2017, 8:1…」；「If less than 10% data of a specific measure are missing, mul…」

- 细节论点（全文档 + 页码） ｜ Short-term probiotic augmentation in depression treatment: study protocol for a randomised controlled trial ｜ `基准与数据集` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4230029957" page="13" tier="fulltext">When should a trial of fluoxetine for major depression be declared failed? Am J Psychiatry 2003, 160(4):734-740.</cite>

- 细节论点（全文档 + 页码） ｜ Preliminary mechanism analysis on the hypoglycemic effect of mannan-oligosaccharides ｜ `其他/未归类` ｜ 命中方向：数值
  <cite id="https://openalex.org/W2948377211" page="9" tier="fulltext">Fang Z. Explore the relationship between the major depressive disorder and the microbiota by 16S rRNA sequences analysis (in Chinese).</cite>
  - 同篇其它可定位片段：「IRS-1及Glut4的转录负相关, 显示肠道菌群与胰岛素抵抗相关信号通路之间存在显著关联性.」；「用是对胰岛素的增敏, 改善胰岛素抵抗, 而胰岛素抵抗 也是2型糖尿病的主要发病机制, 机体对胰岛素敏感性 降低, 导致患…」

- 细节论点（全文档 + 页码） ｜ Preliminary mechanism analysis on the hypoglycemic effect of mannan-oligosaccharides ｜ `其他/未归类` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W2948377211" page="1" tier="fulltext">IRS-1及Glut4的转录负相关, 显示肠道菌群与胰岛素抵抗相关信号通路之间存在显著关联性.</cite>

- 结论级转述（摘要档，不允许页码） ｜ Fecal microbiota transplantation from chronic unpredictable mild stress mice donors affects anxiety-like and depression-like behavior in recipient mice via the gut microbiota-inflammation-brain axis ｜ `模型与方法`
  <cite id="https://openalex.org/W2945891876" page="0" tier="abstract">Recent studies have demonstrated that there are significant changes in the gut microbiota (GM) of humans with depression and animal models of depression and chronic stress. In our present study, we de…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Gut microbiota–brain axis in depression: The role of neuroinflammation ｜ `综述/述评`
  <cite id="https://openalex.org/W2990446361" page="0" tier="abstract">Major depressive disorder (MDD) is a psychiatric condition that affects a large number of people in the world, and the treatment existents do not work for all individuals affected. Thus, it is believe…</cite>

## 2018
- 细节论点（全文档 + 页码） ｜ The development and tendency of depression researches: Viewed from the microbiota-gut-brain axis ｜ `模型与方法` ｜ 命中方向：数值、方法
  <cite id="https://openalex.org/W2793354489" page="4" tier="fulltext">发新的抑郁症治疗方法具有重要意义[48,50,51].</cite>
  - 同篇其它可定位片段：「充益心菌可减轻抑郁症状, 甚至能达到与传统治疗 相似的效果. 在抑郁患者的随机对照安慰剂研究中, 补充益心菌, 能够减轻…」；「则能改善抑郁[167,168].」；「了多种抑郁症心理治疗方法[10,11].」

- 细节论点（全文档 + 页码） ｜ The development and tendency of depression researches: Viewed from the microbiota-gut-brain axis ｜ `模型与方法` ｜ 命中方向：数值、方法、对照与基准、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W2793354489" page="6" tier="fulltext">充益心菌可减轻抑郁症状, 甚至能达到与传统治疗 相似的效果. 在抑郁患者的随机对照安慰剂研究中, 补充益心菌, 能够减轻患者的抑郁和焦虑症状, 改善 认知和代谢异常[153~155]. 抑郁的动物模型研究进一步 验证了这种效果, 提示益心菌可能是通过菌-肠-脑轴 改善行为和认知[135,156,157]. 目前已经报道的益心菌基 本都属于乳酸杆菌和双歧杆菌, 如干酪乳杆菌 (Lactobacillus casei)和瑞士乳杆菌(Lactobacillus hel- veticus)以及两歧双歧杆菌(Bifidobacterium bifidum) 等特定菌株.</cite>

- 细节论点（全文档 + 页码） ｜ Proteomic Profiling Reveals Microbiota-Driven Sensing Mechanisms of Gut-Brain Axis in Depression ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W3212097149" page="6" tier="fulltext">BDNF requires and is mimicked by Galphai1/3 expression in the hippocampus.</cite>
  - 同篇其它可定位片段：「Experimental and proteomics workflow of this study is shown…」；「Oxo-2’-deoxyguanosine and 8-Oxoguanine DNA glycosylase 1 dur…」；「Science Foundation Project of China (81820108015 and 8210159…」

- 全文档结论级论点 ｜ Proteomic Profiling Reveals Microbiota-Driven Sensing Mechanisms of Gut-Brain Axis in Depression ｜ `模型与方法` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W3212097149" page="2" tier="fulltext">Duration of immobility were used to evaluate the depression-like behavior.</cite>

- 细节论点（全文档 + 页码） ｜ Gut microbiota and autism ｜ `综述/述评` ｜ 命中方向：数值、方法、收益幅度
  <cite id="https://openalex.org/W2799289703" page="8" tier="fulltext">在MIA ASD动物模型中, 脆弱拟杆菌干预能够改变 肠道微生物组成, 降低神经毒性物质4EPS, 从而改 善ASD症状. 虽然已经明确对于ASD发生关联的一 些菌群存在, 但不宜采取过激方法清除, 肠道应该是 一个平衡的生态系统, 药物干预导致总体失衡而引 发严重后果. 然而益生菌, 特别是乳酸菌在人类出生 之时最早定植肠道, 在整个肠道微生物逐步建立平 衡过程中发挥不可替代的作用.</cite>
  - 同篇其它可定位片段：「Round J L, Mazmanian S K. Inducible foxp3+ regulatory T-cell…」；「常, 这些异常均可由肠道微生物异常导致(图1).」

- 全文档结论级论点 ｜ Gut microbiota and autism ｜ `综述/述评` ｜ 命中方向：方法、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W2799289703" page="1" tier="fulltext">主代谢和吸收、改善肠漏等方式改善和治疗自闭症. 益生菌以肠道菌群为靶点或可成为自闭症有效辅助治疗方法.</cite>

- 细节论点（全文档 + 页码） ｜ Recognizing Depression from the Microbiota–Gut–Brain Axis ｜ `系统/框架` ｜ 命中方向：数值、收益幅度
  <cite id="https://openalex.org/W2806340304" page="8" tier="fulltext">Since then, the clinical research using probiotics to treat depression has been increasing [136–138].</cite>
  - 同篇其它可定位片段：「Phenotype Associated with Depression by 16s rRNA Gene Sequen…」；「Ns8 Improves Behavioral, Cognitive, and Biochemical Aberrati…」；「Rm, H. History and Evolution of the Monoamine Hypothesis of…」

- 细节论点（全文档 + 页码） ｜ Recognizing Depression from the Microbiota–Gut–Brain Axis ｜ `系统/框架` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W2806340304" page="13" tier="fulltext">Phenotype Associated with Depression by 16s rRNA Gene Sequencing and Lc/Ms-Based Metabolomics.</cite>

## 2017
- 细节论点（全文档 + 页码） ｜ Gut microbes and skin disease, gut-brain-skin axis: A review ｜ `综述/述评` ｜ 命中方向：数值、方法
  <cite id="https://openalex.org/W2574479635" page="10" tier="fulltext">Wang R H. The research on the relationship of intestinal flora disturbance and the pathogenesis of eczema in mice (in Chinese). Master Dissertation. Guilin: Medical College of Guilin, 2014 [王若涵. 肠道菌群紊乱模型小鼠皮肤湿疹样改变的相关机制研究. 硕士学位 论文. 桂林: 桂林医学院, 2014]</cite>
  - 同篇其它可定位片段：「Fujimura K, Lynch S. Microbiota in allergy and asthma and th…」；「Foster J A, McVey Neufeld K A. Gut-brain axis: how the micro…」；「Xu Z, Knight R. Dietary effects on human gut microbiome dive…」

- 细节论点（全文档 + 页码） ｜ Gut microbes and skin disease, gut-brain-skin axis: A review ｜ `综述/述评` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W2574479635" page="10" tier="fulltext">Fujimura K, Lynch S. Microbiota in allergy and asthma and the emerging relationship with the gut microbiome. Cell Host Microb, 2015, 17: 592–602</cite>

## 2016
- 细节论点（全文档 + 页码） ｜ Effects of Jiangzhiligan Decoction on intestinal microbiota and enzyme activities of rats with non-alcoholic fatty liver disease induced by high-fat diet* ｜ `模型与方法` ｜ 命中方向：数值、方法
  <cite id="https://openalex.org/W4413909249" page="2" tier="fulltext">1.2.1 动物分组 实验前大鼠先适应性饲养5 d,正常组 (Normal diet group,ND)(N = 12)以普通饲料饲养,其余大 鼠采用高脂饲料诱导NAFLD大鼠模型,饲养12周后,处死正 常组和模型组大鼠各4只,取肝组织苏木精-伊红染色(HE 染色),观察组织病理学变化,观察到模型组肝脏出现不同 程度的脂肪变性和空泡样变,验证模型成功后,将造模组剩 余20只大鼠随机分为模型组(High fat diet group,HFD)和降 脂理肝汤组(Jiangzhiligan decoction group,JZLGT),每组10 只,继续以高脂饮食喂养.</cite>
  - 同篇其它可定位片段：「诱导NAFLD大鼠模型. 高脂饲料配方:2%胆固醇,10%猪油, 88%基础饲料.」

- 细节论点（全文档 + 页码） ｜ Effects of Jiangzhiligan Decoction on intestinal microbiota and enzyme activities of rats with non-alcoholic fatty liver disease induced by high-fat diet* ｜ `模型与方法` ｜ 命中方向：数值、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4413909249" page="4" tier="fulltext">细菌的过度生长或某些菌群种类和数量的改变以及肠粘膜 通透性的增加诱导胰岛素抵抗、诱发肝脏炎症反应,启动纤 维化过程,在NAFLD的发生发展中也起到了重要作用. 已有 很多研究表明益生菌在改善NAFLD方面有效,已被视为一 种治疗NAFLD的新方式 [14-15]. 鉴于多数中药是口服制剂,会 直接进入肠道与菌群发生作用,有研究推测这些中药具有调 节肠道微生态的作用.</cite>

## 2015
- 细节论点（全文档 + 页码） ｜ The Efficacy and Safety of the Probiotic Bacterium Lactobacillus reuteri DSM 17938 for Infantile Colic: A Meta-Analysis of Randomized Controlled Trials ｜ `系统/框架` ｜ 命中方向：数值
  <cite id="https://openalex.org/W2234740317" page="1" tier="fulltext">X-H (2015) The Efficacy and Safety of the Probiotic Bacterium Lactobacillus reuteri DSM 17938 for Infantile Colic: A Meta-Analysis of Randomized Controlled Trials. PLoS ONE 10(10): e0141445.</cite>
  - 同篇其它可定位片段：「As shown in Fig 1, 165 potentially relevant studies were ide…」

- 细节论点（全文档 + 页码） ｜ The Efficacy and Safety of the Probiotic Bacterium Lactobacillus reuteri DSM 17938 for Infantile Colic: A Meta-Analysis of Randomized Controlled Trials ｜ `系统/框架` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W2234740317" page="4" tier="fulltext">As shown in Fig 1, 165 potentially relevant studies were identified and screened for retrieval.</cite>

- 细节论点（全文档 + 页码） ｜ Advances in Causes and Treatment of Autism ｜ `系统/框架` ｜ 命中方向：数值、对照与基准、收益幅度
  <cite id="https://openalex.org/W2595816603" page="12" tier="fulltext">B6 相比, 同时给予时自闭症症状改善明显[229,230].</cite>

- 全文档结论级论点 ｜ Advances in Causes and Treatment of Autism ｜ `系统/框架` ｜ 命中方向：对照与基准、收益幅度 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W2595816603" page="13" tier="fulltext">益生菌是直接影响肠道微生物组成的活性微生 物, 相比食物干预, 干预目标更明确, 干预作用更直 接和有效. 富含益生菌和益生元的食物可提供大量 有益细菌和促进有益菌生长的物质, 通过发酵食品 或额外补充益生菌可以明显改善肠道微生物和多种 消化问题, 然而, 患有自闭症的儿童经常在食物选择 方面存在困难, 他们选择有限的食物种类, 难以获得 足够多的益生菌和益生元. 因此, 在自闭症人群中, 通过强制和短时补充大量活性益生菌的方式可能比 食物干预更有效.</cite>

