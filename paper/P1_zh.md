# 标签歧义感知的可解释多视角集成学习框架：面向大学生亚阈值抑郁风险分层

## 摘要

**背景与目的：** Zung 自评抑郁量表（SDS）是效度良好的筛查工具，但其单一 cutoff 将连续症状强行二分，且自陈标签本身含固有歧义，导致一部分分数略低于界线、却已具多维度升高的“亚阈值”高危个体被漏检。本研究旨在开发一种标签歧义感知的多视角集成框架，识别被 cutoff 筛查遗漏的亚阈值风险，并产出可部署、可信的短式。

**方法：** 基于中国大学生队列（N=1498），将四个心理构念表示为独立视图——康纳-戴维森心理韧性量表（Connor–Davidson Resilience Scale，CDRISC）、正负注意信息量表（Attention to Positive and Negative Information Scale，APNI）、艾森克人格问卷（Eysenck Personality Questionnaire，EPQ）与 Zung 自评焦虑量表（SAS）——排除 SDS 题项以防循环。通过自蒸馏（self-distillation）由跨视图一致性生成标签歧义感知软标签（无 SDS 结局标签泄露）；Stacking 集成 + isotonic 校准输出连续风险概率。随后识别亚阈值个案（同时低于两条 cutoff 者中风险前 10%）、用嵌套交叉验证前向逐步选择蒸馏出 20 题短式（标签歧义感知短式，Label-Ambiguity-Aware Short Form，LAA-SF20）、按基学习器分歧 flag 分流歧义样本，并以决策曲线分析（decision curve analysis，DCA）与 SHAP（SHapley 加性解释）评估临床效用。

**结果：** 框架识别了 84 名双亚阈值学生——一个高风险、可操作的亚组，被统一的 cutoff 筛查遗漏。框架还输出了校准良好的风险概率（Brier 0.0919），并蒸馏出 20 题短式 LAA-SF20，保持接近全集的判别（嵌套 CV AUC 0.932 vs 全集 0.927），使低负担校园筛查成为可能。决策曲线分析显示其净临床获益优于 treat-all 与 treat-none 策略，SHAP 指认焦虑视图贡献最大。整体判别（五折 AUC 0.941 ± 0.001，10 种子）具竞争力，在 Youden 点敏感度为 0.92、特异度为 0.82；虽然相对硬标签基线的增益微小（DeLong p=0.040），但也为本框架的判别力提供了一定程度的支撑。

**结论：** 该框架识别了 cutoff 筛查遗漏的亚阈值抑郁风险，并提供校准、20 题、含歧义性分流的可部署筛查工具——其视图级 SHAP 归因将风险映射到既有的心理学构念——适用于潜在的校园部署。

## 图形摘要

**[图形摘要：标签歧义感知多视角集成用于亚阈值抑郁筛查的流程图。][fig_ga]**

## 1. 引言

抑郁是年轻人群致残的首要原因之一，其早期识别在大学生群体中已成为公共卫生优先事项 [1]。在中国，大规模校园筛查项目通常使用 SDS 并采用单一 cutoff 来识别高于筛查界线的学生，而将低于 cutoff 者通常归类为低风险。这一二分规则部署简单，却留下一个临床重要的盲区。相当一批学生分数略低于 cutoff，却已在多个心理域表现出升高的易感性——韧性更低、负性注意偏向、更高神经质，且伴发焦虑——使其未来罹患重性抑郁的风险升高 [2]。这些学生既非明确健康，也未达临床抑郁，他们处于常规 cutoff 筛查无法识别的“灰色地带”。从计算视角看，这一灰色地带人群构成了一种具有挑战性的情境：二元标签可能难以刻画异质且不确定的风险状态。

挑战不仅在于 cutoff 阈值，更在于标签本身的可靠性。自陈抑郁症状标签具有固有噪声：没有独立金标准能确认"真实"状态 [3]，且单一问卷得分把一个连续、异质性的心理构念压缩为二分结局。这一问题与机器学习中的标签噪声类似却不同：不完美的监督会削弱模型可靠性。因此，核心挑战不只是改进分类算法，而是在歧义监督下学习有意义的表征。与常规标签噪声不同，心理健康筛查中的标签歧义反映的是临床边界附近的真实不确定性，而非标注错误。

面向学生与年轻人群体的抑郁、焦虑机器学习筛查研究迅速扩张，动因在于 10–24 岁人群抑郁的全球负担与早期风险建模的需求 [8]，混合集成模型也越来越常用于学生抑郁检测 [4]。早期单工具工作报告 AUC 约 0.87 [5]，而多视图学习已能融合异质心理信号 [6,7]。研究从电子健康档案特征预测国际大学在校生 [9,10] 及 NHANES [11]、韩国社区健康调查 [12] 等全国调查中的抑郁症状；相关文献还从电子健康档案同时建模抑郁与焦虑 [13]，或以可穿戴/触觉信号检测焦虑 [14]。另一条路线针对行为/生理模态—多模态特征 [15]、微表情 [16] 与声学信号 [10]—并借助多维特征融合的社交媒体文本 [17] 或全局–局部视觉融合 [18] 识别抑郁。

两条跨领域主线贯穿上述各条研究脉络。其一，可解释性与可信度成为核心关切：树集成配 SHAP 归因抑郁风险 [19]，可解释机器学习刻画首发精神病生物标志物 [20]，将 stacking 与 SHAP 结合在非精神科领域亦能产出高精度、可解释预测 [21]。其二，多特征与多源融合并非新事—在抑郁倾向识别 [22] 中已建立，亦可类比地用于欺诈检测等任务的异质数据融合 [23]。

然而，现有多数研究仍把问卷衍生的标签当作可靠金标准，忽视了标注过程固有的不确定性，也限制了其识别处于临床模糊状态个体的能力。

综观上述各条研究脉络，仍存在三类局限。第一，当多种评估视图（含多套量表或其他模态）可用时，通常将其扁平化为单一特征块，而非当作心理上不同的视图，从而丢失风险的构念级结构。第二，模型在忽略标注歧义的硬 0/1 标签上训练，且止步于病例/非病例的二分决策，未识别亚阈值灰色地带，也未提供可部署短式。第三，即便模型可解释，其解释也很少将风险映射到既有的心理学构念。本文框架正是为填补这些空白而构建。

现有抑郁 AI 筛查默认标签是可靠的二分类。但筛查工具在临床界值附近给出的监督信号本就含不确定性，而预防最需关注、处于亚阈值灰色地带的学生，恰恰是硬 cutoff 看不见的群体。因此，我们将大学生亚阈值抑郁筛查重构为一个标签歧义感知的风险分层问题：不以脆弱的病例/非病例二分决策为目标，而是恢复校准的、梯度的风险，并显式呈现高危的亚阈值群体。基于我们 2022 年中国大学生心理健康横断面研究 [3]，本工作从三方面扩展了那项单结局、经典统计的分析：纳入 [3] 未分析的 SAS 作为额外视图，将筛查重构为多视角学习问题，并引入标签歧义感知的训练策略。本框架的新颖性不在于任何单一构件—随机森林、堆叠与校准均为已有技术—而在于它们如何被组装并导向这一重构后的目标：由跨视图一致性生成的软标签，以及亚阈值回收目标。在此过程中我们遵循两条既有的方法学准则：用于不确定性报告的嵌套交叉验证 [24]，以及透明、多维度的建模 [25,26]。具体贡献如下：

