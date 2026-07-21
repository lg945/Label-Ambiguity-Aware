# P1 修订路线图（Revision Roadmap）

- **日期**：2026-07-19
- **综合来源**：`paper-audit`（诚信核查）+ `peer-review`（模拟同行评审）

---

## 优先级

### P1 · 必改（投稿前阻塞项）
- [ ] **[F1 / MC1] 引用 [46] 核实或替换**：用户提供真实 Cureus / Rasel 来源，或换为已核实可解释性文献。核实前标 **[CITATION VERIFY NEEDED]**。

### P2 · 已修（本轮）
- [x] **[F2 / m1] §4.3 跨工具映射措辞**：内部无睡眠 / 行为视图，已改正（中英双版）。

### P3 · 建议改（低阻塞）
- [ ] **[F3 / m2] "superset" 软化**：改为 "related cohort from the same sampling frame"（除非能证明字面超集）。
- [ ] **[F4 / MC2] zero-leakage 边界句**：在 §2.3 / §2.4 加一句澄清 OOF 防样本级泄露、视图有意复用。
- [ ] **[m3] §3.8 患病率注明**：标注 42.2 / 49.7 / 50.0% 为 SDS≥53 患病率、本队列计算。
- [ ] **[m4] Highlights #2 微缩**。

---

## final_issues.json（摘要）

```json
[
  {"id":"F1","title":"Citation [46] likely fabricated/hallucinated","severity":"major","confidence":"high","source_kind":"llm+local-search","gate_blocker":true},
  {"id":"F2","title":"§4.3 overstates internal views (sleep/behavioural absent)","severity":"moderate","confidence":"high","source_kind":"script","gate_blocker":false,"status":"FIXED"},
  {"id":"F3","title":"'superset cohort of [3]' unproven","severity":"minor","confidence":"medium","source_kind":"llm","gate_blocker":false},
  {"id":"F4","title":"Clarify zero-leakage scope","severity":"minor","confidence":"medium","source_kind":"llm","gate_blocker":false},
  {"id":"F5","title":"Internal Brier not independently recomputed","severity":"info","confidence":"low","source_kind":"llm","gate_blocker":false}
]
```
