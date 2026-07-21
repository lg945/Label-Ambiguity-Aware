# 魔鬼审稿人（DA）意见处理 — 直接改 vs 需讨论

**稿件版本**：P1_en.md / P1_zh.md，2026-07-19 晚间定稿（含 §4.5 COVID 限制、cutoff 引用、公式 display-block）。
**处理原则（用户指令）**：纯措辞、一句话能解决的直接改，且刻意不叠防御句；不是改词就能提升的，只分析、给方案、留用户定夺。伦理函与母语润色按约定投稿前再做，本轮回退不碰。

---

## 一、已直接改的（纯措辞，一句话能解决）

### 1. DA#4（MINOR）`zero-leakage` → `no outcome leakage`
全稿统一替换（EN 4 处 + ZH 4 处，含此前漏改的 §5 "Trained on zero-leakage soft labels" 与 ZH §5 "零泄露软标签"）。
理由：DA 指出 "zero-leakage design" 把"样本级不泄露结局标签"夸成了架构级保证；"no outcome leakage" 精确且不夸大。
注：§2.3 原句 "对抑郁结局零泄露（SDS 题项被排除出特征）" 是**精确真命题**，保留。

### 2. DA-CRITICAL 的 (b) 选项：reframe as "model-flagged tier" not "recovered overlooked cases"
全稿所有 claim 语言把 `recovered / recovering / recovers`（回收）一致改为 `flagged / identified`（标记 / 识别）。共 EN 约 14 处、ZH 约 13 处，含此前漏改的 Abstract Results、§3.3、§4.3 外部"recovered 1,993"、§4.4、§5 等。
**防御过当防控**：只换动词，不叠 "we merely / we do not claim" 之类 hedge；§4.3 已有的"非诊断意义上的漏诊病例、无独立金标准"诚实句保留、不追加。
方法/指标名 "subthreshold-recovery procedure / 亚阈值回收 / 回收率（Fig 8B y 轴）" 作为术语保留（指"筛查阴性池中被本流程标记的比例"，非"找回病人"）。

---

## 二、我们可合理不接受 / 已满足的（不改动）

- **DA#3（MAJOR）软标签增益"even supporting is generous"**：**不接受该弱化**。当前全文统一 "supporting, not headline" 措辞，R1 方法学审稿人已接受为充分；再弱化成"indistinguishable"反而偏离我们"校准+短式+可解释"的整体定位，且 §4.5 已写明"real but small"。保持现状。
- **DA#5（MINOR）外部"replication"跨构念**：**已满足**。§4.3 现写 "preliminary cross-instrument corroboration… uses different scales and label… full external-replication study in preparation"，未读作验证。不改。

---

## 三、需讨论的（不是改词能提升 → 分析 + 方案）

### A. 构造循环性（DA-CRITICAL，结构性部分）
**问题**：84 人由模型自身 top-decile 风险定义，再"验证"其多域升高，有同义反复之嫌；措辞已改"flag"，但**结构性质疑未因改词消失**。
**数据调查结论（已实查 `data/梦美.xlsx`）**：数据集除 Q1–Q11 人口学 + 反应时外，**只有 5 套量表**（CDRISC/APNI/EPQ/SAS/SDS）及其总分/子维度。**没有任何独立于 4 视图、也未进 SDS 的"外部困扰/求助/睡眠/健康"变量**。
→ 因此 DA 方案 (a)「用未参与训练的外部指标做独立锚点」**本数据不可行**，排除。

**可选方案（供讨论）**：
- **(b) 仅措辞 + 诚实声明（推荐，零新实验）**：措辞已改"flag"；保留 §4.3 "无独立金标准"、§4.5 "转化待前瞻随访确认"；可把 §4.6 Outlook 里"前瞻验证"明确写成 *required next step*。对方法学/筛查类论文，标记一个"无金标准、需前瞻确认"的模型高风险层是常态且可辩护的。
- **(c) 未来补数据**：若有后续随访/临床访谈数据，做独立锚点验证（P3 或新课题），不在 P1 范围。

**我的建议**：走 (b)。不虚构锚点，靠诚实声明 + 把前瞻验证提升为明确 next step 来中和循环性质疑。这是最稳、最不虚的路线。

### B. 多视角必要性证据不足（DA-MAJOR）
**问题**：SAS 单视图 AUC 0.922，全集成 0.941（Δ0.019）；84 人低于 SAS cutoff，SAS-only 仅回收 56%。但"多视角必要"只和 vanilla SAS 比，未和**更强的两视图（SAS+EPQ）或调优单焦虑模型**比；可能 SAS+EPQ 就覆盖大部分。
**方案（供讨论）**：
- **跑 SAS+EPQ 两视图集成消融**：我们已有 4 视图，组合 SAS+EPQ 是几分钟的事。报其 AUC 与回收率（预期介于 SAS-only 与四视图之间）。
- 据结果调整 claim：若 SAS+EPQ 回收 ~60–65%，则把"多视角集成而非单一焦虑量表"软化为"不止单一焦虑量表；SAS+EPQ 已覆盖大部分，四视图额外捞回韧性/注意边际个案"。这样反而更诚实、更经得起打。
- **我的建议**：跑这个消融（低成本、高诚信回报），并把 claim 按真实数字收口。是否现在跑，等你拍板。

### C. 亚阈值焦虑 vs 抑郁 竞争解释（DA 忽略项）
**问题**：焦虑视图 SHAP 主导，84 人可能本质是"高特质焦虑"而非"亚阈值抑郁"；我们称其为"亚阈值抑郁"可能过窄。
**方案（供讨论）**：
- 在 §4.4 加一段：承认 SHAP 模式与"84 人为高特质焦虑、非始发抑郁"一致；因此将本流程解释为"浮现 cutoff 之下的多域痛苦/多域升高"，而非特指"亚阈值抑郁"。
- **我的建议**：加这段（便宜、提升诚实、直接回应 DA 忽略项）。措辞上把 "subthreshold depression risk" 在讨论里适度泛化为 "multi-domain distress below cutoff"，但不改标题（标题仍聚焦抑郁筛查这一应用目标）。

---

## 四、待用户决策
1. **A 循环性**：接受 (b) 路线（措辞已改 + 明确前瞻验证为 next step）？还是想更强处理？
2. **B 多视角消融**：现在跑 SAS+EPQ 两视图消融并收口 claim？还是先作为局限声明、留 P3？
3. **C 焦虑竞争解释**：同意在 §4.4 加那段泛化讨论？

> 注：以上 B/C 若执行会改结果数字与正文，故先讨论不擅自改。A 的 (b) 仅涉及 Outlook 一句强化，若你认可我可顺手做。
