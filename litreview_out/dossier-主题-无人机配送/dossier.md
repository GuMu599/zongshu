# 写作素材包（dossier）

- 主题：`主题-无人机配送` ｜ 契约版本 `2026-11-20c` ｜ 锚点 82 条（论点句 69 ｜ 数值 13）｜ 文献池 40 篇
- 口径：全文判定 `2026-11-19b` ｜ 抽取规则 `2026-11-20a` ｜ 分析规则 `2026-11-20c`
- 方向：intent terms=uav、drone、delivery、routing、dispatch、路径规划、调度、无人机配送、低空物流 ｜ slots=数值、方法、数据与样本、对照与基准、局限与失败 ｜ avoid=综述以外的科普与政策解读（每篇最多取 3 条）

> 这一份就是写作要读的全部素材。每个句子只能引下面的锚点编号；锚点字面串是原文，改写措辞可以，**增删数字、加方法名、补页码都不行**。写完填 draft.json，跑 `python -m litreview dossier --check`。

## 一、分节与可用锚点

### `S1` 指标 cost（2 篇文献） ｜ 依据 `cluster:cost`
- 年份：2025、2026 ｜ 中文侧数值 0 条
- 文献：`https://openalex.org/W4407748640`、`https://openalex.org/W7165837744`
- 规则：跨篇比较只在本簇内的同指标、同量纲之间做
- 规则：簇内只有 1 篇时写成个案，不写成『研究表明』
- S0019 ｜ W4407748640 ｜ 第8页 ｜ 细节论点（全文档档）｜ Equation (9) represents the objective function, which minimizes the total delivery cost. T…
- S0020 ｜ W4407748640 ｜ 第16页 ｜ 细节论点（全文档档）｜ C is the total delivery cost, in CNY. C1 is the delivery cost for vehicles, in CNY. C2 is…
- S0021 ｜ W4407748640 ｜ 第20页 ｜ 细节论点（全文档档）｜ International Conference on Control and Computer Vision, ICCCV 2019, Jeju Island, Republic…
- S0053 ｜ W7165837744 ｜ 第5页 ｜ 细节论点（全文档档）｜ The symbols and definitions of the parameters and variables are presented in Table 1.
- S0054 ｜ W7165837744 ｜ 第14页 ｜ 细节论点（全文档档）｜ The detailed procedure is summarized in Algorithm 1 below.
- S0055 ｜ W7165837744 ｜ 第21页 ｜ 细节论点（全文档档）｜ As shown in Table 8, as the drone’s maximum payload capacity increases from 5 kg to 15 kg,…
- N0007 ｜ W4407748640 ｜ 第18页 ｜ `cost=10.1 %` ｜ are reduced. The average delivery cost deviation between case 1 and case 3 is 10.1%, with…
- N0008 ｜ W4407748640 ｜ 第18页 ｜ `cost=10.1 %` ｜ reduced. The average delivery cost deviation between case 1 and case 3 is 10.1%, with a
- N0010 ｜ W7165837744 ｜ 第19页 ｜ `cost=11.43 %`｜区间 1.43→11.43，方向 ↓ ｜ with savings ranging from 1.43% to 11.43%. Compared with the WOA, the average cost
- N0011 ｜ W7165837744 ｜ 第19页 ｜ `cost=6.17 %` ｜ the IWOA reduces the total distribution cost by an average of 6.17% compared with VNS,
- N0012 ｜ W7165837744 ｜ 第19页 ｜ `cost=8.29 %`｜方向 ↓，样本 100.0 ｜ 100 customer points, the IWOA achieves an average cost reduction of 8.29% relative to
- N0013 ｜ W7165837744 ｜ 第20页 ｜ `cost=4723.62`｜区间 4777.05→4723.62，方向 ↓ ｜ increases from 2 to 6, the total cost decreases from 4777.05 to 4723.62.