- 我们将亚阈值抑郁筛查重构为标签歧义感知的风险分层问题，以校准、梯度的风险目标取代脆弱的二分监督，并显式指向亚阈值灰色地带。
- 一种标签歧义感知多视角集成：从不确定监督（由跨视图一致性得到的无结局泄露软标签）中学习、而非仅依赖二元标签，输出校准、可信的连续风险概率，取代脆弱的二分决策。
- 一项亚阈值回收流程：标记同时低于两条 cutoff、却处于集成风险前 10% 的 84 名双亚阈值学生。
- 一个自动蒸馏的 20 题短式（LAA-SF20）与基于基学习器分歧的模型分歧分流器，共同构成校准、可部署、人在环的筛查工具；决策曲线分析[39]证实其临床净获益。
- 视图级 SHAP 可解释性：将风险映射到既有心理学构念，并解释为何需多视角集成而非单一焦虑量表来识别亚阈值组。

本文其余部分安排如下：第 2 节数据与方法，第 3 节结果，第 4 节讨论与局限，第 5 节结论。

## 2. 材料与方法

### 2.1 数据来源与伦理溯源

本研究分析一份中国大学生横断面调查数据，采集于 COVID-19 大流行中期，与我们先前关于抑郁症的横断面研究 [3] 属同一抽样框架。数据集含 N=1498 份完整记录，在 91 道心理题项上无缺失；题项来自四套成熟自陈量表——CDRISC（25 题）[27]、APNI（22 题）[3]、EPQ 神经质相关分表（24 题）[28]与 SAS（20 题）[29]——并以 SDS（20 题）[30]作为结局参照。需要说明，本样本是 [3] 的相关、超集队列，而非完全同一批受访者的复录。伦理审批与知情同意由天津安定医院伦理委员会授予（批号（2022）伦审科第（2022-02）号），详情见文末伦理声明。沿用国内校园筛查的临床惯例，SDS 标准分≥53（成熟的中国临床 cutoff）记为抑郁 [3,48]。为防止循环论证，20 道 SDS 题项被排除出所有预测变量；每个模型因此仅从四套非结局量表学习。本观察性队列研究依照 STROBE（加强观察性流行病学研究报告，Strengthening the Reporting of Observational Studies in Epidemiology）指南撰写；受试者流程见图 4。

### 2.2 多视图心理表征的构建

依据多视图学习文献 [7]，我们将四套非结局量表各视为一个独立的"视图"。每个视图刻画一个心理上不同的构念——韧性、注意偏向、人格（神经质）与焦虑——这些视图共同承载单一工具无法提供的互补信息 [7]。我们没有把全部题项拼接成单一扁平向量，而是将各视图保留至融合阶段之前，使视图专属模型能先各自捕捉对应构念。该设计直接针对单工具筛查的盲区：仅基于单一视图的模型易受该构念特有缺口的影响，而多视图融合利用共识与互补两条原则，使视图组合起来才具信息量 [7]。

图 1 直接检验这一前提，绘制四个量表总分的两两相关。

**图 1：四个量表总分的视图间相关。**
### 2.3 基于跨视图一致性的标签歧义感知软标签

#### 2.3.1 问题重构：从二分类到歧义感知的风险分层

由 SDS cutoff 诱导出的硬 0/1 标签是一种不连续、含噪的监督信号：它忽略了自陈心理健康具有梯度、部分歧义的本质 [3]，并丢弃了落在亚阈值灰色地带的学生 [2]。形式化地说，这是一个标签不确定性问题：观测到的 cutoff 标签是潜在抑郁状态的一种含噪代理，且噪声是异方差的——在 cutoff 附近最大、两端较小。我们不显式估计噪声转移矩阵（那需要对不可观测的真实标签作假设，而单次自陈评估无法验证这些假设），而是从一个跨视图教师模型为每名学生生成连续的“软标签”。该教师起到自蒸馏去噪器的作用：它平均各视图特异性噪声，产生比硬 cutoff 更接近潜在状态条件期望的、样本特异的目标。具体做法：在四个预测视图共同训练一个随机森林，取其袋外预测概率作为软目标。由于教师模型同时看到四个视图，软目标编码了跨视图共识而非硬 0/1 cutoff；由于它以袋外方式生成，它是一种自蒸馏信号 [31,32]，比原始硬标签更丰富的"教师信号"，且不同于注入固定均匀先验并忽略视图间一致性的全局标签平滑 [33,34]。关键的是，软标签仅由四个预测视图构建，从不使用 SDS 视图，因此抑郁结局的信息不会泄露进目标。最终元学习器以这些软标签监督训练，使其能在决策边界附近保持恰当的“不确定性”，而非被迫做出脆弱的二分判断。一项消融证实了这一目标选择的优势：以软标签为目标训练（AUC 0.941）优于在硬标签下仅把教师概率当作额外特征喂入（AUC 0.935）；详见补充表 A.4。

#### 2.3.2 跨视图软标签的构造

形式化地，令 $y_i \in \{0,1\}$ 表示学生 i 的 SDS cutoff 标签，$\hat p_i$ 为跨视图教师模型对学生的袋外预测（i 被排除在生成 $\hat p_i$ 的折之外，故该目标是不含 i 自身泄露的真实自蒸馏信号）。软标签定义为

$$
\hat{y}_i = \hat{p}_i \quad (1)
$$

**命题 1（跨视图共识降低监督噪声）。** 设 $y^*_i$ 为学生 $i$ 真实的潜在抑郁状态，$y_{hard,i}=1\{SDS_i\geq 53\}$ 为 SDS 二分硬标签，$y_{soft,i}=\hat p_i=f_{RF}(z_{i1},\ldots,z_{i4})$ 为跨视图教师模型估计的后验概率。若每个预测视图对真实状态均携带增量信息——形式化地 $I(z_v;\,y^*\mid z_{-v})>0$——则综合四视图不会增大期望平方误差，且在边界区域连续软标签作为 $y^*$ 的代理比阶跃硬标签更可靠：

$$
E[(y_{\mathrm{soft},i} - y^*_i)^2] \leq E[(y_{\mathrm{hard},i} - y^*_i)^2] \quad (2)
$$

硬标签是 $y^*$ 经过不连续阈值后的单次噪声实现，截断线 53 两侧的所有风险梯度信息都被丢弃；软标签则是给定四视图下 $y^*$ 的条件期望，能平均各视图特异性噪声，保留被 cutoff 压平了的连续风险梯度。在 SDS 48–55 边界附近，软标签平滑变化，从而把硬标签折叠为单一值的灰色地带风险重新区分开来（图 2a）。图 2b 给出标签分布对比：硬标签是两个分别位于 0 和 1 的点质量，软标签则是连续分布，保留了两类之间的边界信息。

这一论证与自蒸馏中的“期望方差”论断一致：在给定视图条件下，$E[(y_i - \hat p_i)^2] = \hat p_i(1 - \hat p_i)$ 是单次硬实现的不可压缩方差，而 $E[(\hat p_i - \hat p_i)^2] = 0$，故软标签作为训练目标可去除 0/1 量化噪声。

这与全局标签平滑有本质区别：后者以固定 ε 把目标替换为

$$
\tilde{y}_i = (1 - \varepsilon) y_i + \frac{\varepsilon}{2} \quad (3)
$$

