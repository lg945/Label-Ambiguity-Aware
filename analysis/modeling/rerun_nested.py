# -*- coding: utf-8 -*-
"""First-round revision reruns.

--part main     Strictly nested CV for the internal cohort (R1-5, R2-4/6, R3-2/5).
                Hard / soft / continuous-SDS comparators use the IDENTICAL learner,
                folds and predictors; only the target changes.
--part external Feature-leakage sensitivity for the Xinxiang cross-instrument
                replication (R2-3, R3-4): does excluding PHQ-9 item response times
                change the AUC? Also reports held-out calibration.

All model-development steps (scaling, teacher OOF, stack fitting, isotonic fit,
thresholding) are confined to the outer training fold. Fold membership is written
out so a reviewer can see which students each step could access.
"""
import os, sys, json, argparse
import numpy as np
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import (RandomForestClassifier, RandomForestRegressor,
                              StackingRegressor)
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import roc_auc_score, brier_score_loss
import pyreadstat

ROOT = r"D:\CC\Claw\sci_cs_paper"
OUT = os.path.join(ROOT, "analysis", "out", "rerun")
os.makedirs(OUT, exist_ok=True)
SEED, N_EST = 42, 300


def load_main():
    d, meta = pyreadstat.read_sav(os.path.join(ROOT, "data", "梦美.sav"),
                                 output_format="dict")
    names = set(meta.column_names)

    def col(c):
        a = np.array([np.nan if v is None else float(v) for v in d[c]])
        return np.where(np.isnan(a), np.nanmedian(a), a)

    views = {"CDRISC": [f"CDRISC{i}" for i in range(1, 26)],
             "APNI": [f"APNI{i}" for i in range(1, 23)],
             "EPQ": [f"EPQ{i}" for i in range(1, 25)],
             "SAS": [f"SAS{i}" for i in range(1, 21)]}
    cols = [c for v in views.values() for c in v]
    missing = [c for c in cols + ["SDSbz"] if c not in names]
    if missing:
        raise SystemExit("missing columns: %s" % missing[:8])
    X = np.column_stack([col(c) for c in cols]).astype(float)
    y = (col("SDSbz") >= 53).astype(int)
    return X, y, col("SDSbz"), cols


def make_stack(n_est=N_EST):
    return StackingRegressor(
        estimators=[("rf", RandomForestRegressor(n_estimators=n_est,
                                                 random_state=SEED, n_jobs=1)),
                    ("lr", LinearRegression())],
        final_estimator=LinearRegression(), passthrough=False)


def teacher_oof(Xtr, ytr, n_est=N_EST, inner_seed=101):
    """Teacher OOF computed ONLY inside the supplied training set."""
    skf = StratifiedKFold(5, shuffle=True, random_state=inner_seed)
    p = np.zeros(len(ytr))
    for itr, ite in skf.split(Xtr, ytr):
        rf = RandomForestClassifier(n_estimators=n_est, random_state=SEED, n_jobs=1)
        rf.fit(Xtr[itr], ytr[itr])
        p[ite] = rf.predict_proba(Xtr[ite])[:, 1]
    return p


def paired_bootstrap_auc(y, a, b, n=2000, seed=7):
    rng = np.random.default_rng(seed)
    idx = np.arange(len(y))
    ds = []
    for _ in range(n):
        s = rng.choice(idx, len(idx), replace=True)
        if len(np.unique(y[s])) < 2:
            continue
        ds.append(roc_auc_score(y[s], a[s]) - roc_auc_score(y[s], b[s]))
    return float(np.mean(ds)), float(np.percentile(ds, 2.5)), float(np.percentile(ds, 97.5))


