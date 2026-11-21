# 综述骨架（自动装配，未润色）

- 口径：cell=`主题-中学物理教材` ｜ sort=`relevance_score:desc` ｜ since=`2018` ｜ 候选池 400 条
- 方向：intent terms=textbook、physics、curriculum、secondary school、middle school、教学材料、教材、教科书、中学物理、初中物理、物理教学、科学探究、核心素养 ｜ slots=数值、方法、数据与样本、对照与基准、局限与失败 ｜ avoid=教辅广告、高考政策解读、与物理教材无关的学科教材（每篇最多取 3 条）
- 取样 30 条：全文档 13 ｜ 摘要档 17 ｜ 元数据档 0
- 论点 56 条：detail 22 ｜ conclusion 34 ｜ reference 0

> 本文件由 `python -m litreview review` 装配：每条形如 `<cite id="..." page="...">原文片段</cite>` 的锚点都能在已核验全文里逐字命中；摘要档只给结论级转述、不给数值；元数据档只进参考文献。润色与论证由作者完成，改写完必须再跑 `--check`。

## 2026
- 细节论点（全文档 + 页码） ｜ Baseline Views of Preservice Physics Teachers on Inquiry-Based Approaches and Their Connection with Nature of Science Conceptions ｜ `基准与数据集` ｜ 命中方向：数值、数据与样本
  <cite id="https://openalex.org/W7128598914" page="20" tier="fulltext">Regulation (GDPR) 2016/679 regarding data protection and participant privacy.</cite>
  - 同篇其它可定位片段：「Note: Scores range from 1 to 4. Difficulty subscales are rev…」；「Note: Scores range from 1 to 4. Difficulty subscales are rev…」；「IQR = 0.50) showed moderate understanding with exceptionally…」

- 细节论点（全文档 + 页码） ｜ Baseline Views of Preservice Physics Teachers on Inquiry-Based Approaches and Their Connection with Nature of Science Conceptions ｜ `基准与数据集` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7128598914" page="8" tier="fulltext">Note: Scores range from 1 to 4. Difficulty subscales are reverse-scored (higher scores indicate fewer perceived barriers). Mdn = median; IQR = interquartile range; M = mean; SD = standard deviation.</cite>

- 细节论点（全文档 + 页码） ｜ Baseline Views of Preservice Physics Teachers on Inquiry-Based Approaches and Their Connection with Nature of Science Conceptions ｜ `基准与数据集` ｜ 命中方向：数值 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7128598914" page="9" tier="fulltext">IQR = 0.50) showed moderate understanding with exceptionally narrow dispersion.</cite>