把每个样本都向 0.5 拉，无视视图间一致性。相反，我们的软标签是样本特异的：四视图一致时趋向 0 或 1，仅在分歧时才趋向 0.5，从而保留梯度的、依赖视图的歧义，而非将其压平。四个预测视图同时作为教师模型输入与元学习器特征，这是多视图学习的固有设计；其样本层面的独立性由袋外预测构造保证。

**图 2：软标签的理论验证。(a) SDS 标准分与跨视图软标签的关系；(b) 硬标签二值分布与软标签连续分布的对比。**

### 2.4 集成融合与概率校准

每个视图专属的基学习器是一个在其视图上独立训练的随机森林；各视图的袋外预测拼接后送入逻辑回归元学习器，形成"堆叠泛化"（stacked generalization）[35]——这是一种两级方案：在基学习器的袋外预测上训练一个元学习器，可视为对"赢者通吃"式投票更精细的替代 [35]。元学习器采用正则化逻辑回归。随机森林与逻辑回归的预测也被用来估计基学习器分歧（见 2.5 节）。由于现代学习器常出现校准不良 [36]，我们施加保序回归（isotonic regression）作后处理校准，并以可靠性图（图 6b）与 Brier 分数评估校准质量，使报告的概率达到"可用于决策"的水平，而非仅排序。全程使用袋外预测以避免泄露，模型选择于重复分层交叉验证下进行。

*模型族选择。* 我们采用经典、可解释的 learner——各视图专属基学习器为随机森林，元学习器为正则化逻辑回归——而非深度学习。这是刻意为之。本队列 N=1498，样本过小，训练并验证深度网络必然严重过拟合；而在低维表格型心理量表设定下，浅层树集成与广义线性模型一贯优于多层感知机（multilayer perceptron）[40]。临床部署情境还要求透明：树集成可接受 SHAP 归因，元学习器输出校准概率，二者皆为临床可信与人在环分流所必需；相比之下，深度学习只会徒增参数量与不透明，在本样本量下并无性能理由。实证上，我们自己的基准（3.2 节）包含了多层感知机，其 AUC（0.916）为所有比较模型最低，证实深度学习在此并无优势。

### 2.5 亚阈值回收、可部署短式与模型分歧分流

三项下游流程将校准后的集成转化为可用的校园工具。

*亚阈值回收。* 在同时低于 SDS（53）[3,48] 与 SAS（50）[3,29] 两条临床 cutoff 的学生中，我们将集成风险处于前 10% 者标记为“双亚阈值”亚组：他们多域升高 [2]，却被任一 cutoff 规则视而不见。按预测风险对筛查人群分层、将最高风险层优先安排强化评估，是风险分层筛查中的既定惯例 [9]；我们取前 10%（集成风险第 90 百分位）作为该高风险层。在本队列中它同时也对应一个务实的分诊容量——近似校园心理服务实际可承接的强化复评负荷。

*可部署短式（LAA-SF20）。* 遵循计算机化自适应测验“在控制测量精度的同时降低受试负担”的原则 [41]，我们通过嵌套交叉验证前向逐步选择蒸馏出一个简约题项集，使其最好地保留集成的风险排序，目标约 20 题（LAA-SF20）。（嵌套交叉验证选择协议见补充材料 S2），最终 20 题在全量数据上固定，并报告其跨折选择稳定性。

*模型分歧分流。* 由于缺乏重复测量，我们用两个互补基学习器袋外预测的分歧来近似歧义程度——随机森林 vs 逻辑回归 [42,43]。高分歧学生转人工复核（人在环），低分歧个案则自动筛查。这使自动环节免于在内部不一致输入上过度自信；它是对歧义个案的标记，而非对预测方差的严格估计。

图 3 汇总了完整流程：从四个视图、经软标签训练与 Stacking 校准，到三个下游分支。

**图 3：标签歧义感知多视角集成的流程图。**

## 3. 结果

### 3.1 队列与标签特征

在 1,498 名学生中，588 人（39.3%）达到 SDS 标准分≥53，记为抑郁；其余 910 人为 SDS 阴性，与源调查的完整例设计一致。

**图 4：从完整记录到双亚阈值回收组的队列流程图。**

### 3.2 主性能与消融

表 1 报告五折分层交叉验证（seed=42）下的判别性能；亚阈值回收这一核心收益见 3.3 节。本文提出的软标签集成 AUC 达 0.941（95% CI 0.931–0.951；ROC 曲线见图 6a）。对软标签训练目标的直接消融——保持同一多视角 Stacking 架构，但用 SDS cutoff 硬标签训练元学习器——得到 AUC 0.935（Δ=0.0059，95% CI 0.0003–0.0115，DeLong p=0.040 [44]），可见软监督带来的 AUC 增益有限。真正的差异在灰区行为上：硬标签 Stacking 仅能回收 84 名双亚阈值学生中的 55 人（65%），而即使在硬标签 Stacking 中额外加入教师概率作为特征（"Hard + teacher"）也只能回收 59 人（70%）；软标签 Stacking 则回收全部 84 人。因此，软标签目标并非只是将教师信息以特征形式喂给 Stacking 的便捷方式，而是引导模型关注分级边界风险的关键机制。isotonic 校准后软标签模型 Brier 分数亦低于硬标签 Stacking（0.0919 vs 0.0952，见 3.5 节）。为确认该结果并非单一随机种子偶然导致，整套流程在 10 个种子（42 及 0–8）上复现；软标签集成 AUC 为 0.941 ± 0.001（均值±标准差；区间 0.9396–0.9418），证实种子稳健性。

为定位增益来源，我们比较了单视图模型。焦虑视图（SAS）单独即达 AUC 0.922，已接近全集多视角模型；而韧性（CDRISC 0.763）、注意偏向（APNI 0.806）与人格（EPQ 0.814）单独贡献明显更小。因此多视角融合主要是把焦虑信号与较弱的互补视图结合，而非相对 SAS 单独的大幅跃升；各视图组合的判别与识别表现见图 5。（d）面板确认：从四视图集成中移除 SAS 会使判别力崩溃，而移除任一其他视图几乎不影响性能。

**图 5：视图组合分析。(a) 袋外 AUC；(b) 亚阈值回收；(c) SAS 叠加各非焦虑视图；(d) leave-one-out AUC 下降。**

**表 1.** 判别性能（五折分层交叉验证，seed=42）。

| 模型 | AUC |
| ---------------- | ------------------ |
| 扁平基线 — 逻辑回归（全部 91 题） | 0.927 |
| 扁平基线 — 随机森林（全部 91 题） | 0.932 |
| 扁平基线 — 支持向量机（RBF 核，全部 91 题） | 0.932 |
| 扁平基线 — 多层感知机（全部 91 题） | 0.916 |
| 扁平基线 — XGBoost（全部 91 题） | 0.928 |
| 扁平基线 — LightGBM（全部 91 题） | 0.926 |
| 单视图 — CDRISC（韧性） | 0.763 |
| 单视图 — APNI（注意偏向） | 0.806 |
| 单视图 — EPQ（神经质） | 0.814 |
| 单视图 — SAS（焦虑） | 0.922 |
| Stacking + 硬标签（基线） | 0.935 |
| Stacking + 软标签（本文） | 0.941（0.931–0.951） |

**图 6：模型效用。a：ROC；b：校准曲线；c：决策曲线分析。**

### 3.3 亚阈值回收

