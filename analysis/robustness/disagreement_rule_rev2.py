# -*- coding: utf-8 -*-
"""R3-6 (A2): evaluate the separate model-disagreement routing rule under the
STRICTLY NESTED protocol, and report the three requested quantities:

  (1) errors     - false negatives (screen-positive students in the low-disagreement
                   group that the rule would auto-clear) and false positives
                   (screen-negative students in the high-disagreement group that
                   the rule would send to human review);
  (2) workload   - number and share of students routed to human review;
  (3) overlap    - intersection with the 84 model-identified referrals.

An explicit statement is emitted showing that low-disagreement students still
contain screen-positive cases (R3-6: enrichment does not exempt them).

Only the two complementary base predictions (RF vs LR) are regenerated here,
using the SAME outer folds (seed 42) and the SAME scaling-inside-fold rule as
rerun_nested.py. All other numbers are read from the saved strict-nested OOF.
"""
import os, sys, json
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
import pyreadstat

ROOT = r"D:\CC\Claw\sci_cs_paper"
OUT = os.path.join(ROOT, "analysis", "out", "rerun")
SEED, N_EST = 42, 300
sys.path.insert(0, os.path.join(ROOT, "analysis", "modeling"))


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
    X = np.column_stack([col(c) for c in cols]).astype(float)
    y = (col("SDSbz") >= 53).astype(int)
    sds = col("SDSbz")
    sas = col("SASbz")
    return X, y, sds, sas


def strict_nested_base_oof(X, y):
    """RF and LR OOF predictions with scaling fitted ONLY inside outer-train."""
    outer = StratifiedKFold(5, shuffle=True, random_state=SEED)
    prf, plr = np.zeros(len(y)), np.zeros(len(y))
    folds = []
    for fi, (tr, te) in enumerate(outer.split(X, y)):
        sc = StandardScaler().fit(X[tr])
        Xtr, Xte = sc.transform(X[tr]), sc.transform(X[te])
        rf = RandomForestClassifier(n_estimators=N_EST, random_state=SEED, n_jobs=1)
        rf.fit(Xtr, y[tr])
        prf[te] = rf.predict_proba(Xte)[:, 1]
        lr = LogisticRegression(max_iter=1000)
        lr.fit(Xtr, y[tr])
        plr[te] = lr.predict_proba(Xte)[:, 1]
        folds.append({"fold": fi, "n_test": len(te), "test_indices": te.tolist()})
        print("disagreement fold %d done (test n=%d)" % (fi, len(te)), flush=True)
    return prf, plr, folds


def main():
    X, y, sds, sas = load_main()
    npz = np.load(os.path.join(OUT, "main_nested_oof.npz"))
    y_saved, soft = npz["y"], npz["soft"]
    assert np.array_equal(y, y_saved), "label alignment FAILED"
    assert len(y) == 1498

    prf, plr, folds = strict_nested_base_oof(X, y)
    disagree = np.abs(prf - plr)
    q1, q2 = np.quantile(disagree, [1 / 3, 2 / 3])
    low = disagree <= q1
    mid = (disagree > q1) & (disagree <= q2)
    high = disagree > q2

    # the 84 referrals (strict-nested definition, identical to subgroup_rev2.py)
    below_both = (sds < 53) & (sas < 50)
    thr = float(np.quantile(soft[below_both], 0.90))
    ref84 = below_both & (soft >= thr)

    # ---- (2) workload: high-disagreement tertile sent to human review ----
    n_high = int(high.sum())
    workload = {"n_review": n_high,
                "pct_of_cohort": round(100.0 * n_high / len(y), 1),
                "n_low_auto_cleared": int(low.sum())}

    # ---- (1) errors, treating "high disagreement -> needs review / positive" ----
    # FN = screen-positive students the rule would auto-clear (low+mid tertiles)
    # FP = screen-negative students the rule would send to review (high tertile)
    auto = ~high
    fn = int((auto & (y == 1)).sum())
    fp = int((high & (y == 0)).sum())
    tp = int((high & (y == 1)).sum())
    tn = int((auto & (y == 0)).sum())
    pos_rate = lambda m, n: round(100.0 * m / n, 1) if n else None
    errors = {
        "definition": "high-disagreement tertile routed to human review; "
                      "the other two tertiles auto-cleared",
        "false_negatives_auto_cleared_screen_positive": fn,
        "false_negatives_rate_pct_of_auto_cleared": pos_rate(fn, int(auto.sum())),
        "false_positives_reviewed_screen_negative": fp,
        "false_positives_rate_pct_of_reviewed": pos_rate(fp, n_high),
        "true_positives_reviewed": tp,
        "true_negatives_auto_cleared": tn,
        "total_misrouted": fn + fp,
        "low_tertile_n": int(low.sum()),
        "low_tertile_screen_positive_n": int((low & (y == 1)).sum()),
        "low_tertile_screen_positive_pct": pos_rate(int((low & (y == 1)).sum()), int(low.sum())),
        "mid_tertile_n": int(mid.sum()),
        "mid_tertile_screen_positive_pct": pos_rate(int((mid & (y == 1)).sum()), int(mid.sum())),
        "high_tertile_n": n_high,
        "high_tertile_screen_positive_n": tp,
        "high_tertile_screen_positive_pct": pos_rate(tp, n_high),
        "chi2_p": None,
    }
    # chi-square for tertile x outcome
    try:
        from scipy.stats import chi2_contingency
        ct = np.array([[int((low & (y == 1)).sum()), int((low & (y == 0)).sum())],
                       [int((mid & (y == 1)).sum()), int((mid & (y == 0)).sum())],
                       [int((high & (y == 1)).sum()), int((high & (y == 0)).sum())]])
        chi2, p, _, _ = chi2_contingency(ct)
        errors["chi2"] = round(float(chi2), 2)
        errors["chi2_p"] = float(p)
    except Exception as e:
        errors["chi2_err"] = str(e)

    # ---- (3) overlap with the 84 referrals ----
    ov = int((high & ref84).sum())
    overlap = {"n_84": int(ref84.sum()),
               "n_high_and_84": ov,
               "pct_of_84": round(100.0 * ov / int(ref84.sum()), 1),
               "pct_of_high": round(100.0 * ov / n_high, 1),
               "low_and_84": int((low & ref84).sum())}

    res = {
        "source": "main_nested_oof.npz (strict nested) + RF/LR OOF regenerated "
                  "with the same seed-42 outer folds and in-fold scaling",
        "disagreement_definition": "|p_RF - p_LR| on the 91 predictor items",
        "tertile_cutpoints": [float(q1), float(q2)],
        "errors": errors, "workload": workload, "overlap": overlap,
        "statement_low_disagreement": (
            "The low-disagreement tertile still contains %d SDS screen-positive students "
            "(%.1f%%); enrichment among high-disagreement students therefore does not "
            "establish that low-disagreement students need no assessment."
            % (int((low & (y == 1)).sum()),
               pos_rate(int((low & (y == 1)).sum()), int(low.sum())) or 0)),
        "folds": folds,
    }
    with open(os.path.join(OUT, "disagreement_rev2.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    np.savez_compressed(os.path.join(OUT, "disagreement_oof.npz"),
                        prf=prf, plr=plr, disagree=disagree, y=y,
                        low=low, mid=mid, high=high, ref84=ref84)
    print("\n=== A2 · disagreement routing rule (STRICT NESTED) ===")
    print(json.dumps({k: res[k] for k in ("errors", "workload", "overlap",
                                          "statement_low_disagreement")}, indent=2))


if __name__ == "__main__":
    main()
