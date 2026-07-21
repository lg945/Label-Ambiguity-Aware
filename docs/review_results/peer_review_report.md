# P1 模拟同行评审报告（Simulated Peer Review — CMPB）

- **日期**：2026-07-19
- **方法**：调用 `peer-review` skill，按**临床 ML 方法学期刊审稿人**视角评审（目标刊 CMPB = *Computer Methods and Programs in Biomedicine*, Elsevier）。
- **论文**：A Label-Ambiguity-Aware Multi-View Ensemble Framework for Subthreshold Depression Screening in College Students（P1 英文稿）。

---

## Summary
一项方法扎实、表述诚实的医学生信方法学论文。核心卖点（回收被 cutoff 漏掉的亚阈值风险、而非追求 AUC 跃升）陈述克制；校准 / DCA / SHAP / 亚组稳健性 / 短式可部署性齐全；并主动披露了初步外部验证。主要问题集中在**一处引用诚信**与**一处外部映射措辞（已修）**，余为次要。

**推荐意见：Minor Revision**（[46] 引用经 2026-07-19 核验为真实文献、原"幻觉"误报已撤销；无诚信风险，故维持 Minor Revision）。

---

## Strengths
- **诚实定位**：明确 "recovery 而非 AUC 是 headline"，DeLong p = 0.040 仅作支撑，避免过度宣称。
- **方法透明**：5 折分层 CV、嵌套 CV 选短式、isotonic 校准、DCA、SHAP、OOF 自蒸馏软标签，均可复现。
- **初步外部验证**（N = 24,292）已做，并审慎表述为 "preliminary cross-instrument corroboration"，正面回应泛化性质疑。
- **亚组稳健性**（性别 / 城乡 / 年龄 / 学业 / 民族）显示无系统性偏倚。

---

## Major Comments

**MC1（引用诚信，已解决）**：文献 [46] 原被误判为幻觉引用；经 2026-07-19 WebFetch 抓取 Cureus 官方页面（article 15939）核验，DOI `10.7759/s44389-026-00098-8`、刊名 *Cureus J Comput Sci*、卷 3、文章号 `es44389-026-00098-8` 全部真实一致（*Cureus Journal of Computer Science* 是 Cureus 家族独立子刊，前缀本即 `10.7759/s...`）。**无需替换，引用诚信无虞**。

**MC2（方法澄清）**：请明确 "zero-leakage" 的边界——审稿人可能担心 stacking 复用四视图造成信息泄露。建议说明：zero-leakage 指不泄露 SDS 抑郁结局（SDS 题项已排除）；OOF 构造防止样本级泄露；四视图在教师与元学习器中均为有意复用（这正是多视图学习的核心）。

---

## Minor Comments
- m1：§4.3 跨工具映射措辞（已修，见诚信核查 F2）。
- m2："superset cohort of [3]" 可软化为 "related cohort from the same sampling frame"（见 F3）。
- m3：§3.8 农村 / 低学业 / 年长层的抑郁患病率（42.2% / 49.7% / 50.0%）建议注明为 SDS≥53 患病率、由本队列计算，便于复核。
- m4：Highlights 第 2 条略长，可微缩。
- m5：AI use statement 已合规，保留。

---

## Questions for Authors
- **Q1**：外部验证用 PHQ-9≥10 作标签、GAD-7 / PSS-10 / ISI / 反应时作视图，与内部电池（无睡眠 / 行为视图）并非 1:1 对应，请确认正文已如实说明其为"跨工具、部分对应"的复现（已修）。
- **Q2**：84 名双亚阈值个体是否计划做前瞻性随访以验证其"未来发病风险"？目前为横断面，结论限于"高风险可操作亚组"。
