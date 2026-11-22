# 综述骨架（自动装配，未润色）

- 口径：cell=`综述样本` ｜ sort=`relevance_score:desc` ｜ since=`2015` ｜ 候选池 1184 条
- 方向：intent terms=review、survey、systematic review、meta-analysis、综述、进展 ｜ slots=方法、数据与样本、局限与失败 ｜ avoid=单篇实证研究（每篇最多取 3 条）
- 取样 40 条：全文档 20 ｜ 摘要档 20 ｜ 元数据档 0
- 论点 80 条：detail 31 ｜ conclusion 49 ｜ reference 0

> 本文件由 `python -m litreview review` 装配：每条形如 `<cite id="..." page="...">原文片段</cite>` 的锚点都能在已核验全文里逐字命中；摘要档只给结论级转述、不给数值；元数据档只进参考文献。润色与论证由作者完成，改写完必须再跑 `--check`。

## 2026
- 细节论点（全文档 + 页码） ｜ Artificial intelligence in university physics education: a systematic review of empirical studies ｜ `综述/述评` ｜ 命中方向：方法
  <cite id="https://openalex.org/W7215044219" page="4" tier="fulltext">2.2 Eligibility criteria (PICOS) and study selection The eligibility criteria for article selection were based on the Population, Intervention, Comparator, Outcome, and Study Design (PICOS) framework. Table 2 presents the inclusion and exclusion criteria in detail.</cite>

- 全文档结论级论点 ｜ Artificial intelligence in university physics education: a systematic review of empirical studies ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7215044219" page="15" tier="fulltext">Writing – review & editing. DB: Writing – review & editing.</cite>

- 细节论点（全文档 + 页码） ｜ Artificial intelligence in university physics education: a systematic review of empirical studies ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7215044219" page="14" tier="fulltext">This systematic review of 11 empirical studies shows that AI is</cite>

- 细节论点（全文档 + 页码） ｜ Machine and deep learning in facial expression recognition: a survey based on facial action units ｜ `综述/述评` ｜ 命中方向：数据与样本
  <cite id="https://openalex.org/W7165478558" page="18" tier="fulltext">HOG, CECLM, PCA, and a pre-trained CNN are combined to estimate expressions in approximately 38 ms per sample.</cite>
  - 同篇其它可定位片段：「Ekman’s Facial Action Coding System (FACS) provides a standa…」；「The "FER" and "FAUD" columns report the average accuracy and…」；「At the aggregate level, posed datasets reach an average accu…」

- 全文档结论级论点 ｜ Machine and deep learning in facial expression recognition: a survey based on facial action units ｜ `综述/述评` ｜ 命中方向：方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7165478558" page="1" tier="fulltext">If this paper is publishing under a Transparent Peer Review model then Peer Review reports will publish with the final article.</cite>

- 细节论点（全文档 + 页码） ｜ Machine and deep learning in facial expression recognition: a survey based on facial action units ｜ `综述/述评` ｜ 命中方向：方法、数据与样本 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7165478558" page="19" tier="fulltext">Column meanings: FAUD, whether an FAUD model is proposed; FAUD-d, number of datasets used for testing; FAUD-F1, average F1-score obtained; FER,</cite>

- 细节论点（全文档 + 页码） ｜ A Systematic Literature Review of Technology-Based Physics Instruction in Pre-University or Matriculation College ｜ `综述/述评`
  <cite id="https://openalex.org/W7155617033" page="16" tier="fulltext">The role of learning tasks. Physical Review Physics Education Research, 20(1).</cite>
  - 同篇其它可定位片段：「List of the 21 selected articles reviewed in this study.」

- 全文档结论级论点 ｜ A Systematic Literature Review of Technology-Based Physics Instruction in Pre-University or Matriculation College ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7155617033" page="8" tier="fulltext">The identified papers were systematically evaluated based on the scope of the review.</cite>

- 细节论点（全文档 + 页码） ｜ A Systematic Literature Review of Technology-Based Physics Instruction in Pre-University or Matriculation College ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7155617033" page="9" tier="fulltext">List of the 21 selected articles reviewed in this study.</cite>

