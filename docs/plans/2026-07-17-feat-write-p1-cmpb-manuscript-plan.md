---
title: plan: Write P1 CMPB Manuscript — Label-Ambiguity-Aware Multi-View Ensemble for Subthreshold Depression Screening
type: feat
status: active
date: 2026-07-17
origin: docs/brainstorms/2026-07-16-p1-title-narrative-organization-brainstorm.md
---

# Write P1 CMPB Manuscript

## Overview

撰写 P1 英文稿件，目标刊 **CMPB**（Computer Methods and Programs in Biomedicine，中科院医学大类 2 区）。方法核心 = **C1 标签歧义感知多视角可解释集成筛查框架**（已用 `analysis/c1_minimal.py` 验证：multi-view soft-label AUC=0.9408、亚阈值 91 人双亚阈值复现、自动短式 top-20≈全集、不确定性分流有效）。本 plan 只规划**撰写与投稿**步骤，不写新方法代码。

## Problem Statement / Motivation

大学生抑郁筛查三大缺口：(1) 单量表/扁平特征、忽略多量表"多视角"信息；(2) 黑箱模型难被咨询师采信；(3) **标签本身含歧义**——自陈量表边界模糊、无独立金标准，现有 ML 用硬标签训练、浪费了歧义信息。C1 把"标签歧义"变成训练信号（一致性软标签），并配套校准 / 亚阈值回收 / 自动短式 / 不确定性分流，形成可解释、可部署的筛查工具。

## Proposed Approach（C1 五件技术包）

1. **多视角构造**：4 视图（CDRISC / APNI / EPQ / SAS），预测时排除 SDS 题项防循环；每份量表 = 不同心理构念视图。
2. **歧义感知软标签**：用非 SDS 视图一致性投票生成连续软标签（**零泄露**），替代硬标签训练。
3. **集成 + 校准**：StackingRegressor（基：RF / XGB / LightGBM / LR；元：LR），输出校准连续风险概率。
4. **亚阈值回收**：SDS 阴性中 top10% 风险 flag（91 人，双亚阈值：SDS<53 且 SAS<50 但多域升高）。
5. **自动保校准短式 + 不确定性分流**：greedy top-k 特征选择；集成方差分流高不确定样本供人工复核。

## Technical Considerations

- **数据溯源（必须诚实）**：梦美.sav（N=1498）与父亲 2022 文（Wang et al., *Front. Psychol.* 2022, N=1493）**同源 cohort**；梦美是超集（多含 SAS 焦虑量表，2022 文未用）。须引用 2022 文为数据来源，并说明本稿新增 SAS + ML 方法。
- **伦理**：2022 文已载 *"approved by the Ethical Committee of the Tianjin Anding Hospital"* + 学生在线知情同意。**批号存在**，需父亲补具体批准号 + 日期写入 CMPB 伦理声明。
- **语言**：全英文；用户硬规则——**每句英文逐句过 idiom / 语法 / 搭配，逐段确认后继续**。
- **字数**：CMPB 正文软上限 3500 词（excl. abstract，**Methods/Results/Discussion 都计入**），不是"只算讨论"；Supplement（补充材料）单独算、不占正文字数。目标正文 3500–4500 词，超参全表 / 逐题列表 / 完整 SHAP 明细 / 全部消融表进 Supplementary。若 CMPB 嫌长 → 转 **iScience**（备选，无硬 3500 限，常 5000–7000 词）。
- **AI 声明**：用国产 LLM 起草语言，须如实披露；分析与结果为作者生成。

## Research Impact Assessment（适配）

- **方法贡献**：标签歧义感知软标签（零泄露、AUC +0.006）是核心创新；校准使概率可信；亚阈值回收 + 短式 + 不确定性是"可部署筛查工具"卖点组合。
- **临床效用**：91 人双亚阈值亚组 = 常规筛查阴性但多域升高的可干预个体（**诚实定义：非漏诊病例**）。
- **稳健性**：5 折分层 CV；外部复现留 P3（Depression-Student，CC0）。
- **可复现**：`c1_minimal.py` 已可复现；投稿附代码 + 数据可用性声明（梦美受伦理限制可申明"向通讯作者索取"）。

