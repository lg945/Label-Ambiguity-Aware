# -*- coding: utf-8 -*-
"""Build the expanded 45-reference list, remap in-text citations, and emit
markdown reference blocks + an Excel verification sheet.

REFS is the single source of truth. Vancouver (numbered) style.
Foreign titles kept in English in BOTH docs (common for CN journals);
Chinese papers keep Chinese title.
"""
import re, os

REFS = [
 (1,  "GBD 2019 Mental Disorders Collaborators", 2022,
  "Global, regional, and national burden of 12 mental disorders in 204 countries and territories, 1990-2019: a systematic analysis for the Global Burden of Disease Study 2019",
  "Lancet Psychiatry", "9(2):137-150", "10.1016/S2215-0366(21)00395-3", ""),
 (2,  "Zung WWK", 1965,
  "A Self-Rating Depression Scale",
  "Arch Gen Psychiatry", "12(1):63-70", "10.1001/archpsyc.1965.01720310065008", "verify pages"),
 (3,  "Zung WWK", 1971,
  "A rating instrument for anxiety disorders",
  "Psychosomatics", "12(6):371-379", "10.1016/S0033-3182(71)71479-0", "verify doi/pages"),
 (4,  "Connor KM, Davidson JRT", 2003,
  "Development of a new resilience scale: the Connor-Davidson Resilience Scale (CD-RISC)",
  "Depress Anxiety", "18(2):76-82", "10.1002/da.10113", ""),
 (5,  "Eysenck HJ, Eysenck SBG", 1975,
  "Manual of the Eysenck Personality Questionnaire",
  "London: Hodder & Stoughton", "", "", "book, no DOI"),
 (6,  "Cuijpers P, Smit F", 2004,
  "Subthreshold depression as a risk indicator for major depressive disorder: a systematic review",
  "Acta Psychiatr Scand", "109(5):325-331", "10.1111/j.1600-0447.2004.00301.x", ""),
 (7,  "Wang M, Li J, Yan G, Lei T, Rong W, Sun L", 2022,
  "The relationship between psychological resilience, neuroticism, attentional bias, and depressive symptoms in college Chinese students",
  "Front Psychol", "13:884016", "10.3389/fpsyg.2022.884016", "data source"),
 (8,  "Krumpal I", 2013,
  "Determinants of social desirability bias in sensitive surveys: a literature review",
  "Qual Quant", "47(4):2025-2047", "10.1007/s11135-011-9640-9", ""),
 (9,  "Gibbons RD, Weiss DJ, Kupfer DJ, et al.", 2012,
  "The computerized adaptive test for depression (CAT-DI)",
  "Arch Gen Psychiatry", "69(11):1104-1112", "10.1001/archgenpsychiatry.2012.14", ""),
 (10, "Lundberg SM, Lee SI", 2017,
  "A unified approach to interpreting model predictions",
  "Adv Neural Inf Process Syst", "30:4765-4774", "arXiv:1705.07874", "NIPS 2017; no Crossref DOI"),
 (11, "DeLong ER, DeLong DM, Clarke-Pearson DL", 1988,
  "Comparing the areas under two or more correlated receiver operating characteristic curves: a nonparametric approach",
  "Biometrics", "44(3):837-845", "10.2307/2531595", ""),
 (12, "Vickers AJ, Elkin EB", 2006,
  "Decision curve analysis: a novel method for evaluating prediction models",
  "Med Decis Making", "26(6):565-574", "10.1177/0272989x06295361", ""),
 (13, "Guo C, Pleiss G, Sun Y, Weinberger KQ", 2017,
  "On calibration of modern neural networks",
  "Proc 34th Int Conf Mach Learn (ICML)", "", "arXiv:1706.04599", ""),
 (14, "Niculescu-Mizil A, Caruana R", 2005,
  "Predicting good probabilities with supervised learning",
  "Proc 22nd Int Conf Mach Learn (ICML)", "863-870", "10.1145/1102351.1102430", ""),
 (15, "Wolpert DH", 1992,
  "Stacked generalization",
  "Neural Netw", "5(2):241-259", "10.1016/S0893-6080(05)80023-1", ""),
 (16, "Xu C, Tao D, Xu C", 2013,
  "A survey on multi-view learning",
  "arXiv:1304.5634", "", "10.48550/arXiv.1304.5634", ""),
 (17, "Furlanello T, Lipton ZC, Tschannen M, Itti L, Ansuini A", 2018,
  "Born again neural networks",
  "Proc 35th Int Conf Mach Learn (ICML)", "", "arXiv:1805.04770", ""),
 (18, "Hinton G, Vinyals O, Dean J", 2015,
  "Distilling the knowledge in a neural network",
  "arXiv:1503.02531", "", "", ""),
 (19, "Szegedy C, Vanhoucke V, Ioffe S, Shlens J, Wojna Z", 2016,
  "Rethinking the Inception architecture for computer vision",
  "Proc IEEE Conf Comput Vis Pattern Recognit (CVPR)", "", "arXiv:1512.00567", ""),
 (20, "Muller R, Kornblith S, Hinton GE", 2019,
  "When does label smoothing help?",
  "arXiv:1906.02629", "", "", ""),
 (21, "Gal Y, Ghahramani Z", 2016,
  "Dropout as a Bayesian approximation: representing model uncertainty in deep learning",
  "arXiv:1506.02142", "", "", ""),
 (22, "Lakshminarayanan B, Pritzel A, Blundell C", 2017,
  "Simple and scalable predictive uncertainty estimation using deep ensembles",
  "arXiv:1612.01474", "", "", ""),
 (23, "Grinsztajn L, Oyallon E, Varoquaux G", 2022,
  "Why do tree-based models still outperform deep learning on typical tabular data?",
  "Adv Neural Inf Process Syst", "35", "arXiv:2207.08815", ""),
 (24, "Ebert DD, Buntrock C, Mortier P, Auerbach RP, et al.", 2018,
  "Prediction of major depressive disorder onset in college students",
  "Depress Anxiety", "36:294-304", "10.1002/da.22867", ""),
 (25, "Mumenin N, Abu Yousuf M, Alassafi MO, Mostafa Monowar M, Abdul Hamid M", 2025,
  "DDNet: a robust and reliable hybrid machine learning model for effective detection of depression among university students",
  "IEEE Access", "13:49334-49353", "10.1109/ACCESS.2025.3552041", ""),
 (26, "Yu C, Kong X, Yu W, Ni X, Chen J, Liao X", 2025,
  "Machine learning models for predicting the risk of depressive symptoms in Chinese college students",
  "Front Psychiatry", "16:1648585", "10.3389/fpsyt.2025.1648585", ""),
 (27, "Agarwal N, Dias G, Dollfus S", 2024,
  "Multi-view graph-based interview representation to improve depression level estimation",
  "Brain Inform", "11(1)", "10.1186/s40708-024-00227-w", ""),
 (28, "Franco P, Montalba C, Caulier-Cisterna R, Milovic C, Gonzalez A, Ramirez-Mahaluf JP, Undurraga J, Salas R, Crossley N, Tejos C, Uribe S", 2025,
  "Interpretable machine learning model for characterizing magnetic susceptibility-based biomarkers in first episode psychosis",
  "Comput Methods Programs Biomed", "272:109067", "10.1016/j.cmpb.2025.109067", "CMPB mimic"),
 (29, "Zhang H, Wang H, Han S, Li W, Zhuang L", 2023,
  "Detecting depression tendency with multimodal features",
  "Comput Methods Programs Biomed", "240:107702", "10.1016/j.cmpb.2023.107702", "CMPB mimic"),
 (30, "Li X, Yi X, Ye J, Zheng Y, Wang Q", 2024,
  "SFTNet: a microexpression-based method for depression detection",
  "Comput Methods Programs Biomed", "243:107923", "10.1016/j.cmpb.2023.107923", "CMPB mimic"),
 (31, "Wei Y, Qin S, Liu F, Liu R, Zhou Y, Chen Y, Xiong X, Zheng W, Ji G, Meng Y, Wang F, Zhang R", 2025,
  "Acoustic-based machine learning approaches for depression detection in Chinese university students",
  "Front Public Health", "13:1561332", "10.3389/fpubh.2025.1561332", "Chinese-college mimic"),
 (32, "Nemesure MD, Heinz MV, Huang R, Jacobson NC", 2021,
  "Predictive modeling of depression and anxiety using electronic health records and a novel machine learning approach with artificial intelligence",
  "Sci Rep", "11:1980", "10.1038/s41598-021-81368-4", ""),
 (33, "Vu T, Dawadi R, Yamamoto M, Tay JT, Watanabe N, Kuriya Y", 2025,
  "Prediction of depressive disorder using machine learning approaches: findings from the NHANES",
  "BMC Med Inform Decis Mak", "25", "10.1186/s12911-025-02903-1", "verify article no."),
 (34, "Li R, Wang X, Luo L, Yuan Y", 2024,
  "Identifying the most crucial factors associated with depression based on interpretable machine learning: a case study from CHARLS",
  "Front Psychol", "15:1392240", "10.3389/fpsyg.2024.1392240", ""),
 (35, "Kim GM, Cha S, Jung M, Kim S", 2025,
  "Machine learning prediction of depression in culturally diverse families: findings from the Korea Community Health Survey",
  "Front Public Health", "13:1666084", "10.3389/fpubh.2025.1666084", ""),
 (36, "Guo Y, Lu H, Chen A, Guo J, Lai Y, Lu Z", 2025,
  "The burden of depressive disorder among the global 10-24 age group and the construction of an early risk factors model",
  "Front Psychiatry", "16:1594074", "10.3389/fpsyt.2025.1594074", ""),
 (37, "Calle P, Bates A, Reynolds JC, Liu Y, Cui H, Ly S, Wang C, Zhang Q, de Armendi AJ, Shettar SS, Fu K-M, Tang Q, Pan C", 2025,
  "Integration of nested cross-validation, automated hyperparameter optimization, and high-performance computing to reduce and quantify the variance of test performance estimation of deep learning models",
  "Comput Methods Programs Biomed", "", "10.1016/j.cmpb.2025.109063", "verify vol/pages"),
 (38, "Liu C, Yu S", 2026,
  "Students' stress prediction and explainable analysis based on improved decision trees",
  "Front Psychol", "16:1684529", "10.3389/fpsyg.2025.1684529", ""),
 (39, "Wanjari S, Thakre M, Asole AJ, Raut S, Adu-Duodu K, Li Y, Wilson S", 2026,
  "PsyBridge: a hybrid intelligent framework for multi-dimensional mental health assessment and decision support",
  "arXiv preprint", "", "", "preprint; verify arXiv ID"),
 (40, "Lu J, Liao B, Liu Y, Chen H", 2025,
  "Interpretable ICO fraud prediction model by fusing multi-source heterogeneous data (融合多源异构数据的ICO欺诈预测与可解释分析模型)",
  "J Appl Res Comput (计算机应用研究)", "", "10.19734/j.issn.1001-3695.2024.05.0220", "Chinese"),
 (41, "Huang X, Ye J, Liu C, Zeng Q, Guo W, Guo Z", 2025,
  "A Stacking-SHAP ensemble method for landslide susceptibility prediction with high accuracy and interpretability (一种兼具精度与可解释性的Stacking-SHAP滑坡易发性预测集成方法)",
  "Acta Geod Cartogr Sin (测绘学报)", "54(10):1826-1840", "10.11947/j.AGCS.2025.20250139", "Chinese; key mimic"),
 (42, "Li S, Diao Y, Zhang H, Yang L, Lin H, Fan X", 2025,
  "Hierarchical data augmentation based multi-dimensional feature fusion for social media depression recognition (基于层次数据增强的多维度特征融合社交媒体抑郁症识别)",
  "Comput Eng Appl (计算机工程与应用)", "61(19)", "10.3778/j.issn.1002-8331.2406-0368", "Chinese"),
 (43, "Zhang S, Qiu J, Zhao X, Xiao K, Chen X, Mao K", 2026,
  "Edge-vision depression screening via global-local feature fusion (全局-局部特征融合驱动的抑郁症筛查方法研究)",
  "J Electron Inf Technol (电子与信息学报)", "48(1):321-334", "10.11999/JEIT250035", "Chinese; verify vol/pages"),
 (44, "Zhou Y, Wang H, Ren Y, Hu X", 2019,
  "Multi-feature fusion method for depression tendency recognition (多特征融合的抑郁倾向识别方法)",
  "J Comput Appl (计算机应用)", "39(1):168-175", "10.11772/j.issn.1001-9081.2018051180", "Chinese; verify vol/pages"),
 (45, "Mishra S, et al.", 2025,
  "An emotionally intelligent haptic system - anxiety detection",
  "Comput Methods Programs Biomed", "260:108590", "10.1016/j.cmpb.2025.108590", "CMPB"),
]

