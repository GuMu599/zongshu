# 车机协同末端配送的指标证据：基于已核验全文的综述

> 证据分级说明：本文引用 38 篇文献、34 句正文，用到素材包 82 条锚点中的 63 条；句子里的数字都能在所列锚点的原文片段里逐字回读，页码随锚点留存。摘要档锚点只支撑结论级转述，全文档才给数值细节。

## 一、研究版图与问题类型

综述类文献把地面车辆与飞行器的协同配送视为末端环节降本增效的主要方向，并把设计问题归纳为若干关键议题；把飞行器与地面配送机器人并置比较的综述则指出，两者都被视为改变末端配送的候选方案，但缺少放在同一口径下的比较。<sup>[1]</sup><sup>[2]</sup>

在载具分工上，混合配送范式被单独提出，研究对象是飞行器与地面运力在同一配送过程中的整合；面向电商订单的建模研究则把问题写成末端效率与成本两类指标。<sup>[4]</sup><sup>[3]</sup>

以飞行器补足地面运力的协同配送模型被用于处理供应链末端的物流难题；把自动配送车与地面车队纳入同一路由框架的工作，进一步把运力协同写进模型。<sup>[5]</sup><sup>[10]</sup>

应急场景构成一个独立分支：灾后协同运输把飞行器与地面车辆的联合路由写成混合整数规划，公共卫生事件下的医疗物资投送也被列入同一类问题。<sup>[7]</sup><sup>[8]</sup>

外卖与即时配送方向出现了骑行与飞行器联合的模式，研究关注多站点分单与路由优化的耦合；另有工作把配送范围、效率与成本列为既有系统的三类瓶颈。<sup>[6]</sup><sup>[12]</sup>

建模层面，带时间窗与两级车机路由都被写成数学模型；精确算法一侧，分支切割与分支定价被用来处理同类配送路由问题。<sup>[14]</sup><sup>[11]</sup>

启发式与元启发式仍是大规模实例的主力，车机路由被视为需要同时优化车辆与飞行器路径的问题；相关综述以同步水平为轴，对既有工作做了分类。<sup>[9]</sup><sup>[15]</sup>

2026 年出现的几项工作把关注点从能不能送转向怎么送得更省：多目标按需配送、速度与能耗的非线性耦合、异构飞行器编队都被单独建模。<sup>[18]</sup><sup>[19]</sup><sup>[20]</sup>

能耗与载荷的关系被单独讨论：飞行器能耗随载荷变化；柜机作为中转节点、以及农村稀疏需求下的车机路由，则把问题扩展到设施选址与长途运输。<sup>[17]</sup><sup>[21]</sup><sup>[24]</sup>

也有工作把配送服务与新的建模范式结合，讨论航空载具在配送中的落地步骤；还有研究把监管与运营约束放进模型，讨论模块化框架对中小物流企业的适用性。<sup>[16]</sup><sup>[13]</sup>

多中心路由、途中同步与时间窗优化被放在同一类问题下讨论，目标函数普遍包含等待损失与服务延迟。<sup>[22]</sup><sup>[23]</sup><sup>[25]</sup>

这些文献的结论都停留在摘要层：它们能说明研究版图与问题类型，不能提供本主题的数值证据。<sup>[1]</sup><sup>[2]</sup>

## 二、成本

把成本写成目标函数的一类工作，在车辆限行区的设定下比较不同取送策略：算例之间的平均成本偏差为 10.1%；目标函数的一、二、三项分别是车辆调用成本、车辆能耗成本与飞行器能耗成本。<sup>[26]</sup>

另一类工作把成本拆到机型与客户规模上：与 WOA 相比的平均节约区间为 1.43% 到 11.43%，与 VNS 相比平均降低 6.17%，在 100 个客户点的算例上相对降幅为 8.29%。<sup>[27]</sup>

客户点由 2 增到 6 时，总成本由 4777.05 降至 4723.62；把飞行器最大载重由 5 kg 提高到 15 kg，50 客户算例的总成本由 2721.92 降到 2697.17，100 客户算例由 4773.24 降到 4723.62。<sup>[27]</sup>