- 结论级转述（摘要档，不允许页码） ｜ Contribution of Different Teaching Approaches to Reducing Learners’ Cognitive Load in Physics Classrooms: A Systematic Review and Meta-Analysis ｜ `综述/述评`
  <cite id="https://openalex.org/W7202347325" page="0" tier="abstract">Cognitive load is a key factor influencing student success. As physics plays a significant role in developing critical thinking, it is important to identify the most effective approach for achieving t…</cite>

- 结论级转述（摘要档，不允许页码） ｜ 结肠息肉内镜下切除术后护理研究进展综述(Research Progress Review on Postoperative Nursing After Endoscopic Resection of Colonic Polyps) ｜ `综述/述评`
  <cite id="https://openalex.org/W7202090538" page="0" tier="abstract">Abstract:Colonic polyps are high-incidence precancerous lesions of the digestive system. Endoscopic resection is currently the preferred minimally invasive therapy for colonic polyps in clinical pract…</cite>

## 2025
- 细节论点（全文档 + 页码） ｜ 城市气象观测与研究进展综述 ｜ `综述/述评`
  <cite id="https://openalex.org/W4415384018" page="2" tier="fulltext">精度)推动领域边界扩展915,迫使综述内容持续迭代。</cite>
  - 同篇其它可定位片段：「测风误差降至0.几米/秒,台风路径预报误差缩减60%。」

- 细节论点（全文档 + 页码） ｜ 城市气象观测与研究进展综述 ｜ `综述/述评` ｜ 命中方向：方法、局限与失败 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4415384018" page="2" tier="fulltext">3.1 研究综述:进展的认知基石。成果整合与脉络梳 理,研究综述通过对领域内文献的系统分析,归纳已有 成果的核心观点、研究方法与技术路线,形成结构化知 识体系,为识别研究空白提供基础。例如,城市气象领 域通过梳理立体化观测网络等技术创新,明确技术迭代 路径。问题诊断与方向锚定,通过批判性评价现有研究 的局限性(如观测数据质控瓶颈),综述揭示亟待突破 的关键问题,驱动后续研究聚焦核心挑战。如城市气候 效应研究中,综述指出“热岛与气溶胶交互机制”的认 知不足,引导数值模型优化方向。</cite>

- 全文档结论级论点 ｜ 城市气象观测与研究进展综述 ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4415384018" page="2" tier="fulltext">关系:综述系统梳理已有成果,为进展奠定认知基础;</cite>

- 细节论点（全文档 + 页码） ｜ A systematic literature review of project-based learning in secondary school physics: theoretical foundations, design principles, and implementation strategies ｜ `综述/述评`
  <cite id="https://openalex.org/W4408072724" page="2" tier="fulltext">Systematic Reviews and Meta-Analyses (PRISMA) 2020 checklist.</cite>
  - 同篇其它可定位片段：「RQ2: What is the context of the reviewed studies?」

- 细节论点（全文档 + 页码） ｜ A systematic literature review of project-based learning in secondary school physics: theoretical foundations, design principles, and implementation strategies ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4408072724" page="2" tier="fulltext">RQ2: What is the context of the reviewed studies?</cite>

- 全文档结论级论点 ｜ A systematic literature review of project-based learning in secondary school physics: theoretical foundations, design principles, and implementation strategies ｜ `综述/述评` ｜ 命中方向：数据与样本 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4408072724" page="18" tier="fulltext">Ethical approval was not required as the study did not involve human participants.</cite>

- 细节论点（全文档 + 页码） ｜ Teaching Strategies in Physics Education: A Systematic Literature Review ｜ `综述/述评`
  <cite id="https://openalex.org/W4412014807" page="4" tier="fulltext">Based on the analysis of 31 systematically reviewed</cite>
  - 同篇其它可定位片段：「This includes the following steps: Step 1. Formulating」

