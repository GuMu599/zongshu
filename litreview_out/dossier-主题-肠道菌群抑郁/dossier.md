# 写作素材包（dossier）

- 主题：`主题-肠道菌群抑郁` ｜ 契约版本 `2026-11-20c` ｜ 锚点 250 条（论点句 170 ｜ 数值 80）｜ 文献池 100 篇
- 口径：全文判定 `2026-11-19b` ｜ 抽取规则 `2026-11-23b` ｜ 分析规则 `2026-11-23a`
- 方向：intent terms=gut microbiota、microbiome、microbiota、depression、depressive、probiotic、randomized、diversity、fecal microbiota transplantation、inflammation、肠道菌群、肠道微生物、抑郁、益生菌、菌群多样性、脑肠轴、粪菌移植 ｜ slots=数值、方法、数据与样本、对照与基准、局限与失败、收益幅度 ｜ avoid=健康科普与保健品宣传、与抑郁结局无关的纯菌种分类学研究、动物行为学以外的机制综述堆砌（每篇最多取 2 条）

> 这一份就是写作要读的全部素材。每个句子只能引下面的锚点编号；锚点字面串是原文，改写措辞可以，**增删数字、加方法名、补页码都不行**。写完填 draft.json，跑 `python -m litreview dossier --check`。

## 一、分节与可用锚点