def calib_slope_intercept(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    z = np.log(p / (1 - p)).reshape(-1, 1)
    lr = LogisticRegression(max_iter=1000).fit(z, y)
    return float(lr.coef_[0, 0]), float(lr.intercept_[0])


def run_main():
    X, y, sds, cols = load_main()
    outer = StratifiedKFold(5, shuffle=True, random_state=SEED)
    oof = {k: np.zeros(len(y)) for k in ["soft", "hard", "cont"]}
    soft_cal = np.zeros(len(y))
    vis = []
    for fi, (tr, te) in enumerate(outer.split(X, y)):
        # scaling fitted on outer-tr only
        sc = StandardScaler().fit(X[tr])
        Xtr, Xte = sc.transform(X[tr]), sc.transform(X[te])
        # teacher OOF strictly inside outer-tr (no test-fold labels ever seen)
        p_tr = teacher_oof(Xtr, y[tr])
        # dev/cal split: isotonic fitted on calibration students inside outer-tr
        dev, cal = train_test_split(np.arange(len(tr)), test_size=0.2,
                                    stratify=y[tr], random_state=fi)
        s = sds[tr]
        sds_norm = (s - s.min()) / max(s.max() - s.min(), 1e-9)
        for name, target in [("soft", p_tr), ("hard", y[tr].astype(float)),
                             ("cont", sds_norm)]:
            m = make_stack().fit(Xtr[dev], target[dev])
            oof[name][te] = np.clip(m.predict(Xte), 0, 1)
            if name == "soft":
                p_cal = np.clip(m.predict(Xtr[cal]), 0, 1)
                iso = IsotonicRegression(out_of_bounds="clip").fit(p_cal, y[tr][cal])
                soft_cal[te] = iso.predict(oof["soft"][te])
        vis.append({"fold": fi, "n_outer_train": len(tr), "n_dev": len(dev),
                    "n_calibration": len(cal), "n_outer_test": len(te),
                    "test_indices": te.tolist()})
        print("main fold %d done (test n=%d)" % (fi, len(te)), flush=True)

    d = paired_bootstrap_auc(y, oof["soft"], oof["hard"])
    res = {
        "visibility": vis,
        "auc": {k: float(roc_auc_score(y, v)) for k, v in oof.items()},
        "auc_soft_calibrated": float(roc_auc_score(y, soft_cal)),
        "brier": {k: float(brier_score_loss(y, v)) for k, v in oof.items()},
        "brier_soft_calibrated": float(brier_score_loss(y, soft_cal)),
        "held_out_calibration_slope_intercept": list(calib_slope_intercept(y, soft_cal)),
        "delta_soft_minus_hard": {
            "point": float(roc_auc_score(y, oof["soft"]) - roc_auc_score(y, oof["hard"])),
            "bootstrap_mean": d[0], "bootstrap_ci95": [d[1], d[2]],
            "note": "CI includes model fitting via paired bootstrap over OOF predictions; "
                    "10-seed variability is NOT sampling uncertainty."},
        "design_note": (
            "Teacher OOF, scaling, stack fitting, isotonic fitting and any thresholding "
            "are confined to the outer training fold. Outer test indices are listed per fold. "
            "Hard, soft and continuous-SDS comparators use the IDENTICAL StackingRegressor, "
            "folds and 91 predictors; only the target differs (R3-2). "
            "Frozen item selection and the Youden operating point are NOT applied to test folds."),
    }
    json.dump(res, open(os.path.join(OUT, "main_nested.json"), "w"), indent=2)
    np.savez(os.path.join(OUT, "main_nested_oof.npz"), y=y, **oof, soft_cal=soft_cal)
    print(json.dumps({k: res[k] for k in ["auc", "auc_soft_calibrated", "brier",
                                          "held_out_calibration_slope_intercept",
                                          "delta_soft_minus_hard"]}, indent=2), flush=True)


def run_external():
    import pandas as pd
    df = pd.read_csv(os.path.join(ROOT, "data", "external", "xinxiang_merged.csv"))
    y = (df["phq_score"].to_numpy() >= 10).astype(int)
    gad = [f"gad_question{i}" for i in range(1, 8)]
    pss = [f"pss_question{i}" for i in range(1, 15)]   # 14 items, NOT "PSS-10"
    isi = [f"isi_question{i}" for i in range(1, 8)]
    rt = {}
    for name, nq in [("phq", 9), ("gad", 7), ("isi", 7), ("pss", 14)]:
        tc = [f"{name}_time{i}" for i in range(1, nq + 1)]
        rt[name] = df[tc].mean(axis=1).to_numpy()

    def mat(cols):
        return np.nan_to_num(df[cols].to_numpy().astype(float))

    versions = {
        "as_submitted_incl_phq_item_times": np.column_stack(
            [rt[k] for k in ["phq", "gad", "isi", "pss"]]),
        "exclude_phq_item_times": np.column_stack(
            [rt[k] for k in ["gad", "isi", "pss"]]),
        "no_response_time_view": None,
    }
    out = {}
    skf = StratifiedKFold(5, shuffle=True, random_state=SEED)
    for vname, rtmat in versions.items():
        blocks = [mat(gad), mat(pss), mat(isi)] + ([rtmat] if rtmat is not None else [])
        # scaling inside each fold
        oof = np.zeros(len(y))
        for tr, te in skf.split(blocks[0], y):
            Xtr, Xte = [], []
            for b in blocks:
                sc = StandardScaler().fit(b[tr])
                Xtr.append(sc.transform(b[tr]))
                Xte.append(sc.transform(b[te]))
            Xtr, Xte = np.hstack(Xtr), np.hstack(Xte)
            p_tr = teacher_oof(Xtr, y[tr], n_est=150, inner_seed=101)
            m = make_stack(n_est=150).fit(Xtr, p_tr)
            oof[te] = np.clip(m.predict(Xte), 0, 1)
        out[vname] = {"auc": float(roc_auc_score(y, oof)),
                      "brier": float(brier_score_loss(y, oof)),
                      "n_views": len(blocks)}
        print("external %s AUC=%.4f" % (vname, out[vname]["auc"]), flush=True)
    res = {
        "purpose": "Feature-leakage sensitivity check requested by R3-4. NOT a reproduction "
                   "of the manuscript's AUC 0.966 (RF reduced to 150 trees for runtime); "
                   "compare versions WITHIN this table only, never across cohorts.",
        "naming_corrections": {
            "PSS-10": "the released stress instrument has 14 items; relabel as 14-item PSS",
            "mean reaction time": "questionnaire item response times, not a cognitive task battery",
            "external validation": "cross-instrument conceptual replication of the workflow"},
        "phq_fields_used_as_inputs": "phq_time1..9 present ONLY in the first version; "
                                     "PHQ-9 item scores are never inputs; label is phq_score>=10",
        "versions": out,
    }
    json.dump(res, open(os.path.join(OUT, "external_sensitivity.json"), "w"), indent=2)
    print(json.dumps(res, indent=2), flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["main", "external"], required=True)
    a = ap.parse_args()
    (run_main if a.part == "main" else run_external)()