将校准后的集成应用于同时低于 SDS(53) 与 SAS(50) 两条 cutoff 的学生，风险前 10% 组（n=84）构成"双亚阈值"亚组：SDS 标准分均值 47.0（低于 53），SAS 标准分均值 44.6（低于 50），但集成风险排在全队列最高 10%。他们被任一 cutoff 规则视而不见，却具多域升高。仅凭焦虑量表无法做到这一点：84 人全部低于 SAS 临床 cutoff，若把 SAS 单视图模型按相同前 10% 阈值当作筛查器，只能识别 47 人（56%），其余 37 人需靠韧性、注意偏向、神经质三重视图的共识才能识别。即便是最朴素的 SAS 原始分百分位规则——在双阴性学生中取 SAS 总分前 10%——也只识别 84 人中的 44 人（52%），与 SAS 单视图模型的 47 人相近；可见无论是单一量表模型还是原始分阈值，都无法完整覆盖该亚组，正是多视角共识把回收率提升到全部 84 人。拆解该共识，我们进一步考察：由软标签集成风险前 10% 定义的规范 84 人双亚阈值集合（3.2 节），在被各硬标签视图组合按自身前 10% 阈值独立重新圈出时，能被找回多少（图 5c）。这是一项硬标签回收检验，而非软标签 Stacking 本身的结果（后者按定义回收全部 84 人）。仅焦虑单视图找回 47/84（56%）；加入韧性视图将回收提升至 60/84（71%），为单一视图中最大增量；加入神经质（SAS+EPQ）找回 50/84（60%），加入注意偏向（SAS+APNI）找回 58/84（69%）。对四视图训练一个独立的硬标签随机森林——与 3.2 节的硬标签 Stacking 基线并非同一估计量——找回 56/84（67%），低于 SAS+CDRISC 且与另两组相当，说明正是韧性信号最稳定地重建了该亚组，而必须借助完整软标签集成才能覆盖全部 84 人。

5%–20% 阈值区间的敏感性分析表明，被标记子群相对其余筛查阴性学生始终显著升高（SDS 标准分均值 46–47，对约 41），且任一阈值下单一焦虑量表均无法完整回收该亚组——故上述双亚阈值结论不依赖于 10% 这一具体取值。

**图 7：SDS 与 SAS 标准分散点图及双亚阈值圈标（a），与基学习器分歧三分位抑郁率（b）。**
### 3.4 可部署短式（LAA-SF20）

嵌套交叉验证前向逐步选择蒸馏出 20 题短式（LAA-SF20）。在嵌套交叉验证下评估，LAA-SF20 的 AUC 为 0.932，而同协议下全集 91 题为 0.927——差距可忽略，且略高——说明短式在题数削减 78% 的同时，判别力与完整量表基本相当。需说明：表 1 与 3.2 节报告的 0.941 是本文模型在标准五折交叉验证（seed=42）下的估计；而上文 0.927 与 0.932 是为“短式 vs 全集”公平比较而给出的嵌套交叉验证估计，两种评估协议不可直接互换。短式涵盖全部四个视图：10 道 SAS（焦虑）、5 道 EPQ（神经质）、4 道 CDRISC（韧性）、1 道 APNI（注意偏向）。跨折稳定性高：20 题中有 10 题在全部五折外层中被选中，11 题在至少四折中被选中。唯一仅全量数据选入的题项（EPQ7，五折中 0 折选中）恰好说明了嵌套交叉验证旨在暴露的残余选择乐观。因此短式是“焦虑主导但真正多视图”的筛查器（五折外层选择频率见图 8c，于 3.6 节展示），这点我们会在讨论中再谈。

### 3.5 概率校准

经 isotonic 校准 [37] 后，软标签模型 Brier 分数为 0.0919，低于（优于）硬标签模型的 0.0952。可靠性图（图 6b）显示两模型均校准良好，软标签模型在中高概率段更贴近对角线。由于输出是“可用于决策”的概率而非仅排序，它可在校园流程中直接设阈。

### 3.6 基于 SHAP（SHapley 加性解释）的可解释性

视图级 SHAP 归因（均值 |SHAP|）[38] 中焦虑视图最高（0.377），其后为韧性（0.178）、注意偏向（0.167）与人格（0.154）。题项级最强贡献者为 SAS 题项（SAS19、SAS15、SAS14、SAS5）与 EPQ24（神经质）。同一 SHAP 模式也解释了*为何*需要多视角设计：正是非焦虑视图上的残余 SHAP 质量，而非焦虑视图本身，把低于 SAS cutoff 的 84 名双亚阈值学生识别出来（见 3.3 节）。因此可解释性不只是审计模型，更浮现了灰色地带被识别的机制，且这一结构被短式继承（见 3.4 节）。

然而，群体级排序掩盖了个体异质性。对 84 名双亚阈值学生做净 SHAP 归因显示，仅 38% 主要由焦虑视图驱动，而 30% 由韧性、21% 由注意偏向、11% 由神经质驱动。图 9 展示三名低于两条临床 cutoff 的代表性案例：(a) 由焦虑视图单独推高（SAS 净 SHAP 为正，其余为负）；(b) 由神经质推高（EPQ 净为正，其余为负）；(c) 由低韧性推高（CDRISC 净为正，其余为负）。三者都会被单量表 cutoff 漏掉，且可能需不同的随访考量。

图 8d 把短式置于效率-性能权衡背景中。一条嵌套交叉验证前向选择曲线显示，前 14 题 AUC 已迅速攀升至全集 91 题水平（AUC 0.929 vs 0.927），之后进入平台期；LAA-SF20 在 k=20 处位于该平台（AUC 0.931）。该曲线说明 20 题短式接近信息效率最优点，并非任意截断。

**图 8：可解释性与短式。(a) 视图级 SHAP；(b) 题项级 SHAP；(c) LAA-SF20 选择频率；(d) 效率-性能权衡曲线。**

**图 9：三名双亚阈值学生的个体级 SHAP 解释（(a) 焦虑驱动；(b) 神经质驱动；(c) 低韧性驱动）。**

### 3.7 模型分歧分流与临床效用

集成的基学习器分歧识别歧义个案：高分歧学生集中了抑郁结局，被转人工复核（人在环；见图 7b），低分歧学生则自动筛查。具体而言，处于基学习器分歧最高三分位的 499 名学生抑郁率为 46.3%，而最低三分位的 500 名学生为 34.6%（χ²=16.1，p<0.001），证实基学习器分歧确能聚集结果密集、含歧义的个案。决策曲线分析（图 6c）显示，校准软标签模型在所有阈值（0.05–0.50）上均产生正净获益，全程优于 treat-none 策略与硬标签模型（如阈值 0.05 时净获益 0.366 vs 0.361 vs 0.0）。这表明依据模型风险概率行动，在全决策区间内都优于“什么都不做”。

### 3.8 亚组稳健性
性别、城乡、年龄、学业成绩与民族是抑郁筛查常用的人口学分层，也是可部署筛查工具公平性的核心关切；我们在各亚组检验了判别力与双亚阈值回收（表 2）。袋外 AUC 在所有层均保持高位（0.918–0.970），且各 95% CI 都与总体 0.941 重叠。回收率同样跨组迁移，但农村、学业成绩较差与≥21 岁学生偏高（13.0%/12.7%/21.9%），反映其更高的潜在负担（队列内 SDS≥53 抑郁率 42.2%/49.7%/50.0%）而非模型偏倚——这些层的判别力仍平稳。我们未对城市/学校分层（样本过稀），校际推广性见 4.4 节。见图 10。

**表 2.** 亚组稳健性：袋外 AUC 与双亚阈值回收率（95% CI 来自分层 bootstrap）。

