# 综述骨架（自动装配，未润色）

- 口径：cell=`主题-无人机配送` ｜ sort=`relevance_score:desc` ｜ since=`2023` ｜ 候选池 400 条
- 方向：intent terms=uav、drone、delivery、routing、dispatch、路径规划、调度、无人机配送、低空物流 ｜ slots=数值、方法、数据与样本、对照与基准、局限与失败 ｜ avoid=综述以外的科普与政策解读（每篇最多取 3 条）
- 取样 40 条：全文档 15 ｜ 摘要档 25 ｜ 元数据档 0
- 论点 69 条：detail 27 ｜ conclusion 42 ｜ reference 0

> 本文件由 `python -m litreview review` 装配：每条形如 `<cite id="..." page="...">原文片段</cite>` 的锚点都能在已核验全文里逐字命中；摘要档只给结论级转述、不给数值；元数据档只进参考文献。润色与论证由作者完成，改写完必须再跑 `--check`。

## 2026
- 细节论点（全文档 + 页码） ｜ Time Dependent Truck–Drone Green Vehicle Routing Problem with Pickup and Delivery in Large Cities ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W7165837744" page="21" tier="fulltext">As shown in Table 8, as the drone’s maximum payload capacity increases from 5 kg to 15 kg, the total operational cost Z decreases gradually. For the 50-customer case, the total cost decreases from 2721.92 to 2697.17. For the 100-customer case, the total cost decreases from 4773.24 to 4723.62.</cite>
  - 同篇其它可定位片段：「The detailed procedure is summarized in Algorithm 1 below.」；「The symbols and definitions of the parameters and variables…」

- 细节论点（全文档 + 页码） ｜ Time Dependent Truck–Drone Green Vehicle Routing Problem with Pickup and Delivery in Large Cities ｜ `模型与方法` ｜ 命中方向：数值、方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7165837744" page="14" tier="fulltext">The detailed procedure is summarized in Algorithm 1 below.</cite>

- 细节论点（全文档 + 页码） ｜ Time Dependent Truck–Drone Green Vehicle Routing Problem with Pickup and Delivery in Large Cities ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7165837744" page="5" tier="fulltext">The symbols and definitions of the parameters and variables are presented in Table 1.</cite>

- 细节论点（全文档 + 页码） ｜ 冶金铁路无人调车机械系统的路径规划与控制研究 ｜ `系统/框架` ｜ 命中方向：数值、方法
  <cite id="https://openalex.org/W7166102547" page="1" tier="fulltext">河南钢铁集团安阳钢铁股份公司运输作业部 河南 安阳 455004 摘 要:冶金铁路无人调车系统需适应短距离、低速、复杂轨道环境。系统构建包括:分析调车作业环境特征, 构建路径规划技术体系,涵盖全局路径规划与局部路径优化;设计运动控制系统,涉及车辆动力学建模与轨迹跟踪控 制策略;通过硬件在环仿真平台模拟实际环境进行系统集成,并构建性能评估指标体系,从路径规划效率、轨迹跟踪 精度、系统鲁棒性等维度全面验证系统运行效果。</cite>

- 全文档结论级论点 ｜ 冶金铁路无人调车机械系统的路径规划与控制研究 ｜ `系统/框架` ｜ 命中方向：方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7166102547" page="3" tier="fulltext">时间直接反映路径规划算法的响应速度与运行效率,路径</cite>

- 全文档结论级论点 ｜ 冶金铁路无人调车机械系统的路径规划与控制研究 ｜ `系统/框架` ｜ 命中方向：方法、局限与失败 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7166102547" page="3" tier="fulltext">有强鲁棒性。轨迹跟踪中,滑模面可设计为位置与速度 误差线性组合,确保状态有限时间收敛。针对非线性特 性,需采用高阶或终端滑模设计消除抖振。结合边界层 方法或饱和函数替代符号函数,降低控制输入高频切换 对执行机构冲击,提升实际可行性。调车作业中车辆负 载变化导致动力学参数时变,影响跟踪精度。自适应控 制通过在线估计参数变化并调整控制律应对此问题。设计 可采用模型参考自适应控制,以理想轨迹为参考模型,通 过调整控制器参数使实际输出跟踪参考;或采用自抗扰控 制,将参数变化视为扩展状态,通过非线性组合实现扰 动补偿。自适应律设计需满足稳定性条件,避免参数估 计发散。</cite>