- 细节论点（全文档 + 页码） ｜ Teaching Strategies in Physics Education: A Systematic Literature Review ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4412014807" page="7" tier="fulltext">The systematic review confirms that students exposed to technology-aided teaching methods exhibit increased curiosity and deeper engagement, aligning with 21st- century education frameworks emphasizing interactive, student-driven learning (González-Pérez & Ramírez- Montoya, 2022).</cite>

- 全文档结论级论点 ｜ Teaching Strategies in Physics Education: A Systematic Literature Review ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4412014807" page="2" tier="fulltext">Design and Procedure This study employed a systematic literature review (SLR) in addressing the objectives of the study.</cite>

- 结论级转述（摘要档，不允许页码） ｜ Machine and Deep Learning in Agricultural Engineering: A Comprehensive Survey and Meta-Analysis of Techniques, Applications, and Challenges ｜ `综述/述评`
  <cite id="https://openalex.org/W4415206585" page="0" tier="abstract">Machine learning and deep learning techniques integrated with advanced sensing technologies have revolutionized agricultural engineering, addressing complex challenges in food production, quality asse…</cite>

## 2024
- 细节论点（全文档 + 页码） ｜ A systematic review of immersive educational technologies in medical physics and radiation physics ｜ `综述/述评`
  <cite id="https://openalex.org/W4403306606" page="13" tier="fulltext">In Table 4, our systematic review distinctly fills a gap in the</cite>
  - 同篇其它可定位片段：「PRISMA 2020 statement: an updated guideline for reporting sy…」；「The chosen timeframe of 2012 to 2023 for this systematic rev…」；「The significant number of “prototype” stages (11 instances)…」

- 全文档结论级论点 ｜ A systematic review of immersive educational technologies in medical physics and radiation physics ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4403306606" page="4" tier="fulltext">Flowchart of the systematic review process carried out in this work.</cite>

- 全文档结论级论点 ｜ A systematic review of immersive educational technologies in medical physics and radiation physics ｜ `综述/述评` ｜ 命中方向：数据与样本 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4403306606" page="13" tier="fulltext">Specifically, the distribution of participant types across the reviewed</cite>

- 细节论点（全文档 + 页码） ｜ Augmented reality technology in teaching about physics: a systematic review of opportunities and challenges ｜ `综述/述评`
  <cite id="https://openalex.org/W4388851730" page="9" tier="fulltext">After further discussion, a complete agreement was reached. Both reviewers had more than 10</cite>
  - 同篇其它可定位片段：「Berryman D R 2012 Augmented Reality: A Review Med. Ref. Serv…」

- 全文档结论级论点 ｜ Augmented reality technology in teaching about physics: a systematic review of opportunities and challenges ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4388851730" page="35" tier="fulltext">We are very grateful to the anonymous reviewers whose insightful comments and concrete suggestions helped us to improve the quality of our manuscript considerably.</cite>

- 全文档结论级论点 ｜ Augmented reality technology in teaching about physics: a systematic review of opportunities and challenges ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4388851730" page="6" tier="fulltext">The goal of this review is to provide a comprehensive overview of opportunities and challenges in AR-based teaching and learning about physics topics.</cite>

- 全文档结论级论点 ｜ 航空航天电子设备冷却技术综述与研究进展 ｜ `综述/述评` ｜ 命中方向：方法、局限与失败
  <cite id="https://openalex.org/W4401139874" page="1" tier="fulltext">摘 要:随着航空航天电子设备的不断发展,对其散热和温度管理的要求也越来越高。综述了当前航空航天电子 设备冷却技术的研究进展和应用前景。传统冷却技术的局限性促使研究人员寻求创新的解决方案。微通道冷却技术通 过微小通道的设计和优化,提供了高效的散热和温度控制。纳米流体冷却技术则利用纳米颗粒在流体中的悬浮状态, 改善了传热性能和散热效率。</cite>
  - 同篇其它可定位片段：「航空航天电子设备冷却技术的综述表明,传统冷却 技术的局限性推动了新型冷却技术的发展。微通道冷却 技术、纳米流体冷却技术和…」

