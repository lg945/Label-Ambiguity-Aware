# 论文相关 Skill 总目录（按场景索引）

> 整理自 `~/.workbuddy/skills`（共 1153 个 SKILL.md）。论文相关主要集中在
> `auto-empirical-research-skills/skills/`（69 个研究写作包）+ 顶层
> `citation-manager / paper-downloader / paper-police / figure-table-audit / paper-quick-reader / arxiv-watcher`。
>
> **触发词你可能记不住**，所以本目录按【场景 → 该调哪个 skill】组织。
> **长期规则（用户 2026-07-17 明示）**：遇到论文类任务，助手主动按当前场景挑最相关 skill 调用，**不等你记触发词**；必要时**同时调两个综合结果**（如写稿+补文献）。
> 随时可让我加载其中任意 skill，或让我"按当前场景挑"。

---

## 一、起草 / 写作（最核心，写 P1 初稿用）
| Skill 调用名 | 来源包 | 干什么 | 触发场景 |
|---|---|---|---|
| **ml-paper-writing** | 33-Galaxy-Dawn / 07-Orchestra | 顶会 ML 论文写作规范、叙事原则、引用防幻觉、LaTeX 模板 | 写/改 ML 论文任意章节、要英文 idiom、要结构 |
| academic-paper | 24-Imbad0202 | 学术论文通用写作/审稿/管线 | 写综述/方法/引言 |
| academic-paper-reviewer | 24-Imbad0202 | 模拟审稿 | 自审、估命中率 |
| academic-pipeline | 24-Imbad0202 | 从数据到投稿管线 | 全流程自动化 |
| scientific-writing | 03-K-Dense-AI / 04-K-Dense-AI | 科学写作 | 方法/结果写作 |
| write-paper | 15-Felpix | 逐节写稿 | 出初稿 |
| econ-abstract-writing / academic-writing | 27-dariia-m | 摘要/学术写作 | 写摘要、英文 idiom |
| write-well / assess-outline | 22-christopherkenny | 写作质量/大纲评估 | 润色、大纲 |
| composer / strategist | 01-lishix520 | 论文组合/策略 | 搭框架 |
| research-proposal | 02-luwill | 研究计划 | 写 proposal |
| paper-audit | 35-bahayonghang | 论文审计 | 投稿前体检 |
| latex-paper-en / typst-paper / latex-thesis-zh | 35-bahayonghang | LaTeX/Typst 论文 | 投 LaTeX 刊（我们投 docx 刊暂不用） |
| Paper-WorkFlow / research-productivity-skills | 69 / 68 | 写作流程管理 | 流程 |

## 二、文献 / 综述（补文献、找缺口、判创新性）
| literature-review | 54-scdenney / 36-taoyunudt / 03-K-Dense / 04-K-Dense | 证据地图、缺口判定 | 写 related work、判创新性 |
| shiquda-openalex-skill | 59 | OpenAlex 检索 | 找文献、查被引 |
| arxiv-watcher | 顶层 | 追踪新 preprint | 跟新文 |
| slr-prisma | 52-keemanxp | 系统综述 PRISMA | 系统综述 |
| hypothesis-generation | 03-K-Dense / 04-K-Dense | 假说生成 | 立假说 |
| research-ideation | 33-Galaxy-Dawn | 选题头脑风暴 | 想点子 |
| research-companion | 34-andrehuang | 研究助手 | 综合 |

## 三、引用 / 格式 / 去 AI
| citation-manager | 顶层 | Zotero 管理 | 引文管理 |
| citation-verification / citation-checker | 33-Galaxy-Dawn / 62-PHY041 | 引文核验 | **防幻觉（!!重要，每篇必核）** |
| zotero-obsidian-bridge | 33-Galaxy-Dawn | 笔记联动 | 知识管理 |
| validate-bib | 15-Felpix | bib 校验 | 参考文献格式 |
| chinese-de-aigc | 48-copaper / 49-voidborne | 中文去 AI | 降 AI 率 |
| writing-anti-ai | 33-Galaxy-Dawn | 英文去 AI | 降 AI 率 |
| anti-hallucination | 27-dariia-m | 防幻觉 | 事实核查 |
| apsa-style / latex-to-quarto / latex-to-typst | 22-christopherkenny | 格式转换 | 格式 |