这些结果都来自各自的算例设置：原文以符号表与算法框呈现代价函数，没有点名方法名，因此只能按文献逐条报告，不能合并成一个平均降幅。<sup>[26]</sup><sup>[27]</sup>

## 三、成本与误差率

在二维平面上建模的车机配送问题里，车辆与飞行器保持恒定速度，飞行器汇合后需立即更换电池。<sup>[28]</sup>

误差指标按相对最小值的平均偏差报告：三组结果分别为 1.37%、1.73% 与 2.69%，对应的最大值为 516.1252；完成全部客户的服务成本为 232.1869 美元。<sup>[28]</sup>

该文给出的是启发式算法，能处理中大规模算例，但正文没有点名具体方法，成本与误差的关系只能当作该文的个案结果。<sup>[28]</sup>

## 四、配送时间与行驶里程

以进化算法求解的对比实验显示，总配送时间的改进区间为 39% 到 60%，总里程的改进区间为 7% 到 69%。<sup>[29]</sup>

在 50 与 100 个节点的数据集上，该算法优于对照的 SaNSDE 变体，正文同样没有点名方法名，只能按该文自述的进化算法记录。<sup>[29]</sup>

## 五、响应延迟

中文侧有一篇把消防机器人的响应延迟作为核心指标：火场环境下平均路径调整延迟超过 2.3 秒，作者建议从算法、感知与协同三方面优化。<sup>[30]</sup>

这一节的证据只到延迟量级，且该文与配送场景不同，不能据此比较不同算法。<sup>[30]</sup>

## 六、跨篇分歧与口径

两篇报告的成本降幅分别为 6.17% 与 10.1%，但前者对照 VNS，后者比较的是同一算例在不同设定下的偏差：基准不同而量纲相同，只能判为口径未对齐。<sup>[27]</sup><sup>[26]</sup>

在口径对齐之前，不能把 10.1% 与 6.17% 的差当作方法优劣的证据；要比较需要同一数据集、同一对照基线下的重跑结果。<sup>[26]</sup><sup>[27]</sup>

## 七、中文侧证据

本轮中文侧全文里直接以载具配送为主题的只有两篇：一篇讨论通信受限下的多机协同覆盖，一篇讨论城市建筑群中的动态障碍物识别与避障。<sup>[31]</sup><sup>[32]</sup>

其余中文文献属于相邻领域：村庄规划与治理、施工机器人、冶金轨道车辆、林业遥感、机场空域安防；它们说明路径类方法在中文文献里分布很广，但不能当作配送场景的实验证据。<sup>[33]</sup><sup>[34]</sup><sup>[36]</sup><sup>[38]</sup><sup>[35]</sup>

相邻领域里也有可迁移的量：村庄规划报告审批效率提升 30% 以上，机场统计的非法侵入事件超过 120 起，山地场景要求飞行节点与障碍物的法向距离大于 100 米，并规定风速超过 5 级、能见度低于 500 米时暂停运输。<sup>[33]</sup><sup>[35]</sup><sup>[37]</sup>

这些量能支撑安全阈值与空域管理是落地前提，但不能回答配送效率问题；中文侧的数值记录只有一条，不足以做跨文献比较。<sup>[30]</sup>

因此中文侧的结论只到证据稀薄、方向分散，不把英文结论冒充成中文文献的结论。<sup>[31]</sup><sup>[38]</sup><sup>[37]</sup>

## 八、局限与证据缺口

方法维度未见报告：数值记录里没有一条点名方法名，方法×指标只能按文献成行比较，不能按方法归纳。<sup>[26]</sup>

数据集与样本量同样稀薄：只有一条记录给出样本规模，局限与失败原因的抽取为零，中文侧数值记录只有一条。<sup>[27]</sup><sup>[30]</sup>