- 全文档结论级论点 ｜ 航空航天电子设备冷却技术综述与研究进展 ｜ `综述/述评` ｜ 命中方向：局限与失败 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4401139874" page="3" tier="fulltext">航空航天电子设备冷却技术的综述表明,传统冷却 技术的局限性推动了新型冷却技术的发展。微通道冷却 技术、纳米流体冷却技术和相变材料冷却技术都展现 出了潜力和优势。这些技术仍面临一些挑战,包括稳定 性、制造和成本等方面。未来的研究应注重解决这些问 题,并推动冷却技术的进一步发展。航空航天电子设备 冷却技术的创新成果将为航空航天工业带来更高效、可 靠和安全的电子设备,助力行业的发展。</cite>

- 全文档结论级论点 ｜ 航空航天电子设备冷却技术综述与研究进展 ｜ `综述/述评` ｜ 命中方向：方法、局限与失败 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4401139874" page="2" tier="fulltext">术的风扇或风道可以根据设备的不同需求进行调整和优 化。通过改变风扇的转速、调整风道的设计或者添加散 热装置,可以满足不同设备的散热要求。然而,强制对 流冷却技术也存在一些挑战和限制。例如,较高的功耗 和噪音、设备的复杂性以及额外的能源消耗等问题都需 要考虑。</cite>

- 结论级转述（摘要档，不允许页码） ｜ The use of machine learning on administrative and survey data to predict suicidal thoughts and behaviors: a systematic review ｜ `综述/述评`
  <cite id="https://openalex.org/W4392372453" page="0" tier="abstract">Background: Machine learning is a promising tool in the area of suicide prevention due to its ability to combine the effects of multiple risk factors and complex interactions. The power of machine lea…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Global estimate of burnout among the public health workforce: a systematic review and meta-analysis ｜ `综述/述评`
  <cite id="https://openalex.org/W4398161659" page="0" tier="abstract">INTRODUCTION: Burnout is an occupational phenomenon resulting from chronic workplace stress. We conducted this review to estimate the pooled global prevalence of burnout among the public health workfo…</cite>

- 结论级转述（摘要档，不允许页码） ｜ The Unified Theory of Acceptance and Use of Technology (UTAUT) in Higher Education: A Systematic Review ｜ `综述/述评`
  <cite id="https://openalex.org/W4392121261" page="0" tier="abstract">This systematic review evaluates the application of the Unified Theory of Acceptance and Use of Technology (UTAUT) model in higher education, analyzing 162 SSCI/SCI-E articles from 2008 to 2022. It re…</cite>

## 2023
- 细节论点（全文档 + 页码） ｜ Investigating Strategies and Best Practices in Teaching Heat and Temperature: a Systematic Review in Science and Physics Education ｜ `综述/述评`
  <cite id="https://openalex.org/W4385320612" page="1" tier="fulltext">Review in Science and Physics Education. Jurnal Penelitian Pendidikan IPA, 9(7), 263–269. https://doi.org/10.29303/jppipa.v9i7.4328 Investigating Strategies and Best Practices in Teaching Heat and Temperature: a Systematic Review in Science and Physics Education</cite>

- 全文档结论级论点 ｜ Investigating Strategies and Best Practices in Teaching Heat and Temperature: a Systematic Review in Science and Physics Education ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4385320612" page="3" tier="fulltext">This review investigates the strategies and best practices utilized in science education and physics education intended for imparting heat and temperature concepts effectively.</cite>

- 全文档结论级论点 ｜ Investigating Strategies and Best Practices in Teaching Heat and Temperature: a Systematic Review in Science and Physics Education ｜ `综述/述评` ｜ 命中方向：方法 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4385320612" page="4" tier="fulltext">In addition, the collaborative learning approach is also in line with socio-constructivism theory, where students interact with peers and learn to work in teams.</cite>

- 细节论点（全文档 + 页码） ｜ Flipped classroom strategies and innovative teaching approaches in physics education: A systematic review ｜ `综述/述评`
  <cite id="https://openalex.org/W4376111569" page="10" tier="fulltext">activities in a flipped introductory physics class. Physical Review Physics Education Research, 12(1), 010140.</cite>