- 细节论点（全文档 + 页码） ｜ Bridging Laboratory Inquiry and History of Science: Enhancing Scientific Literacy Through Explicit and Reflective Approaches to the Nature of Science ｜ `综述/述评` ｜ 命中方向：数值、方法
  <cite id="https://openalex.org/W7160192349" page="4" tier="fulltext">RQ4: How does our historical–experimental approach facilitate the transition from a naïve, static view of science to an understanding of its provisional and cumulative nature, and what conceptual challenges remain?</cite>
  - 同篇其它可定位片段：「Along this line, the “family resemblance” approach (Irzik &…」；「They can be categorized in various ways based on their form…」

- 细节论点（全文档 + 页码） ｜ Bridging Laboratory Inquiry and History of Science: Enhancing Scientific Literacy Through Explicit and Reflective Approaches to the Nature of Science ｜ `综述/述评` ｜ 命中方向：数值、方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7160192349" page="30" tier="fulltext">Along this line, the “family resemblance” approach (Irzik & Nola, 2010) recognizes a plurality of methods, including inductive, deductive, and abductive reasoning, along with methodological principles.</cite>

- 细节论点（全文档 + 页码） ｜ Bridging Laboratory Inquiry and History of Science: Enhancing Scientific Literacy Through Explicit and Reflective Approaches to the Nature of Science ｜ `综述/述评` ｜ 命中方向：数值 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7160192349" page="24" tier="fulltext">They can be categorized in various ways based on their form and function (Winther, 2021;</cite>

- 结论级转述（摘要档，不允许页码） ｜ Cognitive demand, skill representation, and curriculum alignment in a ninth-grade physics textbook within the scope of the Century of Türkiye Education Model ｜ `模型与方法`
  <cite id="https://openalex.org/W7223680111" page="0" tier="abstract">This study examined the learning and assessment components in the ninth-grade physics textbook prepared within the scope of the Century of Türkiye Education Model in terms of cognitive depth, scientif…</cite>

- 结论级转述（摘要档，不允许页码） ｜ 核心素养导向下传统文化融入物理新教材的分析和教学建议——以人教版八年级上册为例 ｜ `其他/未归类`
  <cite id="https://openalex.org/W7213536222" page="0" tier="abstract">在初中物理课堂教学中融入中华优秀传统文化是新时代物理学科落实立德树人根本任务的重要抓手也是培养学生核心素养的要求。2024年人教版初中物理新教材对中华优秀传统文化的融入进行整体规划。笔者以人教版八年级上册为例对其中传统文化素材的数量及分布情况进行总结并从核心素养的角度对其教育意义进行探讨最后提出课堂教学中融入传统文化的建议。</cite>

## 2025
- 细节论点（全文档 + 页码） ｜ 初中物理教学中信息化技术教学方法分析 ｜ `其他/未归类` ｜ 命中方向：数值、方法、局限与失败
  <cite id="https://openalex.org/W4416760909" page="1" tier="fulltext">天津市第六十三中学Ǔ天津Ǔ300100 摘Ȟ要:在信息化时代背景下,信息技术的飞速发展正深刻改变着各行各业,教育领域也不例外。初中物理教学 作为培养学生科学素养的重要环节,积极引入信息化技术,为传统教学模式注入了新的活力与变革。在此背景下,本 文深入分析了信息化技术在初中物理教学中的应用方法,详细探讨了其对教学效果的显著提升作用,同时也深刻剖析 了应用过程中可能面临的挑战及相应的应对策略。本文旨在为初中物理教师提供有益的参考,帮助他们更好地运用信 息化技术开展教学,以期提高物理教学质量,促进学生物理学科素养的全面发展。</cite>

- 全文档结论级论点 ｜ 初中物理教学中信息化技术教学方法分析 ｜ `其他/未归类` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4416760909" page="2" tier="fulltext">行初中物理教材的章节设置、知识点分布相适应,能够 辅助教材内容的讲解与拓展。</cite>

- 全文档结论级论点 ｜ 初中物理教学中信息化技术教学方法分析 ｜ `其他/未归类` ｜ 命中方向：方法 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4416760909" page="3" tier="fulltext">结语:信息化技术在初中物理教学中的应用为物理 教学带来了新的生机与活力,为提高教学质量、培养学 生的物理学科素养提供了有力支持。通过多媒体教学手 段、虚拟实验平台和在线教学资源的应用,能够激发学 生的学习兴趣,促进学生对知识的理解和掌握,培养学 生的科学探究能力和创新思维。在未来的教学中,初中 物理教师应不断探索和创新信息化技术的应用方法,使 其更好地服务于物理教学,培养出更多具有创新精神和 实践能力的高素质人才。</cite>

- 细节论点（全文档 + 页码） ｜ 信息化视阈下初中物理探究式教学研究 ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7215907407" page="3" tier="fulltext">理科爱好者,2025(3):122-124. 作者简介:谢奇峰(1977.1—),性别:男,民族:汉族, 广东省江门市人,学历:本科,单位:江门市新会葵城中 学,职位:教导处主任,研究方向:课堂教学改革。</cite>

- 全文档结论级论点 ｜ 信息化视阈下初中物理探究式教学研究 ｜ `模型与方法` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7215907407" page="1" tier="fulltext">[摘要]信息化教育的时代背景给初中物理课堂教学带来了新的技术支持以及教学方式的选择。探究性教学注重学生的主体地位 以及独立思考,可以很好地提高课堂的活跃程度以及学生的学习效率。本文从信息化角度阐释了初中物理探究性教学的意义 所在,分析信息技术对学生学习积极性调动、知识框架形成和对物理概念的认识等方面的帮助,并给出应用策略,包含情景 构建、问题引导、“做中学”以及信息技术运用改进探究步骤等。研究发现,信息化探究性教学模式不仅使学生物理成绩有所 提升而且培养学生的科学素质和自学意识,可作为教学改革的借鉴。</cite>

- 细节论点（全文档 + 页码） ｜ 信息化视阈下初中物理探究式教学研究 ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7215907407" page="1" tier="fulltext">Research on Exploratory Teaching of Junior High School Physics from the Perspective of Informatization XIE Qifeng Jiangmen Xinhui Kuicheng Middle School, Jiangmen, Guangdong, 529100, China</cite>

- 细节论点（全文档 + 页码） ｜ 跨学科融合美育理念在高中语文教学中的实践探索 ｜ `其他/未归类` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4414191377" page="4" tier="fulltext">南师范大学学报(哲学社会科学版),1995(2):125.</cite>
  - 同篇其它可定位片段：「东师范大学学报(人文社会科学版),2009(6):114.」；「目编号CCNU24ZZ157)阶段性研究成果。」