### `S2` 指标 cost+error rate（1 篇文献） ｜ 依据 `cluster:cost+error rate`
- 年份：2023 ｜ 中文侧数值 0 条
- 文献：`https://openalex.org/W4389432372`
- 规则：跨篇比较只在本簇内的同指标、同量纲之间做
- 规则：簇内只有 1 篇时写成个案，不写成『研究表明』
- S0006 ｜ W4389432372 ｜ 第4页 ｜ 结论级转述（全文档档）｜ TSPD, and designed a heuristic algorithm to handle medium and large-scale instances.
- S0007 ｜ W4389432372 ｜ 第6页 ｜ 细节论点（全文档档）｜ In this paper, VRPDTWDD is assumed to be explored in two-dimensional (2D) space.
- S0008 ｜ W4389432372 ｜ 第6页 ｜ 结论级转述（全文档档）｜ The truck and drone both maintain a constant speed during the delivery process, and the dr…
- N0001 ｜ W4389432372 ｜ 第19页 ｜ `error rate=1.37 %` ｜ 342.3882, and the average error rate relative to the minimum value is 1.37%. The maximum
- N0002 ｜ W4389432372 ｜ 第19页 ｜ `error rate=1.73 %` ｜ value is 516.1252, and the average error rate relative to the minimum value is 1.73%. The
- N0003 ｜ W4389432372 ｜ 第19页 ｜ `error rate=2.69 %` ｜ the average error rate relative to the minimum value is 2.69%. The maximum value of
- N0004 ｜ W4389432372 ｜ 第20页 ｜ `cost=232.1869 $` ｜ provide delivery services to all customers, at a total delivery cost of $232.1869. Figure…

### `S3` 指标 delivery time+travel distance（1 篇文献） ｜ 依据 `cluster:delivery time+travel distance`
- 年份：2024 ｜ 中文侧数值 0 条
- 文献：`https://openalex.org/W4403753861`
- 规则：跨篇比较只在本簇内的同指标、同量纲之间做
- 规则：簇内只有 1 篇时写成个案，不写成『研究表明』
- S0015 ｜ W4403753861 ｜ 第11页 ｜ 细节论点（全文档档）｜ The algorithm developed in this paper outperforms the NNHis SaNSDE I algorithm in datasets…
- S0016 ｜ W4403753861 ｜ 第12页 ｜ 细节论点（全文档档）｜ P.M. (2023b). A framework for the analysis of metaheuristics for the travelling salesman p…
- S0017 ｜ W4403753861 ｜ 第12页 ｜ 结论级转述（全文档档）｜ Recent dynamic vehicle routing problems: A survey.
- N0005 ｜ W4403753861 ｜ 第1页 ｜ `delivery time=39 %` ｜ (2015), and the performance of the algorithm was compared by benchmarking the results of t…
- N0006 ｜ W4403753861 ｜ 第11页 ｜ `travel distance=7 %` ｜ total distance was between 7% and 69%, from VRP to

### `S4` 指标 latency（1 篇文献） ｜ 依据 `cluster:latency`
- 年份：2025 ｜ 中文侧数值 1 条
- 文献：`https://openalex.org/W4414190838`
- 规则：跨篇比较只在本簇内的同指标、同量纲之间做
- 规则：簇内只有 1 篇时写成个案，不写成『研究表明』
- S0032 ｜ W4414190838 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 从算法、感知、协同等方面给出优化策略以提升路径规划的智能化、实时性和抗干扰能力,给实战部署提供可靠的技术支撑。
- S0033 ｜ W4414190838 ｜ 第3页 ｜ 细节论点（全文档档）｜ 北京工业大学,2024. 作者简介:陈虎(1981.4—),单位名称:胜利油田应急 救援中心滨州综合应急救援站,毕业学校:中国石油大学 (华东)。
- S0034 ｜ W4414190838 ｜ 第3页 ｜ 细节论点（全文档档）｜ 智能城市应用·2025 第8卷 第7期 Smart City Application.2025,8(7) 118 Copyright © 2025 by authors and V…
- N0009 ｜ W4414190838 ｜ 第2页 ｜ `latency=2.3 s` ｜ 只有57%且平均路径调整还延迟超2.3s,由于火场环境不

### `X1` 跨篇分歧与口径 ｜ 依据 `conflicts`
- 文献：`https://openalex.org/W4407748640`、`https://openalex.org/W7165837744`
- 规则：分歧只能写成『口径未对齐』或『条件不同』，除非同一指标同量纲同条件下方向相反
- 规则：每组分歧都要给出两侧锚点编号
- N0007 ｜ W4407748640 ｜ 第18页 ｜ `cost=10.1 %` ｜ are reduced. The average delivery cost deviation between case 1 and case 3 is 10.1%, with…
- N0008 ｜ W4407748640 ｜ 第18页 ｜ `cost=10.1 %` ｜ reduced. The average delivery cost deviation between case 1 and case 3 is 10.1%, with a
- N0011 ｜ W7165837744 ｜ 第19页 ｜ `cost=6.17 %` ｜ the IWOA reduces the total distribution cost by an average of 6.17% compared with VNS,

