---
title: P1 标题/叙事/组织 头脑风暴（第三轮）
date: 2026-07-16
status: complete
recommended-approach: 叙事框架 A(亚阈值 rescue 应用卖点) + 计算机特征版标题 CT1/CT5（多视角集成学习+可解释融合为方法主轴，统计DCA/Youden为辅，符合计算机学院业绩定位）
---

# P1 标题 / 叙事 / 组织 头脑风暴（第三轮）

## Research Question
在已用数据证伪"迂回筛查专抓病耻隐瞒者"（EPQ-L 检验不支持）、并实证支持"多域融合能捞回 SDS 亚阈值但多域痛苦的高危隐匿亚组"之后，P1 应如何**定位标题、组织叙事、安排章节**，才能既诚实又最大化新颖度与可接受度？

## Problem Decomposition
- **Core question**: 贡献主轴从"绕过病耻感"改为"识别单套截断漏掉的亚阈值多域痛苦者"后，标题/叙事/组织怎么跟着调。
- **Key constraints**: ① 只用梦美(N=1498)+1 个公开复现集，无独立金标准，故"病耻感"只能当动机不能当实证；② 预测抑郁的特征**必须排除 SDS 题项**（循环底线，AUC 0.993→非循环 0.937）；③ 目标刊灵活（先北核后免费SCI），叙事要兼顾 CS 审稿人与心理/精神科读者。
- **Prior art in this project**: 已跑通非循环融合(b_test2: AUC 0.937)、非循环短表(b_test3)、P1 故事地基(p1_story)、EPQ-L 个体层验证(epq_l_verify2: 捞回 91 人/焦虑48.98 vs 37.19/韧性85.81 vs 95.44/SDS阴性内分高焦虑 AUC 0.929)。
- **Success criteria**: 标题一眼能懂且差异化；叙事诚实不自相矛盾；章节让"亚阈值 rescue"成为记忆点而非附属；与最近对手(#4 AUC 0.87 单视图无 DCA)明显拉开。

## Approaches Compared（三种叙事框架）

### Approach A: 「超越单一截断 / 亚阈值 rescue」主轴（推荐）
- **Description**: 以"单套量表固定截断(SDS≥53)漏掉一群跨维度痛苦但不过线的亚阈值者"为痛点，多域融合正是为识别这群人而生；rescue 的 91 人是论文记忆点。
- **Theoretical properties**: 锚定临床"亚阈值抑郁/subthreshold depression"成熟概念，站得住；不依赖任何无法证实的机制假设。
- **Identification requirements**: 无（描述性亚组分析 + 预测模型，均在本数据内可证）。
- **Computational cost**: 低（已跑通）。
- **Data requirements**: 仅现有数据。
- **Software**: sklearn/xgboost/shap/sklearn DCA 自写。
- **Monte Carlo evidence**: 亚阈值抑郁文献充足，概念稳健。
- **Verdict**: ✅ 最诚实、最差异化、记忆点最强。

### Approach B: 「低表面效度 / 病耻感规避」主轴
- **Description**: 以抑郁量表表面效度高、病耻感致隐瞒为动机，主张用低表面效度的多域常规测评迂回筛查。
- **Theoretical properties**: 动机层面成立（文献支持病耻感普遍存在），但本数据 EPQ-L 检验**不支持**"装好偏倚专门驱动 rescue"（高 L 背离率 5.3% < 低 L 7.6%）。
- **Identification requirements**: 需独立金标准(PHQ-9/临床)才能实证，本数据无。
- **Computational cost**: 低。
- **Data requirements**: 当前不足；需重采+加金标准。
- **Software**: 同 A。
- **Monte Carlo evidence**: —。
- **Verdict**: ⚠️ 仅作引言动机（引文献）+ 诚实局限，不可当实证主轴，否则易被怼。

### Approach C: 「零额外负担 / 入学数据复用」主轴
- **Description**: 以"高校入学普测本就收多套表，融合它们零新增学生负担"为实用卖点。
- **Theoretical properties**: 工程/部署视角，对心理中心决策者友好，但学术新颖度弱（像系统论文而非方法论文）。
- **Identification requirements**: 无。
- **Computational cost**: 低。
- **Data requirements**: 现有。
- **Software**: 同 A。
- **Monte Carlo evidence**: —。
- **Verdict**: 🔧 适合作"价值落点"章节，不宜单独当主轴（易显得水文）。

## Recommendation
**Selected: Approach A 为主轴 + B 作引言动机 + C 作价值落点。**
理由：A 是我们数据真能撑住且临床有意义的主轴；B 的"病耻感"作为引言动机引用文献即可，并在局限里诚实写明"本数据未发现装好偏倚专门驱动该效应"；C 放在讨论/价值段。三件套叠加既新颖又诚实，且不与最近对手重叠。

## 方法论大原则（用户 2026-07-16 追加修订，必须遵守）
- **本论文定位 = 计算机 / 综合类期刊的跨学科融合论文，用于充计算机学院教师业绩**，故**标题与方法主轴必须体现计算机特征**。
- **计算机方法为本、统计方法为辅**：主要框架必须是 ML/CS 方法——**多视角学习(multi-view learning)、集成学习(ensemble / Stacking)、可解释机器学习(XAI / SHAP)、特征融合**；统计手段（DCA / Youden / 校准 / PSM）仅作**效用验证与稳健性辅助**，不得喧宾夺主。
- 因此标题须把"多视角学习 / 集成学习 / 可解释机器学习"等 CS 术语放在**显眼位置**；"亚阈值 rescue / 非循环"作为方法创新点与应用卖点附后，不能盖过方法词。

## 标题候选（计算机特征版，推荐）

**中文（计算机 / 综合刊风格，方法词前置）：**
- **CT1 《非循环多视角集成学习与可解释融合识别大学生亚阈值抑郁隐匿风险》** ← 推荐(中文)
- CT2 《面向大学生抑郁隐匿风险识别的多视角可解释机器学习框架》
- CT3 《多域心理量表的多视角融合与可解释集成学习筛查框架》
- CT4 《基于多视图集成学习与 SHAP 解释的大学生抑郁风险融合识别》

**英文（免费 SCI：JMS / JBI / CMPB，方法词前置）：**
- **CT5 *Non-Circular Multi-View Ensemble Learning with Interpretable Fusion for Detecting Subthreshold Depression Risk in College Students*** ← 推荐(英文)
- CT6 *Multi-View Interpretable Ensemble Learning for Hidden Depression Risk Screening Beyond Single-Scale Assessment*
- CT7 *Multi-View Fusion with Interpretable Ensemble Learning for Identifying Subthreshold Depression Overlooked by Unidimensional Scales*

> 钩子词改为：**Multi-View Ensemble Learning / 多视角集成学习**（CS 方法主轴）+ **Interpretable Fusion / 可解释融合**（XAI）。"Non-Circular / 非循环"点出方法创新（排除抑郁表防循环）；"Subthreshold / 亚阈值隐匿"是应用卖点。比原"Beyond a Single Cutoff"更 CS 化、更符合学院业绩定位。

## 标题候选（原版，偏应用 / 心理，仅作对比保留，不推荐）
- T2 《超越单一截断：融合多域心理测评识别大学生亚阈值抑郁隐匿风险》
- T5 *Beyond a Single Cutoff: Multi-Domain Psychometric Fusion Identifies Subthreshold Depression Risk...*
- （其余 T1/T3/T4/T6/T7 同上轮，均偏应用表述，不再主推）

## 章节组织（目标：北核 9 页 / 转 SCI 12–14 页）

1. **引言** — 痛点(单套截断漏亚阈值 + 病耻感文献动机) → 缺口(单视图/无 DCA) → 三条贡献。
2. **相关工作** — 抑郁 ML 筛查；多视图学习；可解释(SHAP)+临床效用(DCA)；指出真空白。
3. **数据与方法**
   - 3.1 数据(梦美 N=1498、5 量表、标签 SDS≥53、**非循环特征构造：预测时排除 SDS 题项**)
   - 3.2 多视角融合(4 视图→早期/晚期融合→Stacking)
   - 3.3 可解释(SHAP 特征级+量表级)
   - 3.4 筛查决策(Youden 阈值 + DCA + 校准曲线)
4. **实验**
   - 4.1 设置(5 折 CV、基线 LR/RF/XGB、指标)
   - 4.2 性能(**非循环 AUC 0.937**，融合 vs 仅 SAS 0.919)
   - 4.3 量表级 SHAP(焦虑主导，贡献可视化)
   - **4.4 隐匿亚组分析(亮点)**：SDS 阴性 910 人中捞回 top10%=91 人，焦虑 48.98 vs 37.19(p=2e-36)、韧性 85.81 vs 95.44(p=2e-9)；SDS 阴性内分高焦虑 AUC 0.929
   - 4.5 临床效用(DCA 净获益 vs「只查焦虑」「全员干预」；Youden 阈值)
5. **讨论** — 意义(把入学普测变零负担可解释分诊工具) + 局限(单样本/标签靠 SDS/病耻感未证实需金标准) + 未来(SSTN、独立金标准复采)
6. **结论**

## 三条贡献陈述（精炼版，嵌进引言）
1. **非循环多域融合框架**：首次将焦虑/韧性/注意偏向/人格 4 套常规入学校测量表作为多视角融合做抑郁风险筛查，刻意排除抑郁量表题项以规避循环，AUC 达 0.937。
2. **亚阈值隐匿高危亚组识别**：实证刻画一群"SDS 亚阈值但多域痛苦"的个体（占 SDS 阴性 10%），为单套固定截断漏检的高危人群，比单纯报 AUC 更具临床意义。
3. **可解释 + 临床效用**：量表级 SHAP 给出"哪套在驱动风险"的临床洞察；DCA 证明全校筛查净获益为正、优于"只查焦虑"与"全员干预"。

## Key Decisions
- 主轴定为 A（亚阈值 rescue），B 降级为引言动机，C 作价值落点。
- 标题钩子统一用"Multi-View Ensemble Learning / 多视角集成学习"+"Interpretable Fusion / 可解释融合"（CS 方法主轴前置），取代偏心理的"Beyond a Single Cutoff"；"非循环 / 亚阈值"作方法创新 + 应用卖点附后。计算机方法为主、统计为辅的大原则见"方法论大原则"段。
- 4.4 隐匿亚组分析升为实验章亮点节，是区别于 #4 等对手的核心记忆点。
- 病耻感 EPQ-L 检验写入"局限/未来"，不作实证。

## Assumptions Made
- 默认先投北核(计算机工程与应用)，写长则转免费 SCI；标题备中英两套。
- 复现集(Depression-Student)用于 P3，不在 P1 主叙事，但可在 4.2 提一句鲁棒性。

## Open Questions
- 北核 vs SCI 最终落点是否影响标题详略（SCI 标题可更长更方法化）？
- 4.4 亚组是否进一步做"案例式"个例展示（取 3–5 个高分个例）增强可读性？待规划阶段定。

## References
- 最近对手 #4: ML Chinese college students (Frontiers 2025, AUC 0.87, 单视图, 无 DCA)
- 方法骨架: B1 滑坡 Stacking-SHAP(测绘学报 2025)、B2 ICO 融合+SHAP(计算机应用研究 2025)、DDNet(IEEE Access 2025)、父亲 2022 文
- 实证脚本: CKWX/analysis/{b_test2,b_test3,p1_story,epq_l_verify2}.py