- 全文档结论级论点 ｜ 跨学科融合美育理念在高中语文教学中的实践探索 ｜ `其他/未归类` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4414191377" page="1" tier="fulltext">让语文课堂成为学生美育培育的一大阵地。在教学过程中,语文教师应该充分挖掘教材中的美育因素培养学生的审美能力;</cite>

- 全文档结论级论点 ｜ 跨学科融合美育理念在高中语文教学中的实践探索 ｜ `其他/未归类` ｜ 命中方向：方法 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4414191377" page="3" tier="fulltext">教学活动设计,师生的感性和精神达到了完满与和谐。</cite>

- 细节论点（全文档 + 页码） ｜ 数字智能手段支持下初中地理创新教学研究 ｜ `其他/未归类` ｜ 命中方向：数值、方法、对照与基准
  <cite id="https://openalex.org/W4414827569" page="2" tier="fulltext">课堂教学便能达到事半功倍的效果。例如,在学习“陆 地和海洋”相关知识时,教师可以从国家中小学智慧教 育平台中筛选板块运动、3D 地球模型等动态视频或动 画资源。在筛选这些资源的同时,要将这些资源与教 材内容、教学大纲等进行充分对照,确保这些资源与 教学的适配度。期间,还应考虑到学生的接受程度, 资源进行必要的加工。比如,为了帮助学生更好地掌 握各大洲和大洋的分布格局,教师可以针对3D 地球模 型进行有效加工,将其中的几个大洲、大洋名称标注 进行隐藏,但保留出基本的轮廓,这样可以有效强化 学生的记忆。同时,教师还可以截取其中的关键分布 片段,添加一些语音讲解,帮助学生更好地掌握重点。</cite>
  - 同篇其它可定位片段：「乌兰浩特市第十二中学,内蒙古兴安盟乌兰浩特137400 摘要:现阶段,教育改革正在持续深化。教育工作者正不断地探索新型的…」

- 细节论点（全文档 + 页码） ｜ 数字智能手段支持下初中地理创新教学研究 ｜ `其他/未归类` ｜ 命中方向：数值、方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4414827569" page="1" tier="fulltext">乌兰浩特市第十二中学,内蒙古兴安盟乌兰浩特137400 摘要:现阶段,教育改革正在持续深化。教育工作者正不断地探索新型的教学模式,推动教学的升级。数字智能 作为一种推进教育数字化的重要手段,在教育领域有着重要的研究意义。基于此,文章以初中地理教学为例,聚 焦数字智能手段的应用。首先探讨了利用数字智能手段创新初中地理教学的意义,继而分析了数字智能手段在初 中地理教学中的应用现状,最后则提出了数字智能手段支持下初中地理创新教学策略,期望能为广大初中地理教 师开展数字化教学提供参考。</cite>

- 全文档结论级论点 ｜ 数字智能手段支持下初中地理创新教学研究 ｜ `其他/未归类` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4414827569" page="1" tier="fulltext">堂上,学生可以接触更多的网络资源,体验更新奇的 学习方式,从而提高核心素养。随着时间的推移,教 育数字化进程将不断加快。</cite>

- 结论级转述（摘要档，不允许页码） ｜ Integrating Lampung Local Wisdom into Science Education: Development and Validation of a Culturally Responsive Textbook to Enhance Physics Learning Outcomes ｜ `系统/框架`
  <cite id="https://openalex.org/W4415121204" page="0" tier="abstract">The consistently low national performance in science, particularly at the junior high level, highlights the urgent need for innovative approaches in Indonesian science education. Despite policy reform…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Representation of the Nature of Science in High School Physics Textbooks in Indonesia ｜ `系统/框架`
  <cite id="https://openalex.org/W7123416125" page="0" tier="abstract">Understanding the Nature of Science (NoS) is widely acknowledged as a fundamental component of scientific literacy and an essential goal in physics education. Textbooks play a pivotal role in shaping…</cite>