### `B1` 摘要档文献（只能结论级转述） ｜ 依据 `tier:abstract`
- 文献：`https://openalex.org/W4318464221`、`https://openalex.org/W4362583780`、`https://openalex.org/W4383894985`、`https://openalex.org/W4385462098`、`https://openalex.org/W4386053882`、`https://openalex.org/W4393870602`、`https://openalex.org/W4400119952`、`https://openalex.org/W4402521215`、`https://openalex.org/W4405787520`、`https://openalex.org/W4409710710`、`https://openalex.org/W4414988478`、`https://openalex.org/W4415611735`、`https://openalex.org/W7123242867`、`https://openalex.org/W7133412880`、`https://openalex.org/W7137217880`、`https://openalex.org/W7141574873`、`https://openalex.org/W7153195319`、`https://openalex.org/W7160852048`、`https://openalex.org/W7165040616`、`https://openalex.org/W7165747665`、`https://openalex.org/W7166804027`、`https://openalex.org/W7166821108`、`https://openalex.org/W7172418196`、`https://openalex.org/W7221748926`、`https://openalex.org/W7222916883`
- 规则：摘要档锚点只支撑结论级转述，写页码或数值细节即违规
- 规则：综述与建模类文献只用于交代研究版图，不当作本主题的实验证据
- S0001 ｜ W4318464221 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Recently, owing to the high mobility and low cost of drones, drone-based delivery systems…
- S0002 ｜ W4362583780 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Background: UAVs (Unmanned Aerial Vehicles) and SUGVs (Sidewalk Unmanned Ground Vehicles)…
- S0003 ｜ W4383894985 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ In light of e-commerce's exponential growth trajectory over recent years, it has never bee…
- S0004 ｜ W4385462098 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This paper analyses a new hybrid paradigm resulting from the integration of unmanned aeria…
- S0005 ｜ W4386053882 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The employment of drones for the distribution of goods represents a significant avenue for…
- S0009 ｜ W4393870602 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Order distribution and routing optimization of takeout delivery is a challenging research…
- S0013 ｜ W4400119952 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This study focuses on collaborative UAV/UGV routing problem in emergency logistics aiming…
- S0014 ｜ W4402521215 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ In recent years, the delivery of medical supplies has faced significant challenges due to…
- S0018 ｜ W4405787520 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The Vehicle Routing Problem with Drones (VRPD) seeks to optimize the routing paths for bot…
- S0022 ｜ W4409710710 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ With the growing demand for delivery services and the escalating labor costs, much effort…
- S0035 ｜ W4414988478 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ We address the Truck-based Drone Delivery Routing Problem with Time Windows, a generalizat…
- S0039 ｜ W4415611735 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Drone delivery has gained significant traction in e-commerce, particularly for parcel and…
- S0045 ｜ W7123242867 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Introduction This thesis explores how a modular conceptual framework can support UAV-based…
- S0046 ｜ W7133412880 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Este documento presenta un modelo matemático basado en el problema de ruteo de vehículos c…
- S0047 ｜ W7137217880 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The increasing demand for efficient last-mile delivery has spurred interest in optimizing…
- S0048 ｜ W7141574873 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Autonomous Aerial Vehicles (AAVs) - known as drones - employment in delivery services is o…
- S0049 ｜ W7153195319 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Drone delivery is rapidly emerging as a cost-effective and energy efficient alternative fo…
- S0050 ｜ W7160852048 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ This paper investigates the multi-objective drone routing problem for on-demand delivery c…
- S0051 ｜ W7165040616 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Existing truck–drone collaborative routing models predominantly assume fixed flight speeds…
- S0052 ｜ W7165747665 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Addressing the “last mile” logistics challenge, this paper proposes a truck and heterogene…
- S0059 ｜ W7166804027 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Truck-drone delivery is an emerging last-mile logistics mode combining the long-haul capac…
- S0060 ｜ W7166821108 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ With the rapid growth in e-commerce demand, increasing pressure on same-day delivery, and…
- S0061 ｜ W7172418196 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Truck–UAV collaborative delivery can improve last-mile logistics efficiency, but fixed-nod…
- S0065 ｜ W7221748926 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ Rural last-mile logistics remains challenging because of sparse demand, limited road infra…
- S0069 ｜ W7222916883 ｜ 摘要档 ｜ 结论级转述（摘要档档）｜ The growth of e-commerce and the demand for ever shorter delivery lead times put considera…