## Acceptance Criteria

- [ ] 结构化摘要 ≤350 词（4 段：Background and Objective / Methods / Results / Conclusions）完成
- [ ] Introduction / Methods / Results / Discussion 完成，每句 idiom 审过
- [ ] 所有数字与 `c1_out.txt` 一致（AUC 0.9408 / 91 人 / top-20 / 不确定性分流）
- [ ] 伦理声明含 Tianjin Anding Hospital EC 批准号 + 日期（父亲提供）
- [ ] AI 使用声明 + Highlights(3–5) + Graphical Abstract + ≤50 参考文献（Vancouver 编号）
- [ ] Supplementary 含超参全表 / 逐题列表 / 完整 SHAP / 全部消融表
- [ ] 诚实边界写入 Discussion（SAS 主导、多视角边际增益、91 人非漏诊、标签非独立金标准、横断面、单样本）

## Milestones / 怎么干（逐节推进，每节审完再下一节）

- **M1 题目 + 摘要**：英文题已定（见下）；写 4 段结构化摘要。
- **M2 Introduction（英文，~700 词）**：背景 → 缺口 → 贡献 4–5 点。逐句审 idiom。
- **M3 Methods（英文，~1200–1500 词）**：2.1 数据 + 伦理溯源；2.2 多视角构造（排除 SDS）；2.3 软标签（零泄露）；2.4 集成 + 校准；2.5 亚阈值 + 短式 + 不确定性。逐句审。
- **M4 Results（英文，~1000 词）**：主表（AUC 对比）、消融、91 人双亚阈值、top-20 短式、不确定性分流、SHAP（量表级）。逐句审。
- **M5 Discussion（英文，~600–800 词）**：对比文献、临床意义、诚实局限。逐句审。
- **M6 包装**：Highlights、Graphical Abstract 草图、AI 声明、参考文献格式化（Vancouver）。
- **M7 Supplementary**：汇总细节表（超参 / 逐题 / 完整 SHAP / 全部消融）。
- **M8 全稿一致性 + idiom 终检**：对照 `c1_out.txt` 核数；通读 idiom。
- **M9 投稿**：CMPB Editorial Manager；若不中 / 嫌长 → iScience → PeerJ CS / Scientific Reports。

> **已定英文题**：*A Label-Ambiguity-Aware Multi-View Ensemble Framework for Subthreshold Depression Screening in College Students*

## Dependencies & Risks

- **伦理号缺失** → 阻塞投稿；缓解：父亲补 Tianjin Anding Hospital EC 批准号（**确定存在**，见 2022 文）。
- **英文质量** → 用户不信任 AI 英文；缓解：逐句审 + 父亲（教授）终审通讯。
- **字数** → 方法重易超 3500；缓解：细节进 Supplement，或转 iScience。
- **标签循环性质疑** → 审稿人问"用焦虑预测抑郁是否循环"；缓解：方法节明确定义排除 SDS 题项、SAS 为近端症状但属不同构念、软标签零泄露。
- **单样本（N=1498）** → 泛化性质疑；缓解：诚实局限 + P3 外部复现。

## Sources & References

- **Origin brainstorm:** docs/brainstorms/2026-07-16-p1-title-narrative-organization-brainstorm.md
- 方法验证: `analysis/c1_minimal.py` + `analysis/c1_out.txt`
- 数据溯源 / 伦理: 父亲 2022 文（Wang et al., 2022, *Front. Psychol.*, doi:10.3389/fpsyg.2022.884016）— Ethical Committee of Tianjin Anding Hospital
- 期刊格式: CMPB Guide for Authors（结构化摘要 / 3500 词 / 单盲 / Vancouver / AI 声明）
- 权威交接: `CKWX/成果物总览_开工清单.md`