### `S1` 指标 SMD（4 篇文献） ｜ 依据 `cluster:SMD`
- 年份：2023、2026 ｜ 中文侧数值 0 条
- 文献：`https://openalex.org/W4382630770`、`https://openalex.org/W7118700676`、`https://openalex.org/W7126026947`、`https://openalex.org/W7128812587`
- 规则：跨篇比较只在本簇内的同指标、同量纲之间做
- 规则：簇内只有 1 篇时写成个案，不写成『研究表明』
- S0067 ｜ W4382630770 ｜ 第4页 ｜ 细节论点（全文档档）｜ Edinburgh Postnatal Depression Scale (EPDS) (n = 1).
- S0068 ｜ W4382630770 ｜ 第13页 ｜ 细节论点（全文档档）｜ Supplementary Figure 3. Funnel plot that examined publication bias.
- S0118 ｜ W7118700676 ｜ 第5页 ｜ 细节论点（全文档档）｜ Characteristics of included studies. ßN = number of participants; SD = standard deviation;…
- S0119 ｜ W7118700676 ｜ 第7页 ｜ 细节论点（全文档档）｜ Forest plot of the effect of probiotic monotherapy versus placebo on depressive symptoms a…
- S0122 ｜ W7126026947 ｜ 第9页 ｜ 结论级转述（全文档档）｜ Forest plot of the association between fecal microbiota transplantation and Depression Sca…
- S0123 ｜ W7126026947 ｜ 第14页 ｜ 细节论点（全文档档）｜ D) patients with anxiety and depression behaviors. Microb Cell Fact. (2021) 20:233.
- S0125 ｜ W7128812587 ｜ 第7页 ｜ 细节论点（全文档档）｜ Functional constipation. MCID interpretation (dual outcomes): For constipation, the MCID i…
- S0126 ｜ W7128812587 ｜ 第11页 ｜ 细节论点（全文档档）｜ Clinical Relevance: MCID generally refers to a clinically meaningful improvement, such as…
- N0021 ｜ W4382630770 ｜ 第4页 ｜ `SMD=-0.34` ｜ compared with those in the placebo group (SMD = -0.34
- N0022 ｜ W4382630770 ｜ 第6页 ｜ `SMD=-0.13` ｜ icantly different from the placebo (SMD = -0.13[-0.49,
- N0023 ｜ W4382630770 ｜ 第6页 ｜ `SMD=-0.35` ｜ probiotics on depression were significant (SMD = -0.35[-
- N0046 ｜ W7118700676 ｜ 第1页 ｜ `SMD=-0.38` ｜ statistically significant reduction in depressive symptoms (SMD = −0.38, 95% CI:
- N0047 ｜ W7118700676 ｜ 第4页 ｜ `SMD=-0.35` ｜ Overall, probiotic interventions were associated with a significant improvement in depress…
- N0048 ｜ W7118700676 ｜ 第7页 ｜ `SMD=-0.31` ｜ probiotic monotherapy remained (SMD = -0.31, 95% CI: -0.47
- N0049 ｜ W7118700676 ｜ 第8页 ｜ `SMD=-0.35` ｜ compared to the primary analysis (SMD = -0.35), this sensitivity
- N0050 ｜ W7118700676 ｜ 第9页 ｜ `SMD=-0.21` ｜ funded studies (SMD = -0.21, p = 0.35). This underscores a
- N0059 ｜ W7126026947 ｜ 第1页 ｜ `SMD=5.3` ｜ Methods: A systematic search of articles in the database (PubMed, EMBASE, Web of Science,…
- N0060 ｜ W7126026947 ｜ 第7页 ｜ `SMD=-0.42` ｜ difference between FMT and placebo [SMD: 0.42; 95% CI: (-0.42,
- N0061 ｜ W7126026947 ｜ 第8页 ｜ `SMD=-0.09` ｜ In terms of donor source, neither single-donor [SMD: -0.09;
- N0062 ｜ W7128812587 ｜ 第3页 ｜ `SMD=0.5` ｜ from 5 RCTs, reporting a moderate Standardized Mean Difference (SMD) of 0.27 (95% CI: 0.05…
- N0063 ｜ W7128812587 ｜ 第4页 ｜ `SMD=0.48` ｜ (SMD = 0.48), suggesting that strain specificity may outweigh strain
- N0064 ｜ W7128812587 ｜ 第4页 ｜ `SMD=0.49` ｜ actually demonstrated a significant effect size (SMD = 0.49)

### `X1` 跨篇分歧与口径 ｜ 依据 `conflicts`
- 文献：`https://openalex.org/W4399055080`、`https://openalex.org/W4415384166`、`https://openalex.org/W7117385189`、`https://openalex.org/W7130727902`、`https://openalex.org/W7202387729`、`https://openalex.org/W7220615057`
- 规则：分歧只能写成『口径未对齐』或『条件不同』，除非同一指标同量纲同条件下方向相反
- 规则：每组分歧都要给出两侧锚点编号
- N0031 ｜ W4399055080 ｜ 第11页 ｜ `accuracy=94.5 %` ｜ the results of signature metagenomic analysis can be pictured as a heatmap, the applicatio…
- N0040 ｜ W4415384166 ｜ 第2页 ｜ `effective rate=72.5 %` ｜ 组90.00%的总有效率显著高于对照组的72.50%,这一结 果充分彰显了SSRIs联合益生菌治疗方案的优越性。大量 临床实践表明
- N0066 ｜ W7130727902 ｜ 第8页 ｜ `accuracy=70 %` ｜ 抑郁症患者自杀风险的分类模型, 在鉴别具有自杀倾 向的患者方面诊断准确率超过70%. 研究还发现, 脑脊 液体积、灰质体积及白质体积等特征对建模和分类具 有显著贡献.
- N0080 ｜ W7220615057 ｜ 第3页 ｜ `effective rate=97.1 %`｜样本 70.0 ｜ 加味参苓白术散+电针 RCT,n=70 总有效率 97.10%,与西药组差异无统计学意义

### `B1` 摘要档文献（只能结论级转述） ｜ 依据 `tier:abstract`
- 文献：`https://openalex.org/W2945891876`、`https://openalex.org/W2990446361`、`https://openalex.org/W3017160392`、`https://openalex.org/W3096396220`、`https://openalex.org/W3182386283`、`https://openalex.org/W4200399725`、`https://openalex.org/W4224309511`、`https://openalex.org/W4317435571`、`https://openalex.org/W4382631241`、`https://openalex.org/W4388952435`、`https://openalex.org/W4405533600`、`https://openalex.org/W4407109087`、`https://openalex.org/W4408392967`、`https://openalex.org/W4409126177`、`https://openalex.org/W4410595720`、`https://openalex.org/W4411687435`、`https://openalex.org/W4412621055`、`https://openalex.org/W4412728174`、`https://openalex.org/W4414000009`、`https://openalex.org/W4414863552`、`https://openalex.org/W4415214655`、`https://openalex.org/W7126059258`、`https://openalex.org/W7128925992`、`https://openalex.org/W7135603397`、`https://openalex.org/W7160174795`、`https://openalex.org/W7160209618`、`https://openalex.org/W7172005554`、`https://openalex.org/W7211894618`、`https://openalex.org/W7217199306`、`https://openalex.org/W7225862288`
- 规则：摘要档锚点只支撑结论级转述，写页码或数值细节即违规
- 规则：综述与建模类文献只用于交代研究版图，不当作本主题的实验证据
- S0015 ｜ W2945891876 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Recent studies have demonstrated that there are significant changes in the gut microbiota…
- S0018 ｜ W2990446361 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Major depressive disorder (MDD) is a psychiatric condition that affects a large number of…
- S0023 ｜ W3017160392 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Probiotics have been proposed to ameliorate cognitive impairment and depressive disorder v…
- S0028 ｜ W3096396220 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Gut microbiota are suspected to affect brain functions and behavior as well as lowering in…
- S0037 ｜ W3182386283 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The brain-gut-microbiome axis is a bidirectional communication pathway between the gut mic…
- S0042 ｜ W4200399725 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ BACKGROUND: Despite their popularity, the efficacy of interventions targeting gut microbio…
- S0045 ｜ W4224309511 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Depression is a severe mental disorder that places a significant economic burden on public…
- S0052 ｜ W4317435571 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Depression is the most common mental disorder and the leading cause of disability and suic…
- S0069 ｜ W4382631241 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ BACKGROUND: Adolescent depression is becoming one of the major public health concerns, bec…
- S0072 ｜ W4388952435 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Numerous studies have identified the important role of the gut microbiota in maintaining o…
- S0081 ｜ W4405533600 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The relationships of the gut microbiota-inflammation-brain axis in depressive bipolar diso…
- S0082 ｜ W4407109087 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Introduction: Depression represents a significant global health challenge, affecting appro…
- S0083 ｜ W4408392967 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Background Depression and cardiovascular disease (CVD) exhibit a bidirectional relationshi…
- S0084 ｜ W4409126177 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Probiotics may improve mood, but their role as adjunctive therapy for major depressive dis…
- S0093 ｜ W4410595720 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ BACKGROUND: Microbiota modifiers offer potential benefits for improving the wide spectrum…
- S0098 ｜ W4411687435 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Plateau environments present unique mental health challenges owing to stressors including…
- S0099 ｜ W4412621055 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Objective: The objective of this narrative literature review article is to address the pos…
- S0100 ｜ W4412728174 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Background: More than merely determining our sleep pattern, our body’s internal clock also…
- S0105 ｜ W4414000009 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ In recent years, there has been growing interest in the role of the gut microbiome in modu…
- S0106 ｜ W4414863552 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Background: Depressive symptoms are common in neuropsychiatric disorders, significantly af…
- S0107 ｜ W4415214655 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ In the post-COVID-19 era, depression incidence has risen sharply, and a healthy diet is co…
- S0124 ｜ W7126059258 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The interaction between the gut microbiota and the central nervous system has been recogni…
- S0127 ｜ W7128925992 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Aim: This review summarizes current evidence on the role of gut microbiota modulation usin…
- S0134 ｜ W7135603397 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Major Depressive Disorder (MDD) is a common and debilitating condition; however, many peop…
- S0137 ｜ W7160174795 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Anxiety and depression are among the most common mental health problems worldwide, affecti…
- S0138 ｜ W7160209618 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Introduction Depression affects over 280 million people worldwide and remains insufficient…
- S0151 ｜ W7172005554 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Introduction Major depressive disorder (MDD) is a leading cause of global disability, ofte…
- S0162 ｜ W7211894618 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The relationship between the gut microbiome and mental health, particularly depression, ha…
- S0163 ｜ W7217199306 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Introduction: Despite improvement in antidepressant treatment, half of the major depressiv…
- S0170 ｜ W7225862288 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Neuroendocrine homeostatic imbalance induced by psychological stress is closely associated…

### `Z1` 中文侧证据 ｜ 依据 `language`
- 文献：`https://openalex.org/W2595816603`、`https://openalex.org/W2793354489`、`https://openalex.org/W2799289703`、`https://openalex.org/W2948377211`、`https://openalex.org/W4323530183`、`https://openalex.org/W4410324889`、`https://openalex.org/W4410527352`、`https://openalex.org/W4411099240`、`https://openalex.org/W4411101964`、`https://openalex.org/W4413909249`、`https://openalex.org/W4415383846`、`https://openalex.org/W4415384166`、`https://openalex.org/W4415412498`、`https://openalex.org/W7117385189`、`https://openalex.org/W7130727902`、`https://openalex.org/W7156025971`、`https://openalex.org/W7164738107`、`https://openalex.org/W7165768318`、`https://openalex.org/W7167829677`、`https://openalex.org/W7202387729`、`https://openalex.org/W7203602469`、`https://openalex.org/W7207547413`、`https://openalex.org/W7207560711`、`https://openalex.org/W7207582377`、`https://openalex.org/W7220495710`、`https://openalex.org/W7220615057`、`https://openalex.org/W7222932929`
- 规则：中文侧条数少就显式说明，不拿英文结论冒充中文文献结论
- S0005 ｜ W2595816603 ｜ 第12页 ｜ 细节论点（全文档档）｜ B6 相比, 同时给予时自闭症症状改善明显[229,230].
- S0006 ｜ W2595816603 ｜ 第13页 ｜ 结论级转述（全文档档）｜ 益生菌是直接影响肠道微生物组成的活性微生 物, 相比食物干预, 干预目标更明确, 干预作用更直 接和有效. 富含益生菌和益生元的食物可提供大量 有益细菌和促进有益菌生长的物质, 通…
- S0007 ｜ W2793354489 ｜ 第4页 ｜ 细节论点（全文档档）｜ 发新的抑郁症治疗方法具有重要意义[48,50,51].
- S0008 ｜ W2793354489 ｜ 第6页 ｜ 细节论点（全文档档）｜ 充益心菌可减轻抑郁症状, 甚至能达到与传统治疗 相似的效果. 在抑郁患者的随机对照安慰剂研究中, 补充益心菌, 能够减轻患者的抑郁和焦虑症状, 改善 认知和代谢异常[153~155…
- S0009 ｜ W2799289703 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 主代谢和吸收、改善肠漏等方式改善和治疗自闭症. 益生菌以肠道菌群为靶点或可成为自闭症有效辅助治疗方法.
- S0010 ｜ W2799289703 ｜ 第8页 ｜ 细节论点（全文档档）｜ 在MIA ASD动物模型中, 脆弱拟杆菌干预能够改变 肠道微生物组成, 降低神经毒性物质4EPS, 从而改 善ASD症状. 虽然已经明确对于ASD发生关联的一 些菌群存在, 但不宜…
- S0016 ｜ W2948377211 ｜ 第1页 ｜ 细节论点（全文档档）｜ IRS-1及Glut4的转录负相关, 显示肠道菌群与胰岛素抵抗相关信号通路之间存在显著关联性.
- S0057 ｜ W4323530183 ｜ 第2页 ｜ 细节论点（全文档档）｜ 草6g。嘱患者忌肥甘厚腻辛辣之品,可适度运动,参加 社会活动以条畅情志。 二诊:患者诉服药7剂后血便已停止,但大便有黏 液,每日1次,基本成形,仍时有口苦,守上方加茵陈。 三诊,患…
- S0058 ｜ W4323530183 ｜ 第2页 ｜ 结论级转述（全文档档）｜ 证。叶师临床多见此类溃疡性结肠炎活动期伴见不良情 绪的患者,认为泄痢日久,责之于肝,本质为肝郁脾 虚,木郁克土或土虚木乘,而从症状上分析病机侧重湿 热为患。叶师认为这类病人其本责之…
- S0089 ｜ W4410324889 ｜ 第3页 ｜ 细节论点（全文档档）｜ 学监测(如中心静脉导管、肺动脉漂浮导管)等;NYHA 分级为II-IV级;年龄18 岁至80 岁。排除标准: (1) 合并严重脑血管疾病。(2) 糖尿病、恶性肿瘤、凝血功能障碍、肝…
- S0090 ｜ W4410324889 ｜ 第6页 ｜ 细节论点（全文档档）｜ 低心脏纤维化,抑制心肌肥厚,从而改善心力衰竭。Eggerthella 浓度升高(图4)有助于区别不同心力衰竭 患者的程度。
- S0091 ｜ W4410527352 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 抑郁症是临床常见的精神障碍疾病,药物治疗不良反应多,患者耐受度和依从性均差。中国传统运动功 法通过调理脏腑、强筋壮骨,改善患者的焦虑抑郁心理状态,具有独特的作用和疗效。肠道菌群失调…
- S0092 ｜ W4410527352 ｜ 第5页 ｜ 细节论点（全文档档）｜ 中国传统功法干预策略目前主要聚焦于临床上对抑郁症患者负面情绪以及身体功能方面。在机制方 面以肠道菌群的多样性以及相对丰度改变为主。但是仍存在以下问题:(1) 细胞、分子水平上的治疗…
- S0094 ｜ W4411099240 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 摘 要:为更好地落实疗养护理服务工作,本研究结合我中心上呼吸道感染感染指南及疗养新规,制定了构建优 化疗养护理微信群方法,显著优化了特殊时期的疗养沟通,极大地促进了各项疗养工作的…
- S0095 ｜ W4411099240 ｜ 第2页 ｜ 细节论点（全文档档）｜ 国际护理与健康·2025 第6卷 第2期 微信工作小组。由护士长担任群主,组织分类,医生辅 助配合工作。分别成立心理护理小组、医护指导小组、 日常护理维护小组。每组有4名人员组…
- S0096 ｜ W4411101964 ｜ 第4页 ｜ 细节论点（全文档档）｜ 阴交、太冲、神门穴进行电针治疗,治疗后大鼠血清中5-羟色胺(5-HT)水平显著提高,提出针灸通过调 节肠道菌群,促进短链脂肪酸(SCFAs)的分泌,进而影响5-HT 的合成,改善抑…
- S0101 ｜ W4413909249 ｜ 第2页 ｜ 细节论点（全文档档）｜ 1.2.1 动物分组 实验前大鼠先适应性饲养5 d,正常组 (Normal diet group,ND)(N = 12)以普通饲料饲养,其余大 鼠采用高脂饲料诱导NAFLD大鼠模型…
- S0102 ｜ W4413909249 ｜ 第4页 ｜ 细节论点（全文档档）｜ 细菌的过度生长或某些菌群种类和数量的改变以及肠粘膜 通透性的增加诱导胰岛素抵抗、诱发肝脏炎症反应,启动纤 维化过程,在NAFLD的发生发展中也起到了重要作用. 已有 很多研究表明益…
- S0108 ｜ W4415383846 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 摘Ȟ要:鸡大肠杆菌病作为养鸡业中极为常见且危害深远的禽类疾病,由致病性大肠杆菌引发,给全球养鸡产业 带来了巨大的经济损失。本文系统且深入地阐述了鸡大肠杆菌病的诊断方法,涵盖临床诊断…
- S0109 ｜ W4415383846 ｜ 第2页 ｜ 细节论点（全文档档）｜ 脂上形成灰白色、圆形等中等大小菌落(直径1-3mm);
- S0110 ｜ W4415384166 ｜ 第1页 ｜ 细节论点（全文档档）｜ 摘Ȟ要:目的:探究选择性5-羟色胺再摄取抑制剂(SSRIs)联合益生菌治疗抑郁症的临床效果。方法:选取
- S0111 ｜ W4415384166 ｜ 第2页 ｜ 细节论点（全文档档）｜ 准化的随访问卷。问卷内容包括患者本周益生菌服用情 况(是否漏服、错服)、胃肠道反应(如腹胀、腹泻、 腹痛等)、情绪状态变化等。对于电话随访中出现疑问 或异常情况的患者,及时安排提前…
- S0112 ｜ W4415412498 ｜ 第2页 ｜ 细节论点（全文档档）｜ 便样本和126份血清样本, 以研究肠道微生物群对母猪
- S0113 ｜ W4415412498 ｜ 第2页 ｜ 细节论点（全文档档）｜ 在母猪分娩后24 h内从肛门收集粪便样本, 所有 粪便样本装入EP管后立即浸入液氮中, 运输到实验室 后存放在−80°C冰柜中. 同时, 从耳缘静脉采集血液样 本, 并在4°C下以…
- S0116 ｜ W7117385189 ｜ 第5页 ｜ 细节论点（全文档档）｜ 点刺放血治疗急性化脓性扁桃体炎患者30例,并与 阿莫西林克拉维酸钾颗粒30例做对照。结果治疗组 总有效率为96.70%,对照组为90.0%,表明凉膈散 加减配合少商、商阳点刺放血治…
- S0117 ｜ W7117385189 ｜ 第6页 ｜ 细节论点（全文档档）｜ 通过大量基础及药理研究表明,连翘作为“疮 家圣药”,该药的活性成分具有抗炎、抗菌、抗病 毒、解热、免疫调节的多重药理作用,可降低IL-6 和TNF-α等促炎因子。而在以连翘为主要药…
- S0128 ｜ W7130727902 ｜ 第7页 ｜ 细节论点（全文档档）｜ 剂对利血平诱导的抑郁小鼠干预效果(网络版附图8).
- S0129 ｜ W7130727902 ｜ 第8页 ｜ 细节论点（全文档档）｜ 康受试者在自然刺激下的血氧水平依赖信号(BOLD) 变化(网络版附图9), 结果显示, 抑郁症患者感知处理 缺陷主要集中在高阶认知加工区域, 如背外侧前额叶 皮层和岛叶.
- S0135 ｜ W7156025971 ｜ 第1页 ｜ 细节论点（全文档档）｜ 摘 要:2型糖尿病(Type 2 Diabetes Mellitus, T2DM)是一种复杂的代谢性疾病,传统上认为其发病与胰岛素抵 抗和β细胞功能受损有关。近年来,大量证据表明…
- S0136 ｜ W7156025971 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 诱因,通过调控肠道菌群改善糖代谢紊乱成为研究热点。
- S0143 ｜ W7164738107 ｜ 第2页 ｜ 细节论点（全文档档）｜ 病位在心,与其他脏腑紧密相关。王今达教授根 据脓毒症病情进展及症状的严重程度,结合中医 “异病同治”的原则提出了“三证三法”理论。将脓 毒症分为热、瘀、虚三证,再次基础上,结合临…
- S0144 ｜ W7164738107 ｜ 第4页 ｜ 结论级转述（全文档档）｜ 能兴奋垂体-肾上腺皮质系统,提高应激反应能力。
- S0147 ｜ W7165768318 ｜ 第21页 ｜ 结论级转述（全文档档）｜ 注:HC: 健康对照;TD: 典型发育;EEG: 脑电图;DA: 多巴胺;NE: 去甲肾上腺素;FMT: 粪菌移植;
- S0149 ｜ W7167829677 ｜ 第2页 ｜ 细节论点（全文档档）｜ 为神经调节剂(阿米替林、去甲替林、丙咪嗪和地昔 帕明),通过调节体内5-HT的释放改善内脏痛和中 枢性疼痛,除镇痛外还具有抗胆碱能作用。以上提 示5-HT相关机制在内脏痛治疗中显示…
- S0150 ｜ W7167829677 ｜ 第6页 ｜ 细节论点（全文档档）｜ 在内脏痛的发生与发展过程中发挥关键作用。基于 现有证据,本文提出如下机制模型(图1):肠道及脑 组织中释放的5-HT可直接或间接激活传入神经元, 并与TRP通道协同作用,共同调节神…
- S0152 ｜ W7202387729 ｜ 第1页 ｜ 细节论点（全文档档）｜ 肾三脏功能失调与任、带二脉失固为发病根本。近年来中医治疗采用中药口服、中药制剂外用、针灸、 艾灸、中药联合中药熏洗/针灸/穴位埋线/中药灌肠等内外联合方案论治带下病,多靶点改善阴道…
- S0153 ｜ W7202387729 ｜ 第5页 ｜ 细节论点（全文档档）｜ 服28 天,可有效改善外阴瘙痒、白带增多呈豆腐渣样等临床症状、恢复阴道微生态平衡,降低复发率。
- S0154 ｜ W7203602469 ｜ 第6页 ｜ 结论级转述（全文档档）｜ 病(Inflammatory Bowel Disease, IBD)与精神疾病共病的治疗策略,建议将压力管理作为IBD 护理的重点。 综上所述,肠道菌群可能通过改善中枢及外周神经系…
- S0155 ｜ W7203602469 ｜ 第7页 ｜ 细节论点（全文档档）｜ 贝克抑郁量表评分显著下降(−5.7 vs.
- S0156 ｜ W7207547413 ｜ 第1页 ｜ 细节论点（全文档档）｜ 要:卒中后抑郁与焦虑是卒中后高发神经精神并发症,可延缓神经康复,增加复发及死亡风险。该病临床漏诊 率较高,缺乏早期特异性标志物,传统药物起效慢且不良反应明显。外泌体作为一类直径30…
- S0157 ｜ W7207547413 ｜ 第6页 ｜ 结论级转述（全文档档）｜ 注不足,进一步降低了研究的精准性。
- S0158 ｜ W7207560711 ｜ 第3页 ｜ 结论级转述（全文档档）｜ 抗原呈递能力降低,进而导致T 细胞活化不足;
- S0159 ｜ W7207560711 ｜ 第3页 ｜ 细节论点（全文档档）｜ 皮素-1(ET-1)水平,减轻血管痉挛,维持血管内 皮屏障完整性,减少液体外渗及组织水肿。秦峰 等在大鼠实验中发现,犀角地黄汤可下调 Caspase-3 表达,显著抑制细胞凋亡,从…
- S0160 ｜ W7207582377 ｜ 第4页 ｜ 结论级转述（全文档档）｜ 临盲法实施困难的固有局限,假针刺对照的设计 尚无统一标准,部分研究的假针刺方案可能未能 完全控制期望效应,影响结果的可信度。
- S0161 ｜ W7207582377 ｜ 第5页 ｜ 细节论点（全文档档）｜ 难的固有局限;4部分研究的随机化方法、分配
- S0164 ｜ W7220495710 ｜ 第5页 ｜ 细节论点（全文档档）｜ 肝郁日久伤脾,脾虚失运则屏障功能下降。 白术、茯苓、陈皮、甘草等健脾药可升清降浊, 增强肠屏障修复与菌群稳态。研究发现,健脾 药通过提高肠道能量供给与改善局部免疫微环境, 从而上调…
- S0165 ｜ W7220495710 ｜ 第6页 ｜ 细节论点（全文档档）｜ 表达增加约 2 倍),并改善肠道菌群;
- S0166 ｜ W7220615057 ｜ 第2页 ｜ 细节论点（全文档档）｜ 试验组的治疗有效率(96.77%)显著高于对照组 (77.42%,p<0.05),且不良反应发生率(3.23%) 明显低于对照组(19.35%,p<0.05),在改善呕吐、 恶心、…
- S0167 ｜ W7220615057 ｜ 第8页 ｜ 结论级转述（全文档档）｜ 指导下,抑郁症与胃肠疾病被视为互为因果、共病 共治的典型病理状态。中药以整体调节、辨证 施治为核心,能够通过调节 HPA 轴、自主神经 系统、神经递质与肠道菌群等多条通路实现脑肠…
- S0168 ｜ W7222932929 ｜ 第5页 ｜ 结论级转述（全文档档）｜ 精亏虚,至HPA 轴功能亢进,肠道菌群多样性降低,促炎菌如大肠杆菌丰度增加,而益生菌如双歧杆菌 数量减少。肠道菌群也可通过HPA 轴逆向影响脑的结构功能,致焦虑、抑郁等情绪障碍。
- S0169 ｜ W7222932929 ｜ 第6页 ｜ 细节论点（全文档档）｜ 平,降低血清IL-1β、IL-18、TNF-α 等促炎因子水平。综上,可知逍遥散可能以肠道菌群调节为上游环 节,通过影响炎症因子、HPA 轴及中枢神经递质调节脑肠轴来缓解围绝经期妇…
- N0001 ｜ W2799289703 ｜ 第2页 ｜ `body weight=90 kg`｜方向 ↑ ｜ 前的体重超过90 kg就会增加自闭症儿童发病的可能
- N0004 ｜ W2948377211 ｜ 第3页 ｜ `body weight=0.6`｜方向 ↑ ｜ (24.8±0.5)~( 28.8±0.6) g, 体重增加缓慢且与模型组无
- N0033 ｜ W4410324889 ｜ 第3页 ｜ `PHQ-9=5 分` ｜ 状定义为:PHQ-9 最终评分 ≥ 5 分。 2.3. 粪便样本及检测处理 在排便后立即用无菌粪便收集管收集新鲜粪便标本,用无菌勺挖取粪便内部没有接触空气和地面的 部分1 满勺,…
- N0035 ｜ W4415384166 ｜ 第1页 ｜ `effective rate=90 %` ｜ 多样性及临床疗效。结果:观察组治疗总有效率为90.00%,显著高于对照组的72.50%(P < 0.05);治疗后观察组汉
- N0036 ｜ W4415384166 ｜ 第2页 ｜ `HAMD=25 %` ｜ 会功能明显改善;进步,25% ≤HAMD-17评分减分
- N0037 ｜ W4415384166 ｜ 第2页 ｜ `HAMD=25 %` ｜ 效,HAMD-17评分减分率< 25%,抑郁症状无改善甚
- N0038 ｜ W4415384166 ｜ 第2页 ｜ `HAMD=75 %` ｜ HAMD-17评分减分率< 75%,抑郁症状大幅减轻,社
- N0039 ｜ W4415384166 ｜ 第2页 ｜ `HAMD=75 %` ｜ 如下:痊愈,HAMD-17评分减分率≥75%,患者抑郁症
- N0040 ｜ W4415384166 ｜ 第2页 ｜ `effective rate=72.5 %` ｜ 组90.00%的总有效率显著高于对照组的72.50%,这一结 果充分彰显了SSRIs联合益生菌治疗方案的优越性。大量 临床实践表明
- N0043 ｜ W7117385189 ｜ 第4页 ｜ `effective rate=5` ｜ 毒饮联合青霉素钠作为观察组,青霉素钠单独使用 作为对照组,治疗AST患儿,连续给药5天后比较二 者的疗效,结果表明观察组总有效率明显高于对照
- N0044 ｜ W7117385189 ｜ 第5页 ｜ `body weight=30` ｜ 30例和治疗组30例,治疗组则采用凉膈散化裁治疗, 对照组根据患儿体重予以头孢曲松钠静脉滴注治 疗。治疗后结果表明治疗组总有效率高于对照组, 且患儿脓点消失时间及患儿发热消退情况均…
- N0045 ｜ W7117385189 ｜ 第5页 ｜ `effective rate=96.7 %` ｜ 点刺放血治疗急性化脓性扁桃体炎患者30例,并与 阿莫西林克拉维酸钾颗粒30例做对照。结果治疗组 总有效率为96.70%,对照组为90.0%,表明凉膈散 加减配合少商、商阳点刺放血治…
- N0065 ｜ W7130727902 ｜ 第6页 ｜ `accuracy=0.95` ｜ 0.95, 显示出较高的诊断准确率.
- N0066 ｜ W7130727902 ｜ 第8页 ｜ `accuracy=70 %` ｜ 抑郁症患者自杀风险的分类模型, 在鉴别具有自杀倾 向的患者方面诊断准确率超过70%. 研究还发现, 脑脊 液体积、灰质体积及白质体积等特征对建模和分类具 有显著贡献.
- N0067 ｜ W7130727902 ｜ 第8页 ｜ `accuracy=93 %`｜方法「深度学习」 ｜ 深度学习模型, 从大脑功能连接拓扑特征中实现对抑 郁症的准确分类, 其分类器在测试数据集上的准确率 达到93%, 显示出卓越的诊断潜力和实际应用前景.
- N0072 ｜ W7202387729 ｜ 第4页 ｜ `effective rate=2` ｜ 连续治疗2 个疗程,可有效改善中医证候评分和阴道健康评分、总有效率高于单纯使用甲硝唑,且复发
- N0073 ｜ W7202387729 ｜ 第4页 ｜ `effective rate=93.3 %` ｜ 每6 d 为一疗程。连续治疗3 个疗程后,疗效显著,总有效率为93.3%。
- N0074 ｜ W7202387729 ｜ 第5页 ｜ `effective rate=94 %`｜方向 ↑ ｜ 清洁度,提高阴道健康水平,提升临床疗效,总有效率94%。
- N0077 ｜ W7220495710 ｜ 第6页 ｜ `interleukin=50 %`｜方向 ↓ ｜ IL-6 水平下降约 35–50%;小檗碱通过抑制
- N0078 ｜ W7220615057 ｜ 第2页 ｜ `cost=1.69`｜方向 ↓ ｜ 效果比最佳(C/E=1.69),显示其在降低治疗成本、
- N0079 ｜ W7220615057 ｜ 第3页 ｜ `effective rate=96.77 %`｜样本 62.0 ｜ RCT,n=62 总有效率 96.77%,显著高于西药组 77.42%
- N0080 ｜ W7220615057 ｜ 第3页 ｜ `effective rate=97.1 %`｜样本 70.0 ｜ 加味参苓白术散+电针 RCT,n=70 总有效率 97.10%,与西药组差异无统计学意义

### `G1` 局限与证据缺口 ｜ 依据 `gaps`
- 必须声明的缺口编号：`g5`、`g7`、`g8`、`g9`、`g10`、`g11`、`g12`、`g13`、`g14`、`g15`、`g16`、`g17`、`g18`、`g19`、`g21`、`g23`、`g24`、`g25`、`g26`、`g27`
- 规则：这一节不许省略、不许留空；没证据的维度写『未见报告』，孤证写成个案
- 规则：draft 里必须用 `gaps` 字段逐条对上编号
- 本节没有可用锚点（那就只能写『没有可核验证据』）。

## 二、可比性（分析层已判，不许自己放宽）
- 主题簇按指标组合归（1 个）；意图词命中率见下，不够格分节的已进禁令表。
- 切面命中率（分母：26 篇有数值记录的文献）：`depression`区分词 57%、`microbiota`区分词 46%、`gut microbiota`区分词 30%、`depressive`区分词 23%、`probiotic`区分词 19%、`randomized`区分词 7%、`抑郁`区分词 7%、`益生菌`区分词 7%、`diversity`区分词 3%、`fecal microbiota transplantation`区分词 3%、`inflammation`区分词 3%、`microbiome`未命中 0%、`粪菌移植`未命中 0%、`肠道微生物`未命中 0%、`肠道菌群`未命中 0%、`脑肠轴`未命中 0%、`菌群多样性`未命中 0%
- 分歧：指标 `accuracy`（%）在 `W7130727902` 第8页=70 与 `W4399055080` 第11页=94.5 之间差 35% ｜ 条件：口径未对齐（数据集/方法未点名或不同）
- 分歧：指标 `effective rate`（%）在 `W4415384166` 第2页=72.5 与 `W7220615057` 第3页=97.1 之间差 34% ｜ 条件：口径未对齐（数据集/方法未点名或不同）

## 三、缺口（逐条声明，编号要对上 draft 的 gaps 字段）
- `g1` ｜ 槽位 ｜ `number`：有 80 处证据 ｜ 补法：—
- `g2` ｜ 槽位 ｜ `method`：有 1 处证据 ｜ 补法：—
- `g3` ｜ 槽位 ｜ `dataset`：有 1 处证据 ｜ 补法：—
- `g4` ｜ 槽位 ｜ `baseline`：有 2 处证据 ｜ 补法：—
- `g5`（必须声明） ｜ 槽位 ｜ `limitation`：0 处证据（成稿只能写成『未见报告』） ｜ 补法：扩大 --limit / 换检索式，或在正文里显式承认这个维度缺数据
- `g6` ｜ 槽位 ｜ 方向要求里的 `gain` 没有探测口径，无法判定有没有证据 ｜ 补法：在 analysis.SLOT_PROBE 里给它定一个字段或字面短语判据
- `g7`（必须声明） ｜ 孤证 ｜ 指标 `AUC` 只有 1 篇全文数值支撑（https://openalex.org/W4394576779 第 4 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g8`（必须声明） ｜ 孤证 ｜ 指标 `CES-D` 只有 1 篇全文数值支撑（https://openalex.org/W3119750767 第 10 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g9`（必须声明） ｜ 孤证 ｜ 指标 `HAMD` 只有 1 篇全文数值支撑（https://openalex.org/W4415384166 第 2 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g10`（必须声明） ｜ 孤证 ｜ 指标 `PHQ-9` 只有 1 篇全文数值支撑（https://openalex.org/W4410324889 第 3 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g11`（必须声明） ｜ 孤证 ｜ 指标 `cost` 只有 1 篇全文数值支撑（https://openalex.org/W7220615057 第 2 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g12`（必须声明） ｜ 孤证 ｜ 指标 `emissions` 只有 1 篇全文数值支撑（https://openalex.org/W4413991844 第 17 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g13`（必须声明） ｜ 孤证 ｜ 指标 `error rate` 只有 1 篇全文数值支撑（https://openalex.org/W7117314075 第 14 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g14`（必须声明） ｜ 孤证 ｜ 指标 `interleukin` 只有 1 篇全文数值支撑（https://openalex.org/W7220495710 第 6 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g15`（必须声明） ｜ 孤证 ｜ 指标 `latency` 只有 1 篇全文数值支撑（https://openalex.org/W7125912790 第 8 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g16`（必须声明） ｜ 孤证 ｜ 指标 `mAP` 只有 1 篇全文数值支撑（https://openalex.org/W3119750767 第 13 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g17`（必须声明） ｜ 孤证 ｜ 指标 `noise` 只有 1 篇全文数值支撑（https://openalex.org/W7125912790 第 2 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g18`（必须声明） ｜ 孤证 ｜ 指标 `precision` 只有 1 篇全文数值支撑（https://openalex.org/W7134933782 第 27 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g19`（必须声明） ｜ 孤证 ｜ 指标 `travel distance` 只有 1 篇全文数值支撑（https://openalex.org/W7125912790 第 4 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g20` ｜ 切面 ｜ 检索意图里 6 个词在 26 篇有数值记录的文献（标题+片段）里一次都没出现：microbiome、粪菌移植、肠道微生物、肠道菌群、脑肠轴、菌群多样性 ｜ 补法：这些词只存在于检索式而不存在于证据句；成稿不要按它们分节
- `g21`（必须声明） ｜ 方法 ｜ 79/80 条记录没有论文点名的方法名，方法×指标只能按文献列 ｜ 补法：要写方法对照就得回全文点名方法的句子，或降档为『未点名方法』
- `g22` ｜ 语言 ｜ 中文侧数值记录 22/80 条 ｜ 补法：—
- `g23`（必须声明） ｜ 时间 ｜ 2015 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果
- `g24`（必须声明） ｜ 时间 ｜ 2016 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果
- `g25`（必须声明） ｜ 时间 ｜ 2017 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果
- `g26`（必须声明） ｜ 时间 ｜ 2021 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果
- `g27`（必须声明） ｜ 时间 ｜ 2022 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果

## 四、禁用表述
- `粪菌移植` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g20） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `肠道微生物` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g20） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `脑肠轴` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g20） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `菌群多样性` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g20） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `「W7125912790」当作方法名` ｜ 原因：该文献全文没点名方法，W7125912790 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W4394576779」当作方法名` ｜ 原因：该文献全文没点名方法，W4394576779 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W4415384166」当作方法名` ｜ 原因：该文献全文没点名方法，W4415384166 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W3083403891」当作方法名` ｜ 原因：该文献全文没点名方法，W3083403891 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W7118700676」当作方法名` ｜ 原因：该文献全文没点名方法，W7118700676 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W3002136943」当作方法名` ｜ 原因：该文献全文没点名方法，W3002136943 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W3119750767」当作方法名` ｜ 原因：该文献全文没点名方法，W3119750767 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W4365516745」当作方法名` ｜ 原因：该文献全文没点名方法，W4365516745 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W4382630770」当作方法名` ｜ 原因：该文献全文没点名方法，W4382630770 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W7117385189」当作方法名` ｜ 原因：该文献全文没点名方法，W7117385189 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W7126026947」当作方法名` ｜ 原因：该文献全文没点名方法，W7126026947 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W7128812587」当作方法名` ｜ 原因：该文献全文没点名方法，W7128812587 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W7130727902」当作方法名` ｜ 原因：该文献全文没点名方法，W7130727902 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W7134933782」当作方法名` ｜ 原因：该文献全文没点名方法，W7134933782 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W7202387729」当作方法名` ｜ 原因：该文献全文没点名方法，W7202387729 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W7220495710」当作方法名` ｜ 原因：该文献全文没点名方法，W7220495710 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W7220615057」当作方法名` ｜ 原因：该文献全文没点名方法，W7220615057 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W2799289703」当作方法名` ｜ 原因：该文献全文没点名方法，W2799289703 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W7117314075」当作方法名` ｜ 原因：该文献全文没点名方法，W7117314075 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W2912729292」当作方法名` ｜ 原因：该文献全文没点名方法，W2912729292 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W2948377211」当作方法名` ｜ 原因：该文献全文没点名方法，W2948377211 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W3009679031」当作方法名` ｜ 原因：该文献全文没点名方法，W3009679031 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W4399055080」当作方法名` ｜ 原因：该文献全文没点名方法，W4399055080 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W4410005089」当作方法名` ｜ 原因：该文献全文没点名方法，W4410005089 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W4410324889」当作方法名` ｜ 原因：该文献全文没点名方法，W4410324889 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W4413991844」当作方法名` ｜ 原因：该文献全文没点名方法，W4413991844 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- 以下文献全文没有点名方法，正文不许给它安方法名：`W7125912790`、`W4394576779`、`W4415384166`、`W3083403891`、`W7118700676`、`W3002136943`、`W3119750767`、`W4365516745`、`W4382630770`、`W7117385189`、`W7126026947`、`W7128812587`、`W7130727902`、`W7134933782`、`W7202387729`、`W7220495710`、`W7220615057`、`W2799289703`、`W7117314075`、`W2912729292`、`W2948377211`、`W3009679031`、`W4399055080`、`W4410005089`、`W4410324889`、`W4413991844`

## 五、参考文献池
- 池外的文献不许出现在正文；`metadata` 档只能出现在这一节。作者/期刊字段不在检索切片里，交付导出时按 GB/T 7714 另取（见 T10）。
- `W2234740317` ｜ 2015 ｜ 全文档 ｜ The Efficacy and Safety of the Probiotic Bacterium Lactobacillus reute… ｜ https://doi.org/10.1371/journal.pone.0141445 ｜ 锚点：S0001、S0002
- `W2574479635` ｜ 2017 ｜ 全文档 ｜ Gut microbes and skin disease, gut-brain-skin axis: A review ｜ https://doi.org/10.1360/n972016-00473 ｜ 锚点：S0003、S0004
- `W2595816603` ｜ 2015 ｜ 全文档 ｜ Advances in Causes and Treatment of Autism ｜ https://doi.org/10.1360/n052015-0108 ｜ 锚点：S0005、S0006
- `W2793354489` ｜ 2018 ｜ 全文档 ｜ The development and tendency of depression researches: Viewed from the… ｜ https://doi.org/10.1360/n972017-01182 ｜ 锚点：S0007、S0008
- `W2799289703` ｜ 2018 ｜ 全文档 ｜ Gut microbiota and autism ｜ https://doi.org/10.1360/n972017-01186 ｜ 锚点：N0001、N0002、S0009、S0010
- `W2806340304` ｜ 2018 ｜ 全文档 ｜ Recognizing Depression from the Microbiota–Gut–Brain Axis ｜ https://doi.org/10.3390/ijms19061592 ｜ 锚点：S0011、S0012
- `W2912729292` ｜ 2019 ｜ 全文档 ｜ Systematic Review of Gut Microbiota and Major Depression ｜ https://doi.org/10.3389/fpsyt.2019.00034 ｜ 锚点：N0003、S0013、S0014
- `W2945891876` ｜ 2019 ｜ 摘要档 ｜ Fecal microbiota transplantation from chronic unpredictable mild stres… ｜ https://doi.org/10.1080/10253890.2019.1617267 ｜ 锚点：S0015
- `W2948377211` ｜ 2019 ｜ 全文档 ｜ Preliminary mechanism analysis on the hypoglycemic effect of mannan-ol… ｜ https://doi.org/10.1360/n052018-00296 ｜ 锚点：N0004、S0016、S0017
- `W2990446361` ｜ 2019 ｜ 摘要档 ｜ Gut microbiota–brain axis in depression: The role of neuroinflammation ｜ https://doi.org/10.1111/ejn.14631 ｜ 锚点：S0018
- `W3002136943` ｜ 2020 ｜ 全文档 ｜ Does food intake mediate the association between mindful eating and ch… ｜ https://doi.org/10.1017/s1368980019003732 ｜ 锚点：N0005、N0006、N0007、N0008、S0019、S0020
- `W3009679031` ｜ 2020 ｜ 全文档 ｜ Disturbance in human gut microbiota networks by parasites and its impl… ｜ https://doi.org/10.1038/s41598-020-60562-w ｜ 锚点：N0009、S0021、S0022
- `W3017160392` ｜ 2020 ｜ 摘要档 ｜ Probiotic Supplementation Improves Cognitive Function and Mood with Ch… ｜ https://doi.org/10.1093/gerona/glaa090 ｜ 锚点：S0023
- `W3033937336` ｜ 2020 ｜ 全文档 ｜ Altered Composition of Gut Microbiota in Depression: A Systematic Revi… ｜ https://doi.org/10.3389/fpsyt.2020.00541 ｜ 锚点：S0024、S0025
- `W3083403891` ｜ 2020 ｜ 全文档 ｜ Dietary fibre intake and its associations with depressive symptoms in… ｜ https://doi.org/10.1017/s0007114520003426 ｜ 锚点：N0010、N0011、N0012、N0013、N0014、S0026、S0027
- `W3096396220` ｜ 2020 ｜ 摘要档 ｜ PROVIT: Supplementary Probiotic Treatment and Vitamin B7 in Depression… ｜ https://doi.org/10.3390/nu12113422 ｜ 锚点：S0028
- `W3098109128` ｜ 2020 ｜ 全文档 ｜ A cross-sectional study of gastrointestinal symptoms, depressive sympt… ｜ https://doi.org/10.1186/s12888-020-02940-2 ｜ 锚点：S0029、S0030
- `W3119750767` ｜ 2020 ｜ 全文档 ｜ Altered gut microbiota due to daily intake of flavonoid-rich orange ju… ｜ https://doi.org/10.21203/rs.3.rs-19114/v1 ｜ 锚点：N0015、N0016、N0017、S0031、S0032
- `W3135461818` ｜ 2021 ｜ 全文档 ｜ Brain Neurotransmitter Modulation by Gut Microbiota in Anxiety and Dep… ｜ https://doi.org/10.3389/fcell.2021.649103 ｜ 锚点：S0033、S0034
- `W3136018806` ｜ 2021 ｜ 全文档 ｜ Buspirone alleviates anxiety, depression, and colitis; and modulates g… ｜ https://doi.org/10.1038/s41598-021-85681-w ｜ 锚点：S0035、S0036
- `W3182386283` ｜ 2021 ｜ 摘要档 ｜ Probiotics, Prebiotics and Postbiotics on Mitigation of Depression Sym… ｜ https://doi.org/10.3390/biom11071000 ｜ 锚点：S0037
- `W3200911177` ｜ 2021 ｜ 全文档 ｜ Mechanisms linking gut microbiota to depression ｜ https://doi.org/10.1192/j.eurpsy.2021.1962 ｜ 锚点：S0038、S0039
- `W3212097149` ｜ 2018 ｜ 全文档 ｜ Proteomic Profiling Reveals Microbiota-Driven Sensing Mechanisms of Gu… ｜ https://doi.org/10.1038/s41398-021-01689-w ｜ 锚点：S0040、S0041
- `W4200399725` ｜ 2021 ｜ 摘要档 ｜ The effect of interventions targeting gut microbiota on depressive sym… ｜ https://doi.org/10.9778/cmajo.20200283 ｜ 锚点：S0042
- `W4213156489` ｜ 2022 ｜ 全文档 ｜ Pro-inflammatory diet and depressive symptoms in the healthcare settin… ｜ https://doi.org/10.1186/s12888-022-03771-z ｜ 锚点：S0043、S0044
- `W4224309511` ｜ 2022 ｜ 摘要档 ｜ A Reciprocal Link Between Gut Microbiota, Inflammation and Depression:… ｜ https://doi.org/10.3389/fnins.2022.852506 ｜ 锚点：S0045
- `W4230029957` ｜ 2019 ｜ 全文档 ｜ Short-term probiotic augmentation in depression treatment: study proto… ｜ https://doi.org/10.21203/rs.2.11787/v1 ｜ 锚点：S0046、S0047
- `W4280555744` ｜ 2022 ｜ 全文档 ｜ The Microbiota–Gut–Brain Axis in Depression: The Potential Pathophysio… ｜ https://doi.org/10.3390/nu14102081 ｜ 锚点：S0048、S0049
- `W4296527701` ｜ 2022 ｜ 全文档 ｜ Tryptophan metabolites in depression: Modulation by gut microbiota ｜ https://doi.org/10.3389/fnbeh.2022.987697 ｜ 锚点：S0050、S0051
- `W4317435571` ｜ 2023 ｜ 摘要档 ｜ Gut-brain axis in depression: Crosstalk between neuroinflammation and… ｜ https://doi.org/10.36922/an.v1i3.272 ｜ 锚点：S0052
- `W4319294194` ｜ 2023 ｜ 全文档 ｜ Fermented dairy foods consumption and depressive symptoms: A meta-anal… ｜ https://doi.org/10.1371/journal.pone.0281346 ｜ 锚点：S0053、S0054
- `W4319295139` ｜ 2023 ｜ 全文档 ｜ The effect of synbiotic supplementation on hypothyroidism: A randomize… ｜ https://doi.org/10.1371/journal.pone.0277213 ｜ 锚点：S0055、S0056
- `W4323530183` ｜ 2022 ｜ 全文档 ｜ 叶松从肝脾论治溃疡性结肠炎经验 ｜ https://doi.org/10.37155/2661-4766-0405-28 ｜ 锚点：S0057、S0058
- `W4361985516` ｜ 2023 ｜ 全文档 ｜ Combined healthy lifestyles and risk of depressive symptoms: a cross-s… ｜ https://doi.org/10.21203/rs.3.rs-2752001/v1 ｜ 锚点：S0059、S0060
- `W4363672783` ｜ 2023 ｜ 全文档 ｜ Gut Microbiota in Anxiety and Depression: Unveiling the Relationships… ｜ https://doi.org/10.3390/ph16040565 ｜ 锚点：S0061、S0062
- `W4365515987` ｜ 2023 ｜ 全文档 ｜ The microbiota-gut-brain axis in stress and depression ｜ https://doi.org/10.3389/fnins.2023.1151478 ｜ 锚点：S0063、S0064
- `W4365516745` ｜ 2023 ｜ 全文档 ｜ Prebiotic and Probiotic Modulation of the Microbiota–Gut–Brain Axis in… ｜ https://doi.org/10.3390/nu15081880 ｜ 锚点：N0018、N0019、N0020、S0065、S0066
- `W4382630770` ｜ 2023 ｜ 全文档 ｜ Effect of prebiotics, probiotics, synbiotics on depression: results fr… ｜ https://doi.org/10.1186/s12888-023-04963-x ｜ 锚点：N0021、N0022、N0023、S0067、S0068
- `W4382631241` ｜ 2023 ｜ 摘要档 ｜ Microbiome and tryptophan metabolomics analysis in adolescent depressi… ｜ https://doi.org/10.1186/s40168-023-01589-9 ｜ 锚点：S0069
- `W4385552600` ｜ 2023 ｜ 全文档 ｜ Patterns of smartphone usage associated with depressive symptoms in nu… ｜ https://doi.org/10.3389/fpsyt.2023.1136126 ｜ 锚点：S0070、S0071
- `W4388952435` ｜ 2023 ｜ 摘要档 ｜ The regulatory role of gut microbiota in inflammation in depression an… ｜ https://doi.org/10.17116/jnevro202312311133 ｜ 锚点：S0072
- `W4390037728` ｜ 2023 ｜ 全文档 ｜ The relationship between sleep, gut microbiota, and metabolome in pati… ｜ https://doi.org/10.1371/journal.pone.0296047 ｜ 锚点：S0073、S0074
- `W4390813584` ｜ 2024 ｜ 全文档 ｜ Adjuvant administration of probiotic effects on sexual function in dep… ｜ https://doi.org/10.1186/s12888-023-05429-w ｜ 锚点：S0075、S0076
- `W4394576779` ｜ 2024 ｜ 全文档 ｜ Immunoregulatory role of the gut microbiota in inflammatory depression ｜ https://doi.org/10.1038/s41467-024-47273-w ｜ 锚点：N0024、N0025、N0026、N0027、N0028、N0029、N0030、S0077、S0078
- `W4399055080` ｜ 2024 ｜ 全文档 ｜ Human Gut Microbiota for Diagnosis and Treatment of Depression ｜ https://doi.org/10.3390/ijms25115782 ｜ 锚点：N0031、S0079、S0080
- `W4405533600` ｜ 2024 ｜ 摘要档 ｜ Disruption of the gut microbiota-inflammation-brain axis in unmedicate… ｜ https://doi.org/10.1038/s41398-024-03207-0 ｜ 锚点：S0081
- `W4407109087` ｜ 2025 ｜ 摘要档 ｜ The Link Between Gut Microbiota and Depression: Exploring the Correlat… ｜ https://doi.org/10.12775/jehs.2025.77.55276 ｜ 锚点：S0082
- `W4408392967` ｜ 2025 ｜ 摘要档 ｜ Gut microbiota: A bridge between depression and cardiovascular disease… ｜ https://doi.org/10.1016/j.microb.2025.100292 ｜ 锚点：S0083
- `W4409126177` ｜ 2025 ｜ 摘要档 ｜ Effects of Probiotics as Adjunctive Therapy to Fluoxetine on Depressio… ｜ https://doi.org/10.1002/fsn3.4698 ｜ 锚点：S0084
- `W4409870790` ｜ 2025 ｜ 全文档 ｜ Multi-omics approach identifies gut microbiota variations associated w… ｜ https://doi.org/10.1038/s41522-025-00707-9 ｜ 锚点：S0085、S0086
- `W4410005089` ｜ 2025 ｜ 全文档 ｜ Gut microbiota variations in depression and anxiety: a systematic revi… ｜ https://doi.org/10.1186/s12888-025-06871-8 ｜ 锚点：N0032、S0087、S0088
- `W4410324889` ｜ 2025 ｜ 全文档 ｜ Distribution Characteristics of Intestinal Microbiota in Patients with… ｜ https://doi.org/10.12677/acm.2025.1551388 ｜ 锚点：N0033、S0089、S0090
- `W4410527352` ｜ 2025 ｜ 全文档 ｜ Exploring the Effect and Mechanism of Chinese Traditional Exercises on… ｜ https://doi.org/10.12677/tcm.2025.145295 ｜ 锚点：S0091、S0092
- `W4410595720` ｜ 2025 ｜ 摘要档 ｜ Symptomatologic outcomes of gut microbiota modifiers (probiotics, preb… ｜ https://doi.org/10.1016/j.critrevonc.2025.104779 ｜ 锚点：S0093
- `W4411099240` ｜ 2025 ｜ 全文档 ｜ 呼吸道疾病高发期优化护理微信群的构建 ｜ https://doi.org/10.37155/2717-5650-0602-53 ｜ 锚点：S0094、S0095
- `W4411101964` ｜ 2025 ｜ 全文档 ｜ Professor Sun Yuanzheng’s Clinical Experience in Treating Perimenopaus… ｜ https://doi.org/10.12677/jcpm.2025.43345 ｜ 锚点：S0096、S0097
- `W4411687435` ｜ 2025 ｜ 摘要档 ｜ Plateau Environment, Gut Microbiota, and Depression: A Possible Concea… ｜ https://doi.org/10.3390/cimb47070487 ｜ 锚点：S0098
- `W4412621055` ｜ 2025 ｜ 摘要档 ｜ ORAL MICROBIOME AND DEPRESSION: EXPLORING THE LINK BETWEEN BUCCAL MICR… ｜ https://doi.org/10.56238/arev7n7-315 ｜ 锚点：S0099
- `W4412728174` ｜ 2025 ｜ 摘要档 ｜ Effects of Probiotic Supplementation on Depressive Symptoms, Sleep Qua… ｜ https://doi.org/10.3390/brainsci15070761 ｜ 锚点：S0100
- `W4413909249` ｜ 2016 ｜ 全文档 ｜ Effects of Jiangzhiligan Decoction on intestinal microbiota and enzyme… ｜ https://doi.org/10.3724/sp.j.1145.2015.11001 ｜ 锚点：S0101、S0102
- `W4413991844` ｜ 2025 ｜ 全文档 ｜ Mechanism of Microbiota-Gut-Brain in Perimenopausal Depression: An Inf… ｜ https://doi.org/10.1017/erm.2025.10011 ｜ 锚点：N0034、S0103、S0104
- `W4414000009` ｜ 2025 ｜ 摘要档 ｜ THE ROLE OF GUT MICROBIOTA IN THE PATHOGENESIS OF DEPRESSION - CURRENT… ｜ https://doi.org/10.31435/ijitss.3(47).2025.3592 ｜ 锚点：S0105
- `W4414863552` ｜ 2025 ｜ 摘要档 ｜ Clinical efficacy of fecal microbiota transplantation in alleviating d… ｜ https://doi.org/10.3389/fpsyt.2025.1656969 ｜ 锚点：S0106
- `W4415214655` ｜ 2025 ｜ 摘要档 ｜ Gut microbiota, nutrients, and depression ｜ https://doi.org/10.3389/fnut.2025.1581848 ｜ 锚点：S0107
- `W4415383846` ｜ 2025 ｜ 全文档 ｜ 鸡大肠杆菌病的诊断与抗菌药物治疗策略 ｜ https://doi.org/10.37155/2811-0617-0412-21 ｜ 锚点：S0108、S0109
- `W4415384166` ｜ 2025 ｜ 全文档 ｜ SSRIs联合益生菌治疗抑郁症患者的临床疗效分析 ｜ https://doi.org/10.37155/2661-4766-0706-9 ｜ 锚点：N0035、N0036、N0037、N0038、N0039、N0040、S0110、S0111
- `W4415412498` ｜ 2025 ｜ 全文档 ｜ Identification of sow infanticide-associated gut microbiota and explor… ｜ https://doi.org/10.1360/ssv-2025-0225 ｜ 锚点：S0112、S0113
- `W7117314075` ｜ 2025 ｜ 全文档 ｜ Polyphenol intake and depressive symptoms in young adults: evidence fr… ｜ https://doi.org/10.1017/s0007114525105886 ｜ 锚点：N0041、N0042、S0114、S0115
- `W7117385189` ｜ 2025 ｜ 全文档 ｜ 连翘及其相关方剂治疗急性化脓性扁桃体炎的研究进展 ｜ https://doi.org/10.65140/ebcm202502.11 ｜ 锚点：N0043、N0044、N0045、S0116、S0117
- `W7118700676` ｜ 2026 ｜ 全文档 ｜ Efficacy of probiotic intervention in unmedicated depression: a system… ｜ https://doi.org/10.3389/fpsyt.2025.1608238 ｜ 锚点：N0046、N0047、N0048、N0049、N0050、S0118、S0119
- `W7125912790` ｜ 2026 ｜ 全文档 ｜ Electroacupuncture improves depression with constipation by balancing… ｜ https://doi.org/10.3389/fmicb.2025.1680596 ｜ 锚点：N0051、N0052、N0053、N0054、N0055、N0056、N0057、N0058、S0120、S0121
- `W7126026947` ｜ 2026 ｜ 全文档 ｜ Efficacy effects of fecal microbiota transplantation on depressive sym… ｜ https://doi.org/10.3389/fpsyt.2025.1629290 ｜ 锚点：N0059、N0060、N0061、S0122、S0123
- `W7126059258` ｜ 2026 ｜ 摘要档 ｜ Diet and gut microbiota during depression and stress ｜ https://doi.org/10.1007/s44187-026-00846-8 ｜ 锚点：S0124
- `W7128812587` ｜ 2026 ｜ 全文档 ｜ Research progress and controversies in the treatment of functional con… ｜ https://doi.org/10.3389/fphar.2026.1735614 ｜ 锚点：N0062、N0063、N0064、S0125、S0126
- `W7128925992` ｜ 2026 ｜ 摘要档 ｜ The Role of Gut Microbiota-Targeted Interventions in the Treatment of… ｜ https://doi.org/10.12775/jehs.2026.88.67972 ｜ 锚点：S0127
- `W7130727902` ｜ 2026 ｜ 全文档 ｜ Research progresses on molecular mechanisms and analytical technologie… ｜ https://doi.org/10.1360/ssv-2025-0290 ｜ 锚点：N0065、N0066、N0067、N0068、S0128、S0129
- `W7133221719` ｜ 2026 ｜ 全文档 ｜ The role of gut microbiota in the pathogenesis of depression ｜ https://doi.org/10.54905/disssi.v30i168.e21ms3743 ｜ 锚点：S0130、S0131
- `W7134933782` ｜ 2026 ｜ 全文档 ｜ The Effect of Probiotics Supplementation on Mental Health Outcomes Amo… ｜ https://doi.org/10.21203/rs.3.rs-8788605/v1 ｜ 锚点：N0069、N0070、N0071、S0132、S0133
- `W7135603397` ｜ 2023 ｜ 摘要档 ｜ The role of the gut microbiota in depression and the mechanisms underl… ｜ — ｜ 锚点：S0134
- `W7156025971` ｜ 2026 ｜ 全文档 ｜ 肠道菌群与 2 型糖尿病的研究进展 ｜ https://doi.org/10.37155/2661-4766-0802-1 ｜ 锚点：S0135、S0136
- `W7160174795` ｜ 2026 ｜ 摘要档 ｜ Role of Gut Microbiota in Anxiety and Depression: A Microbiological an… ｜ https://doi.org/10.55041/ijcope.v2i5.040 ｜ 锚点：S0137
- `W7160209618` ｜ 2026 ｜ 摘要档 ｜ Gut Microbiota and Depression: Mechanistic Links Within the Gut–Brain… ｜ https://doi.org/10.35630/2026/16/iss.2.16 ｜ 锚点：S0138
- `W7161979883` ｜ 2026 ｜ 全文档 ｜ Association between heart disease, depressive symptoms, and digestive… ｜ https://doi.org/10.21203/rs.3.rs-9384117/v1 ｜ 锚点：S0139、S0140
- `W7162852078` ｜ 2026 ｜ 全文档 ｜ The Role of Gut Microbiota in the Development of Depression: A Review ｜ https://doi.org/10.54905/disssi.v30i171.e93ms3880 ｜ 锚点：S0141、S0142
- `W7164738107` ｜ 2026 ｜ 全文档 ｜ 中医药治疗脓毒症心肌病的研究进展 ｜ https://doi.org/10.65140/ebcm202602.23 ｜ 锚点：S0143、S0144
- `W7165690020` ｜ 2026 ｜ 全文档 ｜ Do probiotics modulate dietary intake? Pilot data from a randomized co… ｜ https://doi.org/10.1371/journal.pone.0350801 ｜ 锚点：S0145、S0146
- `W7165768318` ｜ 2026 ｜ 全文档 ｜ Research Progress on Urinary Biomarkers for Autism Spectrum Disorders ｜ https://doi.org/10.1360/ssv-2025-0325 ｜ 锚点：S0147、S0148
- `W7167829677` ｜ 2026 ｜ 全文档 ｜ Mechanisms of 5-hydroxytryptamine receptor-TRP channel interactions in… ｜ https://doi.org/10.3724/cbls.2026051 ｜ 锚点：S0149、S0150
- `W7172005554` ｜ 2026 ｜ 摘要档 ｜ Efficacy of Probiotic Supplementation with Lactobacillus and Bifidobac… ｜ https://doi.org/10.1192/j.eurpsy.2026.10605 ｜ 锚点：S0151
- `W7202387729` ｜ 2026 ｜ 全文档 ｜ The Latest Progress of Traditional Chinese Medicine in the Treatment o… ｜ https://doi.org/10.12677/tcm.2026.158419 ｜ 锚点：N0072、N0073、N0074、S0152、S0153
- `W7203602469` ｜ 2026 ｜ 全文档 ｜ Advances in the Study of Mechanisms Underlying the Role of Gut Microbi… ｜ https://doi.org/10.12677/acm.2026.1682895 ｜ 锚点：S0154、S0155
- `W7207547413` ｜ 2026 ｜ 全文档 ｜ 外泌体介导脑微环境重塑在卒中后情绪障碍中的作用机制研究进展 ｜ https://doi.org/10.65140/ebcm202603.28 ｜ 锚点：S0156、S0157
- `W7207560711` ｜ 2026 ｜ 全文档 ｜ 犀角地黄汤治疗脓毒症的研究进展 ｜ https://doi.org/10.65140/ebcm202603.25 ｜ 锚点：S0158、S0159
- `W7207582377` ｜ 2026 ｜ 全文档 ｜ 中医药干预急性脑梗死的现代研究进展及机制探析 ｜ https://doi.org/10.65140/ebcm202603.26 ｜ 锚点：S0160、S0161
- `W7211894618` ｜ 2026 ｜ 摘要档 ｜ ROLE OF GUT MICROBIOTA IN DEPRESSION: MOLECULAR INSIGHTS AND CLINICAL… ｜ https://doi.org/10.58532/nbennur3174c27 ｜ 锚点：S0162
- `W7217199306` ｜ 2024 ｜ 摘要档 ｜ Probiotics as adjuvant therapy with selective serotonin reuptake inhib… ｜ jamsa.amsa-international.org ｜ 锚点：S0163
- `W7220495710` ｜ 2025 ｜ 全文档 ｜ 从“肝主疏泄”探讨中医调节肠–肝轴干预炎症的作用机制 ｜ he01.tci-thaijo.org ｜ 锚点：N0075、N0076、N0077、S0164、S0165
- `W7220615057` ｜ 2025 ｜ 全文档 ｜ 中药对消化道病理的影响及研究进展 ｜ he01.tci-thaijo.org ｜ 锚点：N0078、N0079、N0080、S0166、S0167
- `W7222932929` ｜ 2026 ｜ 全文档 ｜ Mechanisms of Perimenopausal Emotional Disorders Based on the Brain-Gu… ｜ https://doi.org/10.12677/tcm.2026.1510580 ｜ 锚点：S0168、S0169
- `W7225862288` ｜ 2026 ｜ 摘要档 ｜ Research Advances in Modulation of Psychological Stress and Related An… ｜ https://doi.org/10.12301/spxb202500579 ｜ 锚点：S0170

## 六、成稿草稿格式
```json
{
 "rules": "2026-11-20c",
 "cell": "主题-无人机配送",
 "title": "……研究综述",
 "sections": [
  {
   "id": "S1",
   "sentences": [
    {
     "s": "正文句子。",
     "strength": "detail",
     "anchors": [
      "N0001",
      "S0007"
     ]
    }
   ]
  },
  {
   "id": "M1",
   "kind": "author",
   "title": "方法",
   "sentences": [
    {
     "s": "可复现的方法描述（不引锚点）。",
     "strength": "conclusion"
    }
   ]
  },
  {
   "id": "G1",
   "gaps": [
    "g1",
    "g5"
   ],
   "sentences": [
    {
     "s": "方法维度未见报告。",
     "strength": "conclusion",
     "anchors": [
      "S0002"
     ]
    }
   ]
  }
 ],
 "references": [
  "https://openalex.org/W7165837744"
 ]
}
```
- 违规码：`stale_contract` ｜ `section_missing` ｜ `section_empty` ｜ `no_evidence` ｜ `anchor_unknown` ｜ `detail_on_abstract` ｜ `work_not_in_pool` ｜ `reference_not_in_pool` ｜ `reference_uncited` ｜ `gap_not_stated` ｜ `bad_strength` ｜ `number_not_anchored` ｜ `section_under_cited` ｜ `forbidden_term`
- 正文句子的每个数字都必须能在所引锚点的字面串里读回（数字逐字回读由 verify 层复算）
- detail 档只能引 tier=fulltext 的锚点；摘要档锚点只支撑 conclusion 级转述
- 参考文献池外的文献不许出现；池里挂名却没被正文引用的条目要删掉
- 缺口节必须显式声明 must_state 的每条缺口，不许用措辞掩盖
- 未点名方法的文献不许在正文里被安上方法名（见 methods_not_named）