### `Z1` 中文侧证据 ｜ 依据 `language`
- 文献：`https://openalex.org/W4411781210`、`https://openalex.org/W4412681869`、`https://openalex.org/W4414190838`、`https://openalex.org/W4415464799`、`https://openalex.org/W4416838015`、`https://openalex.org/W4416943609`、`https://openalex.org/W7166102547`、`https://openalex.org/W7213294892`、`https://openalex.org/W7222453958`
- 规则：中文侧条数少就显式说明，不拿英文结论冒充中文文献结论
- S0026 ｜ W4411781210 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 要:通过探讨通信受限条件下多无人机协同环境覆盖路径规划的问题。针对无人机在复杂环境中的协同作业 需求,提出一种基于分布式协同机制和有限通信能力的路径规划算法。该算法通过优化无人机之…
- S0027 ｜ W4411781210 ｜ 第2页 ｜ 结论级转述（全文档档）｜ 基于启发式搜索的路径规划方法,它利用启发式信息来 引导搜索过程,从而加速找到最优解或近似最优解。这 类方法包括遗传算法、蚁群算法、粒子群算法等,它们 具有全局搜索能力强、易于并行化…
- S0028 ｜ W4411781210 ｜ 第3页 ｜ 结论级转述（全文档档）｜ 本文研究了通信受限条件下多无人机协同环境覆盖 路径规划的关键问题,提出了一种有效的解决方案。通 过理论分析和实验验证,证明了该算法在复杂环境中的 可行性和优越性。未来,将继续深化相…
- S0029 ｜ W4412681869 ｜ 第1页 ｜ 细节论点（全文档档）｜ [摘要]“多规合一”是新时代国土空间规划体系改革的重要方向,其实践路径与村庄规划的实用性需求相结合,成为乡村振兴 与城乡融合发展的关键抓手。文中综合运用文献研究、案例分析与实地调研…
- S0030 ｜ W4412681869 ｜ 第3页 ｜ 细节论点（全文档档）｜ 城市建设与规划·2025 第2卷 第3期 Urban Construction and Planning.2025,2(3) 48 Copyright © 2025 by auth…
- S0031 ｜ W4412681869 ｜ 第3页 ｜ 细节论点（全文档档）｜ 村庄提供技术指导,累计解决规划冲突问题2300 余件。
- S0032 ｜ W4414190838 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 从算法、感知、协同等方面给出优化策略以提升路径规划的智能化、实时性和抗干扰能力,给实战部署提供可靠的技术支撑。
- S0033 ｜ W4414190838 ｜ 第3页 ｜ 细节论点（全文档档）｜ 北京工业大学,2024. 作者简介:陈虎(1981.4—),单位名称:胜利油田应急 救援中心滨州综合应急救援站,毕业学校:中国石油大学 (华东)。
- S0034 ｜ W4414190838 ｜ 第3页 ｜ 细节论点（全文档档）｜ 智能城市应用·2025 第8卷 第7期 Smart City Application.2025,8(7) 118 Copyright © 2025 by authors and V…
- S0036 ｜ W4415464799 ｜ 第1页 ｜ 细节论点（全文档档）｜ 石家庄创享科技产业服务有限公司,河北石家庄050000 摘要:智能建造背景下,建筑施工机器人的路径规划与效率优化是提升施工自动化水平的关键。通过融合环境感 知、路径算法与任务调度技…
- S0037 ｜ W4415464799 ｜ 第2页 ｜ 细节论点（全文档档）｜ 2025 年第7 期 术,弥补GPS 信号缺失的影响。路径设计需避开地质 薄弱区域,结合超前地质预报数据,在可能发生坍塌 的区域预设绕行路径。针对狭窄空间作业场景,开发 紧凑型路径…
- S0038 ｜ W4415464799 ｜ 第2页 ｜ 细节论点（全文档档）｜ 依托5G 通信网络构建机器人状态感知网络,网络节
- S0040 ｜ W4416838015 ｜ 第1页 ｜ 细节论点（全文档档）｜ 通过对国内外发生的无人机威胁事件进行梳理汇 总,自2023 年以来,全国范围内共发生有据可查的机 场无人机非法侵入事件超过120 起。部分事件,如2024 年9 月天津滨海机场发生…
- S0041 ｜ W4416838015 ｜ 第2页 ｜ 细节论点（全文档档）｜ 2.1 法规机制不健全造成的顶层设计缺位 一是国家层面缺乏反无人机专项法律规范。《暂 行条例》虽明确了飞行分类与审批流程,但对“非法入 侵保护禁区”“攻击或破坏设施”等行为的法律责…
- S0042 ｜ W4416838015 ｜ 第3页 ｜ 细节论点（全文档档）｜ 2025 年第8 期 等部门,但该平台监管对象仅为登记在册的正规厂商 无人机,且需要无人机具备4G 通信模块,才能实时发 现监控,发生违规情况多属于前节提到的“无意黑飞”, 对等级…
- S0043 ｜ W4416943609 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 摘要:城市复杂建筑群的无人机配送,动态障碍物实时识别与避障是关键挑战。城市化进程加速,建筑群密集度 和飞行环境复杂性增加,无人机配送系统面临显著飞行安全风险。传统避障算法针对静态障…
- S0044 ｜ W4416943609 ｜ 第4页 ｜ 细节论点（全文档档）｜ 2025 年第9 期 5.3 无人机配送系统与智能城市的深度融合发展 未来,无人机配送系统将会与智能城市的各项基 础设施和系统深度融合,智能城市的建设工作,为无 人机提供了更加精准…
- S0056 ｜ W7166102547 ｜ 第1页 ｜ 细节论点（全文档档）｜ 河南钢铁集团安阳钢铁股份公司运输作业部 河南 安阳 455004 摘 要:冶金铁路无人调车系统需适应短距离、低速、复杂轨道环境。系统构建包括:分析调车作业环境特征, 构建路…
- S0057 ｜ W7166102547 ｜ 第3页 ｜ 结论级转述（全文档档）｜ 时间直接反映路径规划算法的响应速度与运行效率,路径
- S0058 ｜ W7166102547 ｜ 第3页 ｜ 结论级转述（全文档档）｜ 有强鲁棒性。轨迹跟踪中,滑模面可设计为位置与速度 误差线性组合,确保状态有限时间收敛。针对非线性特 性,需采用高阶或终端滑模设计消除抖振。结合边界层 方法或饱和函数替代符号函数,降…
- S0062 ｜ W7213294892 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 算法优化及仿真验证工作。实验表明,任务分配效果和路径规划质量提升,有效解决了山区复杂环境下无人机协同运输难题。
- S0063 ｜ W7213294892 ｜ 第3页 ｜ 结论级转述（全文档档）｜ 资运输效率,综合环境适配性显著优于传统路径规划算法。
- S0064 ｜ W7213294892 ｜ 第5页 ｜ 细节论点（全文档档）｜ ∞, dk< Rk < dk< S (9) Fs 为飞行安全性函数,空域内存在中心坐标为Ok, 半径为Rk,的障碍物K,无人机的飞行节点与障碍物的 法向距离dk 应大于安全距离阈值…
- S0066 ｜ W7222453958 ｜ 第1页 ｜ 结论级转述（全文档档）｜ 摘 要:林业调查规划设计对野外勘测精度与作业效率有着较高要求,传统人工作业模式难以适配复杂林区的精 细化作业需求。本文系统梳理无人机遥感技术的完整作业体系与野外作业特征,结合林业…
- S0067 ｜ W7222453958 ｜ 第2页 ｜ 结论级转述（全文档档）｜ 数据基础,为后续地形分析与规划设计提供详实依据。
- S0068 ｜ W7222453958 ｜ 第3页 ｜ 结论级转述（全文档档）｜ 通过梳理无人机遥感技术的体系构成与作业优势, 结合林业调查规划设计的工作内容与技术需求,明确该 技术在资源摸排、地形勘测、空间规划中的应用价值。
- N0009 ｜ W4414190838 ｜ 第2页 ｜ `latency=2.3 s` ｜ 只有57%且平均路径调整还延迟超2.3s,由于火场环境不