- 细节论点（全文档 + 页码） ｜ 面向山地景区无人机物资运输任务协同规划的研究 ｜ `模型与方法` ｜ 命中方向：数值、对照与基准
  <cite id="https://openalex.org/W7213294892" page="5" tier="fulltext">∞, dk< Rk < dk< S (9) Fs 为飞行安全性函数,空域内存在中心坐标为Ok, 半径为Rk,的障碍物K,无人机的飞行节点与障碍物的 法向距离dk 应大于安全距离阈值S=100m。 通过试飞验证所有飞行路径方案的可靠性,包括通信 可靠性、气象可靠性等。实施分级飞行管控制度,严格按 照法规执行运输任务。例如当风速超过5 级、能见度低于 500m 时暂停运输,从制度层面杜绝安全隐患。</cite>

- 全文档结论级论点 ｜ 面向山地景区无人机物资运输任务协同规划的研究 ｜ `模型与方法` ｜ 命中方向：方法、对照与基准 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7213294892" page="3" tier="fulltext">资运输效率,综合环境适配性显著优于传统路径规划算法。</cite>

- 全文档结论级论点 ｜ 面向山地景区无人机物资运输任务协同规划的研究 ｜ `模型与方法` ｜ 命中方向：方法 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7213294892" page="1" tier="fulltext">算法优化及仿真验证工作。实验表明,任务分配效果和路径规划质量提升,有效解决了山区复杂环境下无人机协同运输难题。</cite>

- 全文档结论级论点 ｜ 无人机遥感技术在林业调查规划设计中的应用研究 ｜ `系统/框架` ｜ 命中方向：方法
  <cite id="https://openalex.org/W7222453958" page="1" tier="fulltext">摘 要:林业调查规划设计对野外勘测精度与作业效率有着较高要求,传统人工作业模式难以适配复杂林区的精 细化作业需求。本文系统梳理无人机遥感技术的完整作业体系与野外作业特征,结合林业调查、地形勘测、规划设计 的实际技术诉求,阐释该技术在林业多项场景中的具体应用形式,结合林区复杂环境与设备运行实况,梳理技术落地 过程中存在的各类应用短板,依托林业作业实际场景提出针对性的优化改进思路,可为现代林业勘测与规划工作提质 增效提供技术参考。</cite>
  - 同篇其它可定位片段：「数据基础,为后续地形分析与规划设计提供详实依据。」

- 全文档结论级论点 ｜ 无人机遥感技术在林业调查规划设计中的应用研究 ｜ `系统/框架` ｜ 命中方向：方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W7222453958" page="2" tier="fulltext">数据基础,为后续地形分析与规划设计提供详实依据。</cite>

- 全文档结论级论点 ｜ 无人机遥感技术在林业调查规划设计中的应用研究 ｜ `系统/框架` ｜ 命中方向：方法 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W7222453958" page="3" tier="fulltext">通过梳理无人机遥感技术的体系构成与作业优势, 结合林业调查规划设计的工作内容与技术需求,明确该 技术在资源摸排、地形勘测、空间规划中的应用价值。</cite>

- 结论级转述（摘要档，不允许页码） ｜ An Optimized Collaborative Routing Model for Trucks and Heterogeneous Drones in Delivery and Pickup Services ｜ `系统/框架`
  <cite id="https://openalex.org/W7165747665" page="0" tier="abstract">Addressing the “last mile” logistics challenge, this paper proposes a truck and heterogeneous drones collaborative routing problem (HCRP-DP) to efficiently meet the growing customer demands for delive…</cite>

- 结论级转述（摘要档，不允许页码） ｜ A Literature Review of Vehicle and Drone Delivery Routing Problems in Different Synchronization Level Scenarios ｜ `综述/述评`
  <cite id="https://openalex.org/W7137217880" page="0" tier="abstract">The increasing demand for efficient last-mile delivery has spurred interest in optimizing vehicle and drone routing. This review presents a novel classification of synchronization levels: (i) non-sync…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Time-Efficient Routing and Speed Control for Truck Drone Delivery Under Non-Linear Energy Constraints ｜ `基准与数据集`
  <cite id="https://openalex.org/W7165040616" page="0" tier="abstract">Existing truck–drone collaborative routing models predominantly assume fixed flight speeds, overlooking the non-linear coupling among speed, payload, and energy consumption, which limits urban deliver…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Employing in-context learning prompts with large language models for drone routing in delivery services ｜ `模型与方法`
  <cite id="https://openalex.org/W7141574873" page="0" tier="abstract">Autonomous Aerial Vehicles (AAVs) - known as drones - employment in delivery services is one of the promising transformative technologies. The AAV industry has taken significant steps to develop drone…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Energy-Efficient Drone Logistics for Last-Mile Delivery: Implications of Payload-Dependent Routing Strategies ｜ `其他/未归类`
  <cite id="https://openalex.org/W7153195319" page="0" tier="abstract">Drone delivery is rapidly emerging as a cost-effective and energy efficient alternative for last-mile delivery. Unlike ground vehicles, a drone's energy consumption depends on its payload in addition…</cite>