## 四、语言润色 / 校对
| academic-proofreader | 38-peternka | 英文润色校对 | 终稿润色 |
| humanizer_academic | 44-matsuikentaro1 | 学术人性化 | 去机翻味 |
| humanize-chinese | 49-voidborne | 中文人性化 | 去机翻味 |
| stop-slop / skill-deslop / avoid-ai-writing | 45 / 46 / 47 | 去烂写法 | 润色 |
| proofread | 15-Felpix / 22-christopherkenny | 校对 | 通读 |

## 五、审稿 / 质量门
| paper-self-review | 33-Galaxy-Dawn | 自审清单 | 投稿前 |
| quality-gate | 15-Felpix | 质量门 | 里程碑检查 |
| deep-audit | 15-Felpix | 深度审计 | 方法审计 |
| paper-police | 顶层 | 论文警察 | 违规检查 |
| figure-table-audit | 顶层 | 图表审计 | 图表核查 |
| skill-quality-reviewer / verification-loop | 33-Galaxy-Dawn | 质量评审/验证循环 | 评审 |
| academic-paper-verify | 27-dariia-m | 论文核实 | 事实核实 |

## 六、数据分析 / 实证方法（CS+心理交叉）
| Full-empirical-analysis-skill (Python/Stata/R/StatsPAI) | 00.x | 完整实证分析 | 跑统计 |
| causal-inference / causal-ml / structural-modeling | 11-James-Traina | 因果 | 因果 |
| causal-inference-mixtape | 10-Jill0099 | 因果 | 因果 |
| marginaleffects | 39 | 边际效应 | R 分析 |
| Learning-Bayesian-Statistics | 23 | 贝叶斯 | 贝叶斯 |
| data-analysis / data-finder | 15-Felpix | 数据分析/找数据 | 探索 |

## 七、投稿 / 发表后
| post-acceptance | 33-Galaxy-Dawn | 录用后校样 | 校样 |
| review-response | 33-Galaxy-Dawn | 回复审稿 | Rebuttal |
| submission-guide | 33-Galaxy-Dawn | 投稿指南 | 投稿 |
| agent-identifier | 33-Galaxy-Dawn | 身份识别 | 双盲 |
| paper-replicate-agent | 28 | 复现 | 复现研究 |

## 八、绘图 / 可视化
| academic-plotting | 07-Orchestra | 学术绘图 | 出图 |
| frontend-design / ui-ux-pro-max / web-design-reviewer | 33-Galaxy-Dawn | 界面/图 | Graphical Abstract |

## 九、文献下载 / 管理
| paper-downloader | 顶层 | PDF 下载（OA） | 下文献 |
| scansci-pdf (MCP) | MCP | 合法 OA 下载 | 下文献（已配置，仅 oa_first/legal，禁 scihub） |

---

## 十、P1 当前项目推荐调用组合
- **写初稿**：`ml-paper-writing`（结构+idiom）+ `write-paper`（逐节）
- **补文献/判缺口**：`literature-review` + `shiquda-openalex-skill`
- **引文防幻觉**：`citation-verification`（每篇必核，绝不凭记忆写 BibTeX）
- **终稿润色（中英双版）**：`academic-proofreader` + `chinese-de-aigc`
- **投稿前体检**：`paper-self-review` + `quality-gate` + `figure-table-audit`

> ⚠️ 红线（来自 ml-paper-writing）：AI 写引用错误率约 40%，**绝不凭记忆生成 BibTeX**；必须程序化核验（Semantic Scholar / CrossRef / arXiv / OpenAlex），核验不了标 `[CITATION NEEDED]` 并告知你。
