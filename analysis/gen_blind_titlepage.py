#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Generate double-blind manuscript + title page from P1_en.md.
Blind manuscript: strip identity words (hospital name, ethics number,
self-references to authors' prior work). Title page: full author block,
CRediT, funding, ethics, etc. (hidden from reviewers)."""
import os

SRC = "paper/P1_en.md"
BLIND = "paper/P1_en_blinded.md"
TP = "paper/P1_en_titlepage.md"

text = open(SRC, encoding="utf-8").read()

# ---------- 1) BLIND MANUSCRIPT transforms ----------
repl = [
    # L31: our 2022 study -> an earlier study
    ("Building on our 2022 cross-sectional study of Chinese college students' mental health [3],",
     "Building on an earlier cross-sectional study of Chinese college students' mental health [3],"),
    # L45: our earlier cross-sectional study -> an earlier cross-sectional study
    ("drawn from the same sampling frame as our earlier cross-sectional study of depression [3].",
     "drawn from the same sampling frame as an earlier cross-sectional study of depression [3]."),
    # L45: ethics approval sentence (hospital + number) -> neutral, point to title page
    ("Ethical approval and informed consent were granted by the Ethics Committee of Tianjin Anding Hospital (approval No. (2022) Ethics Review Section (2022-02)); details are provided in the Ethical statement at the end of this article.",
     "Ethical approval and informed consent were obtained in accordance with the Declaration of Helsinki; the full approval reference is provided on the title page."),
    # L214: our 2022 study -> an earlier study
    ("the present cohort is a related sample drawn from the same sampling frame as our 2022 study [3];",
     "the present cohort is a related sample drawn from the same sampling frame as an earlier study [3];"),
    # L234: full ethics statement -> placeholder (moved to title page)
    ("This study was approved by the Medical Ethics Committee of Tianjin Anding Hospital (Tianjin Mental Health Center) (approval No. (2022) Ethics Review Section (2022-02), dated 10 February 2022) and was conducted in accordance with the principles of the Declaration of Helsinki. Written informed consent was obtained from all participants before their participation.",
     "[Ethical approval details are provided on the title page.]"),
    # L237: data availability - drop hospital name + "above" reference
    ("The dataset contains sensitive mental-health information collected under the ethical approval above and is not publicly deposited.",
     "The dataset contains sensitive mental-health information and is not publicly deposited."),
    ("subject to approval by the Ethics Committee of Tianjin Anding Hospital.",
     "subject to ethics-committee approval."),
]

blind = text
missed = []
for old, new in repl:
    if old in blind:
        blind = blind.replace(old, new, 1)
    else:
        missed.append(old)

# Sanity: no leftover identity words in blind
leftover = []
for tok in ["Tianjin Anding", "Anding Hospital", "Ethics Review Section (2022-02)",
            "our 2022 study", "our earlier cross-sectional", "our 2022 cross-sectional",
            "granted by the Ethics Committee of Tianjin"]:
    if tok in blind:
        leftover.append(tok)

open(BLIND, "w", encoding="utf-8").write(blind)
print("BLIND written:", BLIND, "| missed replacements:", missed or "none",
      "| leftover identity tokens:", leftover or "none")

# ---------- 2) TITLE PAGE ----------
title_page = """# Title Page (hidden from reviewers)

## Title
A Label-Ambiguity-Aware Explainable Multi-View Ensemble Learning Framework for Subthreshold Depression Risk Stratification in College Students

## Authors
1. Zhen Li (李震) — lizhen@scujj.edu.cn — [Affiliation 1 — TO BE CONFIRMED]
2. Mengmei Wang (王梦美) † — wangmengmei416@163.com — [Affiliation 2 — TO BE CONFIRMED]
3. Wenjing Cheng (程文婧) — 77216950@qq.com — [Affiliation 3 — TO BE CONFIRMED]
4. Qi Jiang (蒋琦) — 1529900947@qq.com — [Affiliation 4 — TO BE CONFIRMED]
5. Jiangbo Li (李江波) * — 1015950973@qq.com — Tianjin Anding Hospital (Tianjin Mental Health Center), Tianjin, China

† These authors contributed equally (co-first authors).
* Corresponding author.

## Corresponding Author
Jiangbo Li (李江波)
Email: 1015950973@qq.com
Affiliation: Tianjin Anding Hospital (Tianjin Mental Health Center), Tianjin, China

## Author Contributions (CRediT)
- Zhen Li: Conceptualization, Methodology, Software, Formal analysis, Writing – original draft, Writing – review & editing.
- Mengmei Wang: Data curation, Validation, Writing – review & editing. (co-first author; provided the dataset and the 2022 baseline study)
- Wenjing Cheng: [roles to be confirmed — suggested: Investigation, Resources, Writing – review & editing]
- Qi Jiang: [roles to be confirmed — suggested: Validation, Visualization, Writing – review & editing]
- Jiangbo Li: Conceptualization, Supervision, Project administration, Writing – review & editing.

## Funding
[TO BE CONFIRMED — if no external funding, use: "The authors received no external funding for this research."]

## Ethical Approval
This study was approved by the Medical Ethics Committee of Tianjin Anding Hospital (Tianjin Mental Health Center) (approval No. (2022) Ethics Review Section (2022-02), dated 10 February 2022) and was conducted in accordance with the principles of the Declaration of Helsinki. Written informed consent was obtained from all participants before their participation.

## AI Use Statement
A domestic large language model was used to assist with manuscript language polishing and drafting. All data analyses, statistical computations, results, and conclusions were produced by the authors from the original dataset; no language model was used to analyse data or to draw scientific conclusions.

## Data and Code Availability
The dataset contains sensitive mental-health information and is not publicly deposited. The data are available from the corresponding author upon reasonable request, subject to approval by the Ethics Committee of Tianjin Anding Hospital. The analysis code and the LAA-SF20 item configuration will be released in a public, version-controlled repository upon acceptance of the article; a citable snapshot will be archived alongside the published version.

## Acknowledgments
[TO BE CONFIRMED]

## Conflicts of Interest
The authors declare no conflict of interest.
"""

# Title page is maintained manually (P1_en_titlepage.md already carries the
# verified affiliations); do NOT overwrite it here.
print("TITLE PAGE left as-is (maintained manually):", TP)