四个指标里，delivery time、error rate、latency、travel distance 各自只有一篇全文数值支撑，只能写成个案，不能写成研究表明。<sup>[29]</sup><sup>[28]</sup><sup>[30]</sup>

综合这些缺口，本轮不给出跨研究排序，也不把单篇结果外推为领域共识。<sup>[26]</sup>

**本节显式声明的证据缺口**

- `g2` ｜ `method`：0 处证据（成稿只能写成『未见报告』）
- `g3` ｜ `dataset`：0 处证据（成稿只能写成『未见报告』）
- `g5` ｜ `limitation`：0 处证据（成稿只能写成『未见报告』）
- `g6` ｜ 指标 `delivery time` 只有 1 篇全文数值支撑（https://openalex.org/W4403753861 第 1 页）
- `g7` ｜ 指标 `error rate` 只有 1 篇全文数值支撑（https://openalex.org/W4389432372 第 19 页）
- `g8` ｜ 指标 `latency` 只有 1 篇全文数值支撑（https://openalex.org/W4414190838 第 2 页）
- `g9` ｜ 指标 `travel distance` 只有 1 篇全文数值支撑（https://openalex.org/W4403753861 第 11 页）
- `g12` ｜ 13/13 条记录没有论文点名的方法名，方法×指标只能按文献列
- `g13` ｜ 中文侧数值记录 1/13 条

## 参考文献