def md_block():
    lines = []
    for num, aus, yr, title, jour, vp, doi, note in REFS:
        line = f"[{num}] {aus}. {title}. {jour}."
        if vp:
            line += f" {yr};{vp}."
        else:
            line += f" {yr}."
        if doi:
            line += f" doi:{doi}"
        lines.append(line)
    return "\n".join(lines) + "\n"

# ---- remap in-text citations (body only, before References header) ----
OLD2NEW = {1:1,2:6,3:7,4:25,5:26,6:27,7:16,8:13,9:9,10:15,11:17,12:18,
           13:19,14:20,15:21,16:22,17:8,18:24,19:23}

def remap_body(head):
    def repl(m):
        inner = m.group(1)
        nums = [int(x) for x in re.split(r"\s*,\s*", inner)]
        new = [str(OLD2NEW.get(n, n)) for n in nums]
        return "[" + ",".join(new) + "]"
    return re.sub(r"\[(\d+(?:\s*,\s*\d+)*)\]", repl, head)

for md_path, header in [("paper/P1_zh.md","## References")]:
    txt = open(md_path, encoding="utf-8").read()
    if header not in txt:
        print("WARN header not found:", md_path, header); continue
    head, tail = txt.split("\n"+header+"\n", 1)
    new_head = remap_body(head)
    new_txt = new_head + "\n" + header + "\n" + md_block()
    open(md_path, "w", encoding="utf-8").write(new_txt)
    print("updated", md_path, "| refs now:", len(REFS))

# save markdown block for inspection
open("analysis/out/refs_block.txt","w",encoding="utf-8").write(md_block())
print("wrote analysis/out/refs_block.txt")