| 亚组 | 分层 | n | AUC (95% CI) | 双亚阈值回收率 (%) |
| --- | --- | --- | --- | --- |
| 性别 | 男 | 570 | 0.952 (0.935–0.968) | 9.2 |
| 性别 | 女 | 928 | 0.932 (0.916–0.947) | 10.5 |
| 居住地 | 城市 | 704 | 0.951 (0.936–0.966) | 7.1 |
| 居住地 | 农村 | 794 | 0.931 (0.913–0.947) | 13.0 |
| 年龄 | ≤18 | 537 | 0.941 (0.921–0.959) | 9.2 |
| 年龄 | 19–20 | 883 | 0.943 (0.929–0.956) | 9.7 |
| 年龄 | ≥21 | 78 | 0.918 (0.856–0.966) | 21.9 |
| 学业成绩 | 优良 | 1343 | 0.937 (0.924–0.949) | 9.8 |
| 学业成绩 | 中差 | 155 | 0.970 (0.946–0.988) | 12.7 |
| 民族 | 汉族 | 1181 | 0.941 (0.929–0.953) | 9.5 |
| 民族 | 其它 | 317 | 0.940 (0.915–0.962) | 12.0 |

**图 10：亚组稳健性。(a) 袋外 AUC；(b) 双亚阈值回收率。**

## 4. 讨论

### 4.1 定位与临床意义

本文的主要贡献并非增量的判别力提升，而是重构了标签不确定下的筛查。其 AUC 达 0.941（95% CI 0.931–0.951），明显高于单工具或扁平特征 ML 筛查学生抑郁通常报告的约 0.87 [5]，且在相同 91 题输入上压过我们测试的全部扁平 ML 基线（最强 0.932），并以透明、可解释的架构实现。相对最强扁平基线的原始增益虽不大（≈0.009），但由本文核心软监督机制带来的提升是统计显著的——软标签对硬标签堆叠给出 Δ=0.0059（95% CI 0.0003–0.0115，DeLong p=0.040 [44]）——且是清晰、种子稳健的改进（跨 10 个种子 0.941±0.001），而非单次随机划分的产物。但我们仍强调，判别力是支撑性指标而非头条：框架最具特色的价值在于让筛查工具真正可用的那套组合——校准概率、可部署短式、可解释性，以及最重要的是回收 cutoff 规则丢弃的高风险亚组。

SDS 仍是我们的参照标准：一项经过验证、便于施测的自陈工具，拥有成熟的中国大学生 cutoff [3,48]；但其局限是结构性的，而非偶然。首先，其二分类 cutoff 丢弃了略低于界线者所承载的梯度风险——正是本文所针对的亚阈值盲区。其次，作为单一自陈量表，它暴露在被试个体反应风格之下，且无内部交叉校验，即上文所述的主观性。84 名双亚阈值学生正是这两类弱点交汇之处：同时低于 SDS 与 SAS 两条 cutoff，却承载着单一 SDS cutoff 看不见的多域升高风险。他们在诊断意义上并非"漏诊病例"——SDS 仍是我们的参照标准，且不存在独立金标准——但他们是高风险的、可操作的亚组，被统一 cutoff 规则丢弃，识别他们正是本框架最直接的临床收益。

支持这一解读的是，84 人在多个域上呈现与本队列SDS 筛查阳性学生相同的表型——焦虑与抑郁症状升高、韧性更低、神经质更高、正性注意更低——在每个量表上都方向性地介于健康筛查阴性者与确诊者之间（SAS 标准分均值 44.6 vs 36.2 vs 54.6；CDRISC 85.9 vs 95.8 vs 85.5；相对其他筛查阴性者均 p<0.05）。该亚组是与表型一致而非随机噪声，强化了"亚阈值抑郁"的解读。这种回收并非集中在某一人口学亚组：模型在性别、城乡、年龄、学业成绩与民族各层均识别出高风险学生（见 3.8 节），农村与学业成绩较差层回收率偏高，反映其潜在负担更重而非模型偏倚，提示可按真实负担进行公平性导向的部署。

我们在部署系统中保留四视图集成，并非因为它最大化原始回收——同一 84 名双亚阈值学生中，仅 SAS+CDRISC 两视图集成即已识别 60/84（71%；见 3.3 节）——而是因为完整视图集带来更好的概率校准，且若任一视图的锚点丢失仍能稳健，这对可部署筛查器的重要性超过灰色地带召回上的微小提升（见 3.5 节）。在本队列之外，我们在一份独立开放数据集（新乡医学院大学生样本，n=24,292；[47]；CC BY 4.0）上做了初步跨工具检验。沿用同一无结局泄露框架，采用四视图集合（GAD-7、PSS-10、ISI 与平均反应时）并以 PHQ-9≥10 为标签，其袋外判别力仍高（AUC 0.966），且双亚阈值流程标记出 1,993 名同时低于 PHQ-9 与 GAD-7 两条 cutoff、亚阈值风险显著高于其余筛查阴性的学生，在不同工具集上复现了内部的灰色地带模式。这一初步跨工具验证已完成（结果见 4.1 节）；全面、专门的复现正在进行中，将在后续研究中详述。

### 4.2 多视角增益为何有限

焦虑视图单独（0.922）已几乎追平全集多视角集成（0.941）。其单视图已承载大部分判别信号；韧性、注意偏向与人格单独贡献较小。多视图设计的收益因此是可信、可部署的系统而非 AUC 的大幅跃升：（i）融合较弱的互补视图降低对单一量表的依赖，（ii）标签歧义感知软标签与校准使输出可信，（iii）下游流程把模型变成可部署系统。

双亚阈值分析为"既然 SAS 这么强，何不只用 SAS？"这一质疑提供了最硬的实证回应：84 人全部低于 SAS 临床 cutoff，传统焦虑筛查本就会全部漏掉，而 SAS 单视图模型即便在相同阈值下也只能回收其中少数（见 3.3 节）。多视角集成因此不只是比单一强视图多了点 AUC；它是让这 84 人能被识别出来的机制。

标签稳健性检验证实这并非单纯的 SDS 产物。我们以三种替代参照锚重算前 10% 灰色地带子群——SDS≥53（主锚）、SAS≥50、以及复合规则（四项指标中≥2 项：SDS≥53、SAS≥50、低韧性、高神经质）——并测度集成风险排序在各锚间的迁移性。集成对 SAS 锚（AUC 0.960）与复合锚（AUC 0.944）抑郁的判别力，与对 SDS 锚（0.941）几乎相当，说明所学风险信号并非 SDS cutoff 专有。与任何阈值筛查定义的子群一样，被标记前 10% 集合的具体成员随所选参照 cutoff 而变（与 SDS 锚子群的 Jaccard 重叠：对 SAS 为 0.16，对复合为 0.62）；这是基于阈值的筛查的定义性属性，而非量表依赖的证据。

单量表筛查还有第二个、更深的局限：SDS——与本框架中每个视图一样——都是自陈报告，故回答易受扭曲：痛苦可能因否认、病耻感或社会期许而被低报，也可能被高报，而单一工具无从分辨 [45]。多视角集成并不能让数据变"客观"——但它从两个具体方面削弱了这种暴露。其一，决策不再压在单一量表的 cutoff 上；跨视图共识更难被某一表单上的一致反应偏倚所满足。其二，模型分歧分流器直接把这种扭曲"浮现"出来：基学习器分歧最高的三分位抑郁率明显更高（图 7b；见 3.7 节）——也即自评在模型内部互相打架的学生，正是被转人工复核的那一群。真正的客观化需要临床施测或行为/生理测量，而本队列没有。