## 2024
- 细节论点（全文档 + 页码） ｜ 实施有效物理教学提高物理教学质量 ｜ `模型与方法` ｜ 命中方向：数值、方法、局限与失败
  <cite id="https://openalex.org/W4416761232" page="1" tier="fulltext">海原县高级中学Ǔ宁夏Ǔ中卫Ǔ755200 摘Ȟ要:物理作为自然科学的一门重要学科,在初中教育中占据着举足轻重的地位。然而,当前初中物理教学面 临着诸多挑战,学生兴趣不高、教学方法陈旧以及评价体系单一等问题严重制约了物理教学的效果。为了改变这一现 状,教师需要积极探索和实施有效的教学策略,以激发学生的学习兴趣,提高他们的物理素养和创新能力。本文将围 绕当前初中物理教学的现状,提出一系列切实可行的教学策略,旨在为初中物理教学注入新的活力,促进学生的全面</cite>
  - 同篇其它可定位片段：「教育理论与应用·2024 第6卷 第6期」；「教育理论与应用·2024 第6卷 第6期」

- 全文档结论级论点 ｜ 实施有效物理教学提高物理教学质量 ｜ `模型与方法` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4416761232" page="3" tier="fulltext">学策略,为初中物理教学的发展贡献自己的力量。</cite>

- 全文档结论级论点 ｜ 实施有效物理教学提高物理教学质量 ｜ `模型与方法` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4416761232" page="2" tier="fulltext">极性,为初中物理教学注入新的活力。</cite>

- 结论级转述（摘要档，不允许页码） ｜ An integrative review of secondary school quantum physics curricula in Malaysia ｜ `综述/述评`
  <cite id="https://openalex.org/W4389697001" page="0" tier="abstract">As a relatively new subject in the physics curriculum of Malaysian secondary schools, quantum physics (QP) raises questions about its relevance to students and the best approach for teaching it. This…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Critical Thinking Skills Development among Secondary School Students: An Analysis of Chemistry Textbook Grade X (2020) ｜ `系统/框架`
  <cite id="https://openalex.org/W4394854827" page="0" tier="abstract">The current study used qualitative analysis of the Chemistry textbook grade X through the facilitation of NVivo 12 software to analyze the textbook about critical thinking skills development. The text…</cite>

## 2023
- 细节论点（全文档 + 页码） ｜ 体验式教学在高中物理教学中的应用分析 ｜ `其他/未归类` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4390129650" page="1" tier="fulltext">银川市第二中学宁夏银川750000 摘要:所谓体验就是通过亲身经历来加深自身对某种事物的认知和记忆,体验式教学主张通过在高中物理课堂</cite>
  - 同篇其它可定位片段：「现代教育探索·2023 第4卷 第4期」；「现代教育探索·2023 第4卷 第4期」

- 全文档结论级论点 ｜ 体验式教学在高中物理教学中的应用分析 ｜ `其他/未归类` ｜ 命中方向：方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4390129650" page="1" tier="fulltext">生拓展物理架构,打下坚实物理基础的有效举措,高中物理教师们应重视体验式教学的应用。本文将以体验式教学在 高中物理教学中的几点具体应用,来详细阐述这一观点。</cite>

- 全文档结论级论点 ｜ 体验式教学在高中物理教学中的应用分析 ｜ `其他/未归类` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4390129650" page="1" tier="fulltext">略了,物理是一门在现代社会中实际应用范围非常广泛 的学科,社会文明的进步、科技的进步乃至国力的进步 都和物理有着密不可分的关系。而新概念教学所倡导的 也正是教育者们应摒弃传统的教学观念,从只单一重视 学生知识素养,转而注重学生的核心素养发展。体验式 教学走进高中物理课堂,正是顺应时代发展和新概念教 学理念的重要举措,通过体验式教学,让学生成为课堂 上的主导,培养学生积极参与教学,乐于试验,主动探 索,自主思考的学习品质,帮助学生发掘物理的魅力, 进而爱上物理这门学科。</cite>

