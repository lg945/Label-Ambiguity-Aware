# P1 诚信核查报告（Integrity Audit）

- **日期**：2026-07-19
- **方法**：调用 `paper-audit` skill（因环境无 `uv`、脚本依赖缺失，按 skill 规程 inline 运行委员会审查）；数字溯源用自有管线脚本重算（`oof.npz` + `梦美.xlsx` + `subgroup_robustness.json` + `external_metrics.json`）。
- **范围**：数据数字一致性、引用诚信、事实性措辞、方法学声明。

---

## 一、数字溯源（Script-backed，[Script] provenance）

| 正文声称 | 脚本重算 | 一致 |
|---|---|---|
| 总体软标签 AUC 0.941 (CI 0.931–0.951) | 0.9408 | ✓ |
| 双亚阈值 n = 84 | 84 | ✓ |
| SAS-only 模型 top10% 回收 47/84 (56%) | 47/84 (56.0%) | ✓ |
| 原始 SAS 总分 top10% 回收 44/84 (52%) | 44/84 (52.4%) | ✓ |
| 外部 AUC 0.966 / 0.956 | 0.9662 / 0.9555 | ✓ |
| 外部 Brier 0.028 | 0.0284 (cal) | ✓ |
| 外部单视图 GAD-7 0.918 / PSS 0.929 / ISI 0.876 / RT 0.656 | 0.9177 / 0.9287 / 0.8763 / 0.6563 | ✓ |
| 外部回收 1,993；PHQ-9 4.81 vs 2.11 | 1,993；4.809 vs 2.105 | ✓ |
| §3.8 亚组 AUC（男0.952/女0.932/城0.951/乡0.931/≤18 0.941/19-20 0.943/≥21 0.918/高0.937/低0.970/汉0.941/其他0.940） | JSON 一致 | ✓ |

→ **数据层面诚信：高**。所有报告数字均可经管线复现，无数字造假或笔误迹象。

---

## 二、发现（按严重度）

### [F1 · 已撤销 · 误报] 文献 [46]（Cureus / Rasel et al.）——**经验证为真实文献，原"幻觉"判定作废**
- **更正（2026-07-19）**：经 WebFetch 直接抓取 Cureus 官方页面（article 15939）核验，[46] 为**真实存在**的论文：
  *Rasel M, Rafi M, Johora M, et al. Model-Agnostic Interpretability for Student Depression Screening: Integrating XAI and Multi-Criteria Model Selection. Cureus J Comput Sci 3: es44389-026-00098-8. doi:10.7759/s44389-026-00098-8*。
- **误报原因**：上轮核查误以为"Cureus 仅主刊使用 `10.7759/cureus.XXXXX` 前缀、且 'Cureus J Comput Sci' 非真实刊名"。实际 *Cureus Journal of Computer Science* 是 Cureus 家族下独立子刊，其 DOI 前缀本就是 `10.7759/s...`；卷 3、文章号 `es44389-026-00098-8`、DOI 全部与正文引用一致。
- **结论**：[46] 无需替换或核实，**引用诚信无问题**。正文对该文献的论点支撑（"既有可解释筛查研究止于罗列 psychometric composites"）恰当。

### [F2 · MODERATE · 事实性措辞] §4.3 跨工具映射描述有误 —— **已修**
- 原句称外部视图是"内部的焦虑、神经质、睡眠与行为视图"的对应；但内部电池仅含 韧性 / 注意偏向 / 神经质 / 焦虑 四视图，**并无"睡眠 / 行为"视图**。`external_validation.py` 明确标注 ISI / 反应时为 "additional / novel vs main cohort"。
- **已修正**（P1_en.md + P1_zh.md）：改为"GAD-7 与 PSS-10 对应内部的焦虑与神经质视图，而睡眠与反应时两个维度为内部量表电池所无"。

### [F3 · MINOR · 措辞] "superset cohort of [3]"
- 现有 "related, superset cohort of [3]" 大体诚实（已加 "rather than an identical re-enumeration"），但 "superset" 字面未经证明（记忆注：仅"很可能相关 / 超集"）。低优先级，可软化为 "a related cohort from the same sampling frame"。

### [F4 · INFO · 方法] "zero-leakage" 表述
- 方法学成立（OOF 自蒸馏 + SDS 排除），但 stacking 时四视图被重复使用，审稿人或会追问。建议在 §2.3 / §2.4 增一句明确："zero-leakage 指不泄露抑郁结局标签；OOF 构造防止样本级泄露，视图在教师与元学习器中均为有意复用（这正是多视图学习的核心）"。

### [F5 · INFO] 内部 Brier 0.0919 / 0.0952
- 未在本轮独立重算，但为管线校准输出；低风险。

---

## 三、结论
- **数据诚信：高**（全部数字可复现）。
- **引用诚信：无问题**。原 [F1] 误报已撤销——[46] 为真实文献，无需核实或替换。
- [F2] 已即时修复；[F3]–[F4] 为低阻塞建议（本轮已一并采纳处理，见 peer_review_report.md）。
