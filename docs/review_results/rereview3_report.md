# Verification Review Report — P1 (re-review #3, 2026-07-20)

> Mode: `re-review` (academic-paper-reviewer v1.4). Inputs: 原 revision roadmap (R1–R4) + 当前 EN/ZH 稿（本次改动：背景句病句修复、摘要补 Youden 灵敏度/特异度、删 Graphical Abstract 字样、种子稳健性落正文）。
> Tooling: EIC 核验 + Editorial Synthesizer 决策。

## Decision
**Minor Revision** — 无科学阻塞项（4 个 DA 科学项全部 FULLY_ADDRESSED，无 DA-CRITICAL 残留）。决策等价于"已达接收质量，仅余可选的语言/表述润色"。

## Revision Response Checklist

### Priority 1 — Required Revisions（原 DA 科学项）

| # | Original Review Comment | Response Status | Revision Location | Quality Assessment |
|---|------------------------|-----------------|-------------------|-------------------|
| R1 | DA-CRITICAL 循环性：84 人由自身定义"被遗漏病例" | **FULLY_ADDRESSED** | §4.3, §4.6, 摘要结果 | "标记/flag"措辞全局替代"回收/recovered"；§4.6 把前瞻随访列为必需下一步；实证锚点（84 人与 SDS≥53 筛查阳性组全量表方向一致 p<0.05）已落 |
| R2 | DA-MAJOR 单一种子（seed=42） | **FULLY_ADDRESSED** | §3.2 + 表1 注 + 摘要 | 实测 10 种子 soft AUC mean=0.9408, SD=0.0007, 区间[0.9396,0.9418]；正文 1 句 + 表注 1 行 + 摘要"±0.001 (10 seeds)" |
| R3 | DA-MAJOR 多视角必要性未证 | **FULLY_ADDRESSED** | Fig.4 Panel C + §3.3 | SAS 单视图回收 56% → SAS+CDRISC 71%；补"四视图选校准/跨视图稳健而非最大回收"收口句 |
| R4 | DA-MAJOR soft-label 夸大 / "zero-leakage" | **FULLY_ADDRESSED** | 全文 + §2.4 | "supporting not headline"一致；"zero leakage"→"no outcome leakage"（含第34行空格变体已修）；摘要末句去防御过当 |

### Priority 2 — Suggested（前轮 minor）

| # | Original Review Comment | Response Status | Notes |
|---|------------------------|-----------------|-------|
| S1 | NEW-1 "clinically depressed"→"screen-positive" | FULLY_ADDRESSED | §4.3 EN/ZH 已改 |
| S2 | NEW-2 四视图保留理由 | FULLY_ADDRESSED | §3.3 收口句已加 |
| F1 | 引文[46]核验 | NOT_BLOCKING | 前轮已确认属真实文献（误报），投稿前 format 即可 |

### Priority 3 — Nice to Fix

| # | Original Review Comment | Response Status |
|---|------------------------|-----------------|
| N1 | Highlights 3–5 条 ≤85 字符 | 待用户补（非阻塞，包装阶段） |

## New Issues (Discovered During Revision)

| # | Type | Location | Description | Blocking? |
|---|------|----------|-------------|-----------|
| NEW-A | 语法缺陷（已修） | 摘要背景（ZH） | 前稿背景句被两段残句拼坏（"——二者共同导致…，遗漏了…被漏检"冗余病句）。本轮回合已修为"且自陈标签本身含固有歧义，导致一部分分数略低于界线、却已具多维度升高的'亚阈值'高危个体被漏检。" EN 同步改为 "causing … to be missed by screening"。**这是质量提升，非新增缺陷**；亦说明模拟审稿会漏掉母语级语法错，用户人工核句是必要补充。 | 否（已修） |
| NEW-B | 格式边界 | 摘要（EN） | 纯摘要实测 **350 词**（CMPB ≤350，恰达上限）。余量 0，安全但无缓冲。如需再加减词需同步腾位。 | 否 |
| NEW-C | 表述歧义风险（观察） | 摘要结果（EN/ZH） | 报"Youden 点灵敏度 0.92 / 特异度 0.82"。特异度 0.82 意味 18% 的 SDS<53 者被模型标记——这恰是本文"主动捞亚阈值"的设计意图，但审稿人孤立看特异度可能误读为"假阳性高"。建议投稿回应中预备一句解释（模型刻意 favour recall of subthreshold risk），或正文 §3.5 已述。 | 否（MINOR） |
| NEW-D | 结构 | Graphical Abstract | 已按用户要求删"## 图形摘要/Graphical Abstract"标题字样，图与 `fig_ga` 名保留（脚本改按图名匹配）。CMPB 指南未要求 GA，合规无影响。 | 否 |

## Decision Rationale
- 4 个 Priority 1 科学项 **全部 FULLY_ADDRESSED**，无 DA-CRITICAL 残留 → 满足 Accept 的科学门槛。
- 唯一剩余为可选润色（母语 EN、Highlights、NEW-C 解释句），均非阻塞 → 决策为 **Minor Revision**，实质等同 Accept-quality。
- 种子稳健性实测 SD=0.0007 反而**强化**了"结果非种子驱动"的论点，R2 收口扎实。

## Residual Issues (If Any)
- 无科学残留。以下为投稿前可选动作（不影响接收概率）：
  1. 母语逐句润色 EN（用户既定流程，非审稿阻塞）。
  2. 预备 NEW-C 的审稿回应句（模型刻意高 recall 亚阈值）。
  3. 补 Highlights 3–5 条（≤85 字符）。
  4. 伦理批准函真实批号（投稿前补，不阻塞模拟决策）。