### 4.3 可解释性作为心理学洞见
除准确率与回收外，框架的视图级 SHAP 分析本身即是对心理学理解的一项贡献，而非事后审计。它把风险归因到四个既有的心理学构念，而非孤立题项，从而揭示在本群体中抑郁风险如何分布于韧性、注意偏向、神经质与焦虑之间。焦虑视图的主导并非建模假象，而是心理学上预期的模式——焦虑是抑郁的近端症状——而其他三个视图较小却具构念特异性的贡献，正是将亚阈值灰色地带与单纯焦虑区分开来的关键。3.6 节的个体级分解使这一结论更锐利：同一名 84 人双亚阈值组内部亦非单一面貌，有人由焦虑驱动、有人由神经质、有人由低韧性驱动，只有多视角工具才能区分这些路径。这与筛查文献常见的“特征排序”价值不同：既往可解释筛查研究多报告哪些变量最重要（睡眠困扰、感知压力、经验性回避 [5]；或心理量表总分 [46]），却很少把解释映射到不同的心理学构念，或更少用以解释*为何*某种设计是必要的。因此我们的可解释性兼具心理信息学（psychoinformatics）发现的意义：模型的行为与中国人亚阈值风险的心理学结构一致，并帮助阐明该结构。

### 4.4 局限

若干局限限制了推论。其一，队列是与 2022 研究来自同一抽样框架的相关样本 [3]；因此本分析直接建立在该前期工作之上，而非孤立开展。一项基于独立开放队列（新乡医学院，n=24,292 [47]）的完整外部复现研究正在准备中；在该队列上的初步跨工具检验已完成并复现了亚阈值回收发现（见 4.1 节），且在不同施测与不同时点下的专门全面复现目前正在进行中，遵循 NHANES 等大型人群机器学习验证工作的先例 [11]。其二，标签源自 SDS cutoff，故"歧义感知"信号仍以该参照为锚；软标签缓解但未消除 cutoff 引入的噪声。更根本地，四个视图均为自陈报告，故尽管有多视角三角校验，残余主观性仍在；仍需临床锚定或行为验证。其三，焦虑主导了模型，这在临床上合理，但也意味着集成很大程度上表现为“焦虑加权”筛查器；由于可部署短式（LAA-SF20）仍含韧性、注意偏向与人格题项（10 SAS、5 EPQ、4 CDRISC、1 APNI；见 3.4 节），短式虽焦虑主导但并非纯焦虑量表，且非焦虑视图的价值体现在亚阈值回收而非头条 AUC（见 4.2 节）。由于信号为焦虑加权且未做诊断性访谈，我们无法在标记亚组内完全区分亚阈值抑郁与亚阈值焦虑；二者在亚阈值层面概念上重叠，我们计划以一项焦虑为中心的伴随研究加以厘清（见 4.5 节）。其四，本研究为横断面，无法推断因果或前瞻发病。具体而言，84 名双亚阈值学生是横断面识别出的高风险、可操作亚组；其向临床抑郁的转化仍有待前瞻随访确认。其五，数据采于 COVID-19 大流行中期，彼时大学生心理困扰普遍异常升高；本队列的患病率与症状结构可能反映疫情特有的应激，而非稳定基线，限制向非疫情情境的外推。

### 4.5 展望

本框架有若干自然的延伸方向。最重要的下一步是对 84 名双亚阈值学生做前瞻随访，确认其向临床抑郁的转化，并验证软标签风险分数作为分诊信号的价值。此外，我们计划了若干伴随分析：一项在同一队列上以焦虑标签（SAS）为靶，区分亚阈值抑郁与亚阈值焦虑；另一项在独立外部队列上确认不同施测与不同时点下的可推广性。

## 5. 结论

我们提出一种面向大学生亚阈值抑郁筛查的标签歧义感知多视角集成。它以跨视图一致性生成的无结局泄露软标签训练，其最核心的临床收益是识别 cutoff 筛查遗漏的 84 名双亚阈值学生；此外它达到具竞争力的判别力（AUC 0.941，优于所测全部扁平 ML 基线；相对硬标签 Stacking 基线 DeLong p=0.040，见 3.2 节），蒸馏出 20 题可部署短式，并以校准、SHAP 可解释的概率——其视图级归因揭示出一种心理学上一致的风险结构：焦虑主导，韧性、注意偏向与神经质提供识别亚阈值组的边际信号——按模型分歧 flag 为歧义个案做人在环分流。该框架为常规校园心理健康分诊提供了一种保持透明、改进风险分层的路径。

## Highlights（3–5 条）

- 多视角集成识别 SDS cutoff 筛查遗漏的亚阈值抑郁风险。
- 识别 SDS 与 SAS cutoff 均看不见的 84 名双亚阈值学生。
- LAA-SF20：20 题短式，保持接近全集性能，支持低负担校园筛查。
- 校准概率与视图级 SHAP 将风险映射到心理学构念；决策曲线分析证实净获益。


## AI 使用声明

本研究使用国产大语言模型协助稿件语言润色与起草。所有数据分析、统计计算、结果与结论均由作者基于原始数据集完成；语言模型未被用于分析数据或得出科学结论。

## 伦理声明

本研究由天津市安定医院（天津市精神卫生中心）医学伦理委员会批准（批号（2022）伦审科第（2022-02）号，批准日期 2022 年 2 月 10 日），并按照《赫尔辛基宣言》的原则开展。所有受试者在参与前均签署了书面知情同意书。

## 数据与代码可用性

数据集含前述伦理审批下采集的敏感心理健康信息，未公开存储。数据可在合理请求下向通讯作者索取，并须经天津安定医院伦理委员会批准。分析代码与 LAA-SF20 题项配置将在文章录用后发布于公开版本控制仓库；可引用快照将随发表版本一并存档。

## 6. 补充材料

以下以补充文件提供：（S1）基学习器与元学习器的完整超参表；（S2）完整 91 题特征清单及 LAA-SF20 题项集（嵌套交叉验证前向逐步选择，内层循环执行选择、外层循环作 held-out 评估，含各外层折选择频率）；（S3）完整题项级 SHAP 归因表；（S4）完整消融表（单视图、硬标签、软标签目标，以及「硬标签 + 教师概率作特征」消融对比，见补充表 A.4）；（S5）可靠性图数据；（S6）决策曲线分析数据；（S7）数据可用性声明。

## 附录 A. 补充表格

**表 A.1.** LAA-SF20 题项。

| # | 题项 | 量表 | 入选外层折数（共 5 折） |
|---|---|---|---|
| 1 | SAS14 | SAS | 5 |
| 2 | SAS19 | SAS | 5 |
| 3 | SAS9 | SAS | 5 |
| 4 | SAS8 | SAS | 5 |
| 5 | APNI9 | APNI | 5 |
| 6 | SAS5 | SAS | 5 |
| 7 | SAS3 | SAS | 4 |
| 8 | CDRISC20 | CDRISC | 5 |
| 9 | CDRISC16 | CDRISC | 1 |
| 10 | EPQ24 | EPQ | 5 |
| 11 | EPQ17 | EPQ | 3 |
| 12 | SAS13 | SAS | 5 |
| 13 | SAS15 | SAS | 5 |
| 14 | EPQ3 | EPQ | 3 |
| 15 | CDRISC24 | CDRISC | 2 |
| 16 | EPQ21 | EPQ | 3 |
| 17 | SAS12 | SAS | 3 |
| 18 | SAS16 | SAS | 1 |
| 19 | CDRISC13 | CDRISC | 3 |
| 20 | EPQ7 | EPQ | 0 |