- 结论级转述（摘要档，不允许页码） ｜ Content analysis of the independent curriculum physics science textbook from the perspective of critical thinking aspects and HOTS ｜ `模型与方法`
  <cite id="https://openalex.org/W4386533037" page="0" tier="abstract">This study aims to reveal characteristics of critical thinking and cognitive elements in HOTS category questions from the Independent Curriculum Senior High School Physics Science Textbook in the mate…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Science Curriculum Requirements: Science Process Skills in Textbook Activities ｜ `模型与方法`
  <cite id="https://openalex.org/W4381571652" page="0" tier="abstract">Science textbooks play an important role in making scientific knowledge and applications available to learners. In most countries, science curriculum expects to cultivate scientifically literate indiv…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Analyzing the Alignment between AI Curriculum and AI Textbooks through Text Mining ｜ `系统/框架`
  <cite id="https://openalex.org/W4386465538" page="0" tier="abstract">The field of artificial intelligence (AI) is permeating education worldwide, reflecting societal changes driven by advancements in computing technology and the data revolution. Herein, we analyze the…</cite>

## 2022
- 细节论点（全文档 + 页码） ｜ Active Learning in STEM Education with Regard to the Development of Inquiry Skills ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4303946448" page="17" tier="fulltext">CVTI SR IT Akadémia—Vzdelávanie Pre 21. Storoˇcie. Available online: https://itakademia.sk/ (accessed on 26 August 2022).</cite>
  - 同篇其它可定位片段：「OECD. PISA 2006: Science Competencies for Tomorrow’s World,…」

- 细节论点（全文档 + 页码） ｜ Active Learning in STEM Education with Regard to the Development of Inquiry Skills ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4303946448" page="18" tier="fulltext">OECD. PISA 2006: Science Competencies for Tomorrow’s World, Executive Summary; OECD Publishing: Paris, France, 2007; p. 56.</cite>

- 细节论点（全文档 + 页码） ｜ Active Learning in STEM Education with Regard to the Development of Inquiry Skills ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4303946448" page="21" tier="fulltext">Engineering, and Mathematics-Inquiry Learning for 15-16 Years Old Students Based on K-13 Indonesian Curriculum: The Impact</cite>

- 细节论点（全文档 + 页码） ｜ 《材料物理化学》课程思政教学改革与实践 ｜ `其他/未归类` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7216258102" page="3" tier="fulltext">讯,2021,47(11):106-107. 作者简介:刘超(1978.9-)男,毕业与天津大学,所学 专业是化学工程与技术,当前就职单位于河北地质大学, 职称级别为副教授。</cite>

- 全文档结论级论点 ｜ 《材料物理化学》课程思政教学改革与实践 ｜ `其他/未归类` ｜ 命中方向：方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7216258102" page="1" tier="fulltext">的实施者,我们应找准合适的切入点,从教学内容和教学 设计入手,将两者完美融合,达到协同育人的目的。同时, 积极进行课程思政改革和探索是时代赋予新时代人民教 师的历史使命和最新要求,也是作为一名党员教师义不容 辞的责任。</cite>

- 全文档结论级论点 ｜ 《材料物理化学》课程思政教学改革与实践 ｜ `其他/未归类` ｜ 命中方向：方法 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7216258102" page="2" tier="fulltext">集思广益,将行之有效的方法在团队内部推广,并持续进 行教学方法和教学模式的改革。团队成员持续进行思政学 习,努力提高自身思政教学水平,团队成员之间紧密合作, 立志打造和谐型、合作型、创新型课程思政教学团队。鼓 励青年教师积极申报各级思政教育教学改革课题,通过课 题的立项研究和论文的撰写过程,督促团队成员对课程思 政教学各个环节的打磨。另外,团队鼓励教学走出去,经 常参加国内思政教学研讨会,借鉴和吸收来自全国各地的 教育专家的思想和理念,在更大范围、更高层次对思政教 学改革进行思考和创新。通过课程思政教学团队的持续建 设,思政教学能力明显提高,课程思政育人效果初现。</cite>

- 结论级转述（摘要档，不允许页码） ｜ What Does the Curriculum Say? Review of the Particle Physics Content in 27 High-School Physics Curricula ｜ `综述/述评`
  <cite id="https://openalex.org/W4306936726" page="0" tier="abstract">This international curricular review provides a structured overview of the particle physics content in 27 state, national, and international high-school physics curricula. The review was based on a co…</cite>

