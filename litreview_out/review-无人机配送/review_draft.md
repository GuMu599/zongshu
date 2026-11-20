# 综述骨架（自动装配，未润色）

- 口径：cell=`主题-无人机配送` ｜ sort=`relevance_score:desc` ｜ since=`2023` ｜ 候选池 400 条
- 取样 12 条：全文档 12 ｜ 摘要档 0 ｜ 元数据档 0
- 论点 13 条：detail 12 ｜ conclusion 1 ｜ reference 0

> 本文件由 `python -m litreview review` 装配：每条形如 `<cite id="..." page="...">原文片段</cite>` 的锚点都能在已核验全文里逐字命中；摘要档只给结论级转述、不给数值；元数据档只进参考文献。润色与论证由作者完成，改写完必须再跑 `--check`。

## 2026
- 细节论点（全文档 + 页码） ｜ Time Dependent Truck–Drone Green Vehicle Routing Problem with Pickup and Delivery in Large Cities ｜ `模型与方法`
  <cite id="https://openalex.org/W7165837744" page="5" tier="fulltext">The symbols and definitions of the parameters and variables are presented in Table 1.</cite>

- 细节论点（全文档 + 页码） ｜ 冶金铁路无人调车机械系统的路径规划与控制研究 ｜ `系统/框架`
  <cite id="https://openalex.org/W7166102547" page="1" tier="fulltext">河南钢铁集团安阳钢铁股份公司运输作业部 河南 安阳 455004 摘 要:冶金铁路无人调车系统需适应短距离、低速、复杂轨道环境。系统构建包括:分析调车作业环境特征, 构建路径规划技术体系,涵盖全局路径规划与局部路径优化;设计运动控制系统,涉及车辆动力学建模与轨迹跟踪控 制策略;通过硬件在环仿真平台模拟实际环境进行系统集成,并构建性能评估指标体系,从路径规划效率、轨迹跟踪 精度、系统鲁棒性等维度全面验证系统运行效果。</cite>

- 全文档结论级论点 ｜ 冶金铁路无人调车机械系统的路径规划与控制研究 ｜ `系统/框架`
  <cite id="https://openalex.org/W7166102547" page="2" tier="fulltext">影响轨迹跟踪精度。建模需通过实验数据拟合迟滞环节</cite>
  - 同篇其它可定位片段：「路段缩短距离以提高灵敏度。可采用模糊控制或查表法,」；「棒性与适应性:鲁棒性设计通过提高算法对模型误差容」；「有强鲁棒性。轨迹跟踪中,滑模面可设计为位置与速度 误差线性组合,确保状态有限时间收敛。针对非线性特 性,需采用高阶或终端…」

- 细节论点（全文档 + 页码） ｜ 面向山地景区无人机物资运输任务协同规划的研究 ｜ `模型与方法`
  <cite id="https://openalex.org/W7213294892" page="5" tier="fulltext">∞, dk< Rk < dk< S (9) Fs 为飞行安全性函数,空域内存在中心坐标为Ok, 半径为Rk,的障碍物K,无人机的飞行节点与障碍物的 法向距离dk 应大于安全距离阈值S=100m。 通过试飞验证所有飞行路径方案的可靠性,包括通信 可靠性、气象可靠性等。实施分级飞行管控制度,严格按 照法规执行运输任务。例如当风速超过5 级、能见度低于 500m 时暂停运输,从制度层面杜绝安全隐患。</cite>

- 细节论点（全文档 + 页码） ｜ 无人机遥感技术在林业调查规划设计中的应用研究 ｜ `系统/框架`
  <cite id="https://openalex.org/W7222453958" page="3" tier="fulltext">外作业周期,降低整体勘测效率。通用型传感设备多针</cite>

## 2025
- 细节论点（全文档 + 页码） ｜ Hybrid Memetic Search for Electric Vehicle Routing With Time Windows, Simultaneous Pickup-Delivery, and Partial Recharges ｜ `基准与数据集`
  <cite id="https://openalex.org/W4411550704" page="7" tier="fulltext">Specifically, S1 is set as a copy of S because the elite solution</cite>

- 细节论点（全文档 + 页码） ｜ Time-Dependent Vehicle Routing Problem with Drones Under Vehicle Restricted Zones and No-Fly Zones ｜ `模型与方法`
  <cite id="https://openalex.org/W4407748640" page="12" tier="fulltext">Step 2: Check whether the vehicle’s capacity and battery status requirements are met.</cite>

- 细节论点（全文档 + 页码） ｜ 通信受限条件下多无人机协同环境覆盖路径规划 ｜ `模型与方法`
  <cite id="https://openalex.org/W4411781210" page="1" tier="fulltext">要:通过探讨通信受限条件下多无人机协同环境覆盖路径规划的问题。针对无人机在复杂环境中的协同作业 需求,提出一种基于分布式协同机制和有限通信能力的路径规划算法。该算法通过优化无人机之间的信息交换和路径 选择,实现了在通信受限条件下的高效环境覆盖。实验结果表明,该算法能够显著提高多无人机协同作业的效率和准 确性,为无人机在复杂环境中的协同应用提供了新的思路和方法。</cite>

- 细节论点（全文档 + 页码） ｜ “多规合一”下国土空间规划中实用性村庄规划技术分析 ｜ `系统/框架`
  <cite id="https://openalex.org/W4412681869" page="1" tier="fulltext">[摘要]“多规合一”是新时代国土空间规划体系改革的重要方向,其实践路径与村庄规划的实用性需求相结合,成为乡村振兴 与城乡融合发展的关键抓手。文中综合运用文献研究、案例分析与实地调研等方法,基于“多规合一”政策框架,系统梳理 实用性村庄规划的技术体系与实施路径,重点探讨规划编制、数据整合、生态修复及村民参与等核心环节。研究证实,数据协 同平台可使规划审批效率提升30%以上,参与式设计工具将村民满意度提高至85%。通过对比浙江、福建等典型案例的技术应 用成效,提出强化纵向传导机制、完善弹性留白等政策建议,为村庄规划的科学性与可操作性提供理论支撑与实践参考。</cite>

- 细节论点（全文档 + 页码） ｜ 消防机器人路径智能规划系统优化方法研究 ｜ `系统/框架`
  <cite id="https://openalex.org/W4414190838" page="2" tier="fulltext">概8%且规划花的时间差不多能减少30%,并且结合代价地</cite>

## 2024
- 细节论点（全文档 + 页码） ｜ VRPD-DT: Vehicle Routing Problem with Drones Under Dynamically Changing Traffic Conditions ｜ `模型与方法`
  <cite id="https://openalex.org/W4394867680" page="6" tier="fulltext">Windows 11. All codes were developed in Python 3.10.</cite>

- 细节论点（全文档 + 页码） ｜ An Evolutionary Algorithm For the Vehicle Routing Problem with Drones with Interceptions ｜ `基准与数据集`
  <cite id="https://openalex.org/W4403753861" page="8" tier="fulltext">The algorithm is evaluated over 30 independent runs on</cite>

## 2023
- 细节论点（全文档 + 页码） ｜ Vehicle Routing Problem with Drones Considering Time Windows and Dynamic Demand ｜ `模型与方法`
  <cite id="https://openalex.org/W4389432372" page="6" tier="fulltext">In this paper, VRPDTWDD is assumed to be explored in two-dimensional (2D) space.</cite>