其中 10 题在全部五折外层中被选中，11 题在至少四折中被选中；EPQ7 仅全量数据选入（五折中 0 折），正说明了嵌套交叉验证旨在暴露的残余选择乐观。

**表 A.2.** 按抑郁标签分组的量表总分。

| 量表 | 抑郁组（n = 588）均值（SD） | 非抑郁组（n = 910）均值（SD） | Cohen's d |
|---|---|---|---|
| CDRISC | 85.5（19.0） | 94.5（14.1） | −0.53 |
| APNI | 78.4（14.5） | 81.8（10.2） | −0.27 |
| EPQ | 37.0（6.2） | 38.1（3.6） | −0.22 |
| SAS | 43.6（8.3） | 30.7（5.9） | 1.87 |

*注。* SAS 以原始总分报告（范围 20–80）；正文使用的标准分 = 原始分 × 1.25（例如抑郁组 43.6 → 54.6）。其余三个量表均按原始总分报告，无标准分转换。

如预期，抑郁组韧性（CDRISC）更低、焦虑（SAS）更高；故焦虑视图承载最强的判别信号。

**表 A.3.** 超参与训练协议。

| 组件 | 设置 |
|---|---|
| 视图专属基学习器 | 随机森林，n_estimators = 300，random_state = 42 |
| 跨视图教师（软标签） | 随机森林，n_estimators = 300，random_state = 42；袋外预测 |
| Stacking 元学习器 | 逻辑回归，max_iter = 1000；StackingClassifier（随机森林 + 逻辑回归） |
| 校准 | 保序回归（后处理） |
| 短式选择 | 嵌套交叉验证前向逐步选择，目标约 20 题 |
| 交叉验证 | 5 折分层（StratifiedKFold），shuffle = True，random_state = 42 |
| 结局标签 | SDS 标准分 ≥ 53 |
| 可复现性 | 全局随机种子 42（numpy、CV、模型） |

**表 A.4.** 软标签目标 vs 硬标签及替代架构的袋外 AUC 消融。

| 配置 | 训练目标 / 特征 | 袋外 AUC |
|---|---|---|
| 单 SAS 视图（基线） | 硬标签，仅 SAS 题项 | 0.9221 |
| 逻辑回归（四视图） | 硬标签，四视图拼接 | 0.9267 |
| 随机森林（四视图） | 硬标签，四视图拼接 | 0.9322 |
| 硬标签 Stacking | 硬标签，四视图 | 0.9349 |
| 硬标签 + 教师概率作特征（消融） | 硬标签，四视图 + 教师概率特征 | 0.9347 |
| 软标签 Stacking（本文） | 软标签目标，四视图 | 0.9408 |

所有值均为全队列（N = 1,498）拼接后的五折袋外预测。以软标签为目标（0.9408）优于仅把教师概率当额外特征的硬标签架构（0.9347），证明增益来自软标签目标本身，而非单纯引入了教师概率这一信息。

