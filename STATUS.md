# P1 论文：标签歧义感知多视角集成筛查（CMPB 投稿）

> 更新：2026-07-20 凌晨（re-review #3 后）
> 状态：草稿达成接收质量（Minor Revision，无科学阻塞）；待母语润色 + 去AI + 双盲分文件 + 补伦理函后投稿

---

## 一、论文概况
- **英文标题**：A Label-Ambiguity-Aware Multi-View Ensemble Framework for Subthreshold Depression Screening in College Students
- **目标期刊**：CMPB（Computer Methods and Programs in Biomedicine），CAS 医学 2 区，英文刊，非北核；投英文刊、无中文标题
- **方法内核**：标签歧义感知（label-ambiguity-aware）多视角可解释集成；软标签 = 跨视图教师**袋外**预测（零泄露）；**排除 SDS 题项**防循环（方法小节说明，"非循环"不进题目）
- **数据**：梦美.sav（N=1498，COVID 初期中国大学生）；4 套国际量表中文版 CDRISC/APNI/EPQ/SAS + 排除 SDS；标签 SDS≥53=抑郁、SAS≥50=焦虑
- **核心卖点**：竞争 AUC 0.936 + 校准概率 + 可解释(SHAP 量表级) + 双亚阈值捞回 84 人 + 抗伪装稳健 + 可部署短式(~15–20 题) + 初步外部验证复现

## 二、核心结果（已算；写正文前再跑一遍管线核对一致性）
- 竞争 AUC 0.936（LR 0.927 → Stacking 0.9359）；嵌套 CV LAA-SF20 AUC 0.932；五折模型 0.941
- 双亚阈值回收 **84 人**（SDS<53 & SAS<50 & 集成风险 top10%）；SAS 原始分 top10% 仅回收 44/84（52.4%），SAS-only 模型 47/84
- 初步外部验证（新乡医学院 N=24,292，[47] Zhao 2024, CC BY 4.0）：软标签 AUC **0.966**，回收 **1,993** 名双亚阈值（PHQ<10 且 GAD<5），其 PHQ-9 均值 4.81 vs 其余阴性 2.11
- 视图组合消融（view_combos.py，回应 DA-B"多视角必要性"）：SAS 0.922/47(56%)、SAS+EPQ 0.928/50(60%)、SAS+CDRISC 0.929/60(71%)、SAS+APNI 0.928/58(69%)、四视图 0.932/56(67%) → 韧性(CDRISC)视图驱动"回收"而非"AUC"（Fig4C）
- 实证表型（回应 DA-CRITICAL"无独立锚点"）：84 标记组在 SASbz/CDRISC/EPQa/APNI 上方向性介于健康阴性(SASbz36.2/CDRISC95.8)与确诊抑郁 SDS+(SASbz54.6/CDRISC85.5)之间，均 p<0.05 → 用本队列确诊组作参照锚点，支持"亚阈值抑郁"解读（§4.3）
- 9 图（Fig.1–8 + 图形摘要）；亚组稳健性（性别/居住地/年龄/成绩/民族）袋外 AUC 均稳 0.91–0.97 且与总体 0.941 的 CI 重叠

## 三、文件清单（活跃）
- `paper/P1_en.md` / `P1_zh.md` —— 真源，中英双版锁步同步
- `paper/P1_en.docx` / `P1_zh.docx` —— 生成物（图注 keep_with_next 绑定防跨页；图按原生宽度嵌入，图内字≈正文）
- `analysis/` 脚本 + `analysis/out/`（oof.npz, subgroup_robustness.json, external/external_metrics.json）
- `scripts/gen_docx_en.py` / `gen_docx_zh.py` —— docx 生成管线
- `data/梦美.sav` + `梦美.xlsx`
- `docs/cover_letter_draft.md` —— 投稿信草稿（已修掉"first installment/(P3)"内部代号）
- 图生成：`analysis/make_subgroup_fig.py`（Fig.8，图内无标题，仅脚注）

## 四、已知遗留 / 风险
- `build_refs.py` 的 REFS 元组与 md 参考文献顺序脱节（含旧 OLD2NEW 重映射），重跑会破坏 ZH 参考文献 → **暂不动**，待专门修复（不在模拟送审范围）
- **伦理批准号 + 日期**：天津安定医院 EC，父 2022 文已载明，具体批号待父亲给 → 阻塞实际投稿，不阻塞模拟送审
- 防卫语句/口水话：已基本收回（多轮审稿后），用户仍可能在母语润色阶段再小改
- **P2/P3 合并规划（用户 7/19 提议）**：P2(焦虑标签 SAS≥50) 与 P3(外部复现) 分量可能不足，后续或合并为一篇；当前 P1 §4.6 仅以 forward-reference 埋下（焦虑伴随研究 + 外部复现），未写死合并、未用内部代号进稿件
- `paper/P1_zh - 副本 (2).docx` 为用户 Word 另存副本（与主文件同内容），待用户确认是否删除