[1] W4318464221. Drone Routing for Drone-Based Delivery Systems: A Review of Trajectory Planning, Charging, and Security. 2023. https://doi.org/10.3390/s23031463
[2] W4362583780. A Comparative Review of Air Drones (UAVs) and Delivery Bots (SUGVs) for Automated Last Mile Home Delivery. 2023. https://doi.org/10.3390/logistics7020021
[3] W4383894985. Last mile delivery Optimisation model for drone-enabled Vehicle Routing Problem. 2023. https://doi.org/10.59973/emjsr.11
[4] W4385462098. A new hybrid distribution paradigm: Integrating drones in medicines delivery. 2023. https://doi.org/10.1016/j.eswa.2023.120992
[5] W4386053882. Multivisit Drone-Vehicle Routing Problem with Simultaneous Pickup and Delivery considering No-Fly Zones. 2023. https://doi.org/10.1155/2023/1183764
[6] W4393870602. Order Distribution and Routing Optimization for Takeout Delivery under Drone–Rider Joint Delivery Mode. 2024. https://doi.org/10.3390/jtaer19020041
[7] W4400119952. Collaborative Truck/Drone Routing Problem: An Application to Disaster Logistics. 2024. https://doi.org/10.52693/jsas.1474515
[8] W4402521215. Vehicle-UAV Integrated Routing Optimization Problem for Emergency Delivery of Medical Supplies. 2024. https://doi.org/10.3390/electronics13183650
[9] W4405787520. SmartPathfinder: Pushing the Limits of Heuristic Solutions for Vehicle Routing Problem with Drones Using Reinforcement L…. 2024. https://doi.org/10.1109/iros58592.2024.10801949
[10] W4409710710. Integrating Autonomous Vehicles and Drones for Last-Mile Delivery: A Routing Problem with Two Types of Drones and Multip…. 2025. https://doi.org/10.3390/drones9040280
[11] W4414988478. A Branch-Cut-and-Price algorithm for the Truck-based Drone Delivery Routing Problem with Time Windows. 2025. hal.science
[12] W4415611735. Drone–Rider Joint Delivery Routing with Arc Obstacle Avoidance. 2025. https://doi.org/10.3390/app152111469
[13] W7123242867. Drone For Urban Last-mile Delivery. 2025. su.diva-portal.org
[14] W7133412880. Solution to the multi-echelon vehicle routing problem considering time windows and drones in the last mile delivery for…. 2023. noesis.uis.edu.co
[15] W7137217880. A Literature Review of Vehicle and Drone Delivery Routing Problems in Different Synchronization Level Scenarios. 2026. https://doi.org/10.3390/drones10030206
[16] W7141574873. Employing in-context learning prompts with large language models for drone routing in delivery services. 2026. https://doi.org/10.1371/journal.pone.0321917
[17] W7153195319. Energy-Efficient Drone Logistics for Last-Mile Delivery: Implications of Payload-Dependent Routing Strategies. 2026. https://doi.org/10.48550/arxiv.2604.07514
[18] W7160852048. A Multi-Objective Drone Routing Problem for On-Demand Delivery Considering Hybrid Delivery Modes. 2026. https://doi.org/10.3390/math14101589
[19] W7165040616. Time-Efficient Routing and Speed Control for Truck Drone Delivery Under Non-Linear Energy Constraints. 2026. https://doi.org/10.3390/drones10060466
[20] W7165747665. An Optimized Collaborative Routing Model for Trucks and Heterogeneous Drones in Delivery and Pickup Services. 2026. https://doi.org/10.1109/tits.2026.3704201
[21] W7166804027. Locker-based Truck-Drone Routing with Integrated Considerations of Pickups, Deliveries, and No-Fly Zones. 2026. https://doi.org/10.48550/arxiv.2606.30680
[22] W7166821108. A Study on Drone Logistics Delivery Based on Multi-Center Routing. 2026. https://doi.org/10.3390/drones10070502
[23] W7172418196. Research on Route Optimization for Truck–Drone Delivery Considering En Route Synchronization. 2026. https://doi.org/10.3390/app16157751
[24] W7221748926. An Exact Branch-Price-and-Cut Algorithm for a Truck-as-Hub Vehicle Routing Problem with Drones. 2026. https://doi.org/10.48550/arxiv.2610.15016
[25] W7222916883. OPTIMIZATION OF MIXED VEHICLE-DRONE ROUTING WITH TIME WINDOWS FOR LAST-MILE DELIVERY. 2026. https://doi.org/10.21474/ijar01/24329
[26] W4407748640. Time-Dependent Vehicle Routing Problem with Drones Under Vehicle Restricted Zones and No-Fly Zones. 2025. https://doi.org/10.3390/app15042207
[27] W7165837744. Time Dependent Truck–Drone Green Vehicle Routing Problem with Pickup and Delivery in Large Cities. 2026. https://doi.org/10.3390/electronics15132781
[28] W4389432372. Vehicle Routing Problem with Drones Considering Time Windows and Dynamic Demand. 2023. https://doi.org/10.3390/app132413086
[29] W4403753861. An Evolutionary Algorithm For the Vehicle Routing Problem with Drones with Interceptions. 2024. https://doi.org/10.48550/arxiv.2409.14173
[30] W4414190838. 消防机器人路径智能规划系统优化方法研究. 2025. https://doi.org/10.33142/sca.v8i7.17151
[31] W4411781210. 通信受限条件下多无人机协同环境覆盖路径规划. 2025. https://doi.org/10.37155/2717-5170-0702-30
[32] W4416943609. 城市复杂建筑群无人机配送中动态障碍物实时识别与避障算法研究. 2025. https://doi.org/10.63887/jerp.2025.1.9.51
[33] W4412681869. “多规合一”下国土空间规划中实用性村庄规划技术分析. 2025. https://doi.org/10.33142/ucp.v2i3.16745
[34] W4415464799. 智能建造背景下建筑施工机器人的路径规划与效率优化. 2025. https://doi.org/10.63887/fet.2025.1.7.72
[35] W4416838015. 机场防范无人机侵入策略研究. 2025. https://doi.org/10.63887/jeti.2025.1.8.55
[36] W7166102547. 冶金铁路无人调车机械系统的路径规划与控制研究. 2026. https://doi.org/10.37155/2717-5197-0810-64
[37] W7213294892. 面向山地景区无人机物资运输任务协同规划的研究. 2026. https://doi.org/10.33142/sca.v9i9.20372
[38] W7222453958. 无人机遥感技术在林业调查规划设计中的应用研究. 2026. https://doi.org/10.37155/2717-5162-0804-25