- 结论级转述（摘要档，不允许页码） ｜ A Multi-Objective Drone Routing Problem for On-Demand Delivery Considering Hybrid Delivery Modes ｜ `系统/框架`
  <cite id="https://openalex.org/W7160852048" page="0" tier="abstract">This paper investigates the multi-objective drone routing problem for on-demand delivery considering hybrid delivery modes. Unlike previous studies that assume a single delivery strategy or statically…</cite>

- 结论级转述（摘要档，不允许页码） ｜ A Study on Drone Logistics Delivery Based on Multi-Center Routing ｜ `系统/框架`
  <cite id="https://openalex.org/W7166821108" page="0" tier="abstract">With the rapid growth in e-commerce demand, increasing pressure on same-day delivery, and rising last-mile logistics costs, UAV-based logistics systems have emerged as a promising solution for efficie…</cite>

- 结论级转述（摘要档，不允许页码） ｜ OPTIMIZATION OF MIXED VEHICLE-DRONE ROUTING WITH TIME WINDOWS FOR LAST-MILE DELIVERY ｜ `模型与方法`
  <cite id="https://openalex.org/W7222916883" page="0" tier="abstract">The growth of e-commerce and the demand for ever shorter delivery lead times put considerable pressure on last-mile logistics operators. This article proposes a unified mixed-integer linear programmin…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Locker-based Truck-Drone Routing with Integrated Considerations of Pickups, Deliveries, and No-Fly Zones ｜ `基准与数据集`
  <cite id="https://openalex.org/W7166804027" page="0" tier="abstract">Truck-drone delivery is an emerging last-mile logistics mode combining the long-haul capacity of trucks with the flexible service capability of drones. In locker-based operations, smart lockers serve…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Research on Route Optimization for Truck–Drone Delivery Considering En Route Synchronization ｜ `系统/框架`
  <cite id="https://openalex.org/W7172418196" page="0" tier="abstract">Truck–UAV collaborative delivery can improve last-mile logistics efficiency, but fixed-node rendezvous often causes waiting loss and service delay. To address this problem, this paper proposes a route…</cite>

- 结论级转述（摘要档，不允许页码） ｜ An Exact Branch-Price-and-Cut Algorithm for a Truck-as-Hub Vehicle Routing Problem with Drones ｜ `系统/框架`
  <cite id="https://openalex.org/W7221748926" page="0" tier="abstract">Rural last-mile logistics remains challenging because of sparse demand, limited road infrastructure, and long travel distances. We study a Truck-as-Hub Vehicle Routing Problem with Drones in Rural Are…</cite>

## 2025
- 细节论点（全文档 + 页码） ｜ Time-Dependent Vehicle Routing Problem with Drones Under Vehicle Restricted Zones and No-Fly Zones ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4407748640" page="8" tier="fulltext">Equation (9) represents the objective function, which minimizes the total delivery cost. The first term corresponds to the vehicle dispatch cost, the second term represents the vehicle energy consumption cost, and the third term accounts for the drone energy consumption cost.</cite>
  - 同篇其它可定位片段：「International Conference on Control and Computer Vision, ICC…」

- 细节论点（全文档 + 页码） ｜ Time-Dependent Vehicle Routing Problem with Drones Under Vehicle Restricted Zones and No-Fly Zones ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4407748640" page="16" tier="fulltext">C is the total delivery cost, in CNY. C1 is the delivery cost for vehicles, in CNY. C2 is the</cite>

- 细节论点（全文档 + 页码） ｜ Time-Dependent Vehicle Routing Problem with Drones Under Vehicle Restricted Zones and No-Fly Zones ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4407748640" page="20" tier="fulltext">International Conference on Control and Computer Vision, ICCCV 2019, Jeju Island, Republic of Korea, 15–18 June 2019;</cite>

- 细节论点（全文档 + 页码） ｜ Hybrid Memetic Search for Electric Vehicle Routing With Time Windows, Simultaneous Pickup-Delivery, and Partial Recharges ｜ `基准与数据集` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4411550704" page="7" tier="fulltext">i=1 (xi, yi), where (xi, yi) is the Cartesian plane coordinate of node ni. For each subproblem Gi, the same MS is applied (lines 9– 19). After all MS procedures are finished, the solutions from all subproblems are assembled to construct a complete solution S′ for the original problem.</cite>

- 全文档结论级论点 ｜ Hybrid Memetic Search for Electric Vehicle Routing With Time Windows, Simultaneous Pickup-Delivery, and Partial Recharges ｜ `基准与数据集` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4411550704" page="14" tier="fulltext">A case study on capacitated vehicle routing problem,” IEEE Trans.</cite>

