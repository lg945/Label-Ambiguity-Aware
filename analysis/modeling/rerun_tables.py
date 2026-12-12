# -*- coding: utf-8 -*-
"""Re-run EVERY numeric result quoted in Results under the SAME strict nested
protocol as rerun_nested.py (scaler / all fitting confined to outer training
folds). Produces analysis/out/rerun/tables.json for the old->new comparison.

Covers: Table 1 flat baselines + single views; view-combination AUC and the
84-student reference-set recovery; DCA net benefit; Brier. Short-form nested
selection is deliberately NOT recomputed here (proposed for withdrawal from
the main text; pending author decision).
"""
import os, sys, json
import numpy as np
import pyreadstat
sys.path.insert(0, os.path.dirname(__file__))
from rerun_nested import load_main, ROOT, OUT, SEED, N_EST
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import (RandomForestClassifier, GradientBoostingClassifier,
                              HistGradientBoostingClassifier)
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import roc_auc_score, brier_score_loss


def flat_models():
    m = {
        "LR": LogisticRegression(max_iter=2000),
        "RF": RandomForestClassifier(n_estimators=N_EST, random_state=SEED, n_jobs=1),
        "SVM_RBF": SVC(kernel="rbf", probability=True, random_state=SEED),
        "MLP": MLPClassifier(max_iter=300, random_state=SEED),
        "GB_sklearn": GradientBoostingClassifier(random_state=SEED),
        "HGB_sklearn": HistGradientBoostingClassifier(random_state=SEED),
    }
    try:
        from xgboost import XGBClassifier
        m["XGB"] = XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05,
                                 subsample=0.9, colsample_bytree=0.9,
                                 eval_metric="logloss", random_state=SEED, n_jobs=1)
    except Exception as e:
        print("XGB unavailable:", e, flush=True)
    try:
        from lightgbm import LGBMClassifier
        m["LGBM"] = LGBMClassifier(n_estimators=300, learning_rate=0.05,
                                   num_leaves=15, random_state=SEED, n_jobs=1,
                                   verbose=-1)
    except Exception as e:
        print("LGBM unavailable:", e, flush=True)
    return m


def oof_for(cols, X, y, model, skf):
    """Strictly nested OOF: scaler fitted inside each training fold only."""
    Xs = X[:, cols]
    p = np.zeros(len(y))
    for tr, te in skf.split(Xs, y):
        sc = StandardScaler().fit(Xs[tr])
        a, b = sc.transform(Xs[tr]), sc.transform(Xs[te])
        clf = model.fit(a, y[tr])
        p[te] = clf.predict_proba(b)[:, 1]
    return p


def net_benefit(ytrue, p, thr):
    pred = (p >= thr).astype(int)
    tp = ((pred == 1) & (ytrue == 1)).sum()
    fp = ((pred == 1) & (ytrue == 0)).sum()
    n = len(ytrue)
    return tp / n - (fp / n) * (thr / (1 - thr))