### `G1` 局限与证据缺口 ｜ 依据 `gaps`
- 必须声明的缺口编号：`g2`、`g3`、`g5`、`g6`、`g7`、`g8`、`g9`、`g12`、`g13`
- 规则：这一节不许省略、不许留空；没证据的维度写『未见报告』，孤证写成个案
- 规则：draft 里必须用 `gaps` 字段逐条对上编号
- 本节没有可用锚点（那就只能写『没有可核验证据』）。

## 二、可比性（分析层已判，不许自己放宽）
- 主题簇按指标组合归（4 个）；意图词命中率见下，不够格分节的已进禁令表。
- 切面命中率（分母：5 篇有数值记录的文献）：`delivery`背景词 80%、`drone`背景词 80%、`routing`背景词 80%、`dispatch`未命中 0%、`uav`未命中 0%、`低空物流`未命中 0%、`无人机配送`未命中 0%、`调度`未命中 0%、`路径规划`未命中 0%
- 分歧：指标 `cost`（%）在 `W7165837744` 第19页=6.17 与 `W4407748640` 第18页=10.1 之间差 64% ｜ 条件：口径未对齐（数据集/方法未点名或不同）

## 三、缺口（逐条声明，编号要对上 draft 的 gaps 字段）
- `g1` ｜ 槽位 ｜ `number`：有 13 处证据 ｜ 补法：—
- `g2`（必须声明） ｜ 槽位 ｜ `method`：0 处证据（成稿只能写成『未见报告』） ｜ 补法：扩大 --limit / 换检索式，或在正文里显式承认这个维度缺数据
- `g3`（必须声明） ｜ 槽位 ｜ `dataset`：0 处证据（成稿只能写成『未见报告』） ｜ 补法：扩大 --limit / 换检索式，或在正文里显式承认这个维度缺数据
- `g4` ｜ 槽位 ｜ `baseline`：有 2 处证据 ｜ 补法：—
- `g5`（必须声明） ｜ 槽位 ｜ `limitation`：0 处证据（成稿只能写成『未见报告』） ｜ 补法：扩大 --limit / 换检索式，或在正文里显式承认这个维度缺数据
- `g6`（必须声明） ｜ 孤证 ｜ 指标 `delivery time` 只有 1 篇全文数值支撑（https://openalex.org/W4403753861 第 1 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g7`（必须声明） ｜ 孤证 ｜ 指标 `error rate` 只有 1 篇全文数值支撑（https://openalex.org/W4389432372 第 19 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g8`（必须声明） ｜ 孤证 ｜ 指标 `latency` 只有 1 篇全文数值支撑（https://openalex.org/W4414190838 第 2 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g9`（必须声明） ｜ 孤证 ｜ 指标 `travel distance` 只有 1 篇全文数值支撑（https://openalex.org/W4403753861 第 11 页） ｜ 补法：综述里这条只能写成个案，不能写成『研究表明』
- `g10` ｜ 切面 ｜ 检索意图里 6 个词在可见原文（标题+片段）里一次都没出现：dispatch、uav、低空物流、无人机配送、调度、路径规划 ｜ 补法：这些词只存在于检索式而不存在于证据句；成稿不要按它们分节
- `g11` ｜ 切面 ｜ 3 个意图词命中率≥60%，只能当背景词：delivery、drone、routing ｜ 补法：分面改用指标组合簇，别用这些词
- `g12`（必须声明） ｜ 方法 ｜ 13/13 条记录没有论文点名的方法名，方法×指标只能按文献列 ｜ 补法：要写方法对照就得回全文点名方法的句子，或降档为『未点名方法』
- `g13`（必须声明） ｜ 语言 ｜ 中文侧数值记录 1/13 条 ｜ 补法：中文全文多为首页摘要+标题串，需更多中文全文或降档为摘要级表述