## 五、后续流程（2026-07-20 起）
- **模拟送审已完成（首轮 7/19）**：轻量 peer-review（9 条）+ academic-paper-reviewer v1.4（5 审稿人 + 魔鬼），结论 Major Revision；按用户指令不纠结伦理函/母语润色。
- **复审 re-review（7/19 深夜，用户"审稿吧"）**：v1.4 re-review 模式核验 A/B/C 是否关闭 DA 项。结论仍为 **Major Revision 但收窄**——DA-CRITICAL 循环性(R1)、DA-MAJOR 多视角必要性(R3)、软标签/zero-leakage(R4) 全部 **FULLY_ADDRESSED**；仅剩 **R2 单一种子(seed=42)** 与 **F1 引文[46]核验** 两个 P1 项未关。复审中顺手修掉第 34 行残留 "zero leakage"→"no outcome leakage"（ZH L35 本已正确，中英锁步）。报告见 docs/review_results/rereview_report.md。
- **R2 单一种子（7/20 收口）**：用户授权"正文一句话+表注一行"轻量修复。新建 analysis/seed_robustness.py，在 10 种子[42,0–8]复现本文软标签 stacking OOF 全流程，实测 **soft AUC mean=0.9408, SD=0.0007, 区间[0.9396,0.9418]**——波动±0.001，远小于硬标签差(Δ0.0059)。落地：§3.2 加种子稳健性一句 + Table 1 表注一行 + 摘要 Results 加 "±0.001 (10 seeds)"。R2 正式收口。
- **摘要补 CMPB 要求的灵敏度/特异度（7/20）**：CMPB 指南期刊特定段明要求 Results 含 "precision, sensitivity and specificity values"。报 **Youden 点 灵敏度 0.92 / 特异度 0.82**（top-decile 因刻意捞亚阈值、对 SDS 标签灵敏度仅 0.25，不适于摘要）。英文摘要 348 词(≤350)。
- **复审 re-review #2（7/20，用户"改完重审"）**：v1.4 re-review 模式核验 R2 收口 + 扫描新增。结论 **Major Revision → Minor Revision（无科学阻塞项）**。4 个 DA 科学项全收口；F1[46]前轮确认为真实文献误报、不阻塞。报告见 docs/review_results/rereview2_report.md。
- **本轮摘要/结构精修（7/20 凌晨，用户人工核句后）**：①修背景句病句——前稿 ZH 背景被两段残句拼坏（"——二者共同导致…，遗漏了…被漏检"冗余），本轮回合修为"且自陈标签本身含固有歧义，导致一部分分数略低于界线、却已具多维度升高的'亚阈值'高危个体被漏检"；EN 同步 "causing … to be missed by screening"（删 who/already 控 350 词）。②删 Graphical Abstract 标题字样（图与 fig_ga 名保留，gen_docx_* 三脚本改按 fig_ga 名匹配）。③纯摘要实测 **350 词**（恰达 CMPB ≤350 上限）。
- **复审 re-review #3（7/20 凌晨，用户"改完跑一次审稿"）**：v1.4 re-review 核验本轮精修。结论 **Minor Revision（无科学阻塞，等同 Accept-quality）**。4 个 DA 科学项全 FULLY_ADDRESSED，无 DA-CRITICAL 残留；新增 NEW-A（背景病句已修，质量提升）、NEW-B（摘要恰 350 词边界）、NEW-C（Youden 特异度 0.82 孤立看或被误读，备解释句）、NEW-D（GA 字样已删合规）。报告见 docs/review_results/rereview3_report.md。
- 下一步（待用户指示）：①逐句母语审校润色 EN 稿 → ②去AI(chinese-de-aigc, ZH) → ③双盲分文件+投稿信+身份词扫描 → ④EM 字段模拟 → ⑤补伦理批准函（批号待父亲给）。R2/指标/摘要精修均已落地，无需再为这些返工。

## 六、关键约定（贯穿全程，勿破）
- 计算机方法为本、统计为辅；标题须显 CS 特征
- 外部验证只报主数 + 软化（preliminary + in preparation），不"含糊预告"、不"而非确证"
- 图内不放标题（仅脚注）；图注与图 keep_with_next 同页
- 严禁内部代号（P2/P3）进稿件；严禁过当防御语句
- P2/P3 合并为投稿策略规划，可在 STATUS/对话讨论，不进 P1 稿件正文（仅 forward-reference）
- 引用须程序化核验，不能凭记忆写 BibTeX（[47] 已 WebSearch 核实）