def main():
    X, y, sds, cols = load_main()
    skf = StratifiedKFold(5, shuffle=True, random_state=SEED)
    N = len(y)
    views = {"CDRISC": list(range(0, 25)), "APNI": list(range(25, 47)),
             "EPQ": list(range(47, 71)), "SAS": list(range(71, 91))}

    # ---- double-negative population and the 84-student reference set ----
    d, _ = pyreadstat.read_sav(os.path.join(ROOT, "data", "梦美.sav"),
                               output_format="dict", usecols=["SDSbz", "SASbz"])
    sdsbz = np.array([np.nan if v is None else float(v) for v in d["SDSbz"]])
    sasbz = np.array([np.nan if v is None else float(v) for v in d["SASbz"]])
    below_both = (sdsbz < 53) & (sasbz < 50)
    nested = np.load(os.path.join(OUT, "main_nested_oof.npz"))
    soft_oof, hard_oof = nested["soft"], nested["hard"]
    thr_ref = np.quantile(soft_oof[below_both], 0.90)
    ref84 = below_both & (soft_oof >= thr_ref)
    n_ref = int(ref84.sum())

    # ---- Table 1: flat baselines (all 91 items) ----
    flat = {}
    for name, mdl in flat_models().items():
        p = oof_for(list(range(91)), X, y, mdl, skf)
        flat[name] = {"auc": round(float(roc_auc_score(y, p)), 4),
                      "brier": round(float(brier_score_loss(y, p)), 4)}
        print("flat %-12s AUC=%.4f" % (name, flat[name]["auc"]), flush=True)

    # ---- single views ----
    single = {}
    for v, c in views.items():
        p = oof_for(c, X, y, LogisticRegression(max_iter=2000), skf)
        single[v] = round(float(roc_auc_score(y, p)), 4)
        print("single %-8s AUC=%.4f" % (v, single[v]), flush=True)

    # ---- view combinations: AUC + recovery of the fixed reference set ----
    from itertools import combinations
    combos = {}
    for k in range(1, 5):
        for names in combinations(views.keys(), k):
            c = [i for nm in names for i in views[nm]]
            p = oof_for(c, X, y, LogisticRegression(max_iter=2000), skf)
            key = "+".join(names)
            # top-decile within double-negative students, using this model's own OOF
            t = np.quantile(p[below_both], 0.90)
            flag = below_both & (p >= t)
            combos[key] = {"auc": round(float(roc_auc_score(y, p)), 4),
                           "recover_ref84": int((flag & ref84).sum()),
                           "recover_frac": round(float((flag & ref84).sum() / n_ref), 3)}
    print("view combos done (%d)" % len(combos), flush=True)

    # ---- DCA on the whole cohort (NOT evidence for the double-negative subgroup) ----
    grid = np.round(np.arange(0.01, 0.51, 0.01), 2)
    nb_soft = [round(float(net_benefit(y, soft_oof, t)), 4) for t in grid]
    nb_all = [round(float(net_benefit(y, np.ones(N), t)), 4) for t in grid]

    res = {
        "protocol": "Strict nested 5-fold (seed 42): scaler and every fit confined to "
                    "outer training folds. NOT directly comparable with the original "
                    "Table 1 (which used full-sample scaling / precomputed teacher OOF).",
        "n": N, "n_depressive": int(y.sum()), "n_double_negative": int(below_both.sum()),
        "reference_set": {"n": n_ref,
                          "definition": "SDSbz<53 & SASbz<50 & top-decile STRICT-NESTED soft-label risk",
                          "mean_sdsbz": round(float(sdsbz[ref84].mean()), 2),
                          "mean_sdsbz_other_neg": round(float(sdsbz[below_both & ~ref84].mean()), 2)},
        "ensemble_auc": {"soft": round(float(roc_auc_score(y, soft_oof)), 4),
                         "hard": round(float(roc_auc_score(y, hard_oof)), 4)},
        "ensemble_brier": {"soft": round(float(brier_score_loss(y, soft_oof)), 4),
                           "hard": round(float(brier_score_loss(y, hard_oof)), 4)},
        "flat_baselines": flat,
        "single_views": single,
        "view_combinations": combos,
        "dca": {"thresholds": grid.tolist(), "net_benefit_soft": nb_soft,
                "net_benefit_treat_all": nb_all,
                "caveat": "Whole-cohort DCA cannot establish referral benefit in the "
                          "double-negative subgroup, where every reference outcome is negative."},
        "short_form": "NOT recomputed. Proposal: withdraw from main text (R1-4, R3-6); "
                      "retain as exploratory in Additional file 1 without the 0.932 vs 0.927 claim.",
    }
    json.dump(res, open(os.path.join(OUT, "tables.json"), "w"), indent=2)
    print("DONE -> tables.json", flush=True)


if __name__ == "__main__":
    main()