## 四、禁用表述
- `dispatch` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g10） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `uav` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g10） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `低空物流` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g10） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `无人机配送` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g10） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `调度` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g10） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `路径规划` ｜ 原因：只存在于检索式，可见原文里 0 次命中（g10） ｜ 允许的用法：只在描述检索范围时出现，不能用来分节或当论文内容表述
- `delivery` ｜ 原因：命中率≥60%，是背景词（g11） ｜ 允许的用法：可以叙述总体背景，不能用来给文献分节
- `drone` ｜ 原因：命中率≥60%，是背景词（g11） ｜ 允许的用法：可以叙述总体背景，不能用来给文献分节
- `routing` ｜ 原因：命中率≥60%，是背景词（g11） ｜ 允许的用法：可以叙述总体背景，不能用来给文献分节
- `「W4389432372」当作方法名` ｜ 原因：该文献全文没点名方法，W4389432372 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W7165837744」当作方法名` ｜ 原因：该文献全文没点名方法，W7165837744 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W4403753861」当作方法名` ｜ 原因：该文献全文没点名方法，W4403753861 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W4407748640」当作方法名` ｜ 原因：该文献全文没点名方法，W4407748640 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- `「W4414190838」当作方法名` ｜ 原因：该文献全文没点名方法，W4414190838 是文献编号不是方法 ｜ 允许的用法：按文献成行叙述，写『方法未点名』
- 以下文献全文没有点名方法，正文不许给它安方法名：`W4389432372`、`W7165837744`、`W4403753861`、`W4407748640`、`W4414190838`

## 五、参考文献池
- 池外的文献不许出现在正文；`metadata` 档只能出现在这一节。作者/期刊字段不在检索切片里，交付导出时按 GB/T 7714 另取（见 T10）。
- `W4318464221` ｜ 2023 ｜ 摘要档 ｜ Drone Routing for Drone-Based Delivery Systems: A Review of Trajectory… ｜ https://doi.org/10.3390/s23031463 ｜ 锚点：S0001
- `W4362583780` ｜ 2023 ｜ 摘要档 ｜ A Comparative Review of Air Drones (UAVs) and Delivery Bots (SUGVs) fo… ｜ https://doi.org/10.3390/logistics7020021 ｜ 锚点：S0002
- `W4383894985` ｜ 2023 ｜ 摘要档 ｜ Last mile delivery Optimisation model for drone-enabled Vehicle Routin… ｜ https://doi.org/10.59973/emjsr.11 ｜ 锚点：S0003
- `W4385462098` ｜ 2023 ｜ 摘要档 ｜ A new hybrid distribution paradigm: Integrating drones in medicines de… ｜ https://doi.org/10.1016/j.eswa.2023.120992 ｜ 锚点：S0004
- `W4386053882` ｜ 2023 ｜ 摘要档 ｜ Multivisit Drone-Vehicle Routing Problem with Simultaneous Pickup and… ｜ https://doi.org/10.1155/2023/1183764 ｜ 锚点：S0005
- `W4389432372` ｜ 2023 ｜ 全文档 ｜ Vehicle Routing Problem with Drones Considering Time Windows and Dynam… ｜ https://doi.org/10.3390/app132413086 ｜ 锚点：N0001、N0002、N0003、N0004、S0006、S0007、S0008
- `W4393870602` ｜ 2024 ｜ 摘要档 ｜ Order Distribution and Routing Optimization for Takeout Delivery under… ｜ https://doi.org/10.3390/jtaer19020041 ｜ 锚点：S0009
- `W4394867680` ｜ 2024 ｜ 全文档 ｜ VRPD-DT: Vehicle Routing Problem with Drones Under Dynamically Changin… ｜ https://doi.org/10.48550/arxiv.2404.09065 ｜ 锚点：S0010、S0011、S0012
- `W4400119952` ｜ 2024 ｜ 摘要档 ｜ Collaborative Truck/Drone Routing Problem: An Application to Disaster… ｜ https://doi.org/10.52693/jsas.1474515 ｜ 锚点：S0013
- `W4402521215` ｜ 2024 ｜ 摘要档 ｜ Vehicle-UAV Integrated Routing Optimization Problem for Emergency Deli… ｜ https://doi.org/10.3390/electronics13183650 ｜ 锚点：S0014
- `W4403753861` ｜ 2024 ｜ 全文档 ｜ An Evolutionary Algorithm For the Vehicle Routing Problem with Drones… ｜ https://doi.org/10.48550/arxiv.2409.14173 ｜ 锚点：N0005、N0006、S0015、S0016、S0017
- `W4405787520` ｜ 2024 ｜ 摘要档 ｜ SmartPathfinder: Pushing the Limits of Heuristic Solutions for Vehicle… ｜ https://doi.org/10.1109/iros58592.2024.10801949 ｜ 锚点：S0018
- `W4407748640` ｜ 2025 ｜ 全文档 ｜ Time-Dependent Vehicle Routing Problem with Drones Under Vehicle Restr… ｜ https://doi.org/10.3390/app15042207 ｜ 锚点：N0007、N0008、S0019、S0020、S0021
- `W4409710710` ｜ 2025 ｜ 摘要档 ｜ Integrating Autonomous Vehicles and Drones for Last-Mile Delivery: A R… ｜ https://doi.org/10.3390/drones9040280 ｜ 锚点：S0022
- `W4411550704` ｜ 2025 ｜ 全文档 ｜ Hybrid Memetic Search for Electric Vehicle Routing With Time Windows,… ｜ https://doi.org/10.1109/tetci.2025.3579302 ｜ 锚点：S0023、S0024、S0025
- `W4411781210` ｜ 2025 ｜ 全文档 ｜ 通信受限条件下多无人机协同环境覆盖路径规划 ｜ https://doi.org/10.37155/2717-5170-0702-30 ｜ 锚点：S0026、S0027、S0028
- `W4412681869` ｜ 2025 ｜ 全文档 ｜ “多规合一”下国土空间规划中实用性村庄规划技术分析 ｜ https://doi.org/10.33142/ucp.v2i3.16745 ｜ 锚点：S0029、S0030、S0031
- `W4414190838` ｜ 2025 ｜ 全文档 ｜ 消防机器人路径智能规划系统优化方法研究 ｜ https://doi.org/10.33142/sca.v8i7.17151 ｜ 锚点：N0009、S0032、S0033、S0034
- `W4414988478` ｜ 2025 ｜ 摘要档 ｜ A Branch-Cut-and-Price algorithm for the Truck-based Drone Delivery Ro… ｜ hal.science ｜ 锚点：S0035
- `W4415464799` ｜ 2025 ｜ 全文档 ｜ 智能建造背景下建筑施工机器人的路径规划与效率优化 ｜ https://doi.org/10.63887/fet.2025.1.7.72 ｜ 锚点：S0036、S0037、S0038
- `W4415611735` ｜ 2025 ｜ 摘要档 ｜ Drone–Rider Joint Delivery Routing with Arc Obstacle Avoidance ｜ https://doi.org/10.3390/app152111469 ｜ 锚点：S0039
- `W4416838015` ｜ 2025 ｜ 全文档 ｜ 机场防范无人机侵入策略研究 ｜ https://doi.org/10.63887/jeti.2025.1.8.55 ｜ 锚点：S0040、S0041、S0042
- `W4416943609` ｜ 2025 ｜ 全文档 ｜ 城市复杂建筑群无人机配送中动态障碍物实时识别与避障算法研究 ｜ https://doi.org/10.63887/jerp.2025.1.9.51 ｜ 锚点：S0043、S0044
- `W7123242867` ｜ 2025 ｜ 摘要档 ｜ Drone For Urban Last-mile Delivery ｜ su.diva-portal.org ｜ 锚点：S0045
- `W7133412880` ｜ 2023 ｜ 摘要档 ｜ Solution to the multi-echelon vehicle routing problem considering time… ｜ noesis.uis.edu.co ｜ 锚点：S0046
- `W7137217880` ｜ 2026 ｜ 摘要档 ｜ A Literature Review of Vehicle and Drone Delivery Routing Problems in… ｜ https://doi.org/10.3390/drones10030206 ｜ 锚点：S0047
- `W7141574873` ｜ 2026 ｜ 摘要档 ｜ Employing in-context learning prompts with large language models for d… ｜ https://doi.org/10.1371/journal.pone.0321917 ｜ 锚点：S0048
- `W7153195319` ｜ 2026 ｜ 摘要档 ｜ Energy-Efficient Drone Logistics for Last-Mile Delivery: Implications… ｜ https://doi.org/10.48550/arxiv.2604.07514 ｜ 锚点：S0049
- `W7160852048` ｜ 2026 ｜ 摘要档 ｜ A Multi-Objective Drone Routing Problem for On-Demand Delivery Conside… ｜ https://doi.org/10.3390/math14101589 ｜ 锚点：S0050
- `W7165040616` ｜ 2026 ｜ 摘要档 ｜ Time-Efficient Routing and Speed Control for Truck Drone Delivery Unde… ｜ https://doi.org/10.3390/drones10060466 ｜ 锚点：S0051
- `W7165747665` ｜ 2026 ｜ 摘要档 ｜ An Optimized Collaborative Routing Model for Trucks and Heterogeneous… ｜ https://doi.org/10.1109/tits.2026.3704201 ｜ 锚点：S0052
- `W7165837744` ｜ 2026 ｜ 全文档 ｜ Time Dependent Truck–Drone Green Vehicle Routing Problem with Pickup a… ｜ https://doi.org/10.3390/electronics15132781 ｜ 锚点：N0010、N0011、N0012、N0013、S0053、S0054、S0055
- `W7166102547` ｜ 2026 ｜ 全文档 ｜ 冶金铁路无人调车机械系统的路径规划与控制研究 ｜ https://doi.org/10.37155/2717-5197-0810-64 ｜ 锚点：S0056、S0057、S0058
- `W7166804027` ｜ 2026 ｜ 摘要档 ｜ Locker-based Truck-Drone Routing with Integrated Considerations of Pic… ｜ https://doi.org/10.48550/arxiv.2606.30680 ｜ 锚点：S0059
- `W7166821108` ｜ 2026 ｜ 摘要档 ｜ A Study on Drone Logistics Delivery Based on Multi-Center Routing ｜ https://doi.org/10.3390/drones10070502 ｜ 锚点：S0060
- `W7172418196` ｜ 2026 ｜ 摘要档 ｜ Research on Route Optimization for Truck–Drone Delivery Considering En… ｜ https://doi.org/10.3390/app16157751 ｜ 锚点：S0061
- `W7213294892` ｜ 2026 ｜ 全文档 ｜ 面向山地景区无人机物资运输任务协同规划的研究 ｜ https://doi.org/10.33142/sca.v9i9.20372 ｜ 锚点：S0062、S0063、S0064
- `W7221748926` ｜ 2026 ｜ 摘要档 ｜ An Exact Branch-Price-and-Cut Algorithm for a Truck-as-Hub Vehicle Rou… ｜ https://doi.org/10.48550/arxiv.2610.15016 ｜ 锚点：S0065
- `W7222453958` ｜ 2026 ｜ 全文档 ｜ 无人机遥感技术在林业调查规划设计中的应用研究 ｜ https://doi.org/10.37155/2717-5162-0804-25 ｜ 锚点：S0066、S0067、S0068
- `W7222916883` ｜ 2026 ｜ 摘要档 ｜ OPTIMIZATION OF MIXED VEHICLE-DRONE ROUTING WITH TIME WINDOWS FOR LAST… ｜ https://doi.org/10.21474/ijar01/24329 ｜ 锚点：S0069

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

