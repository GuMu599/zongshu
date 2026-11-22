# 写作素材包（dossier）

- 主题：`主题-中学物理教材` ｜ 契约版本 `2026-11-20c` ｜ 锚点 113 条（论点句 112 ｜ 数值 1）｜ 文献池 80 篇
- 口径：全文判定 `2026-11-19b` ｜ 抽取规则 `2026-11-20a` ｜ 分析规则 `2026-11-20c`
- 方向：intent terms=textbook、physics、curriculum、nature of science、alignment、教材、教科书、中学物理、初中物理、物理教材 ｜ slots=数值、方法、数据与样本、对照与基准、局限与失败 ｜ avoid=教辅广告、与教材无关的教学法随笔（每篇最多取 2 条）

> 这一份就是写作要读的全部素材。每个句子只能引下面的锚点编号；锚点字面串是原文，改写措辞可以，**增删数字、加方法名、补页码都不行**。写完填 draft.json，跑 `python -m litreview dossier --check`。

## 一、分节与可用锚点

### `S1` 指标 energy（1 篇文献） ｜ 依据 `cluster:energy`
- 年份：2023 ｜ 中文侧数值 0 条
- 文献：`https://openalex.org/W4378908586`
- 规则：跨篇比较只在本簇内的同指标、同量纲之间做
- 规则：簇内只有 1 篇时写成个案，不写成『研究表明』
- S0039 ｜ W4378908586 ｜ 第4页 ｜ 细节论点（全文档档）｜ work focusing on scientific processes. Part B of the questionnaire (46 items) concerned ph…
- S0040 ｜ W4378908586 ｜ 第17页 ｜ 细节论点（全文档档）｜ IEA. TIMSS Advanced 2015. Trends in International Mathematics and Science Study. Teacher Q…
- N0001 ｜ W4378908586 ｜ 第12页 ｜ `energy=100`｜区间 0→100 ｜ T: Well, then you have said that it requires the same amount of energy from 0 degrees to 1…

