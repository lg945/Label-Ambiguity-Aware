#!/usr/bin/env python3
"""Build a submission-ready figures package for Editorial Manager.

Copies every figure used in the paper (main Fig. 1-10, external
validation Fig. S1-S4, and the graphical abstract) into
analysis/figures_submission/ with paper-numbered names, and zips the
folder to analysis/figures_submission.zip.

Both the combined ("组合图") and the individual panel ("原图") source
files are included so the editor can use either.

Usage: python make_figures_zip.py
"""
import os
import shutil
import zipfile

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "analysis", "figures")
DST = os.path.join(BASE, "analysis", "figures_submission")
ZIP = os.path.join(BASE, "analysis", "figures_submission.zip")

# (source png, target name)  -- combined figure first, then its panels
FIGURES = [
    ("fig1_viewcorr.png", "Figure_1_InterViewCorrelations.png"),
    ("fig9_softlabel.png", "Figure_2_SoftLabel.png"),
    ("fig9_softlabel_A.png", "Figure_2a_SDSvsSoftLabel.png"),
    ("fig9_softlabel_B.png", "Figure_2b_HardVsSoftDistribution.png"),
    ("fig2_framework.png", "Figure_3_Pipeline.png"),
    ("fig4_cohort.png", "Figure_4_CohortFlow.png"),
    ("fig3_viewcombos.png", "Figure_5_ViewCombos.png"),
    ("fig3_viewcombos_A.png", "Figure_5a_AUC.png"),
    ("fig3_viewcombos_B.png", "Figure_5b_Recovery.png"),
    ("fig3_viewcombos_C.png", "Figure_5c_SASplusNonAnxiety.png"),
    ("fig3_viewcombos_D.png", "Figure_5d_LeaveOneOutDrop.png"),
    ("fig7_utility.png", "Figure_6_ModelUtility.png"),
    ("fig7_utility_A.png", "Figure_6a_ROC.png"),
    ("fig7_utility_B.png", "Figure_6b_Calibration.png"),
    ("fig7_utility_C.png", "Figure_6c_DCA.png"),
    ("fig5_groups.png", "Figure_7_SDSvsSAS.png"),
    ("fig5_groups_A.png", "Figure_7a_DoubleSubthresholdFlagging.png"),
    ("fig5_groups_B.png", "Figure_7b_DisagreementTertiles.png"),
    ("fig6_interp.png", "Figure_8_Interpretability.png"),
    ("fig6_interp_A.png", "Figure_8a_ViewSHAP.png"),
    ("fig6_interp_B.png", "Figure_8b_ItemSHAP.png"),
    ("fig6_interp_C.png", "Figure_8c_SelectionFrequency.png"),
    ("fig6_interp_D.png", "Figure_8d_EfficiencyTradeoff.png"),
    ("fig8_cases.png", "Figure_9_IndividualSHAP.png"),
    ("fig8_cases_A.png", "Figure_9a_AnxietyDriven.png"),
    ("fig8_cases_B.png", "Figure_9b_NeuroticismDriven.png"),
    ("fig8_cases_C.png", "Figure_9c_LowResilienceDriven.png"),
    ("fig8_subgroup.png", "Figure_10_SubgroupRobustness.png"),
    ("fig8_subgroup_A.png", "Figure_10a_AUC.png"),
    ("fig8_subgroup_B.png", "Figure_10b_Recovery.png"),
    ("figE1_discrimination.png", "Figure_S1_ExternalDiscrimination.png"),
    ("figE2_calibration.png", "Figure_S2_ExternalCalibration.png"),
    ("figE3_dca.png", "Figure_S3_ExternalDCA.png"),
    ("figE4_grayzone.png", "Figure_S4_ExternalGrayZone.png"),
    ("fig_ga.png", "Graphical_Abstract.png"),
]


def main():
    if os.path.exists(DST):
        shutil.rmtree(DST)
    os.makedirs(DST, exist_ok=True)

    manifest = ["Submission figures package (named by paper figure number)\n",
                "Combined figures and individual panels are both included.\n"]
    missing = []
    for src, tgt in FIGURES:
        sp = os.path.join(SRC, src)
        if not os.path.exists(sp):
            missing.append(src)
            continue
        shutil.copy(sp, os.path.join(DST, tgt))
        manifest.append("  %-45s <- %s\n" % (tgt, src))
    manifest_path = os.path.join(DST, "MANIFEST.txt")
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write("".join(manifest))

    if os.path.exists(ZIP):
        os.remove(ZIP)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(DST):
            for fn in sorted(files):
                fp = os.path.join(root, fn)
                z.write(fp, os.path.relpath(fp, DST))

    print("Copied %d figures into %s" % (len(FIGURES) - len(missing), DST))
    print("Zip written: %s" % ZIP)
    if missing:
        print("WARNING missing source files: %s" % ", ".join(missing))


if __name__ == "__main__":
    main()
