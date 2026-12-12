# -*- coding: utf-8 -*-
"""附件用：严格嵌套、300 棵树的外部概念复现，两个特征版本同协议对照。

版本 A：完整四视图（含抑郁问卷逐题作答时间）
版本 B：排除抑郁问卷逐题作答时间（第三位审稿人要求的版本）
两版本使用完全相同的折、相同的学习器与树数，因此差值可直接归因于字段排除。

输出 analysis/out/rerun/external_final.json
"""
import os, sys, json
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from rerun_nested import ROOT, OUT, SEED, teacher_oof
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor, StackingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import roc_auc_score, brier_score_loss

N_EST, NJOBS = 300, 2


def make_stack():
    return StackingRegressor(
        estimators=[("rf", RandomForestRegressor(n_estimators=N_EST,
                                                 random_state=SEED, n_jobs=NJOBS)),
                    ("lr", LinearRegression())],
        final_estimator=LinearRegression(), passthrough=False, n_jobs=NJOBS)


def main():
    df = pd.read_csv(os.path.join(ROOT, "data", "external", "xinxiang_merged.csv"))
    y = (df["phq_score"].to_numpy() >= 10).astype(int)
    gad = [f"gad_question{i}" for i in range(1, 8)]
    pss = [f"pss_question{i}" for i in range(1, 15)]
    isi = [f"isi_question{i}" for i in range(1, 8)]
    rt = {}
    for name, nq in [("phq", 9), ("gad", 7), ("isi", 7), ("pss", 14)]:
        tc = [f"{name}_time{i}" for i in range(1, nq + 1)]
        rt[name] = df[tc].mean(axis=1).to_numpy()

    def mat(cols):
        return np.nan_to_num(df[cols].to_numpy().astype(float))

    versions = {
        "A_including_phq_item_times": np.column_stack(
            [rt[k] for k in ["phq", "gad", "isi", "pss"]]),
        "B_excluding_phq_item_times": np.column_stack(
            [rt[k] for k in ["gad", "isi", "pss"]]),
    }
    skf = StratifiedKFold(5, shuffle=True, random_state=SEED)
    out = {}
    for vname, rtmat in versions.items():
        blocks = [mat(gad), mat(pss), mat(isi), rtmat]
        oof = np.zeros(len(y))
        for fi, (tr, te) in enumerate(skf.split(blocks[0], y)):
            Xtr, Xte = [], []
            for b in blocks:
                sc = StandardScaler().fit(b[tr])
                Xtr.append(sc.transform(b[tr])); Xte.append(sc.transform(b[te]))
            Xtr, Xte = np.hstack(Xtr), np.hstack(Xte)
            p_tr = teacher_oof(Xtr, y[tr], n_est=N_EST, inner_seed=101)
            m = make_stack().fit(Xtr, p_tr)
            oof[te] = np.clip(m.predict(Xte), 0, 1)
            print("%s fold %d done" % (vname, fi), flush=True)
        out[vname] = {"auc": round(float(roc_auc_score(y, oof)), 4),
                      "brier": round(float(brier_score_loss(y, oof)), 4)}
        print("%s AUC=%.4f" % (vname, out[vname]["auc"]), flush=True)

    res = {
        "purpose": "Strictly nested, 300-tree cross-instrument conceptual replication "
                   "for the revised Additional file. The two versions differ ONLY in whether "
                   "PHQ-9 item response times are included; folds, learner and tree count "
                   "are identical, so the AUC difference is attributable to that field alone.",
        "n": int(len(y)), "n_cases": int(y.sum()),
        "label": "PHQ-9 >= 10",
        "views": "GAD-7 (7 items), 14-item PSS (14 items), ISI (7 items), "
                 "mean questionnaire item response times (4 or 3 columns)",
        "naming": "The released stress instrument has 14 items (not PSS-10); the time "
                  "variables are questionnaire item response times (not a cognitive task battery). "
                  "This is conceptual replication of the workflow, not external validation "
                  "of the internal model or of the short form; AUCs are not compared across cohorts.",
        "versions": out,
        "delta_A_minus_B": round(out["A_including_phq_item_times"]["auc"] -
                                 out["B_excluding_phq_item_times"]["auc"], 4),
        "old_manuscript_claim": "0.966 (loose protocol, full-sample scaling / in-sample calibration) "
                                "is withdrawn and NOT replaced by any cross-cohort comparison.",
    }
    json.dump(res, open(os.path.join(OUT, "external_final.json"), "w"), indent=2)
    print(json.dumps(res, indent=2), flush=True)


if __name__ == "__main__":
    main()