## 2021
- 结论级转述（摘要档，不允许页码） ｜ Comparison of nature of science representations in five Chinese high school physics textbooks ｜ `系统/框架`
  <cite id="https://openalex.org/W3170438561" page="0" tier="abstract">Formal understanding of the nature of science (NOS) has been considered to be a major contributor to nurturing students’ scientific literacy. In China, this view has been endorsed in the new standard…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Mapping the nature of science in the Italian physics curriculum: from missing links to opportunities for reform ｜ `系统/框架`
  <cite id="https://openalex.org/W4206721639" page="0" tier="abstract">The article describes the analysis of the Italian physics curriculum documents in terms of the coverage of nature of science (NOS). NOS is not explicitly presented as part of the Italian high-school p…</cite>

- 结论级转述（摘要档，不允许页码） ｜ THE ALIGNMENT BETWEEN THIRD-GRADE PRIMARY SCHOOL SCIENCE TEXTBOOKS AND CURRICULUM STANDARDS IN CHINA AND JAPAN ｜ `系统/框架`
  <cite id="https://openalex.org/W3166588561" page="0" tier="abstract">This study applied the Porter’s alignment model to construct a localized two-dimensional framework based on Anderson's taxonomy. The research chose the third-grade primary school science textbooks fro…</cite>

## 2020
- 细节论点（全文档 + 页码） ｜ 初中物理教学科学方法教育的研究 ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4232393812" page="1" tier="fulltext">中图分类号:G633.7 文献标识码:A</cite>
  - 同篇其它可定位片段：「第2 卷◆第7 期◆版本1.0◆2020 年 Journal of International Education Fo…」；「第2 卷◆第7 期◆版本1.0◆2020 年 Journal of International Education Fo…」

- 全文档结论级论点 ｜ 初中物理教学科学方法教育的研究 ｜ `模型与方法` ｜ 命中方向：方法、局限与失败 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4232393812" page="2" tier="fulltext">但学生对科学方法的理解往往是表面的、肤浅的,并且是零星的、不连 续的,往往收效甚微。人教版教材虽然加大了科学方法的显化程度,但 仍有不足之处,其总体显化程度还略显不够。所以应该以科学知识和科 学方法两条线索去组织教材,使知识线和方法线在教材中同时展开、并 行前进。在以物理知识体系作为课程内容展开主线的同时设计一个物理 科学方法体系。以知识的发生发展过程和伴随知识发展过程中所蕴涵的 科学方法为基础,按知识的发展过程及其间所运用的科学方法整理出线 索进而组织教材。</cite>

- 全文档结论级论点 ｜ 初中物理教学科学方法教育的研究 ｜ `模型与方法` ｜ 命中方向：方法 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4232393812" page="1" tier="fulltext">理教科书必须对典型的物理科学方法在恰当时机加以显化。</cite>

- 细节论点（全文档 + 页码） ｜ 多媒体技术在初中物理教学中的应用研究 ｜ `模型与方法` ｜ 命中方向：数值、方法
  <cite id="https://openalex.org/W4246626647" page="1" tier="fulltext">[摘 要] 随着信息技术的快速崛起,对于传统的课堂教学结构进行了颠覆和改变,让传统的课堂教学逐渐转变为教育信息化的课堂,多媒体 技术在初中物理的应用,可以有效的将两者教学形式进行优势互补,开发和丰富教学资源,拓展学生的知识视野和提升学习兴趣,创新教学 形式和方法,优化课堂结构,在教学中通过多媒体提升物理教学的成效。 [关键词] 多媒体技术;初中物理;物理教学;应用研究 中图分类号:G633 文献标识码:A</cite>
  - 同篇其它可定位片段：「第2 卷◆第11 期◆版本1.0◆2020 年 Journal of International Education F…」

- 全文档结论级论点 ｜ 多媒体技术在初中物理教学中的应用研究 ｜ `模型与方法` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4246626647" page="1" tier="fulltext">初中物理较为的抽象和复杂,在物理教学中培养的是学生平衡和转 化的思想,提升学生从宏观到微观的辩证精神,这些具有高度抽象的概 念,学生总是难以理解,通过多媒体技术的课堂引入,转变了传统的讲 学领悟学习,而是给予学生直观,具化可视的生动形象认知,在物理教 学中融入知识性和趣味性,充分发挥多媒体技术的优势,激发学生的学 习兴趣,提升物理教学的质量。</cite>