### `B1` 摘要档文献（只能结论级转述） ｜ 依据 `tier:abstract`
- 文献：`https://openalex.org/W2433831049`、`https://openalex.org/W2588100863`、`https://openalex.org/W2588135681`、`https://openalex.org/W2589011235`、`https://openalex.org/W3100087510`、`https://openalex.org/W3165313626`、`https://openalex.org/W3166588561`、`https://openalex.org/W3170438561`、`https://openalex.org/W4206721639`、`https://openalex.org/W4229447108`、`https://openalex.org/W4232795308`、`https://openalex.org/W4284711373`、`https://openalex.org/W4295539483`、`https://openalex.org/W4304777460`、`https://openalex.org/W4352978461`、`https://openalex.org/W4376457516`、`https://openalex.org/W4380901235`、`https://openalex.org/W4386465538`、`https://openalex.org/W4386533037`、`https://openalex.org/W4388303075`、`https://openalex.org/W4389688484`、`https://openalex.org/W4391581182`、`https://openalex.org/W4392091443`、`https://openalex.org/W4393943827`、`https://openalex.org/W4402092966`、`https://openalex.org/W4403740192`、`https://openalex.org/W4404831825`、`https://openalex.org/W4405738961`、`https://openalex.org/W4410346526`、`https://openalex.org/W4411568250`、`https://openalex.org/W4412396301`、`https://openalex.org/W4415456103`、`https://openalex.org/W4416289744`、`https://openalex.org/W7123416125`、`https://openalex.org/W7126098119`、`https://openalex.org/W7139078569`、`https://openalex.org/W7164926587`、`https://openalex.org/W7167251295`、`https://openalex.org/W7172397670`、`https://openalex.org/W7203529230`、`https://openalex.org/W7203571994`、`https://openalex.org/W7217554311`、`https://openalex.org/W7218179941`、`https://openalex.org/W7220194927`、`https://openalex.org/W7220453612`、`https://openalex.org/W7220792158`、`https://openalex.org/W7223181958`、`https://openalex.org/W7223680111`
- 规则：摘要档锚点只支撑结论级转述，写页码或数值细节即违规
- 规则：综述与建模类文献只用于交代研究版图，不当作本主题的实验证据
- S0001 ｜ W2433831049 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study assessed the (i) ways in which, and extent to which, several aspects of nature…
- S0002 ｜ W2588100863 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Purpose of this work is to determine the physics teacher candidates’ views on Physics 11 t…
- S0003 ｜ W2588135681 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The study aimed at unit-based determining the physics teacher candidates’ views on Physics…
- S0004 ｜ W2589011235 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study aims to investigate the 10th and 11th grade Physics textbooks in accordance wit…
- S0011 ｜ W3100087510 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study was conducted to identify the degree to which the objectives of higher secondar…
- S0012 ｜ W3165313626 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Nature of science (NOS) is a vital component of scientific literacy that refers to the sci…
- S0013 ｜ W3166588561 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study applied the Porter’s alignment model to construct a localized two-dimensional f…
- S0014 ｜ W3170438561 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Formal understanding of the nature of science (NOS) has been considered to be a major cont…
- S0015 ｜ W4206721639 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The article describes the analysis of the Italian physics curriculum documents in terms of…
- S0016 ｜ W4229447108 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ If the concepts used in curriculum, textbooks, classroom teaching, and assessment are not…
- S0021 ｜ W4232795308 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This chapter focuses on text that examined representations of nature of science (NOS) in h…
- S0032 ｜ W4284711373 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Education is considered to be one of the key tools for addressing sustainable environmenta…
- S0033 ｜ W4295539483 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study investigates the alignment between curriculum standards and textbooks, based on…
- S0034 ｜ W4304777460 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Guided by the analytical framework in the current literature, whereby ten nature of scienc…
- S0037 ｜ W4352978461 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Although textbooks play important roles in shaping implemented physics curricula, there is…
- S0038 ｜ W4376457516 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Learning science including physics cannot be separated from the nature of science or Natur…
- S0041 ｜ W4380901235 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study provides insights into Moroccan Life and Earth Science teachers’ perspectives o…
- S0042 ｜ W4386465538 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The field of artificial intelligence (AI) is permeating education worldwide, reflecting so…
- S0043 ｜ W4386533037 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study aims to reveal characteristics of critical thinking and cognitive elements in H…
- S0044 ｜ W4388303075 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Over the past two decades, the goal of supporting students and teachers in developing view…
- S0045 ｜ W4389688484 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Issues related to the quality of textbooks are often a topic of discussion in science. How…
- S0048 ｜ W4391581182 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Alignment analysis refers to the degree of alignment between the content or objectives of…
- S0049 ｜ W4392091443 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Textbooks are the learning and assessment materials developed on the curriculum. It provid…
- S0050 ｜ W4393943827 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The study analyzed two grade X physics textbooks published by Erlangga and Yudhistira. The…
- S0053 ｜ W4402092966 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Similar things have also been done to support the implementation of the previous curriculu…
- S0054 ｜ W4403740192 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Socioscientific issues (SSI) provide an essential framework for understanding and managing…
- S0055 ｜ W4404831825 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Education is considered to be one of the key tools for addressing sustainable environmenta…
- S0056 ｜ W4405738961 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study aimed to determine how well a physics textbook aligns with the curriculum -the…
- S0061 ｜ W4410346526 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The study presents an analysis of two Malaysian Physics textbooks used in all government s…
- S0062 ｜ W4411568250 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study aimed to investigate the alignment between National Curriculum for English Lang…
- S0063 ｜ W4412396301 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study offers a comprehensive evaluation of two English language textbooks, Way to Go…
- S0064 ｜ W4415456103 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ With the introduction of the Merdeka Curriculum in the Indonesian educational system, new…
- S0069 ｜ W4416289744 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This article examines the extent to which mathematics textbooks align with modern curricul…
- S0074 ｜ W7123416125 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Understanding the Nature of Science (NoS) is widely acknowledged as a fundamental componen…
- S0079 ｜ W7126098119 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The 2024 People’s Education Press seventh-grade mathematics textbook and the Mathematics C…
- S0082 ｜ W7139078569 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The effectiveness of Information Technology (IT) education at the Middle Basic level depen…
- S0085 ｜ W7164926587 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The alignment between textbooks and the national curriculum is essential for maintaining c…
- S0088 ｜ W7167251295 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study selects the exercises in the 2024 People's Education Edition of the seventh-gra…
- S0093 ｜ W7172397670 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Curriculum reform efforts often face obstacles in classrooms within education systems that…
- S0094 ｜ W7203529230 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The purpose of Pakistan's National Curriculum (NCP, 2022-23) is to move school science edu…
- S0095 ｜ W7203571994 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ In this research, the alignment between the NCP 2022-23 Mathematics curriculum and the Gra…
- S0100 ｜ W7217554311 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study find out the alignment of the Grade 7 Geography (Punjab Textbook Board, 2022 ed…
- S0101 ｜ W7218179941 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ It is an alignment study between Single National Curriculum (SNC) and textbook of general…
- S0102 ｜ W7220194927 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study investigates how end-of-unit exercises in the 2025 Grade 11 English textbook pr…
- S0103 ｜ W7220453612 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Analysing the textbook is necessary to ensure its alignment with the goals that are promot…
- S0104 ｜ W7220792158 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The purpose of this research was to analyse the alignment of the Single National Curriculu…
- S0105 ｜ W7223181958 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study examines the perceived suitability and pedagogical value of prescribed literary…
- S0108 ｜ W7223680111 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study examined the learning and assessment components in the ninth-grade physics text…

### `Z1` 中文侧证据 ｜ 依据 `language`
- 文献：`https://openalex.org/W3045754451`、`https://openalex.org/W4229611622`、`https://openalex.org/W4230396088`、`https://openalex.org/W4235062901`、`https://openalex.org/W4238006018`、`https://openalex.org/W4238122773`、`https://openalex.org/W4244383926`、`https://openalex.org/W4250268027`、`https://openalex.org/W4390129650`、`https://openalex.org/W4409863155`、`https://openalex.org/W4415490884`、`https://openalex.org/W4415536183`、`https://openalex.org/W4416760909`、`https://openalex.org/W4416761199`、`https://openalex.org/W7125100918`、`https://openalex.org/W7125209740`、`https://openalex.org/W7162503959`、`https://openalex.org/W7171357077`、`https://openalex.org/W7171864248`、`https://openalex.org/W7215907407`、`https://openalex.org/W7216406915`、`https://openalex.org/W7223674320`、`https://openalex.org/W7225386634`、`https://openalex.org/W7225434272`
- 规则：中文侧条数少就显式说明，不拿英文结论冒充中文文献结论
- S0009 ｜ W3045754451 ｜ 第2页 ｜ 细节论点（全文档档）｜ 张新丽(1979--),女,汉族,山东邹平 人,博士研究生,副教授,研究方向:非线 性动力系统。
- S0010 ｜ W3045754451 ｜ 第2页 ｜ 细节论点（全文档档）｜ 考[D].华中科技大学,2014.
- S0017 ｜ W4229611622 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 理解,使初中物理教学的品质得以改善,为系统开展物理知识的学习,奠定坚实的基础。
- S0018 ｜ W4229611622 ｜ 第1页 ｜ 细节论点（全文档档）｜ 础必做题及开放性的选做题两部分。基础必做题分值应设定在60~80 分,
- S0019 ｜ W4230396088 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 提出的课程理念:提高生物科学素养;面向全体学生;倡导探究性学习;
- S0020 ｜ W4230396088 ｜ 第1页 ｜ 细节论点（全文档档）｜ 第3 卷◆第4 期◆版本 1.0◆2020 年
- S0022 ｜ W4235062901 ｜ 第1页 ｜ 细节论点（全文档档）｜ 2.1认知水平维度分析 利用表1的分析框架对教材习题的问题任务认知水平进行编码、统计 和处理,得到其认知水平分布比重图(如图2所示)。
- S0023 ｜ W4235062901 ｜ 第1页 ｜ 细节论点（全文档档）｜ 本文选取人民教育出版社2012版《化学》(九年级上下册)教科书作为 研究对象,本版教材共12个单元,每单元下设有不同课题。每课题后设有 “练习与应用”以及“单元小结”练习题,由于“…
- S0024 ｜ W4238006018 ｜ 第1页 ｜ 结论级转述（全文档档）｜ [摘 要] 初中物理学科是一门实践性较强的学科,书本中涉及的很多知识都需要学生和教师共同进行实践,这对于学生深化对课堂知识的吸收 和掌握也尤为重要。但是在当前教育工作的发展背景下,…
- S0025 ｜ W4238006018 ｜ 第2页 ｜ 细节论点（全文档档）｜ 外·教师版(中等教育),2019,38(6):80-81.
- S0026 ｜ W4238122773 ｜ 第1页 ｜ 细节论点（全文档档）｜ 员进行实验操作,步骤如下:(1)测直径:用螺旋测微器在导线的3 个不
- S0027 ｜ W4238122773 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 点的学习,深入了解并掌握相关概念、电路的连接方法和电流表的使用;
- S0028 ｜ W4244383926 ｜ 第1页 ｜ 细节论点（全文档档）｜ [摘 要] 在新课改的时代浪潮中,我国教学方法正在不断创新,如何加强情景教学模式在教学中的应用,是现代初中生物课堂的改革方向。 本文从多方面角度,探讨了初中生物教学中的情景教学模式…
- S0029 ｜ W4244383926 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 例如,在进行初中鲁科版生物教材《生物圈中的微生物》这一课时, 教师可以先提出问题:什么是微生物?生活中有哪些微生物?当问题提 出后,要给学生一定的思考时间。学生会通过自己的生活经验…
- S0030 ｜ W4250268027 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 中学生动手能力不足的问题,提高实验成功率和物理知识的教学效率。
- S0031 ｜ W4250268027 ｜ 第1页 ｜ 细节论点（全文档档）｜ 学习物理知识,最终达到提升高中物理教学效率和教学质量的目的。 [关键词] 高中物理教学;实验教学;作用与研究 中图分类号:G633.7 文献标识码:A
- S0046 ｜ W4390129650 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 生拓展物理架构,打下坚实物理基础的有效举措,高中物理教师们应重视体验式教学的应用。本文将以体验式教学在 高中物理教学中的几点具体应用,来详细阐述这一观点。
- S0047 ｜ W4390129650 ｜ 第1页 ｜ 细节论点（全文档档）｜ 银川市第二中学宁夏银川750000 摘要:所谓体验就是通过亲身经历来加深自身对某种事物的认知和记忆,体验式教学主张通过在高中物理课堂
- S0059 ｜ W4409863155 ｜ 第2页 ｜ 细节论点（全文档档）｜ 3.3 提升实践能力 物理开放性实验给予中学生充分的动手操作机会。学 生不再局限于按部就班地遵循固定步骤,而是需要自主选 择器材、搭建装置、进行操作。在这个过程中,他们能熟 练掌握…
- S0060 ｜ W4409863155 ｜ 第4页 ｜ 细节论点（全文档档）｜ 课程教材专项研究课题成果(GSJC-Z2024012);陇东学院 2023 年教育教学改革研究项目(JG-06,JG-04)。
- S0065 ｜ W4415490884 ｜ 第2页 ｜ 结论级转述（全文档档）｜ 各要素既具有相对独立性(如教师的个性化教学风 格、学生的多元发展需求),又通过教学活动、管 理流程、资源配置等形成动态关联。例如,课程改 革的推进需要教师培训、教材更新、评价体系调…
- S0066 ｜ W4415490884 ｜ 第5页 ｜ 细节论点（全文档档）｜ 项目(项目编号:XSP25YBZ178)的阶段性成果。
- S0067 ｜ W4415536183 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 摘要:本文旨在探讨如何通过融合竞赛物理元素,优化中学物理教学策略,以提高学生的物理学习兴趣、实践能 力和创新思维。文章首先分析了当前中学物理教学的现状和挑战,然后提出了融合竞赛物理…
- S0068 ｜ W4415536183 ｜ 第2页 ｜ 细节论点（全文档档）｜ 2.2 开展实验研究 实验探究是中学物理教学的重要组成部分。通过 引导学生参与实验设计和实验操作,可以培养学生的 实践能力和创新思维。在实验探究过程中,学生可以 亲自动手、观察现象…
- S0070 ｜ W4416760909 ｜ 第1页 ｜ 细节论点（全文档档）｜ 天津市第六十三中学Ǔ天津Ǔ300100 摘Ȟ要:在信息化时代背景下,信息技术的飞速发展正深刻改变着各行各业,教育领域也不例外。初中物理教学 作为培养学生科学素养的重要环节,积极引入…
- S0071 ｜ W4416760909 ｜ 第2页 ｜ 结论级转述（全文档档）｜ 行初中物理教材的章节设置、知识点分布相适应,能够 辅助教材内容的讲解与拓展。
- S0072 ｜ W4416761199 ｜ 第1页 ｜ 细节论点（全文档档）｜ 文昌市华侨中学Ǔ海南Ǔ文昌Ǔ571321 摘Ȟ要:本文旨在深入剖析初中生物教学中学生阅读理解能力培养的重要性与现状,并在此基础上,系统性地探 讨一系列行之有效的提升策略。通过细化分…
- S0073 ｜ W4416761199 ｜ 第3页 ｜ 结论级转述（全文档档）｜ 综上所述,强化初中生物教学中学生阅读理解能力 的方法多种多样,但核心在于细化分析教材内容、优化 教学方法、强化实践应用以及构建多元化评价体系。教 师应根据学生的实际情况与教学需求,…
- S0075 ｜ W7125100918 ｜ 第2页 ｜ 细节论点（全文档档）｜ 健康等前沿成果进入教材滞后4~6 年;
- S0076 ｜ W7125100918 ｜ 第3页 ｜ 细节论点（全文档档）｜ 5.2 量化结果 知识维度:开展教学改革以来三年,学 生期末卷面平均82.5 分,较2019 级提升 5.2 分。能力维度:三年级课程设计作品优 良率79.4%,同比提升4.3%。…
- S0077 ｜ W7125209740 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 选择这四个城市作为研究对象,主要基 于以下思考:其一,这四个城市是经济最发 达、教育资源最丰富的地区,在教育创新方 面具有先行先试的政策优势;其二,四地拥 有众多科技企业和高校资源…
- S0078 ｜ W7125209740 ｜ 第2页 ｜ 细节论点（全文档档）｜ 教材资源缺乏、教学缺乏规范等困难[7,8]。
- S0083 ｜ W7162503959 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 据学生的学习进度和特点提供定制化的教学内容和辅导 方案,激发学生的学习兴趣和潜力。在交通领域,自动 驾驶技术通过传感器和AI算法实现车辆的自主驾驶,有 望减少交通事故,提高交通效率…
- S0084 ｜ W7162503959 ｜ 第2页 ｜ 细节论点（全文档档）｜ 3AI 技术在中职物理教学中的运用效果分析 3.1 学生学习效果的提升 AI技术在中职物理教学中的应用,有效提升了学 生的学习效果,主要体现在以下五个方面:(1)知识 理解更透…
- S0089 ｜ W7171357077 ｜ 第4页 ｜ 结论级转述（全文档档）｜ 针对教师AI融合教学设计能力不足的这一问 题,学校应设立专项技能培训课程。培训重点围绕 正确使用AI指令设计课前预习题目、优化教学课 件、解读学生学情数据等实操内容展开。同时,学…
- S0090 ｜ W7171357077 ｜ 第5页 ｜ 细节论点（全文档档）｜ 的影响研究--以初中数学为例[D].华中师范大学, 2024.
- S0091 ｜ W7171864248 ｜ 第3页 ｜ 细节论点（全文档档）｜ 任务2:小组自主规划实验方案,独立完成实操探究 确定核心探究问题后,教师引导学生调动已学生物学 科基础理论:生物性状由遗传物质与环境共同作用,遗传 物质起主导作用;耐寒性作为冬小麦…
- S0092 ｜ W7171864248 ｜ 第4页 ｜ 细节论点（全文档档）｜ 第一,长周期探究项目实施周期长与常规课时有限的 矛盾突出。冬小麦完整种植观测周期覆盖秋、冬、春三个 季节,持续近8 个月,大量野外观测、实验室实验无法在 固定45min 正课时间内…
- S0096 ｜ W7215907407 ｜ 第1页 ｜ 结论级转述（全文档档）｜ [摘要]信息化教育的时代背景给初中物理课堂教学带来了新的技术支持以及教学方式的选择。探究性教学注重学生的主体地位 以及独立思考,可以很好地提高课堂的活跃程度以及学生的学习效率。本文…
- S0097 ｜ W7215907407 ｜ 第3页 ｜ 细节论点（全文档档）｜ 理科爱好者,2025(3):122-124. 作者简介:谢奇峰(1977.1—),性别:男,民族:汉族, 广东省江门市人,学历:本科,单位:江门市新会葵城中 学,职位:教导处主任,…
- S0099 ｜ W7216406915 ｜ 第3页 ｜ 结论级转述（全文档档）｜ 在教学手段和方法的创新工作中,不能仅仅依靠教材进行,还需对外部资源进行充分利用,让其效果达到最大化。
- S0106 ｜ W7223674320 ｜ 第3页 ｜ 细节论点（全文档档）｜ 的《加强中小学科技教育十条措施》更细一些,师 资怎么建、素养怎么评、家校社怎么协同,都有涉 及。关键是政府不能管得太细,手伸到每一堂课怎 么上,那就偏了。 学校是主角,得主动往外走…
- S0107 ｜ W7223674320 ｜ 第6页 ｜ 细节论点（全文档档）｜ 教育的意见:教基〔2025〕7号[EB/OL].北京:教育部, 2025.
- S0109 ｜ W7225386634 ｜ 第1页 ｜ 细节论点（全文档档）｜ 子书AI 智能服务体系创新与应用研究》,项目批准号:GJJ2404610
- S0110 ｜ W7225386634 ｜ 第2页 ｜ 结论级转述（全文档档）｜ 国外研究侧重人工智能技术在高校图书 馆的场景落地与校企协同资源共享机制建 设。国外高校普遍依托人工智能、大数据技 术搭建图书馆智慧服务平台,实现学术资源 智能推送、科研数据整合、个…
- S0111 ｜ W7225434272 ｜ 第2页 ｜ 细节论点（全文档档）｜ 中1 号解读任务单,最后依据数据提出猜想;
- S0112 ｜ W7225434272 ｜ 第4页 ｜ 细节论点（全文档档）｜ 课程·教材·教法,2024(11).

### `G1` 局限与证据缺口 ｜ 依据 `gaps`
- 必须声明的缺口编号：`g2`、`g3`、`g4`、`g5`、`g6`、`g9`、`g10`、`g11`、`g12`、`g13`、`g14`、`g15`、`g16`、`g17`、`g18`
- 规则：这一节不许省略、不许留空；没证据的维度写『未见报告』，孤证写成个案
- 规则：draft 里必须用 `gaps` 字段逐条对上编号
- 本节没有可用锚点（那就只能写『没有可核验证据』）。

## 二、可比性（分析层已判，不许自己放宽）
- 主题簇按指标组合归（1 个）；意图词命中率见下，不够格分节的已进禁令表。
- 切面命中率（分母：1 篇有数值记录的文献）：`physics`背景词 100%、`alignment`未命中 0%、`curriculum`未命中 0%、`nature of science`未命中 0%、`textbook`未命中 0%、`中学物理`未命中 0%、`初中物理`未命中 0%、`教材`未命中 0%、`教科书`未命中 0%、`物理教材`未命中 0%
- 没有满足可比条件的跨篇分歧（可比条件：同指标 + 同量纲 + 不同文献）。

## 三、缺口（逐条声明，编号要对上 draft 的 gaps 字段）
- `g1` ｜ 槽位 ｜ `number`：有 1 处证据 ｜ 补法：—
- `g2`（必须声明） ｜ 槽位 ｜ `method`：0 处证据（成稿只能写成『未见报告』） ｜ 补法：扩大 --limit / 换检索式，或在正文里显式承认这个维度缺数据
- `g3`（必须声明） ｜ 槽位 ｜ `dataset`：0 处证据（成稿只能写成『未见报告』） ｜ 补法：扩大 --limit / 换检索式，或在正文里显式承认这个维度缺数据
- `g4`（必须声明） ｜ 槽位 ｜ `baseline`：0 处证据（成稿只能写成『未见报告』） ｜ 补法：扩大 --limit / 换检索式，或在正文里显式承认这个维度缺数据
- `g5`（必须声明） ｜ 槽位 ｜ `limitation`：0 处证据（成稿只能写成『未见报告』） ｜ 补法：扩大 --limit / 换检索式，或在正文里显式承认这个维度缺数据
- `g6`（必须声明） ｜ 孤证 ｜ 指标 `energy` 只有 1 篇全文数值支撑（https://openalex.org/W4378908586 第 12 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g7` ｜ 切面 ｜ 检索意图里 9 个词在 1 篇有数值记录的文献（标题+片段）里一次都没出现：alignment、curriculum、nature of science、textbook、中学物理、初中物理、教材、教科书、物理教材 ｜ 补法：这些词只存在于检索式而不存在于证据句；成稿不要按它们分节
- `g8` ｜ 切面 ｜ 1 个意图词在 1 篇有数值记录的文献里命中率≥60%，只能当背景词：physics ｜ 补法：分面改用指标组合簇，别用这些词
- `g9`（必须声明） ｜ 方法 ｜ 1/1 条记录没有论文点名的方法名，方法×指标只能按文献列 ｜ 补法：要写方法对照就得回全文点名方法的句子，或降档为『未点名方法』
- `g10`（必须声明） ｜ 语言 ｜ 中文侧数值记录 0/1 条 ｜ 补法：中文全文多为首页摘要+标题串，需更多中文全文或降档为摘要级表述
- `g11`（必须声明） ｜ 时间 ｜ 2015 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果
- `g12`（必须声明） ｜ 时间 ｜ 2016 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果
- `g13`（必须声明） ｜ 时间 ｜ 2017 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果
- `g14`（必须声明） ｜ 时间 ｜ 2018 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果
- `g15`（必须声明） ｜ 时间 ｜ 2019 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果
- `g16`（必须声明） ｜ 时间 ｜ 2020 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果
- `g17`（必须声明） ｜ 时间 ｜ 2021 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果
- `g18`（必须声明） ｜ 时间 ｜ 2022 年没有任何全文数值记录（检索窗口 since=2015） ｜ 补法：按年切检索式，或承认这一年没有可核验的量化结果

## 四、禁用表述
- `教科书` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g7） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `物理教材` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g7） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `「W4378908586」当作方法名` ｜ 原因：该文献全文没点名方法，W4378908586 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- 以下文献全文没有点名方法，正文不许给它安方法名：`W4378908586`

## 五、参考文献池
- 池外的文献不许出现在正文；`metadata` 档只能出现在这一节。作者/期刊字段不在检索切片里，交付导出时按 GB/T 7714 另取（见 T10）。
- `W2433831049` ｜ 2016 ｜ 摘要档 ｜ A longitudinal analysis of the extent and manner of representations of… ｜ https://doi.org/10.1002/tea.21339 ｜ 锚点：S0001
- `W2588100863` ｜ 2017 ｜ 摘要档 ｜ Investigation with respect to content and general properties of physic… ｜ https://doi.org/10.1063/1.4976431 ｜ 锚点：S0002
- `W2588135681` ｜ 2017 ｜ 摘要档 ｜ Examination in terms of content of physics 9 textbook suitable to the… ｜ https://doi.org/10.1063/1.4976430 ｜ 锚点：S0003
- `W2589011235` ｜ 2017 ｜ 摘要档 ｜ Analysis of physics textbooks for 10th and 11th grades in accordance w… ｜ https://doi.org/10.1063/1.4976427 ｜ 锚点：S0004
- `W3001464308` ｜ 2020 ｜ 全文档 ｜ Eliciting students’ understanding of nature of science with text-based… ｜ https://doi.org/10.1080/09500693.2020.1714094 ｜ 锚点：S0005、S0006
- `W3039486931` ｜ 2020 ｜ 全文档 ｜ Representations of Nature of Science in New Korean Science Textbooks:… ｜ https://doi.org/10.1007/978-981-15-5155-0_2 ｜ 锚点：S0007、S0008
- `W3045754451` ｜ 2020 ｜ 全文档 ｜ 工科研究生《数学物理方程》案例教学研究 ｜ https://doi.org/10.32629/er.v3i7.2977 ｜ 锚点：S0009、S0010
- `W3100087510` ｜ 2020 ｜ 摘要档 ｜ Analysis of Alignment between National Curriculum of Education and Tex… ｜ https://doi.org/10.47067/reads.v6i3.256 ｜ 锚点：S0011
- `W3165313626` ｜ 2021 ｜ 摘要档 ｜ Representations of Nature of Science in High School Physics Textbooks ｜ https://doi.org/10.15294/jpfi.v17i1.24805 ｜ 锚点：S0012
- `W3166588561` ｜ 2021 ｜ 摘要档 ｜ THE ALIGNMENT BETWEEN THIRD-GRADE PRIMARY SCHOOL SCIENCE TEXTBOOKS AND… ｜ https://doi.org/10.33225/jbse/21.20.507 ｜ 锚点：S0013
- `W3170438561` ｜ 2021 ｜ 摘要档 ｜ Comparison of nature of science representations in five Chinese high s… ｜ https://doi.org/10.1080/09500693.2021.1933647 ｜ 锚点：S0014
- `W4206721639` ｜ 2021 ｜ 摘要档 ｜ Mapping the nature of science in the Italian physics curriculum: from… ｜ https://doi.org/10.1080/09500693.2021.2017061 ｜ 锚点：S0015
- `W4229447108` ｜ 2022 ｜ 摘要档 ｜ ALIGNMENT OF CONCEPTS OF MEIOSIS AMONG CURRICULUM, TEXTBOOKS, CLASSROO… ｜ https://doi.org/10.33225/jbse/22.21.232 ｜ 锚点：S0016
- `W4229611622` ｜ 2020 ｜ 全文档 ｜ 初中物理教学中应用分层教学策略探究 ｜ https://doi.org/10.32629/jief.v2i10.2296 ｜ 锚点：S0017、S0018
- `W4230396088` ｜ 2020 ｜ 全文档 ｜ 高中生物教学中的任务教学法应用分析 ｜ https://doi.org/10.32629/er.v3i4.2668 ｜ 锚点：S0019、S0020
- `W4232795308` ｜ 2017 ｜ 摘要档 ｜ A Longitudinal Analysis of the Extent and Manner of Representations of… ｜ https://doi.org/10.4324/9781315650524-2 ｜ 锚点：S0021
- `W4235062901` ｜ 2019 ｜ 全文档 ｜ 科学素养视域下初中化学教材习题分析框架的研究 ｜ https://doi.org/10.32629/er.v2i12.2241 ｜ 锚点：S0022、S0023
- `W4238006018` ｜ 2020 ｜ 全文档 ｜ 利用综合实践活动拓展初中物理实验教学 ｜ https://doi.org/10.32629/er.v3i5.2719 ｜ 锚点：S0024、S0025
- `W4238122773` ｜ 2020 ｜ 全文档 ｜ 高中物理教学中常见电学实验问题分析 ｜ https://doi.org/10.32629/jief.v2i5.1361 ｜ 锚点：S0026、S0027
- `W4244383926` ｜ 2020 ｜ 全文档 ｜ 初中生物教学中的情景教学分析 ｜ https://doi.org/10.32629/jief.v2i8.2122 ｜ 锚点：S0028、S0029
- `W4250268027` ｜ 2020 ｜ 全文档 ｜ 实验在高中物理教学中的作用分析与解读 ｜ https://doi.org/10.32629/jief.v2i11.2409 ｜ 锚点：S0030、S0031
- `W4284711373` ｜ 2022 ｜ 摘要档 ｜ Alignment of the Environmental Science Textbooks, Examinations,and Cur… ｜ https://doi.org/10.36681/tused.2022.93 ｜ 锚点：S0032
- `W4295539483` ｜ 2022 ｜ 摘要档 ｜ Alignment between biology curriculum standards and five textbook editi… ｜ https://doi.org/10.1080/09500693.2022.2119621 ｜ 锚点：S0033
- `W4304777460` ｜ 2022 ｜ 摘要档 ｜ Representation of Nature of Science in Physics Textbooks of Cycle 4 Fu… ｜ https://doi.org/10.12973/eu-jer.11.4.2487 ｜ 锚点：S0034
- `W4318485509` ｜ 2023 ｜ 全文档 ｜ Changing the Narratives of Physics-Learning in Secondary Schools: The… ｜ https://doi.org/10.3390/educsci13020146 ｜ 锚点：S0035、S0036
- `W4352978461` ｜ 2023 ｜ 摘要档 ｜ Textbook and Curriculum Alignment ｜ https://doi.org/10.1063/9780735425514_015 ｜ 锚点：S0037
- `W4376457516` ｜ 2022 ｜ 摘要档 ｜ Representation of Nature of Science (NoS) in Indonesian Physics Textbo… ｜ https://doi.org/10.31980/ripe.v1i1.23 ｜ 锚点：S0038
- `W4378908586` ｜ 2023 ｜ 全文档 ｜ On Mathematics and Physics Teaching in Upper-Secondary School ｜ https://doi.org/10.3390/educsci13060564 ｜ 锚点：N0001、S0039、S0040
- `W4380901235` ｜ 2023 ｜ 摘要档 ｜ INVESTIGATING MOROCCAN TEACHERS’ PERSPECTIVES ON THE ALIGNMENT BETWEEN… ｜ https://doi.org/10.35741/issn.0258-2724.58.3.47 ｜ 锚点：S0041
- `W4386465538` ｜ 2023 ｜ 摘要档 ｜ Analyzing the Alignment between AI Curriculum and AI Textbooks through… ｜ https://doi.org/10.3390/app131810011 ｜ 锚点：S0042
- `W4386533037` ｜ 2023 ｜ 摘要档 ｜ Content analysis of the independent curriculum physics science textboo… ｜ https://doi.org/10.21067/mpej.v7i2.8293 ｜ 锚点：S0043
- `W4388303075` ｜ 2023 ｜ 摘要档 ｜ Nature of Science: A Comparative Analysis of the High School Physics T… ｜ https://doi.org/10.26803/ijlter.22.10.7 ｜ 锚点：S0044
- `W4389688484` ｜ 2023 ｜ 摘要档 ｜ Analysis of Grade X Physics Textbooks on the Basic Measurement Materia… ｜ https://doi.org/10.20527/jvk.v38i2.17137 ｜ 锚点：S0045
- `W4390129650` ｜ 2023 ｜ 全文档 ｜ 体验式教学在高中物理教学中的应用分析 ｜ https://doi.org/10.37155/2717-5561-0404-1 ｜ 锚点：S0046、S0047
- `W4391581182` ｜ 2024 ｜ 摘要档 ｜ Attitudes of Higher Secondary Learners Relating to the Physics Curricu… ｜ https://doi.org/10.47857/irjms.2024.v05i01.0258 ｜ 锚点：S0048
- `W4392091443` ｜ 2023 ｜ 摘要档 ｜ An In-depth Analysis of Assessment Design: Alignment between Baluchist… ｜ https://doi.org/10.52131/pjhss.2023.1104.0705 ｜ 锚点：S0049
- `W4393943827` ｜ 2024 ｜ 摘要档 ｜ Analysis of Physics Textbooks Used in Senior High School for Insertion… ｜ https://doi.org/10.18502/kss.v9i8.15639 ｜ 锚点：S0050
- `W4396915488` ｜ 2024 ｜ 全文档 ｜ Nature of science and domain-specificity: investigating the coverage o… ｜ https://doi.org/10.1080/09500693.2024.2348822 ｜ 锚点：S0051、S0052
- `W4402092966` ｜ 2024 ｜ 摘要档 ｜ ANALYSIS OF THE QUALITY OF PHYSICS TEXTBOOKS IN THE 2013 CURRICULUM AN… ｜ https://doi.org/10.59052/edufisika.v9i2.36876 ｜ 锚点：S0053
- `W4403740192` ｜ 2024 ｜ 摘要档 ｜ Comparative Evaluation of Socioscientific Issues in Secondary Physics… ｜ https://doi.org/10.30900/kafkasegt.1469478 ｜ 锚点：S0054
- `W4404831825` ｜ 2022 ｜ 摘要档 ｜ Alignment of the Environmental Science Textbooks, Examinations and Cur… ｜ https://doi.org/10.36681/tused.2022.109 ｜ 锚点：S0055
- `W4405738961` ｜ 2024 ｜ 摘要档 ｜ Systematic Assessment of Student Autonomy in Science Process Skills: 9… ｜ https://doi.org/10.52826/mcbuefd.1517707 ｜ 锚点：S0056
- `W4408072724` ｜ 2025 ｜ 全文档 ｜ A systematic literature review of project-based learning in secondary… ｜ https://doi.org/10.1057/s41599-025-04579-4 ｜ 锚点：S0057、S0058
- `W4409863155` ｜ 2025 ｜ 全文档 ｜ 中学物理开放性实验的应用实践与理论研究 ｜ https://doi.org/10.33142/fme.v6i2.15412 ｜ 锚点：S0059、S0060
- `W4410346526` ｜ 2025 ｜ 摘要档 ｜ Representation of Nature of Science (NOS) in Malaysian Physics Textboo… ｜ https://doi.org/10.2991/978-2-38476-390-0_46 ｜ 锚点：S0061
- `W4411568250` ｜ 2025 ｜ 摘要档 ｜ An evaluative study of the alignment between primary level textbooks a… ｜ https://doi.org/10.71085/joclsi.04.01.47 ｜ 锚点：S0062
- `W4412396301` ｜ 2025 ｜ 摘要档 ｜ EVALUATING ENGLISH LANGUAGE TEXTBOOKS IN BOSNIAN PRIMARY EDUCATION: ST… ｜ https://doi.org/10.46827/ejes.v12i7.6064 ｜ 锚点：S0063
- `W4415456103` ｜ 2025 ｜ 摘要档 ｜ Assessing the Alignment of "English for Change" Textbook within the Me… ｜ https://doi.org/10.33394/jollt.v13i4.15433 ｜ 锚点：S0064
- `W4415490884` ｜ 2025 ｜ 全文档 ｜ 论协同学理论在中学教学管理中的应用 ｜ https://doi.org/10.62836/jer.v3n10.0733 ｜ 锚点：S0065、S0066
- `W4415536183` ｜ 2025 ｜ 全文档 ｜ 融合竞赛物理元素优化中学物理教学策略 ｜ https://doi.org/10.63887/je.2025.1.8.3 ｜ 锚点：S0067、S0068
- `W4416289744` ｜ 2025 ｜ 摘要档 ｜ Curriculum Alignment and Problem-Solving Instruction in Mathematics: E… ｜ https://doi.org/10.69760/portuni.0109008 ｜ 锚点：S0069
- `W4416760909` ｜ 2025 ｜ 全文档 ｜ 初中物理教学中信息化技术教学方法分析 ｜ https://doi.org/10.37155/2705-0653-0704-11 ｜ 锚点：S0070、S0071
- `W4416761199` ｜ 2025 ｜ 全文档 ｜ 强化初中生物教学中学生阅读理解能力的方法探讨 ｜ https://doi.org/10.37155/2705-0653-0701-37 ｜ 锚点：S0072、S0073
- `W7123416125` ｜ 2025 ｜ 摘要档 ｜ Representation of the Nature of Science in High School Physics Textboo… ｜ https://doi.org/10.21009/1.11209 ｜ 锚点：S0074
- `W7125100918` ｜ 2025 ｜ 全文档 ｜ 建筑物理课程中光学教学的实践与探索 ｜ https://doi.org/10.64083/etm2531025 ｜ 锚点：S0075、S0076
- `W7125209740` ｜ 2025 ｜ 全文档 ｜ 北上广深中小学AI通识课程比较研究 ｜ https://doi.org/10.64083/sse2520703 ｜ 锚点：S0077、S0078
- `W7126098119` ｜ 2025 ｜ 摘要档 ｜ Analysis of the Alignment of Seventh-Grade Mathematics Textbooks with… ｜ https://doi.org/10.25236/fer.2025.081216 ｜ 锚点：S0079
- `W7128598914` ｜ 2026 ｜ 全文档 ｜ Baseline Views of Preservice Physics Teachers on Inquiry-Based Approac… ｜ https://doi.org/10.3390/educsci16020292 ｜ 锚点：S0080、S0081
- `W7139078569` ｜ 2026 ｜ 摘要档 ｜ Information Technology Curriculum Availability and Content Alignment w… ｜ https://doi.org/10.58806/ijsshmr.2026.v5i3n04 ｜ 锚点：S0082
- `W7162503959` ｜ 2026 ｜ 全文档 ｜ AI技术在中职物理教学中运用分析 ｜ https://doi.org/10.37155/2717-5561-0702-1 ｜ 锚点：S0083、S0084
- `W7164926587` ｜ 2026 ｜ 摘要档 ｜ Alignment of the Grade Nine Science and Technology Textbook with the N… ｜ https://doi.org/10.3126/ej.v5i1.95839 ｜ 锚点：S0085
- `W7167082445` ｜ 2026 ｜ 全文档 ｜ Textbook Representations of Chemical Bonding: Insights from Czechia, N… ｜ https://doi.org/10.3390/educsci16071060 ｜ 锚点：S0086、S0087
- `W7167251295` ｜ 2026 ｜ 摘要档 ｜ Analysis of the Alignment between Exercises in New Junior High School… ｜ https://doi.org/10.25236/fer.2026.090522 ｜ 锚点：S0088
- `W7171357077` ｜ 2026 ｜ 全文档 ｜ 人工智能视域下初中数学生活化应用题教学研究 ｜ https://doi.org/10.62836/jer.v4n7.1306 ｜ 锚点：S0089、S0090
- `W7171864248` ｜ 2026 ｜ 全文档 ｜ 多学科整合视角下初中科学长周期探究教学设计、实施与评价 ｜ https://doi.org/10.33142/fme.v7i6.20116 ｜ 锚点：S0091、S0092
- `W7172397670` ｜ 2026 ｜ 摘要档 ｜ Perceived Curriculum–Textbook Alignment and Curriculum Implementation… ｜ https://doi.org/10.71317/kjard.2.8.2026.321 ｜ 锚点：S0093
- `W7203529230` ｜ 2026 ｜ 摘要档 ｜ Curriculum–Textbook Alignment Analysis of the National Curriculum of P… ｜ https://doi.org/10.63056/jllsa.2.6.2026.252 ｜ 锚点：S0094
- `W7203571994` ｜ 2026 ｜ 摘要档 ｜ Curriculum-Textbook Alignment Analysis between the National Curriculum… ｜ https://doi.org/10.67785/pjpp.3.187 ｜ 锚点：S0095
- `W7215907407` ｜ 2025 ｜ 全文档 ｜ 信息化视阈下初中物理探究式教学研究 ｜ https://doi.org/10.33142/fme.v6i11.18409 ｜ 锚点：S0096、S0097
- `W7216406915` ｜ 2021 ｜ 全文档 ｜ 新课改环境下高中生物教学创新分析 ｜ https://doi.org/10.33142/fme.v2i3.4646 ｜ 锚点：S0098、S0099
- `W7217554311` ｜ 2026 ｜ 摘要档 ｜ Curriculum Alignment of the Grade 7 Geography Textbook (Punjab Textboo… ｜ policyjssr.com ｜ 锚点：S0100
- `W7218179941` ｜ 2024 ｜ 摘要档 ｜ Comparing Alignment of Content and Activities of Single National Curri… ｜ irjmss.com ｜ 锚点：S0101
- `W7220194927` ｜ 2026 ｜ 摘要档 ｜ Cognitive Demand and Curriculum Alignment in a Pakistani Grade 11 Engl… ｜ journals.gctownship.edu.pk ｜ 锚点：S0102
- `W7220453612` ｜ 2025 ｜ 摘要档 ｜ Textbook Analysis of “Grow with English” For Sixth Grade: Alignment wi… ｜ https://doi.org/10.31004/jele.v10i5.1410 ｜ 锚点：S0103
- `W7220792158` ｜ 2024 ｜ 摘要档 ｜ Alignment between Single National Curriculum (Snc-2022) and Textbooks… ｜ dialoguesreview.com ｜ 锚点：S0104
- `W7223181958` ｜ 2026 ｜ 摘要档 ｜ From Curriculum to Classroom: Evaluation of the Curriculum Alignment a… ｜ https://doi.org/10.26855/er.2026.08.007 ｜ 锚点：S0105
- `W7223674320` ｜ 2026 ｜ 全文档 ｜ 新时代青少年科学教育创新模式研究 ｜ https://doi.org/10.62836/jer.v4n10.1484 ｜ 锚点：S0106、S0107
- `W7223680111` ｜ 2026 ｜ 摘要档 ｜ Cognitive demand, skill representation, and curriculum alignment in a… ｜ https://doi.org/10.21764/maeuefd.1967450 ｜ 锚点：S0108
- `W7225386634` ｜ 2026 ｜ 全文档 ｜ 产教融合背景下职业本科高校图书馆AI智能体构建策略研究 ｜ https://doi.org/10.64083/etr2640302 ｜ 锚点：S0109、S0110
- `W7225434272` ｜ 2026 ｜ 全文档 ｜ "输出课堂"模式在初中数学教学中的实践探究 ｜ https://doi.org/10.64083/etm2630728 ｜ 锚点：S0111、S0112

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

