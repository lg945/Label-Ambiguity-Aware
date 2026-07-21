# P1 写稿脚本（从 OULAD_CCC 项目复用 + 适配）

来源：`WorkBuddy/2026-07-03-10-10-54/paper_OULAD_CCC/scripts/`。
决策：**复制过来 + 改路径**，不跨项目直接调用（原脚本把 OULAD 的图表映射/文件名硬编码了，直接调会串项目）。

## 双语工作流（用户硬性约定）
用户英语不自信，**每一版稿件都同时维护中文版 + 英文版，两版锁步同步**。
- 真源文件：`paper/P1_en.md`（英文，投稿用）+ `paper/P1_zh.md`（中文，审阅用），**内容一一对应，只是语言不同**。
- 改稿时：先改一版 → 立刻把对应改动同步到另一版（人工/逐句），再各自生成 docx。
- ⚠️ OULAD 里那个 `sync_zh_from_en.py` **不是通用同步工具**，它是某一轮修订的一次性硬编码替换清单，别复用。同步靠"并行维护两个 md"。

## 可直接用（已适配本项目路径）
| 脚本 | 作用 | 输入 → 输出 |
|---|---|---|
| `gen_docx_zh.py` | 中文审阅版 docx（宋体 eastAsia + Times New Roman 拉丁，1.5 倍行距） | `paper/P1_zh.md` → `paper/P1_zh.docx` |
| `gen_docx_en.py` | 英文投稿版 docx（全 TNR） | `paper/P1_en.md` → `paper/P1_en.docx` |
| `gen_docx_en_anon.py` | 盲审版（去身份词）——**仅改投 iScience 等双盲刊才需要**；CMPB 单盲用不上 | `paper/P1_en_anon.md` → `paper/P1_en_anon.docx` |
| `gen_title_page.py` | 标题页/作者信息（解析 md 里 `## Title Page` 块） | `paper/P1_en.md` → `paper/P1_title_page.docx` |
| `de_aigc.py` | 去 AI 痕迹（破折号/套话等）。优先用 `chinese-de-aigc` skill，这个作备份 | md 原地清洗 |

**开写前还需做**：
1. `FIGURE_INFO` 已清空（`{}`）。等图做好放到 `analysis/figures/` 后，按 `编号: (fig_id, 说明, 插在哪节后)` 填回。空着=纯文字 docx，不影响先写正文。
2. docx 生成依赖 `python-docx`、`Pillow`。运行用项目 venv：
   `C:\Users\abcli\.workbuddy\binaries\python\envs\default\Scripts\python.exe scripts/gen_docx_en.py`

## 需要时再复制的工具脚本（留在 OULAD，用到再拿）
- `emdash_fix.py` / `normalize_sig_stars.py` — 破折号、显著性星号规范化
- `manuscript_audit.py` / `citation_audit.py` — 稿件/引用自检
- `build_ref_excel.py` / `fix_refs_en.py` — 参考文献整理
- `verify_docx_fixes.py` — docx 产出核对
- `gen_graphical_abstract.py` — CMPB 需要 Graphical Abstract 时