- 细节论点（全文档 + 页码） ｜ Hybrid Memetic Search for Electric Vehicle Routing With Time Windows, Simultaneous Pickup-Delivery, and Partial Recharges ｜ `基准与数据集` ｜ 命中方向：数值 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4411550704" page="3" tier="fulltext">Constraint (5d) ensures that the delivery and pickup demands</cite>

- 细节论点（全文档 + 页码） ｜ 智能建造背景下建筑施工机器人的路径规划与效率优化 ｜ `模型与方法` ｜ 命中方向：数值、方法
  <cite id="https://openalex.org/W4415464799" page="1" tier="fulltext">石家庄创享科技产业服务有限公司,河北石家庄050000 摘要:智能建造背景下,建筑施工机器人的路径规划与效率优化是提升施工自动化水平的关键。通过融合环境感 知、路径算法与任务调度技术,可实现机器人在复杂施工场景中的自主导航与作业流程优化。路径规划需结合三 维建模与实时障碍物识别,生成无碰撞最优路径;效率优化则通过任务拆分与资源调配,减少机器人闲置与重复 作业。两者协同作用能显著提升施工精度与进度,降低人工成本,为建筑施工的智能化转型提供技术支撑。</cite>

- 细节论点（全文档 + 页码） ｜ 智能建造背景下建筑施工机器人的路径规划与效率优化 ｜ `模型与方法` ｜ 命中方向：数值、方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4415464799" page="2" tier="fulltext">2025 年第7 期 术,弥补GPS 信号缺失的影响。路径设计需避开地质 薄弱区域,结合超前地质预报数据,在可能发生坍塌 的区域预设绕行路径。针对狭窄空间作业场景,开发 紧凑型路径规划模式,通过机器人本体尺寸与作业空 间的几何匹配分析,生成最小转弯半径的优化路径, 提升空间利用率。路径适配技术还需包含能耗优化模 块,根据路径坡度与负载变化调整机器人运行参数, 在保证作业效率的同时减少能源消耗,延长续航时间。</cite>

- 细节论点（全文档 + 页码） ｜ 智能建造背景下建筑施工机器人的路径规划与效率优化 ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4415464799" page="2" tier="fulltext">依托5G 通信网络构建机器人状态感知网络,网络节</cite>

- 全文档结论级论点 ｜ 通信受限条件下多无人机协同环境覆盖路径规划 ｜ `模型与方法` ｜ 命中方向：方法
  <cite id="https://openalex.org/W4411781210" page="1" tier="fulltext">要:通过探讨通信受限条件下多无人机协同环境覆盖路径规划的问题。针对无人机在复杂环境中的协同作业 需求,提出一种基于分布式协同机制和有限通信能力的路径规划算法。该算法通过优化无人机之间的信息交换和路径 选择,实现了在通信受限条件下的高效环境覆盖。实验结果表明,该算法能够显著提高多无人机协同作业的效率和准 确性,为无人机在复杂环境中的协同应用提供了新的思路和方法。</cite>
  - 同篇其它可定位片段：「基于启发式搜索的路径规划方法,它利用启发式信息来 引导搜索过程,从而加速找到最优解或近似最优解。这 类方法包括遗传算法、…」；「本文研究了通信受限条件下多无人机协同环境覆盖 路径规划的关键问题,提出了一种有效的解决方案。通 过理论分析和实验验证,证…」；「基于启发式搜索的路径规划方法,它利用启发式信息来 引导搜索过程,从而加速找到最优解或近似最优解。这 类方法包括遗传算法、…」

- 全文档结论级论点 ｜ 通信受限条件下多无人机协同环境覆盖路径规划 ｜ `模型与方法` ｜ 命中方向：方法、局限与失败 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4411781210" page="2" tier="fulltext">基于启发式搜索的路径规划方法,它利用启发式信息来 引导搜索过程,从而加速找到最优解或近似最优解。这 类方法包括遗传算法、蚁群算法、粒子群算法等,它们 具有全局搜索能力强、易于并行化等优点,但在处理大 规模问题时可能面临计算量大、收敛速度慢等挑战。还 有一些基于模型预测控制(MPC)的路径规划方法,它 们通过预测未来状态并优化当前决策来实现路径规划。</cite>

- 全文档结论级论点 ｜ 通信受限条件下多无人机协同环境覆盖路径规划 ｜ `模型与方法` ｜ 命中方向：方法 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4411781210" page="3" tier="fulltext">本文研究了通信受限条件下多无人机协同环境覆盖 路径规划的关键问题,提出了一种有效的解决方案。通 过理论分析和实验验证,证明了该算法在复杂环境中的 可行性和优越性。未来,将继续深化相关研究,优化算 法性能,拓展应用场景,为无人机技术的发展和应用做 出更大的贡献。</cite>