- 全文档结论级论点 ｜ 多媒体技术在初中物理教学中的应用研究 ｜ `模型与方法` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4246626647" page="1" tier="fulltext">反推物理概念的学习,加深对于物理教学的学习认知。</cite>

- 细节论点（全文档 + 页码） ｜ 实验视频在初中物理教学中的应用探索 ｜ `其他/未归类` ｜ 命中方向：数值、方法
  <cite id="https://openalex.org/W4244814709" page="1" tier="fulltext">[摘 要] 初中物理以观察实验为主,实验教学在初中物理教学中的作用很大。但是受教学环境条件的限制,或者实验器材,设备的限制,很 多实验不能在课堂上有效展示。借助实验微视频可以解决上述问题。如何将微视频实验与初中物理教学相结合,如何有效的开发和利用学生资 源,制作出满足教师和学生需求的微视频实验资源,应用到我们的教学中是值得一线老师研究和借鉴的。笔者从实验视频的作用、来源,获 取的方法,如何应用在教学中进行了一番研究。目的是对一线教学的老师能给于指导和帮助。 [关键词] 实验视频;资源开发;应用 中图分类号:G633.7 文献标识码:A</cite>
  - 同篇其它可定位片段：「第2 卷◆第8 期◆版本1.0◆2020 年 Journal of International Education Fo…」

- 全文档结论级论点 ｜ 实验视频在初中物理教学中的应用探索 ｜ `其他/未归类` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4244814709" page="1" tier="fulltext">初中物理教材的安排上是按照学生的认知程度,在课程设置上多以 现象,实验出现。但是由于各种条件的限制或实验本身的特性,很多重要 的实验在初中物理课堂中都不能有效地开展。而在当前这个信息时代, 各种现代化信息资源正悄然改变我们的学习生活,各种微视频实验更是 因其便捷性、自主性和高效性等特点渗透到学校教育教学中。</cite>

- 细节论点（全文档 + 页码） ｜ 实验视频在初中物理教学中的应用探索 ｜ `其他/未归类` ｜ 命中方向：数值、方法 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4244814709" page="1" tier="fulltext">2.2.3 实验视频在课后作业中的使用。在人教版初中物理书后的许多 作业都设计了许多的实验,可以把这些拍好的实验视频发给学生观看, 然后完成书后的作业,可以使学生轻松完成作业。同时会激励一些学生 动手改进实验。比如碗中放硬币的实验,有学生就进行了改进,在碗里 放一个装水的杯子,把筷子放进去看到筷子是弯的。可是当在杯子和碗 里加水后,筷子又会变直。这种改进,就激发了学生的潜能,超出了我 们的预期,学生掌握的更多,学到的更多。</cite>

- 结论级转述（摘要档，不允许页码） ｜ Secondary school students’ views of nature of science in quantum physics ｜ `模型与方法`
  <cite id="https://openalex.org/W3013717961" page="0" tier="abstract">Epistemological and philosophical issues have always been relevant for the foundations of physics, but usually do not find their way into secondary physics classrooms. As an exception to this, the str…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Comparison of Simulation-Based and Textbook-Based Instructions on Middle School Students’ Achievement, Inquiry Skills and Attitudes ｜ `其他/未归类`
  <cite id="https://openalex.org/W3001289055" page="0" tier="abstract">Simulations, which is a type of educational technology has started to be used widely in classes. Contradictive results show that there is no certain conclusion about the effects of them on students’ d…</cite>

## 2019
- 结论级转述（摘要档，不允许页码） ｜ Analysis of secondary school quantum physics curricula of 15 different countries: Different perspectives on a challenging topic ｜ `其他/未归类`
  <cite id="https://openalex.org/W2945043454" page="0" tier="abstract">Secondary school level quantum physics (QP) courses have recently been implemented in the national curricula of many countries.QP gives opportunities to acquaint students with more recent physics and…</cite>

## 2018
- 结论级转述（摘要档，不允许页码） ｜ Research and Pedagogy - A History of Quantum Physics through Its Textbooks ｜ `其他/未归类`
  <cite id="https://openalex.org/W2567021627" page="0" tier="abstract">Historians of quantum physics and early quantum mechanics have seldom paid attention to the ways the new theory was integrated in physics textbooks, perhaps taking for granted that novelties in scienc…</cite>

