# -*- coding: utf-8 -*-
"""补跑外部概念复现并保存逐人折外预测，用于按新数据重画 Figure S1-S4。

与 rerun_external_final.py 完全相同的协议（300 树、严格嵌套、A/B 两版本只差一列），
唯一区别是每个版本的 out-of-fold 预测被保存下来。
输出 analysis/out/rerun/external_oof.npz（含 A/B 预测、标签、折号）。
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
    oofs, fold_id = {}, np.full(len(y), -1, dtype=int)
    metrics = {}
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
            if vname.startswith("A_"):
                fold_id[te] = fi
            print("%s fold %d done" % (vname, fi), flush=True)
        oofs[vname] = oof
        metrics[vname] = {"auc": round(float(roc_auc_score(y, oof)), 4),
                          "brier": round(float(brier_score_loss(y, oof)), 4)}
        print("%s AUC=%.4f" % (vname, metrics[vname]["auc"]), flush=True)

    np.savez_compressed(os.path.join(OUT, "external_oof.npz"),
                        A=oofs["A_including_phq_item_times"],
                        B=oofs["B_excluding_phq_item_times"],
                        y=y, fold_id=fold_id)
    json.dump({"metrics": metrics,
               "delta_A_minus_B": round(metrics["A_including_phq_item_times"]["auc"] -
                                        metrics["B_excluding_phq_item_times"]["auc"], 4),
               "note": "Strictly nested, 300 trees. OOF predictions saved for "
                       "redrawing Figure S1-S4 with the revised protocol."},
              open(os.path.join(OUT, "external_oof.json"), "w"), indent=2)
    print("SAVED external_oof.npz", flush=True)
    print(json.dumps(metrics, indent=2), flush=True)


if __name__ == "__main__":
    main()
