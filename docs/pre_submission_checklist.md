# P1 投稿前清单（CMPB，双盲）

> 状态：✅ 已完成 / ⚠️ 待处理 / ❌ 阻断项。投稿前逐项打勾。

## 🔴 阻断/高危项（先解决）

1. **[标题三处一致性] ⚠️** 当前 `P1_en.md` 标题是
   *"A Label-Ambiguity-Aware **Explainable** Multi-View Ensemble **Learning** Framework for Subthreshold Depression **Risk Stratification** in College Students"*，
   而旧 cover letter / 项目记忆里记的是更短版本（无 Explainable/Learning/Risk Stratification）。
   **投稿前必须二选一定稿，且「稿件标题 + cover letter + EM 系统填题」三处必须逐字一致**，否则直接 desk-reject 风险。→ 建议：以当前正文长标题为准（本 cover letter 已用长标题），并同步更新项目记忆。

2. **[双盲：盲稿身份词泄露] ⚠️ 真隐患** 当前 `P1_en.md`（盲稿）里仍含有：
   - L45 / L234「Tianjin Anding Hospital」「(2022) Ethics Review Section (2022-02)」
   - L19/L214「our 2022 cohort study [3]」「our earlier cross-sectional study」等自我指称
   双盲下这些必须**从盲稿删除**，移到独立的 **Title Page**。→ 需生成一份「盲稿」（删医院名/城市/伦理号/作者名/自我指称）和一份「标题页」（含全部作者/单位/邮箱/基金/CRediT/COI/伦理）。

3. **[外部验证补充材料] ⚠️** 正文 §4.1 引用了外部验证，但补充材料只列到 S1–S7，**figE1–E4（判别力/校准/DCA/灰色地带散点）未正式纳入**。
   两种策略：(a) 维持 cover letter 写的「on request」——最省事，但审稿人要时再补；(b) **主动**把外部验证做成一个 Supplementary 小节（S8）+ figE1–E4 一起投——对「外部验证是软肋」的质疑更稳。→ 建议选 (b) 主动附，降低被要求补的概率。需把 S8 加进 §6 列表。

## 🟡 应处理项

4. **[Title Page]** 生成独立标题页：作者（震震/梦美/李江波 + 投稿前将再加）、单位、邮箱、ORCID、基金号、CRediT、利益冲突声明、伦理批号。EM 双盲下对审稿人隐藏。

5. **[身份词扫描]** 盲稿生成后跑一次脚本，确认「Tianjin / Anding / 2022-02 / 作者姓名 / 我们/our」等零残留。

6. **[伦理函]** 投稿时上传 `CKWX/cmpb_samples/伦理函.jpg`（已确认批号 (2022) Ethics Review Section (2022-02)，2022-02-10）。

7. **[数据可用性]** 正文写「available from corresponding author upon reasonable request」（因敏感心理健康数据不便公开仓库）。CMPB 一般接受，但需确认期刊是否强制仓库；若强制，需走受控访问（e.g., 伦理委员会审批的申请通道）。代码承诺「upon acceptance」公开（与策略一致）。

8. **[参考文献]** [46][47][48] 已补入 `refs_P1.xlsx` 待你核验；正文/docx 已含。投稿前再扫一遍 [1]–[48] 的 DOI 与年份（本次已核验，3 篇误查已澄清、2 篇真错已改、4 篇细节已补）。

9. **[图形摘要 + 流程图]** 你重画的新图已替换（fig_ga.png / fig2_framework.png），备份在 `*.bak_before_userfix`。确认分辨率和期刊图表要求（CMPB 通常 300 DPI）。

10. **[图表编号闭环]** 正文引用 Fig.1–10、Table 1–2、Table A.1–A.4、S1–S7；确认图件齐全无「引用了但没图」或「有图没引用」。

## 🟢 已就绪

- 外部验证措辞已改正面递进式（§4.1 / §4.5）。
- Table A.2 SAS 行纠错已用 `verify_sas_audit.py` 审计确认无误。
- Fig5c 口径已核清、§3.3 已重写。
- 中英 docx 已与 md 锁步重生成。
- cover letter 已按新口径重写（含建议审稿人）。

## 投稿时 EM 操作要点（来自投稿策略记忆）
- 注册用一作邮箱；Article Type 选 Manuscript (=Article)。
- 学科分类按主题勾选（提高送审命中）。
- Additional Comments 写双盲提醒（不粘 Cover Letter 全文）。
- Suggested Reviewers / Cover Letter 为 optional，提交后可补（EM 稿件页补填或邮件给 Editorial Office 附编号）。
- Funder Registry 查不到校内项目正常，少填合规（标题页已写即可）。
- 录用后换真实仓库地址；提交后去 GitHub revoke 明文 PAT（若用了）。
