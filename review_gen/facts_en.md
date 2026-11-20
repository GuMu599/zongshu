# 英文 6 篇事实抽取（钙钛矿太阳能电池稳定性）

抽取规则：引文一律从 PDF 文本层逐字复制（不改标点、不跨句合并、不翻译）；数字只出现在引文中；PDF 未给出的量写「未见」。

## NE2018
### 文献信息
- 作者（首页可读，前三位 + et al.）：Jeffrey A. Christians, Philip Schulz, Jonathan S. Tinkham, et al.（共 9 位，NREL / Colorado School of Mines）
- 期刊卷页年（原文页眉/首页怎么写就怎么记）：首页为 DOE 公共获取版接收稿（页眉写 "this document represents the authors' peer-reviewed, accepted manuscript"），未见卷页；语料登记 Nature Energy, 2018, DOI 10.1038/s41560-017-0067-y
- 证据层级：同行评议（Nature Energy）
### 器件与体系
- 一句话：正置结构（原文未写 n-i-p，按 FTO 上 TiO2 作电子传输侧判定），吸收层 FAMACs，HTM 为 EH44 或 spiro-OMeTAD，金属电极为 Au；稳定性测试用器件不封装。
- 引文：「For these stability measurements, unencapsulated devices were fabricated with a common architecture of FTO/TiO2/FAMACs/HTM/Au where the HTM was either a standard LiTFSI-doped spiro-OMeTAD or EH44.」
- 页：p5
### 稳定性测试条件
- 一句话：按 ISOS-L-1 在环境空气中连续光照（约 77% 1-Sun），器件处于 510 Ω 静态负载，每 30 min 扫一次 J-V，全程不封装。
- 引文：「As outlined in the ISOS-L-1 protocols, during testing, the devices remained in ambient conditions (Fig. 2) under approximately 77% of 1-Sun irradiation (irradiance integrated from 300 nm to 1650 nm) using a lamp with a spectrum closely matched to the standard solar spectrum (Supplementary Fig. 6). The devices were held at a static load resistance of 510 Ω and every 30 min a current-voltage scan was acquired by sweeping the voltage at ~60 mV/s from forward to reverse bias conditions (reverse sweep).」
- 页：p5
### 关键量化指标
- 一句话：初始 PCE 16.52% 的 SnO2 器件在同样条件下 500 hrs 后保持 >95%；另一批器件 1000 hrs 后平均 88 ± 4 %、最佳 >94%；T80 本字段未见（引文未给）。
- 引文：「Degradation studies were repeated for a SnO2/FAMACs/EH44/MoOx/Al device with 16.52% initial PCE which was found to retain over 95% of its performance after operation under the same test conditions for 500 hrs (Supplementary Fig. 15 and Supplementary Table 4), consistent with the results presented in Fig. 4.」
- 页：p10
- 引文：「average, 88 ± 4 % of their peak efficiency after 1000 hrs with the best device retaining over 94% of its peak efficiency, which compares favourably to some of the best reported operational stability results achieved in inert atmosphere.」
- 页：p10
### 核心策略与机理
- 策略：从 TiO2/PAL/spiro-OMeTAD/Au 出发逐层替换界面与电极，最终改为 SnO2/PAL/EH44/MoOX/Al，使未封装器件在光+氧+湿气联合应力下仍能长期运行。
- 机理：spiro-OMeTAD 中的 LiTFSI 提供高迁移性 Li+，会在工作过程中穿过器件栈并改性其他材料、加剧吸湿降解，因此换用不含 Li+ 的 EH44 空穴传输层。
- 引文：「Using a single formulation PAL, beginning at the most common perovskite solar cell device architecture, TiO2/PAL/spiro-OMeTAD/Au (spiro-OMeTAD = 2,2',7,7'-tetrakis(N,N-di-p-methoxyphenylamino)-9,9'-spirobifluorene), we systematically address solar cell degradation mechanisms related to the charge transport layers, interfaces, contact choices and their integration」
- 页：p2
- 引文：「However, the Li+ cations are highly mobile and can migrate throughout the device stack during operation, resulting in the unintentional modification of other materials in the device stack」
- 页：p3
### 作者自述局限
- 引文：「In tests conducted following ISOS-L-2 protocols,33 which include both high temperature (~70 °C) and humidity (ambient humidity ~50%), the best unencapsulated SnO2/FAMACs/EH44/MoOx/Al devices retained over 60% of their initial performance after 100 hrs of operation (Supplementary Fig. 17). Further study is required to fully disentangle the effects of humidity and temperature.」
- 页：p10
### 章节骨架
- L1 Introduction(p2) → L1 Device performance(p3) → L1 Operational stability and burn-in degradation(p5) → L1 ToF-SIMS(p7) → L1 Stable perovskite solar cell architectures(p9) → L1 Conclusions(p11) → L1 Methods(p13)

## AEM2018
### 文献信息
- 作者（首页可读，前三位 + et al.）：Nicholas Rolston, Kevin A. Bush, Adam D. Printz, et al.（Stanford University / SLAC）
- 期刊卷页年（原文页眉/首页怎么写就怎么记）：首页写 "To be submitted to: Advanced Energy Materials"（接收稿，无卷页）；语料登记 Adv. Energy Mater. 2018, DOI 10.1002/aenm.201802139
- 证据层级：同行评议（Adv. Energy Mater.）
### 器件与体系
- 一句话：以薄膜应力为核心的体系：吸收层为 CsMAFA（老化对比另用 MAPbI3），基底为玻璃与 PET，器件侧以 Ag 作金属接触；主体是膜级老化而非整器件 ISOS 测试。
- 引文：「In this work, we measured film stresses and examined implications for instability in perovskite solar cells comprising cesium-methylammonium-formamidinium lead iodide-bromide (Cs0.05MA0.16FA0.79Pb(I0.83Br0.17)3, referred to as CsMAFA) which is cubic at room temperature」
- 页：p3
### 稳定性测试条件
- 一句话：不是光照 ISOS 协议，而是把样品分别置于湿热（25 °C、85% RH）与干热（85 °C、25% RH）各 24 h；另外用弯折基底施加 –130 至 130 MPa 的外应力来考察应力对老化的影响。
- 引文：「The substrates were then exposed to either damp air (25 °C, 85% RH) or dry heat (85 °C, 25% RH) for 24 h and photographed after aging in Figure 2a.」
- 页：p4
- 引文：「depositing MAPbI3 on flexible polyethylene terephthalate (PET) substrates and then applying an external stress ranging from –130 MPa (compressive) to 130 MPa (tensile) on the perovskite films by bending the substrates in either a concave (i.e., applied compressive stress) or convex (i.e., applied tensile stress) shape」
- 页：p4
### 关键量化指标
- 一句话：初始 PCE 本字段未见（引文未列）；器件在 N2 手套箱 85 °C 老化 1000 h 后平均 PCE 为 PET 59%、玻璃 46%；T80/T90 未见。
- 引文：「Perovskite devices were also fabricated on glass and PET for CsMAFA films formed at 100 °C that were aged in an N2 glovebox at 85 °C for 1000 h (Figure S13). Although the perovskite on PET experienced a slightly improved average PCE of 59% compared to 46% on glass, the majority of PCE decrease was attributed to metal-halide degradation based on yellowing beneath the Ag contact.」
- 页：p8
### 核心策略与机理
- 策略：降低钙钛矿薄膜残余应力来提升本征稳定性——降低成膜温度、改用高膨胀系数的柔性基底、或在制备后外加压应力。
- 机理：钙钛矿的热膨胀系数远大于玻璃，退火后冷却时基底约束薄膜收缩，从而在膜内产生热失配拉应力，这一应力是开裂与湿热老化的驱动力。
- 引文：「We conclude that reducing the film stress is a novel method for improving perovskite stability, which can be accomplished by lower formation temperatures, flexible substrates with high thermal expansion coefficients, and externally applied compressive stress after fabrication.」
- 页：p2
- 引文：「When perovskites are annealed after deposition and subsequently cooled back to room temperature, a lower-CTE substrate constrains the perovskite from contracting, an effect that generates lattice strain in the film」
- 页：p3
### 作者自述局限
- 引文：「The improved perovskite stability that is discussed is inherent to the perovskite itself, as when transport layers and metal contacts are introduced, a number of additional degradation modes are evident. Thus, reducing film stress enhanced the intrinsic stability of only the perovskite, yet additional caution must be exercised in devices to ensure that other degradation modes are minimized based on chemical interactions with adjacent layers.」
- 页：p8
### 章节骨架
- L1 Introduction(p2) → L1 Results and Discussion(p4) → L1 Conclusion(p10) → L1 Experimental Section(p11) → L1 References(p13)

## NatComm2022
### 文献信息
- 作者（首页可读，前三位 + et al.）：Zhuang Zhang, Huanhuan Wang, T. Jesper Jacobsson, et al.（& Jingshan Luo，Nankai University）
- 期刊卷页年（原文页眉/首页怎么写就怎么记）：Nature Communications| (2022) 13:7639
- 证据层级：同行评议（Nature Communications）
### 器件与体系
- 一句话：这不是单一器件研究，而是对 Perovskite Database 中带稳定性数据的 7419 台器件做大样本统计，因此没有统一的结构/传输层/封装描述，结论按成分、架构、传输层分组给出。
- 引文：「At the time of writing, the Perovskite Database contains stability data for 7419 devices. For most of the data, the total exposure time (Tend) and the efﬁciency at the end of the experiment (Eend) are available (7361 devices).」
- 页：p3
### 稳定性测试条件
- 一句话：测试条件不做统一实验，而是把文献里并存的 ISOS-D/V/L/O/T/LC/LT 各协议按其热、湿、光与偏置等级分档，再用加速因子归一到同一参考条件。
- 引文：「Those protocols include stability testing standards under different environmental stress, i.e., dark storage (ISOS-D), bias stability (ISOS-V), light soaking (ISOS-L), outdoor stability (ISOS-O), thermal cycling (ISOS-T), light cycling (ISOS-LC), solar-thermal cycling (ISOS-LT), each of which has three different levels determined by the level of thermal stress, humidity, light and circuit bias.」
- 页：p2
### 关键量化指标
- 一句话：初始 PCE 未见（元分析未给单一器件数值）；以归一化指标 TS80m 计，大容差因子（FAPbI3 基）器件平均寿命是中等容差（MAPbI3）的 1.9 倍；全无机（小容差因子）为 3.6 倍；测试时长本身未见统一值。
- 引文：「The analysis shows that the perovskites with the larger tolerance factors, i.e., FAPbI3-based perovskites and related mixed compositions, are more stable than perovskites with medium tolerance factors, i.e., primarily MAPbI3. It also shows that the average difference in time to failure as expressed in the TS80m value is a factor of 1.9.」
- 页：p5
- 引文：「For the perovskites with smaller tolerance factors, i.e., primarily all-inorganic perovskites, the difference is even larger with 3.6 times longer average times to failure, which means that the all-inorganic perovskites are the most stable ones.」
- 页：p5
### 核心策略与机理
- 策略：用一个把温度（Arrhenius）、湿度与光强三类加速因子相乘的单一指标 TS80m，把不同测试条件下的历史稳定性数据折算到同一参考条件后再做统计检验。
- 机理：统计上更稳定的路线来自成分与器件工程本身——碳电极能有效阻挡水汽与氧气，而全无机钙钛矿兼具耐湿与热稳定，两者共同保护吸收层。
- 引文：「Here, we propose a single indicator to describe device stability that normalizes the stability results with respect to different environmental stress conditions which enables a direct comparison of different stability results.」
- 页：p1
- 引文：「Carbon electrodes can effectively block moisture and oxygen, and moisture-sensitive and thermally stable all-inorganic perovskites could be well protected.」
- 页：p8
### 作者自述局限
- 引文：「the conclusions are not always true and may be overturned in the future. Time-dependent statistical analysis is needed to draw dynamic conclusions, which is beyond the scope of this work.」
- 页：p8
### 章节骨架
- L1 Results(p1) → L2 The indicator for stability analysis(p1) → L2 Hypothesis test(p3) → L2 Mixed-cation and mixed-anion perovskites(p4) → L2 Two-dimensional (2D) perovskites(p5) → L2 Hole transport layers(p6) → L2 Electron transport layers(p7) → L2 Device configurations(p7) → L2 Encapsulation(p7) → L2 Discussion on uncertainty and reproducibility(p8) → L1 Discussion(p8) → L1 Methods(p9) → L1 Data availability(p9) → L1 References(p9)

## NE2026
### 文献信息
- 作者（首页可读，前三位 + et al.）：Zuhong Zhang, Rui Zhu, Guixiang Li, et al.（通讯含 Meng Li、Antonio Abate、Michael Saliba）
- 期刊卷页年（原文页眉/首页怎么写就怎么记）：Nature Energy | Volume 11 | April 2026 | 623–632
- 证据层级：同行评议（Nature Energy）
### 器件与体系
- 一句话：p–i–n 反式结构 FTO/SAM/三阳离子钙钛矿/C60/SnOx/Ag，Ca-Abz 光开关异构体加在钙钛矿晶界处。
- 引文：「Devices based on the p–i–n architecture were fabricated with the composition fluorine-doped tin oxide (FTO) substrate/SAM/triple-cation perovskite/interface/fullerene (C60)/SnOx/Ag (Supplementary Fig. 40).」
- 页：p5
### 稳定性测试条件
- 一句话：按 ISOS-LC-2 做 24 h 光循环（12 h 光/12 h 暗）且固定 65 °C，用含紫外的氙灯模拟日光循环；另有连续 1-sun MPPT（原文标 ISOS-L-2）与 500 次热循环加测。
- 引文：「According to the ISOS light-cycling protocol (ISOS-LC-2), we employed 24-h cycles (12 h light and 12 h dark) to mimic the daily sun cycle at a fixed temperature of 65 °C.」
- 页：p5
### 关键量化指标
- 一句话：PCE 27.2%（认证 26.9%）；含紫外光循环 2000 h @65 °C 并叠加 500 次 –40 至 85 °C 热循环后保持 >95%；连续 1-sun MPPT 2500 h 保持 91.7%（对照 62.3%）。
- 引文：「result, the PSCs retain over 95% of their initial performance after 2,000 h of ultraviolet-containing light cycling at 65 °C and 500 thermal cycles between –40 °C and 85 °C, and deliver a power conversion efficiency of 27.2% (certified as 26.9%).」
- 页：p1
- 引文：「Figure 4a shows that under continuous one-sun MPPT, the target PSC retained 91.7% of its initial PCE after 2,500 h, whereas the control PSC retained only 62.3%.」
- 页：p5
### 核心策略与机理
- 策略：在晶界锚定光开关异构体，靠其可逆 E/Z 异构在光循环中动态调节局域晶格应变，从而抑制晶界键断裂与缺陷累积。
- 机理：可逆的 E⇄Z 转变使分子像缓冲层一样随钙钛矿在光循环中收缩膨胀而形变，吸收晶间应力、减弱循环导致的晶格应变与晶界损伤。
- 引文：「We further demonstrate a GB-resilience strategy in which photoswitchable isomers anchored at GBs reversibly switch between trans (E) and cis (Z) states, enabling dynamic regulation of local lattice strain during cycling.」
- 页：p2
- 引文：「This reversible molecular response dissipates intergranular stress, mitigates the development of cycling-induced lattice strain and GB damage and thereby enhances operational durability under cyclic illumination, including under harsher cycling stressors.」
- 页：p2
### 作者自述局限
- 说明：原文没有专门的自述局限段落；此处引文是作者对自己加速光循环协议只是近似的自述，用于界定结论外推边界。
- 引文：「We sought to establish an accelerated light cycle that approximates light soaking under maximum power point tracking (MPPT) by shortening the dark-state recovery time.」
- 页：p2
### 章节骨架
- L1 Solar cell degradation under light cycling(p2) → L1 Enhancing light-cyclic resilience of perovskite films(p3) → L1 Improved charge dynamics and PV performance(p4) → L1 Operational stability of the devices(p5) → L1 Conclusions(p5) → L1 Methods(p6) → L2 Materials(p6) → L2 Device fabrication(p6) → L2 Characterization(p6) → L2 Light cycling(p6) → L2 MPPT tracking(p6) → L2 Theoretical calculation(p7) → L1 Data availability(p8) → L1 References(p8)

## Energies2023
### 文献信息
- 作者（首页可读，前三位 + et al.）：Ilaria Matacena, Pierluigi Guerriero, Laura Lancellotti, et al.（University of Naples Federico II / ENEA Portici）
- 期刊卷页年（原文页眉/首页怎么写就怎么记）：Energies 2023, 16, 4951
- 证据层级：同行评议（Energies）
### 器件与体系
- 一句话：n-i-p 结构 glass/ITO/ETL/钙钛矿吸收层/HTL/Au，ETL 为 SnO2（对照）或石墨烯掺杂 SnO2，吸收层为 Cs-FA-MA 三阳离子 I-Br 混合卤化物，HTL 为 Spiro-OMeTAD。
- 引文：「The n-i-p architecture was considered with the glass/ITO/ETL/perovskite-absorber/HTL/Au layer sequence, using SnO2 or graphene-doped SnO2 as the ETL (for the reference and modiﬁed devices, respectively), Pb-based triple-cation (Cs, FA = formamidinium, MA = methylammonium) mixed-halide (I, Br) perovskite as the absorber, and Spiro-OMeTAD as the HTL.」
- 页：p3
### 稳定性测试条件
- 一句话：不按 ISOS 光照协议；只比较「制备完成」与「一周后」两个时间点，用阻抗谱+暗态 I-V 监测，光照 I-V 在环境空气、AM1.5G 下测。
- 引文：「Although PSCs are prone to degradation, over the time scale of 1 week, no signiﬁcant effect was observed on the current-voltage characteristics under illumination for either type of device. Instead, differences were already observed with the IS and I-V characterizations in the dark.」
- 页：p4
- 引文：「Illuminated current-voltage characteristics were carried out at AM1.5G by exposing the solar cells in ambient air in a class AAA dual-lamp solar simulator (WACOM, model WXS-155S-L2) equipped with a 1000 W xenon lamp and a 400 W halogen lamp.」
- 页：p4
### 关键量化指标
- 一句话：初始 PCE 约 15%，FF 约 73%，Jsc 20 mA/cm2，Voc 修饰器件 1051 mV、对照 1033 mV；一周后的保持率数值与 T80/T90 未见（原文只说光照 I-V 无明显变化）。
- 引文：「which showed a slight difference in open circuit voltage with values of 1051 mV for the modiﬁed device (PSC with G-SnO2) and 1033 mV for the reference device (PSC with undoped SnO2), a short circuit current density of 20 mA/cm2, FF of around 73% and a power conversion efﬁciency of around 15%.」
- 页：p4
### 核心策略与机理
- 策略：用阻抗谱（配合暗态 I-V）作为非破坏性探针，追踪等效电路参数与时间常数随时间的漂移，以此判定石墨烯掺杂 SnO2 对稳定性的作用。
- 机理：石墨烯的疏水性是延缓钙钛矿降解的主因，同时它抑制了钙钛矿/ETL 界面复合的增加，使器件电学行为一周内基本不变。
- 引文：「For the present case, the data from the AC and DC analyses suggest that embedding graphene nanoplatelets in SnO2 has a beneﬁcial effect on the degradation of PSCs, inhibiting the increase in recombination mechanisms at the perovskite/ETL interface.」
- 页：p8
- 引文：「In regard to ageing, the hydrophobicity of graphene is the main factor enabling it to retard the degradation of the perovskite and to improve the device's stability」
- 页：p2
### 作者自述局限
- 说明：原文无专门局限段落；该句把观测窗口自标为 short time scale (1 week)，可作时间尺度局限引用。
- 引文：「Interestingly, the IS and I-V characteristics in dark conditions revealed a different evolution in the presence/absence of graphene nanoplatelets on a short time scale (1 week), whereas the photovoltaic parameters remained unchanged for both types of devices.」
- 页：p8
### 章节骨架
- L1 1. Introduction(p1) → L1 2. Materials and Methods(p3) → L2 2.1. Materials(p3) → L2 2.2. Device Fabrication(p3) → L2 2.3. Characterization(p4) → L1 3. Results(p4) → L1 4. Conclusions(p7) → L1 References(p8)

## arXiv2025
### 文献信息
- 作者（首页可读，前三位 + et al.）：V. Ivanov, E. Ageev, D. Danilov, et al.（通讯 D.S. Gets，ITMO University / St. Petersburg State University）
- 期刊卷页年（原文页眉/首页怎么写就怎么记）：arXiv 预印本，首页无卷页；语料登记 DOI 10.48550/arxiv.2512.07523
- 证据层级：预印本（arXiv，未经同行评议）
### 器件与体系
- 一句话：p-i-n 结构 ITO/PEDOT:PSS/MAPbBr2I/C60/BCP/Ag，通过改变 PEDOT:PSS 厚度来调节空穴传输层厚度。
- 引文：「we fabricated SC with the following TLs: ITO/PEDOT:PSS/MAPbBr2I/C60/BCP/Ag (Figure 2a and 2b) with different PEDOT:PSS thicknesses (Figures S3, S4). We intentionally selected PEDOT:PSS due to the possibility of fine thickness tuning by spincoating parameters.」
- 页：p5
### 稳定性测试条件
- 一句话：不做 ISOS 全套，用连续 1-sun 光照下的稳态测量（含 MPPT 概念下的 JSC 追踪），取性能降到初始 80% 的时间为 T80。
- 引文：「Along with H-index it is better to perform steady state measurements of SC like maximum power point tracking under continuous Sun exposure capable of demonstrating how fast the device performance reaches 80% of initial value (T80 time). In our case we performed the JSC tracking under Sun illumination (Figure 3a and 3b).」
- 页：p7
### 关键量化指标
- 一句话：T80 从 15 seconds 提升到 60 minutes，原文称最高 240 times；初始 PCE 本字段未见（引文未列）。
- 引文：「Nullification of the Schottky effect allows to immediate improvement of the mixed halide perovskite up to 240 times increasing the T80 time from 15 seconds up to 60 minutes.」
- 页：p11
- 引文：「A thick transport layer blocks losses of charge-carrier selectivity in a solar cell and leads to an enormous increase of T80 time, from 15 seconds up to 60 minutes.」
- 页：p1
### 核心策略与机理
- 策略：区分 Hoke 效应与 Schottky 效应对性能衰减的贡献，只通过加厚传输层这一简单结构调整把两者分开并抑制其中的 Schottky 损失。
- 机理：离子在传输层/钙钛矿界面堆积形成离子累积层，其镜像力等效减薄传输层、降低载流子选择性，导致 JSC 快速下降。
- 引文：「In this work we demonstrate the interplay of Hoke and Schottky effects originated from ion migration. We indicate how these effects can be separated by simple adjustments of device architecture and show the net value of each effect on the device's performance.」
- 页：p3
- 引文：「Schottky effect affects the charge separation property of SC device via modification of the device band structure due to formation of ion accumulation layers at the interfaces of perovskite with TLs.」
- 页：p4
### 作者自述局限
- 引文：「The loss of charge carrier selectivity also harms all parameters of SC as in case of Hoke effect. However, we assume that JSC is a principal figure of merit in both cases.」
- 页：p4
### 章节骨架
- L1 Abstract(p1) → L1 Introduction(p2) → L1 Results and discussion(p3) → L1 Summary(p11) → L1 Conflict of interests(p11) → L1 Data availability statement(p11) → L1 Acknowledgements(p11) → L1 References(p12)