- 全文档结论级论点 ｜ 城市复杂建筑群无人机配送中动态障碍物实时识别与避障算法研究 ｜ `系统/框架` ｜ 命中方向：方法、局限与失败
  <cite id="https://openalex.org/W4416943609" page="1" tier="fulltext">摘要:城市复杂建筑群的无人机配送,动态障碍物实时识别与避障是关键挑战。城市化进程加速,建筑群密集度 和飞行环境复杂性增加,无人机配送系统面临显著飞行安全风险。传统避障算法针对静态障碍物,难以应对城市 环境中频繁变化的动态障碍物。本文提出基于实时感知的动态障碍物识别与避障算法,结合视觉传感器和深度学 习技术,提升飞行路径安全性与可靠性。实验结果显示,复杂建筑群中该算法能高效识别障碍物,增强无人机避 障能力,为城市配送系统安全性和实用性提供有效保障。</cite>

- 细节论点（全文档 + 页码） ｜ 城市复杂建筑群无人机配送中动态障碍物实时识别与避障算法研究 ｜ `系统/框架` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4416943609" page="4" tier="fulltext">2025 年第9 期 5.3 无人机配送系统与智能城市的深度融合发展 未来,无人机配送系统将会与智能城市的各项基 础设施和系统深度融合,智能城市的建设工作,为无 人机提供了更加精准的导航服务和飞行路径规划能力, 智能交通、物联网技术等也能为无人机提供更为丰富 的实时环境数据,通过与智能城市系统的协同工作, 无人机能够在飞行过程中获取到更多的动态信息,从 而实时调整自身的飞行路径。未来,无人机配送系统 不仅能够提高物流的整体效率,还能够为城市居民带 来更安全、高效的配送服务,随着技术的不断创新发 展,无人机配送系统与智能城市的融合发展,将为未 来城市的智能化运输系统提供重要支撑。</cite>

- 细节论点（全文档 + 页码） ｜ 消防机器人路径智能规划系统优化方法研究 ｜ `系统/框架` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4414190838" page="3" tier="fulltext">北京工业大学,2024. 作者简介:陈虎(1981.4—),单位名称:胜利油田应急 救援中心滨州综合应急救援站,毕业学校:中国石油大学 (华东)。</cite>

- 全文档结论级论点 ｜ 消防机器人路径智能规划系统优化方法研究 ｜ `系统/框架` ｜ 命中方向：方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4414190838" page="1" tier="fulltext">从算法、感知、协同等方面给出优化策略以提升路径规划的智能化、实时性和抗干扰能力,给实战部署提供可靠的技术支撑。</cite>

- 细节论点（全文档 + 页码） ｜ 消防机器人路径智能规划系统优化方法研究 ｜ `系统/框架` ｜ 命中方向：数值、方法 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4414190838" page="3" tier="fulltext">智能城市应用·2025 第8卷 第7期 Smart City Application.2025,8(7) 118 Copyright © 2025 by authors and Viser Technology Pte. Ltd. 距。优先级调度可按照任务紧急程度、路径长度、能耗水 平和角色分工分配执行优先级,高优先级机器人有路径优 先通行权,低优先级机器人要避让,相对静态任务区域可 设固定优先级,动态任务场景则引入动态优先级调整机制 根据实时反馈动态排序,引入中央协调控制节点或者基于 分布式协调算法的共识机制能进一步保证调度决策的全 局一致性和快速响应能力以增强系统稳定性和容错性。</cite>