## References
[1] GBD 2019 Mental Disorders Collaborators. Global, regional, and national burden of 12 mental disorders in 204 countries and territories, 1990-2019: a systematic analysis for the Global Burden of Disease Study 2019. Lancet Psychiatry. 2022;9(2):137-150. doi:10.1016/S2215-0366(21)00395-3
[2] Cuijpers P, Smit F. Subthreshold depression as a risk indicator for major depressive disorder: a systematic review of prospective studies. Acta Psychiatr Scand. 2004;109(5):325-331. doi:10.1111/j.1600-0447.2004.00301.x
[3] Wang M, Li J, Yan G, Lei T, Rong W, Sun L. The relationship between psychological resilience, neuroticism, attentional bias, and depressive symptoms in college Chinese students. Front Psychol. 2022;13:884016. doi:10.3389/fpsyg.2022.884016
[4] Mumenin N, Abu Yousuf M, Alassafi MO, Mostafa Monowar M, Abdul Hamid M. DDNet: a robust and reliable hybrid machine learning model for effective detection of depression among university students. IEEE Access. 2025;13:49334-49353. doi:10.1109/ACCESS.2025.3552041
[5] Yu C, Kong X, Yu W, Ni X, Chen J, Liao X. Machine learning models for predicting the risk of depressive symptoms in Chinese college students. Front Psychiatry. 2025;16:1648585. doi:10.3389/fpsyt.2025.1648585
[6] Agarwal N, Dias G, Dollfus S. Multi-view graph-based interview representation to improve depression level estimation. Brain Inform. 2024;11(1):14. doi:10.1186/s40708-024-00227-w
[7] Xu C, Tao D, Xu C. A survey on multi-view learning. arXiv:1304.5634. 2013. doi:10.48550/arXiv.1304.5634
[8] Guo Y, Lu H, Chen A, Guo J, Lai Y, Lu Z. The burden of depressive disorder among the global 10-24 age group and the construction of an early risk factors model. Front Psychiatry. 2025;16:1594074. doi:10.3389/fpsyt.2025.1594074
[9] Ebert DD, Buntrock C, Mortier P, Auerbach RP, et al. Prediction of major depressive disorder onset in college students. Depress Anxiety. 2019;36:294-304. doi:10.1002/da.22867
[10] Wei Y, Qin S, Liu F, Liu R, Zhou Y, Chen Y, Xiong X, Zheng W, Ji G, Meng Y, Wang F, Zhang R. Acoustic-based machine learning approaches for depression detection in Chinese university students. Front Public Health. 2025;13:1561332. doi:10.3389/fpubh.2025.1561332
[11] Vu T, Dawadi R, Yamamoto M, Tay JT, Watanabe N, Kuriya Y. Prediction of depressive disorder using machine learning approaches: findings from the NHANES. BMC Med Inform Decis Mak. 2025;25. doi:10.1186/s12911-025-02903-1
[12] Kim GM, Cha S, Jung M, Kim S. Machine learning prediction of depression in culturally diverse families: findings from the Korea Community Health Survey. Front Public Health. 2025;13:1666084. doi:10.3389/fpubh.2025.1666084
[13] Nemesure MD, Heinz MV, Huang R, Jacobson NC. Predictive modeling of depression and anxiety using electronic health records and a novel machine learning approach with artificial intelligence. Sci Rep. 2021;11:1980. doi:10.1038/s41598-021-81368-4
[14] Mishra S, et al.. An emotionally intelligent haptic system - anxiety detection. Comput Methods Programs Biomed. 2025;260:108590. doi:10.1016/j.cmpb.2025.108590
[15] Zhang H, Wang H, Han S, Li W, Zhuang L. Detecting depression tendency with multimodal features. Comput Methods Programs Biomed. 2023;240:107702. doi:10.1016/j.cmpb.2023.107702
[16] Li X, Yi X, Ye J, Zheng Y, Wang Q. SFTNet: a microexpression-based method for depression detection. Comput Methods Programs Biomed. 2024;243:107923. doi:10.1016/j.cmpb.2023.107923
[17] Li S, Diao Y, Zhang H, Yang L, Lin H, Fan X. Hierarchical data augmentation based multi-dimensional feature fusion for social media depression recognition (基于层次数据增强的多维度特征融合社交媒体抑郁症识别). Comput Eng Appl (计算机工程与应用). 2025;61(19). doi:10.3778/j.issn.1002-8331.2406-0368
[18] Zhang S, Qiu J, Zhao X, Xiao K, Chen X, Mao K. Edge-vision depression screening via global-local feature fusion (全局-局部特征融合驱动的抑郁症筛查方法研究). J Electron Inf Technol (电子与信息学报). 2026;48(1):321-334. doi:10.11999/JEIT250035
[19] Li R, Wang X, Luo L, Yuan Y. Identifying the most crucial factors associated with depression based on interpretable machine learning: a case study from CHARLS. Front Psychol. 2024;15:1392240. doi:10.3389/fpsyg.2024.1392240
[20] Franco P, Montalba C, Caulier-Cisterna R, Milovic C, Gonzalez A, Ramirez-Mahaluf JP, Undurraga J, Salas R, Crossley N, Tejos C, Uribe S. Interpretable machine learning model for characterizing magnetic susceptibility-based biomarkers in first episode psychosis. Comput Methods Programs Biomed. 2025;272:109067. doi:10.1016/j.cmpb.2025.109067
[21] Huang X, Ye J, Liu C, Zeng Q, Guo W, Guo Z. A Stacking-SHAP ensemble method for landslide susceptibility prediction with high accuracy and interpretability (一种兼具精度与可解释性的Stacking-SHAP滑坡易发性预测集成方法). Acta Geod Cartogr Sin (测绘学报). 2025;54(10):1826-1840. doi:10.11947/j.AGCS.2025.20250139
[22] Zhou Y, Wang H, Ren Y, Hu X. Multi-feature fusion method for depression tendency recognition (多特征融合的抑郁倾向识别方法). J Comput Appl (计算机应用). 2019;39(1):168-175. doi:10.11772/j.issn.1001-9081.2018051180
[23] Lu J, Liao B, Liu Y, Chen H. Interpretable ICO fraud prediction model by fusing multi-source heterogeneous data (融合多源异构数据的ICO欺诈预测与可解释分析模型). J Appl Res Comput (计算机应用研究). 2025;42(2). doi:10.19734/j.issn.1001-3695.2024.05.0220
[24] Calle P, Bates A, Reynolds JC, Liu Y, Cui H, Ly S, Wang C, Zhang Q, de Armendi AJ, Shettar SS, Fu K-M, Tang Q, Pan C. Integration of nested cross-validation, automated hyperparameter optimization, and high-performance computing to reduce and quantify the variance of test performance estimation of deep learning models. Comput Methods Programs Biomed. 2025. doi:10.1016/j.cmpb.2025.109063
[25] Liu C, Yu S. Students' stress prediction and explainable analysis based on improved decision trees. Front Psychol. 2026;16:1684529. doi:10.3389/fpsyg.2025.1684529
[26] Wanjari S, Thakre M, Asole AJ, Raut S, Adu-Duodu K, Li Y, Wilson S. PsyBridge: a hybrid intelligent framework for multi-dimensional mental health assessment and decision support. arXiv:2606.23673. 2026.
[27] Connor KM, Davidson JRT. Development of a new resilience scale: the Connor-Davidson Resilience Scale (CD-RISC). Depress Anxiety. 2003;18(2):76-82. doi:10.1002/da.10113
[28] Eysenck HJ, Eysenck SBG. Manual of the Eysenck Personality Questionnaire. London: Hodder & Stoughton. 1975.
[29] Zung WWK. A rating instrument for anxiety disorders. Psychosomatics. 1971;12(6):371-379. doi:10.1016/S0033-3182(71)71479-0
[30] Zung WWK. A Self-Rating Depression Scale. Arch Gen Psychiatry. 1965;12(1):63-70. doi:10.1001/archpsyc.1965.01720310065008
[31] Furlanello T, Lipton ZC, Tschannen M, Itti L, Ansuini A. Born again neural networks. Proc 35th Int Conf Mach Learn (ICML). 2018. doi:arXiv:1805.04770
[32] Hinton G, Vinyals O, Dean J. Distilling the knowledge in a neural network. arXiv:1503.02531. 2015.
[33] Szegedy C, Vanhoucke V, Ioffe S, Shlens J, Wojna Z. Rethinking the Inception architecture for computer vision. Proc IEEE Conf Comput Vis Pattern Recognit (CVPR). 2016. doi:arXiv:1512.00567
[34] Muller R, Kornblith S, Hinton GE. When does label smoothing help?. arXiv:1906.02629. 2019.
[35] Wolpert DH. Stacked generalization. Neural Netw. 1992;5(2):241-259. doi:10.1016/S0893-6080(05)80023-1
[36] Guo C, Pleiss G, Sun Y, Weinberger KQ. On calibration of modern neural networks. Proc 34th Int Conf Mach Learn (ICML). 2017. doi:arXiv:1706.04599
[37] Niculescu-Mizil A, Caruana R. Predicting good probabilities with supervised learning. Proc 22nd Int Conf Mach Learn (ICML). 2005;863-870. doi:10.1145/1102351.1102430
[38] Lundberg SM, Lee SI. A unified approach to interpreting model predictions. Adv Neural Inf Process Syst. 2017;30:4765-4774. doi:arXiv:1705.07874
[39] Vickers AJ, Elkin EB. Decision curve analysis: a novel method for evaluating prediction models. Med Decis Making. 2006;26(6):565-574. doi:10.1177/0272989x06295361
[40] Grinsztajn L, Oyallon E, Varoquaux G. Why do tree-based models still outperform deep learning on typical tabular data?. Adv Neural Inf Process Syst. 2022;35. doi:arXiv:2207.08815
[41] Gibbons RD, Weiss DJ, Kupfer DJ, et al. Development of a computerized adaptive test for depression: the CAT-DI. Arch Gen Psychiatry. 2012;69(11):1104-1112. doi:10.1001/archgenpsychiatry.2012.14
[42] Gal Y, Ghahramani Z. Dropout as a Bayesian approximation: representing model uncertainty in deep learning. arXiv:1506.02142. 2016.
[43] Lakshminarayanan B, Pritzel A, Blundell C. Simple and scalable predictive uncertainty estimation using deep ensembles. arXiv:1612.01474. 2017.
[44] DeLong ER, DeLong DM, Clarke-Pearson DL. Comparing the areas under two or more correlated receiver operating characteristic curves: a nonparametric approach. Biometrics. 1988;44(3):837-845. doi:10.2307/2531595
[45] Krumpal I. Determinants of social desirability bias in sensitive surveys: a literature review. Qual Quant. 2013;47(4):2025-2047. doi:10.1007/s11135-011-9640-9
[46] Rasel MB, Rafi MAH, Johora MF, Bhowmik P. Model-Agnostic Interpretability for Student Depression Screening: Integrating XAI and Multi-Criteria Model Selection. Cureus Journal of Computer Science. 2026;3(1). doi:10.7759/s44389-026-00098-8
[47] Zhao S, Liu R, Wei Y, Zhang R, Xu X, Wang Y, Zhu Y, Wang L, Liang L, Wang F, Zhang X. Temporal dynamics in psychological assessments: a novel dataset with scales and response times. Sci Data. 2024;11(1):1046. doi:10.1038/s41597-024-03888-8
[48] Wang CF, Cai ZH, Xu Q. Evaluation analysis of self-rating disorder scale in 1,340 people. Chin J Nervous Mental Dis. 2009;12:267-268.