- 全文档结论级论点 ｜ Flipped classroom strategies and innovative teaching approaches in physics education: A systematic review ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4376111569" page="2" tier="fulltext">This review is a rigorous source for physics education researchers.</cite>

- 全文档结论级论点 ｜ Flipped classroom strategies and innovative teaching approaches in physics education: A systematic review ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4376111569" page="2" tier="fulltext">This review well documents pre-class and in-class flipped learning activities.</cite>

- 细节论点（全文档 + 页码） ｜ Computational Literacy as an Important Element of a Digitized Science Teacher Education—A Systematic Review of Curriculum Patterns in Physics Teacher Education Degrees in Germany ｜ `综述/述评` ｜ 命中方向：方法
  <cite id="https://openalex.org/W4387878985" page="23" tier="fulltext">“edu4.0”) in the framework of the joint “Qualitätsoffensive Lehrerbildung”, grant number 01JA2011</cite>
  - 同篇其它可定位片段：「On a more fundamental level, the DPACK framework (see Figure…」

- 全文档结论级论点 ｜ Computational Literacy as an Important Element of a Digitized Science Teacher Education—A Systematic Review of Curriculum Patterns in Physics Teacher Education Degrees in Germany ｜ `综述/述评` ｜ 命中方向：数据与样本 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4387878985" page="21" tier="fulltext">Only in two states (MV, NI) are basic concepts of automation taught in most of the sample.</cite>

- 全文档结论级论点 ｜ Computational Literacy as an Important Element of a Digitized Science Teacher Education—A Systematic Review of Curriculum Patterns in Physics Teacher Education Degrees in Germany ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4387878985" page="23" tier="fulltext">Institutional Review Board Statement: Not applicable.</cite>

- 细节论点（全文档 + 页码） ｜ Science Teaching and Learning Through Digital Education: A Systematic Literature Review ｜ `综述/述评` ｜ 命中方向：方法
  <cite id="https://openalex.org/W4388981395" page="19" tier="fulltext">Framework for Teacher Knowledge. Teachers College Record, 108(6), 1017–1054.</cite>

- 细节论点（全文档 + 页码） ｜ Science Teaching and Learning Through Digital Education: A Systematic Literature Review ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4388981395" page="3" tier="fulltext">Research Questions The goal of this study is to perform a review of the literature on digital education in science teaching and learning. The following questions for research were employed: 1. How is digital education defined in science teaching and learning?</cite>

- 全文档结论级论点 ｜ Science Teaching and Learning Through Digital Education: A Systematic Literature Review ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4388981395" page="17" tier="fulltext">Conclusion Based on the literature review, it can be concluded that digital education yields numerous positive outcomes when incorporated into the teaching and learning process. With teachers serving as facilitators, digital teaching fosters active learning among students (Hafiza Hamzah</cite>

- 细节论点（全文档 + 页码） ｜ The Effectiveness of Inquiry-Based Virtual Laboratories on Students' Physics Creativity: A Systematic Literature Review ｜ `综述/述评`
  <cite id="https://openalex.org/W7224560419" page="10" tier="fulltext">This review of 42 studies published between 2013 and 2022 shows that inquiry-based</cite>
  - 同篇其它可定位片段：「The reviewer included studies published in English or Indone…」；「Discussion This review synthesised 42 studies published betw…」

- 全文档结论级论点 ｜ The Effectiveness of Inquiry-Based Virtual Laboratories on Students' Physics Creativity: A Systematic Literature Review ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7224560419" page="3" tier="fulltext">Unlike previous systematic reviews and meta-analyses that synthesized the</cite>

- 细节论点（全文档 + 页码） ｜ The Effectiveness of Inquiry-Based Virtual Laboratories on Students' Physics Creativity: A Systematic Literature Review ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7224560419" page="4" tier="fulltext">The reviewer included studies published in English or Indonesian between 1 January 2013 and</cite>

- 细节论点（全文档 + 页码） ｜ The Effectiveness of The Problem-Based Learning Model in Improving Conceptual Understanding in Physics Education: A Systematic Literature Review ｜ `综述/述评`
  <cite id="https://openalex.org/W7224563056" page="5" tier="fulltext">Sintesis terhadap 15 artikel menggunakan metode systematic literature review</cite>
  - 同篇其它可定位片段：「Efektivitas Model PBL terhadap Pemahaman Konsep Fisika Anali…」

- 全文档结论级论点 ｜ The Effectiveness of The Problem-Based Learning Model in Improving Conceptual Understanding in Physics Education: A Systematic Literature Review ｜ `综述/述评` ｜ 命中方向：方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7224563056" page="8" tier="fulltext">Learning Approach in Teaching and Learning Physics: A Systematic Literature Review.</cite>

- 细节论点（全文档 + 页码） ｜ The Effectiveness of The Problem-Based Learning Model in Improving Conceptual Understanding in Physics Education: A Systematic Literature Review ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7224563056" page="8" tier="fulltext">Mechanical Waves: Remediated by Problem-Based Instruction. Physical Review Physics Education Research, 18(1), 010140.</cite>

- 结论级转述（摘要档，不允许页码） ｜ Surveying Public Perceptions of Artificial Intelligence in Health Care in the United States: Systematic Review ｜ `综述/述评`
  <cite id="https://openalex.org/W4362522403" page="0" tier="abstract">BACKGROUND: This paper reviews nationally representative public opinion surveys on artificial intelligence (AI) in the United States, with a focus on areas related to health care. The potential health…</cite>

- 结论级转述（摘要档，不允许页码） ｜ A Meta-Analysis and Systematic Review of the Effect of Chatbot Technology Use in Sustainable Education ｜ `综述/述评`
  <cite id="https://openalex.org/W4319440682" page="0" tier="abstract">The development of artificial intelligence in recent years has promoted the use of chatbot technology in sustainable education. Many studies examined the effect of chatbots on learning outcomes. Howev…</cite>

## 2022
- 细节论点（全文档 + 页码） ｜ A Systematic Review on Algebraic Thinking in Education ｜ `综述/述评`
  <cite id="https://openalex.org/W4205809405" page="7" tier="fulltext">The literature review included 36 studies. Research</cite>

- 细节论点（全文档 + 页码） ｜ A Systematic Review on Algebraic Thinking in Education ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4205809405" page="1" tier="fulltext">A Systematic Review on Algebraic Thinking in Education Iskander R. Sibgatullin 1* , Andrey V. Korzhuev 2 , Elmira R. Khairullina 3 , Albina R. Sadykova 4</cite>

- 全文档结论级论点 ｜ A Systematic Review on Algebraic Thinking in Education ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4205809405" page="6" tier="fulltext">The current study is a scoping review of the existing literature on algebraic thinking. This review adhered to</cite>

- 细节论点（全文档 + 页码） ｜ Interactive Laboratories for Science Education: A Subjective Study and Systematic Literature Review ｜ `综述/述评`
  <cite id="https://openalex.org/W4296614677" page="31" tier="fulltext">LateNite Labs1. Available online: http://lwww.edsurge.com/product-reviews/late-nite-labs (accessed on 26 February 2022).</cite>
  - 同篇其它可定位片段：「Q3: Is the method in ISLs innovative, helpful and relevant t…」

- 细节论点（全文档 + 页码） ｜ Interactive Laboratories for Science Education: A Subjective Study and Systematic Literature Review ｜ `综述/述评` ｜ 命中方向：方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4296614677" page="7" tier="fulltext">Q3: Is the method in ISLs innovative, helpful and relevant to the community?</cite>

- 全文档结论级论点 ｜ Interactive Laboratories for Science Education: A Subjective Study and Systematic Literature Review ｜ `综述/述评` ｜ 命中方向：方法 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4296614677" page="4" tier="fulltext">To avoid any possible research bias, we followed a well-defined method for searching of articles, inclusion/exclusion, quality assessment, and data extraction.</cite>

- 结论级转述（摘要档，不允许页码） ｜ Air pollution and public health in Latin America and the Caribbean (LAC): a systematic review with meta-analysis ｜ `综述/述评`
  <cite id="https://openalex.org/W4298110494" page="0" tier="abstract">Background Over the years, air pollution has garnered increased attention from researchers who continue to provide studies and suggestive data that prove there is an ever-increasing risk of air pollut…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Evidence-Informed Public Health, Systematic Reviews and Meta-Analysis ｜ `综述/述评`
  <cite id="https://openalex.org/W4312413343" page="0" tier="abstract">Public health practitioners need to make decisions on the health and well-being of a population on a daily basis. They are faced with numerous questions such as the burden of disease in a community, t…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Survey of Machine Learning Techniques in the Analysis of EEG Signals for Parkinson’s Disease: A Systematic Review ｜ `综述/述评`
  <cite id="https://openalex.org/W4285011618" page="0" tier="abstract">Background: Parkinson’s disease (PD) affects 7–10 million people worldwide. Its diagnosis is clinical and can be supported by image-based tests, which are expensive and not always accessible. Electroe…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Strengthening systematic reviews in public health: guidance in the Cochrane Handbook for Systematic Reviews of Interventions , 2nd edition ｜ `综述/述评`
  <cite id="https://openalex.org/W4213435918" page="0" tier="abstract">AIMS: Decision makers in public health practice and policy rely on access to trustworthy, relevant, synthesized evidence. The second edition of the Cochrane Handbook for Systematic Reviews of Interven…</cite>

## 2021
- 细节论点（全文档 + 页码） ｜ Understanding the role of single‐board computers in engineering and computer science education: A systematic literature review ｜ `综述/述评` ｜ 命中方向：方法
  <cite id="https://openalex.org/W3166487790" page="15" tier="fulltext">The analyses in the studies are performed mainly from a quantitative approach (13 proposals) with descriptive</cite>
  - 同篇其它可定位片段：「In the timeframe of the review from 154 selected studies, 73…」；「J. Á. Ariza, and H. Baez, Understanding the role of single-b…」；「J. Á. Ariza, and H. Baez, Understanding the role of single-b…」

- 全文档结论级论点 ｜ Understanding the role of single‐board computers in engineering and computer science education: A systematic literature review ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W3166487790" page="1" tier="fulltext">J. Á. Ariza, and H. Baez, Understanding the role of single-board computers in engineering and computer science education: A systematic literature review, Comput. Appl. Eng.Educ.</cite>

- 全文档结论级论点 ｜ Understanding the role of single‐board computers in engineering and computer science education: A systematic literature review ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W3166487790" page="15" tier="fulltext">To collect the information, the authors prefer the surveys in the Likert Scale and semi-structured interviews.</cite>

- 结论级转述（摘要档，不允许页码） ｜ Effectiveness of public health measures in reducing the incidence of covid-19, SARS-CoV-2 transmission, and covid-19 mortality: systematic review and meta-analysis ｜ `综述/述评`
  <cite id="https://openalex.org/W3212693288" page="0" tier="abstract">Objective To review the evidence on the effectiveness of public health measures in reducing the incidence of covid-19, SARS-CoV-2 transmission, and covid-19 mortality. Design Systematic review and met…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Effectiveness of non-pharmaceutical public health interventions against COVID-19: A systematic review and meta-analysis ｜ `综述/述评`
  <cite id="https://openalex.org/W3214975582" page="0" tier="abstract">Non-Pharmaceutical Public Health Interventions (NPHIs) have been used by different countries to control the spread of the COVID-19. Despite available evidence regarding the effectiveness of NPHSs, the…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Toxoplasma gondii infection in domestic and wild felids as public health concerns: a systematic review and meta-analysis ｜ `综述/述评`
  <cite id="https://openalex.org/W3159649627" page="0" tier="abstract">Felidae as definitive hosts for Toxoplasma gondii play a major role in transmission to all warm-blooded animals trough oocysts dissemination. Therefore the current comprehensive study was performed to…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Applying natural language processing and machine learning techniques to patient experience feedback: a systematic review ｜ `综述/述评`
  <cite id="https://openalex.org/W3133792808" page="0" tier="abstract">OBJECTIVES: Unstructured free-text patient feedback contains rich information, and analysing these data manually would require a lot of personnel resources which are not available in most healthcare o…</cite>

## 2020
- 结论级转述（摘要档，不允许页码） ｜ Utilization of public health care by people with private health insurance: a systematic review and meta-analysis ｜ `综述/述评`
  <cite id="https://openalex.org/W3045267055" page="0" tier="abstract">BACKGROUND: The objective of this systematic review was to explore the association between private health insurance and health care utilization. METHODS: We searched the MEDLINE, EMBASE, and Cochrane…</cite>

- 结论级转述（摘要档，不允许页码） ｜ A systematic review of the applications of artificial intelligence and machine learning in autoimmune diseases ｜ `综述/述评`
  <cite id="https://openalex.org/W3010274200" page="0" tier="abstract">Autoimmune diseases are chronic, multifactorial conditions. Through machine learning (ML), a branch of the wider field of artificial intelligence, it is possible to extract patterns within patient dat…</cite>

## 2019
- 结论级转述（摘要档，不允许页码） ｜ Associations of Public Transportation Use With Cardiometabolic Health: A Systematic Review and Meta-Analysis ｜ `综述/述评`
  <cite id="https://openalex.org/W2915012811" page="0" tier="abstract">Public transportation provides an opportunity to incorporate physical activity into journeys, but potential health impacts have not been systematically examined. We searched the literature for article…</cite>

## 2017
- 细节论点（全文档 + 页码） ｜ A systematic review of data mining and machine learning for air pollution epidemiology ｜ `综述/述评` ｜ 命中方向：方法
  <cite id="https://openalex.org/W2768650472" page="11" tier="fulltext">Machine Learning Model comparison for forecasting NO2 and PM10 concentrations</cite>

- 全文档结论级论点 ｜ A systematic review of data mining and machine learning for air pollution epidemiology ｜ `综述/述评` ｜ 命中方向：数据与样本 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W2768650472" page="17" tier="fulltext">This work was supported by a Collaborative Health Research Grant for CIHR/NSERC, and the Alberta Institute for Machine Intelligence (AMII). Availability of data and materials The datasets generated or analyzed during our survey are available from the corresponding author upon reasonable request.</cite>

- 全文档结论级论点 ｜ A systematic review of data mining and machine learning for air pollution epidemiology ｜ `综述/述评` ｜ 命中方向：局限与失败 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W2768650472" page="17" tier="fulltext">Neto UMB, Dougherty ER. Error estimation for pattern recognition.</cite>

- 细节论点（全文档 + 页码） ｜ Menthol cigarettes and the public health standard: a systematic review ｜ `综述/述评`
  <cite id="https://openalex.org/W2778254789" page="12" tier="fulltext">Survey on drug use and health. Tob Control. 2014;23(1):7–13.</cite>
  - 同篇其它可定位片段：「Menthol brand switching among adolescents and young adults i…」

- 细节论点（全文档 + 页码） ｜ Menthol cigarettes and the public health standard: a systematic review ｜ `综述/述评` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W2778254789" page="12" tier="fulltext">Menthol brand switching among adolescents and young adults in the National Youth Smoking Cessation Survey. Am J Public Health. 2012;102(7): 1310–2.</cite>

- 全文档结论级论点 ｜ Menthol cigarettes and the public health standard: a systematic review ｜ `综述/述评` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W2778254789" page="10" tier="fulltext">Health Interview Survey; NSDUH: National Survey on Drug Use and Health;</cite>

- 结论级转述（摘要档，不允许页码） ｜ Narratives of community engagement: a systematic review-derived conceptual framework for public health interventions ｜ `综述/述评`
  <cite id="https://openalex.org/W2772482960" page="0" tier="abstract">BACKGROUND: Government policy increasingly supports engaging communities to promote health. It is critical to consider whether such strategies are effective, for whom, and under what circumstances. Ho…</cite>