- 细节论点（全文档 + 页码） ｜ “多规合一”下国土空间规划中实用性村庄规划技术分析 ｜ `系统/框架` ｜ 命中方向：数值、方法、对照与基准
  <cite id="https://openalex.org/W4412681869" page="1" tier="fulltext">[摘要]“多规合一”是新时代国土空间规划体系改革的重要方向,其实践路径与村庄规划的实用性需求相结合,成为乡村振兴 与城乡融合发展的关键抓手。文中综合运用文献研究、案例分析与实地调研等方法,基于“多规合一”政策框架,系统梳理 实用性村庄规划的技术体系与实施路径,重点探讨规划编制、数据整合、生态修复及村民参与等核心环节。研究证实,数据协 同平台可使规划审批效率提升30%以上,参与式设计工具将村民满意度提高至85%。通过对比浙江、福建等典型案例的技术应 用成效,提出强化纵向传导机制、完善弹性留白等政策建议,为村庄规划的科学性与可操作性提供理论支撑与实践参考。</cite>
  - 同篇其它可定位片段：「村庄提供技术指导,累计解决规划冲突问题2300 余件。」；「城市建设与规划·2025 第2卷 第3期 Urban Construction and Planning.2025,2(…」

- 细节论点（全文档 + 页码） ｜ “多规合一”下国土空间规划中实用性村庄规划技术分析 ｜ `系统/框架` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4412681869" page="3" tier="fulltext">村庄提供技术指导,累计解决规划冲突问题2300 余件。</cite>

- 细节论点（全文档 + 页码） ｜ “多规合一”下国土空间规划中实用性村庄规划技术分析 ｜ `系统/框架` ｜ 命中方向：数值 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4412681869" page="3" tier="fulltext">城市建设与规划·2025 第2卷 第3期 Urban Construction and Planning.2025,2(3) 48 Copyright © 2025 by authors and Viser Technology Pte. Ltd. 省西江千户苗寨创新“非遗工坊+旅游体验”模式,将苗绣、 银饰制作等技艺展示嵌入游客游览路线,并设立“非遗传承 人工作室”,由村民直接参与技艺教学与产品销售,年接待 游客超百万人次,带动户均增收2 万元。产业布局需立足资 源禀赋,构建“一村一品、一域一特”的差异化发展格局。</cite>

- 细节论点（全文档 + 页码） ｜ 机场防范无人机侵入策略研究 ｜ `其他/未归类` ｜ 命中方向：数值、方法、局限与失败
  <cite id="https://openalex.org/W4416838015" page="2" tier="fulltext">2.1 法规机制不健全造成的顶层设计缺位 一是国家层面缺乏反无人机专项法律规范。《暂 行条例》虽明确了飞行分类与审批流程,但对“非法入 侵保护禁区”“攻击或破坏设施”等行为的法律责任界 定模糊,缺乏明确的刑事追责条款。特别是在非战时 或紧急状态下,如何依法授权机场管理机构采取强制 拦截措施,尚无法律依据。另外,虽然国家出台相关 的法律条文明确规定所有无人机都需进行实名注册, 但仍有部分商家为赚取利益非法私自售卖无人机,更 有甚者为节省成本,生产安全技术和质量有问题的无 人机。据数据显示,我国国内大约有2 万架无人机仍 处于“黑飞”状态。</cite>
  - 同篇其它可定位片段：「通过对国内外发生的无人机威胁事件进行梳理汇 总,自2023 年以来,全国范围内共发生有据可查的机 场无人机非法侵入事件超…」；「2025 年第8 期 等部门,但该平台监管对象仅为登记在册的正规厂商 无人机,且需要无人机具备4G 通信模块,才能实时发…」；「三是蓝色预警区(发现区)。位监视区外15 公里, 用于发现和识别目标。在该区域不采取反制措施,但 通过国家平台向注册飞手…」

- 细节论点（全文档 + 页码） ｜ 机场防范无人机侵入策略研究 ｜ `其他/未归类` ｜ 命中方向：数值 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4416838015" page="1" tier="fulltext">通过对国内外发生的无人机威胁事件进行梳理汇 总,自2023 年以来,全国范围内共发生有据可查的机 场无人机非法侵入事件超过120 起。部分事件,如2024 年9 月天津滨海机场发生的无人机侵入事件,造成进 出港航班大量延误、雷达信号干扰。更令人担忧的是, 随着俄乌战场、巴以冲突等军事领域利用无人机、穿 越机等实施侦察、干扰、攻击等非对称手段运用,可 能被非合作势力掌握,对我机场造成现实威胁,需紧 前开展无人机威胁多维场景分析研究。</cite>

- 细节论点（全文档 + 页码） ｜ 机场防范无人机侵入策略研究 ｜ `其他/未归类` ｜ 命中方向：数值、局限与失败 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4416838015" page="3" tier="fulltext">2025 年第8 期 等部门,但该平台监管对象仅为登记在册的正规厂商 无人机,且需要无人机具备4G 通信模块,才能实时发 现监控,发生违规情况多属于前节提到的“无意黑飞”, 对等级更高的具有破坏和敌对意图的威胁无法有效监 控监管。</cite>

- 结论级转述（摘要档，不允许页码） ｜ Integrating Autonomous Vehicles and Drones for Last-Mile Delivery: A Routing Problem with Two Types of Drones and Multiple Visits ｜ `系统/框架`
  <cite id="https://openalex.org/W4409710710" page="0" tier="abstract">With the growing demand for delivery services and the escalating labor costs, much effort has been made to achieve faster and cost-efficient delivery. A promising emerging strategy involves the integr…</cite>

- 结论级转述（摘要档，不允许页码） ｜ A Branch-Cut-and-Price algorithm for the Truck-based Drone Delivery Routing Problem with Time Windows ｜ `基准与数据集`
  <cite id="https://openalex.org/W4414988478" page="0" tier="abstract">We address the Truck-based Drone Delivery Routing Problem with Time Windows, a generalization of the Vehicle Routing Problem with Drones that allows drones to serve multiple customers per flight under…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Drone–Rider Joint Delivery Routing with Arc Obstacle Avoidance ｜ `基准与数据集`
  <cite id="https://openalex.org/W4415611735" page="0" tier="abstract">Drone delivery has gained significant traction in e-commerce, particularly for parcel and food delivery. However, existing systems face challenges such as limited delivery range, low efficiency, high…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Drone For Urban Last-mile Delivery ｜ `基准与数据集`
  <cite id="https://openalex.org/W7123242867" page="0" tier="abstract">Introduction This thesis explores how a modular conceptual framework can support UAV-based last-mile delivery for logistics SMEs operating in regulated urban environments. As urban traffic and environ…</cite>

## 2024
- 细节论点（全文档 + 页码） ｜ VRPD-DT: Vehicle Routing Problem with Drones Under Dynamically Changing Traffic Conditions ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4394867680" page="6" tier="fulltext">Windows 11. All codes were developed in Python 3.10.</cite>
  - 同篇其它可定位片段：「Dang, Minh Ho`ang H`a, and Minh-Trien Pham. The min- cost pa…」；「Bruce Golden. The vehicle routing problem with drones: Exten…」；「Liu, and Zhong Liu. A hierarchical solution evaluation metho…」

- 全文档结论级论点 ｜ VRPD-DT: Vehicle Routing Problem with Drones Under Dynamically Changing Traffic Conditions ｜ `模型与方法` ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4394867680" page="9" tier="fulltext">Drone Delivery: What it is and what it means for retailers — insiderintelligence.com.</cite>

- 细节论点（全文档 + 页码） ｜ VRPD-DT: Vehicle Routing Problem with Drones Under Dynamically Changing Traffic Conditions ｜ `模型与方法` ｜ 命中方向：数值 ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4394867680" page="9" tier="fulltext">Bruce Golden. The vehicle routing problem with drones: Extended models and connections. Networks, 70(1):34– 43, 2017.</cite>

- 细节论点（全文档 + 页码） ｜ An Evolutionary Algorithm For the Vehicle Routing Problem with Drones with Interceptions ｜ `基准与数据集` ｜ 命中方向：数值、方法、数据与样本
  <cite id="https://openalex.org/W4403753861" page="11" tier="fulltext">The algorithm developed in this paper outperforms the NNHis SaNSDE I algorithm in datasets with 50 and 100 nodes.</cite>
  - 同篇其它可定位片段：「P.M. (2023b). A framework for the analysis of metaheuristics…」；「Science and Its Applications, 147–162, Springer.」；「Research Part C: Emerging Technologies, 102, 289–315.」

- 细节论点（全文档 + 页码） ｜ An Evolutionary Algorithm For the Vehicle Routing Problem with Drones with Interceptions ｜ `基准与数据集` ｜ 命中方向：数值、方法 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4403753861" page="12" tier="fulltext">P.M. (2023b). A framework for the analysis of metaheuristics for the travelling salesman problem with drone with interceptions. In International Conference on Computational Science and Its Applications, 351–368, Springer.</cite>

- 全文档结论级论点 ｜ An Evolutionary Algorithm For the Vehicle Routing Problem with Drones with Interceptions ｜ `基准与数据集` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4403753861" page="12" tier="fulltext">Recent dynamic vehicle routing problems: A survey.</cite>

- 结论级转述（摘要档，不允许页码） ｜ Order Distribution and Routing Optimization for Takeout Delivery under Drone–Rider Joint Delivery Mode ｜ `模型与方法`
  <cite id="https://openalex.org/W4393870602" page="0" tier="abstract">Order distribution and routing optimization of takeout delivery is a challenging research topic in the field of e-commerce. In this paper, we propose a drone–rider joint delivery mode with multi-distr…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Vehicle-UAV Integrated Routing Optimization Problem for Emergency Delivery of Medical Supplies ｜ `系统/框架`
  <cite id="https://openalex.org/W4402521215" page="0" tier="abstract">In recent years, the delivery of medical supplies has faced significant challenges due to natural disasters and recurrent public health emergencies. Addressing the need for improved logistics operatio…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Collaborative Truck/Drone Routing Problem: An Application to Disaster Logistics ｜ `系统/框架`
  <cite id="https://openalex.org/W4400119952" page="0" tier="abstract">This study focuses on collaborative UAV/UGV routing problem in emergency logistics aiming to optimize the coordinated delivery efforts of both vehicles during disaster situations. By using a mixed int…</cite>

- 结论级转述（摘要档，不允许页码） ｜ SmartPathfinder: Pushing the Limits of Heuristic Solutions for Vehicle Routing Problem with Drones Using Reinforcement Learning ｜ `系统/框架`
  <cite id="https://openalex.org/W4405787520" page="0" tier="abstract">The Vehicle Routing Problem with Drones (VRPD) seeks to optimize the routing paths for both trucks and drones, where the trucks are responsible for delivering parcels to customer locations, and the dr…</cite>

## 2023
- 细节论点（全文档 + 页码） ｜ Vehicle Routing Problem with Drones Considering Time Windows and Dynamic Demand ｜ `模型与方法` ｜ 命中方向：数值
  <cite id="https://openalex.org/W4389432372" page="6" tier="fulltext">In this paper, VRPDTWDD is assumed to be explored in two-dimensional (2D) space.</cite>
  - 同篇其它可定位片段：「Objective function 1 indicates that the total distribution c…」；「Formulas (35)–(37). If pc > pm, then use the OX operation to…」

- 全文档结论级论点 ｜ Vehicle Routing Problem with Drones Considering Time Windows and Dynamic Demand ｜ `模型与方法` ｜ 命中方向：方法、数据与样本 ｜ 本篇第 2 条
  <cite id="https://openalex.org/W4389432372" page="4" tier="fulltext">TSPD, and designed a heuristic algorithm to handle medium and large-scale instances.</cite>

- 全文档结论级论点 ｜ Vehicle Routing Problem with Drones Considering Time Windows and Dynamic Demand ｜ `模型与方法` ｜ 本篇第 3 条
  <cite id="https://openalex.org/W4389432372" page="6" tier="fulltext">The truck and drone both maintain a constant speed during the delivery process, and the drone needs to replace the battery immediately after merging to ensure the next flight.</cite>

- 结论级转述（摘要档，不允许页码） ｜ Drone Routing for Drone-Based Delivery Systems: A Review of Trajectory Planning, Charging, and Security ｜ `综述/述评`
  <cite id="https://openalex.org/W4318464221" page="0" tier="abstract">Recently, owing to the high mobility and low cost of drones, drone-based delivery systems have shown considerable potential for ensuring flexible and reliable parcel delivery. Several crucial design i…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Multivisit Drone-Vehicle Routing Problem with Simultaneous Pickup and Delivery considering No-Fly Zones ｜ `模型与方法`
  <cite id="https://openalex.org/W4386053882" page="0" tier="abstract">The employment of drones for the distribution of goods represents a significant avenue for addressing logistical challenges at the end of the supply chain. The truck-drone cooperative delivery model o…</cite>

- 结论级转述（摘要档，不允许页码） ｜ A Comparative Review of Air Drones (UAVs) and Delivery Bots (SUGVs) for Automated Last Mile Home Delivery ｜ `综述/述评`
  <cite id="https://openalex.org/W4362583780" page="0" tier="abstract">Background: UAVs (Unmanned Aerial Vehicles) and SUGVs (Sidewalk Unmanned Ground Vehicles) are two prominent options to revolutionize last mile home delivery. However, there is no literature yet addres…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Last mile delivery Optimisation model for drone-enabled Vehicle Routing Problem ｜ `基准与数据集`
  <cite id="https://openalex.org/W4383894985" page="0" tier="abstract">In light of e-commerce's exponential growth trajectory over recent years, it has never been more critical to evaluate the last-mile delivery segment for its efficiency and cost-effectiveness. Autonomo…</cite>

- 结论级转述（摘要档，不允许页码） ｜ Solution to the multi-echelon vehicle routing problem considering time windows and drones in the last mile delivery for the management of humanitarian operations ｜ `模型与方法`
  <cite id="https://openalex.org/W7133412880" page="0" tier="abstract">Este documento presenta un modelo matemático basado en el problema de ruteo de vehículos con drones, considerando el estudio de dos escalones y ventanas de tiempo, conocido en la literatura como el 2E…</cite>

- 结论级转述（摘要档，不允许页码） ｜ A new hybrid distribution paradigm: Integrating drones in medicines delivery ｜ `模型与方法`
  <cite id="https://openalex.org/W4385462098" page="0" tier="abstract">This paper analyses a new hybrid paradigm resulting from the integration of unmanned aerial vehicles (UAV), commonly referred to as drones, in logistics and distribution processes. This work is motiva…</cite>

