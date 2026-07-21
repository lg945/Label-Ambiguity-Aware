#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Final, collision-safe citation cleanup for P1_en.md / P1_zh.md.

Strategy
--------
Canonical citation list (first-appearance order, EN body authoritative):
  1=R08 global 10-24 burden | 2=R27 subthreshold (Cuijpers) | 3=R15 our 2022 cohort
  4=R01 DDNet | 5=R04 China univ AUC~0.87 | 6=R09 multi-view graph
  7=R25 Xu multi-view survey | 8=R23 Guo calibration | 9=R28 Gibbons CAT-DI
 10=R26 Wolpert stacked | 11=R20 Furlanello self-distill | 12=R19 Hinton distill
 13=R17 Szegedy label smoothing | 14=R18 Muller label smoothing
 15=R21 Gal MC Dropout | 16=R22 Lakshminarayanan deep ensembles

EN: only 3 body edits (L46 x2, L60 x1) + rebuild References to 16 entries.
ZH: phrase-level fixes for ambiguous tokens, then a SINGLE-PASS numeric remap
    (no cascade), then rebuild References to 16 entries.
"""
import re, io, os

ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
EN = os.path.join(ROOT, "paper", "P1_en.md")
ZH = os.path.join(ROOT, "paper", "P1_zh.md")

# ---- 16-entry Reference blocks (Vancouver) -----------------------------------
REF_EN = """[1] Global burden of depression and early-risk modeling in 10-24-year-olds. Front Psychiatry. 2025. [CITATION NEEDED]
[2] Cuijpers P, Smit F. Subthreshold depression as a risk indicator for major depressive disorder: a systematic review. Acta Psychiatr Scand. 2004;109(5):325-331. doi:10.1111/j.1600-0447.2004.00301.x
[3] Li J, et al. Resilience, neuroticism, attentional bias, and depression in Chinese college students. Front Psychol. 2022. [CITATION NEEDED]
[4] DDNet: a hybrid machine-learning model for depression detection in college students. IEEE Access. 2025. [CITATION NEEDED]
[5] Machine-learning prediction of depressive-symptom risk in Chinese college students. Front Psychiatry. 2025. [CITATION NEEDED]
[6] Multi-view graph representation learning for improved depression grading. Brain Inform. 2024. [CITATION NEEDED]
[7] Xu C, Tao D, Xu C. A survey on multi-view learning. arXiv:1304.5634. 2013. doi:10.48550/arXiv.1304.5634
[8] Guo C, Pleiss G, Sun Y, Weinberger KQ. On calibration of modern neural networks. arXiv:1706.04599. 2017.
[9] Gibbons RD, et al. The computerized adaptive test for depression (CAT-DI). Arch Gen Psychiatry. 2012;69(11):1104-1112. doi:10.1001/archgenpsychiatry.2012.14
[10] Wolpert DH. Stacked generalization. Neural Netw. 1992;5(2):241-259. doi:10.1016/S0893-6080(05)80023-1
[11] Furlanello T, Lipton ZC, Tschannen M, Itti L, Ansuini A. Born again neural networks. arXiv:1805.04770. 2018.
[12] Hinton G, Vinyals O, Dean J. Distilling the knowledge in a neural network. arXiv:1503.02531. 2015.
[13] Szegedy C, Vanhoucke V, Ioffe S, Shlens J, Wojna Z. Rethinking the Inception architecture for computer vision. CVPR. 2016. arXiv:1512.00567.
[14] Muller R, Kornblith S, Hinton GE. When does label smoothing help? arXiv:1906.02629. 2019.
[15] Gal Y, Ghahramani Z. Dropout as a Bayesian approximation: representing model uncertainty in deep learning. arXiv:1506.02142. 2016.
[16] Lakshminarayanan B, Pritzel A, Blundell C. Simple and scalable predictive uncertainty estimation using deep ensembles. arXiv:1612.01474. 2017.
"""

REF_ZH = """[1] 全球 10-24 岁抑郁负担与早期风险模型. Frontiers in Psychiatry. 2025. [CITATION NEEDED]
[2] Cuijpers & Smit (2004). 亚阈值抑郁作为 MDD 风险指示. Acta Psychiatr Scand 109(5):325-331. 2004. doi:10.1111/j.1600-0447.2004.00301.x
[3] Li et al. (2022). 心理韧性/神经质/注意偏倚与中国大学生抑郁. Frontiers in Psychology. 2022. [CITATION NEEDED]
[4] DDNet：大学生抑郁检测的混合 ML 模型. IEEE Access. 2025. [CITATION NEEDED]
[5] 中国大学生抑郁症状风险 ML 预测. Frontiers in Psychiatry. 2025. [CITATION NEEDED]
[6] 多视图图表示提升抑郁分级. Brain Informatics. 2024. [CITATION NEEDED]
[7] Xu, Tao & Xu (2013). A Survey on Multi-View Learning. arXiv:1304.5634. 2013. doi:10.48550/arXiv.1304.5634
[8] Guo et al. (2017). 现代神经网络校准. arXiv:1706.04599. 2017.
[9] Gibbons et al. (2012). CAT-DI 计算机化自适应抑郁测验. Arch Gen Psychiatry 69(11):1104-1112. 2012. doi:10.1001/archgenpsychiatry.2012.14
[10] Wolpert (1992). Stacked Generalization. Neural Networks 5(2):241-259. 1992. doi:10.1016/S0893-6080(05)80023-1
[11] Furlanello et al. (2018). Born-Again Networks（自蒸馏）. arXiv:1805.04770. 2018.
[12] Hinton et al. (2015). 知识蒸馏（Distilling the Knowledge）. arXiv:1503.02531. 2015.
[13] Szegedy et al. (2016). Rethinking Inception（标签平滑）. arXiv:1512.00567. 2016.
[14] Muller et al. (2019). When Label Smoothing Helps. arXiv:1906.02629. 2019.
[15] Gal & Ghahramani (2016). Dropout 即贝叶斯近似（MC Dropout 不确定性）. arXiv:1506.02142. 2016.
[16] Lakshminarayanan et al. (2017). 集成不确定性（深集成）. arXiv:1612.01474. 2017.
"""


def rebuild_refs(text, block):
    """Replace everything after '## References' with the canonical block."""
    idx = text.find("## References")
    if idx == -1:
        raise RuntimeError("## References not found")
    head = text[:idx]
    return head + "## References\n\n" + block


# ============================ EN =============================================
with io.open(EN, encoding="utf-8") as f:
    en = f.read()

# L46: self-distillation [8,9] -> [11,12]; label smoothing [9,10] -> [13,14]
en = en.replace("self-distillation signal [8, 9]", "self-distillation signal [11, 12]")
en = en.replace("global label smoothing [9, 10]", "global label smoothing [13, 14]")
# L60: broken token -> [15,16]
en = en.replace("[R21, R??13]", "[15, 16]")
en = rebuild_refs(en, REF_EN)

with io.open(EN, "w", encoding="utf-8") as f:
    f.write(en)

# ============================ ZH =============================================
with io.open(ZH, encoding="utf-8") as f:
    zh = f.read()

# Split body (before References) so we never touch the ref list with numeric remap
ref_idx = zh.find("## References")
body = zh[:ref_idx]
refs_old = zh[ref_idx:]

# -- Step A: phrase-level fixes for ambiguous tokens (unique contexts) ---------
body = body.replace("自蒸馏信号 [4, 5]", "自蒸馏信号 [11, 12]")
body = body.replace("全局标签平滑 [6, 7]", "全局标签平滑 [13, 14]")
body = body.replace("校准不良 [4]", "校准不良 [8]")
body = body.replace("堆叠泛化（stacked generalization）[8]", "堆叠泛化（stacked generalization）[10]")
body = body.replace("投票更精细的替代 [8]", "投票更精细的替代 [10]")
body = body.replace("[R21, R??13]", "[15, 16]")

# -- Step B: SINGLE-PASS numeric remap (no cascade) ----------------------------
remap = {1: 3, 2: 7, 3: 2, 5: 9, 9: 5}
pat = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")

def _sub(m):
    nums = [int(x) for x in m.group(1).split(",")]
    out = [str(remap.get(n, n)) for n in nums]
    return "[" + ", ".join(out) + "]"

body = pat.sub(_sub, body)

zh = body.rstrip("\n") + "\n\n## References\n\n" + REF_ZH

with io.open(ZH, "w", encoding="utf-8") as f:
    f.write(zh)

print("DONE. EN + ZH written.")
