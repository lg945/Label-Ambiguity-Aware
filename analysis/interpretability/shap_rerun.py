# -*- coding: utf-8 -*-
"""SHAP 重算（C 项）：对**最终堆叠模型**做 permutation Shapley，替换 07-22 的 XGBoost 代理旧值。

为什么不用 shap 包 / TreeExplainer：
  1) 本文的解释对象是最终集成 StackingRegressor(RF, LR) -> LR，不是单棵森林，
     TreeSHAP 只能解释树模型，无法覆盖元学习器；
  2) 旧脚本 analysis/interpretability/shap_cases.py 实际解释的是一个**额外拟合的
     XGBoost 代理**（`xgb_clf`），与主模型不同 —— 这正是审稿人质疑的来源；
  3) 隔离环境里 shap 依赖 numba 编译失败，故按 Lundberg & Lee (2017) 的
     permutation sampling 估计算子自行实现，数学上就是 Shapley 值的无偏采样估计。

口径（写进方法时照此陈述）：
  - 价值函数 f(x) = 最终 StackingRegressor 的 predict 输出（连续风险分数）；
  - 参照分布 = 中位数插补（标准化空间即全队列均值向量，等价 "average student"）；
  - 每名观测每条特征路径采样 M 次排列；视图级 = 该视图内题项 Shapley 之和。
  - 模型为**全样本重拟合**的最终模型（解释用惯例）；嵌套协议的判别力指标不受影响。

产出：
  analysis/out/rerun/shap_rev2.json     全部汇总数字
  analysis/out/rerun/shap_view_rev2.csv 视图级 mean|phi|
  analysis/out/rerun/shap_item_rev2.csv 题项级 mean|phi|
"""
import os, sys, json, datetime
import numpy as np

ROOT = r"D:\CC\Claw\sci_cs_paper"
sys.path.insert(0, os.path.join(ROOT, "analysis", "modeling"))
from rerun_nested import load_main, make_stack, teacher_oof  # noqa: E402

OUT = os.path.join(ROOT, "analysis", "out", "rerun")
M = int(sys.argv[1]) if len(sys.argv) > 1 else 40
SEED = 42
VIEWS = {"CDRISC": ["CDRISC%d" % i for i in range(1, 26)],
         "APNI": ["APNI%d" % i for i in range(1, 23)],
         "EPQ": ["EPQ%d" % i for i in range(1, 25)],
         "SAS": ["SAS%d" % i for i in range(1, 21)]}


def perm_shapley(f, X, base, view_of, m=M, seed=SEED, idx_subset=None):
    """Permutation-sampling Shapley values for the full feature set.

    f         : callable, batch predict (n x d) -> (n,)
    X         : (n, d) feature matrix in the model's input space
    base      : (d,) reference vector (median imputation)
    view_of   : list of view labels, length d
    idx_subset: optional row indices; SHAP computed for those rows only
    """
    rng = np.random.default_rng(seed)
    rows = np.arange(len(X)) if idx_subset is None else np.asarray(idx_subset)
    Xs = X[rows]
    n, d = Xs.shape
    phi = np.zeros((n, d), dtype=np.float64)
    for r in range(m):
        order = rng.permutation(d)
        Z = np.tile(base, (n, 1))
        prev = f(Z)
        for k in order:
            Z[:, k] = Xs[:, k]
            cur = f(Z)
            phi[:, k] += (cur - prev)
            prev = cur
    return rows, phi / m


def main():
    X, y, sds, cols = load_main()
    from sklearn.preprocessing import StandardScaler
    sc = StandardScaler().fit(X)
    Xs = sc.transform(X)
    base = np.median(Xs, axis=0)

    # 最终模型：全样本 teacher OOF 软目标 -> stack 重拟合
    p_full = teacher_oof(Xs, y)
    model = make_stack().fit(Xs, p_full)
    f = lambda Z: np.clip(model.predict(Z), 0, 1)   # noqa: E731

    view_of = [next(v for v in VIEWS if c.startswith(v)) for c in cols]
    names = [c for c in cols]

    print("permutation Shapley: n=%d d=%d M=%d ..." % (len(Xs), len(cols), M), flush=True)
    rows_all, phi = perm_shapley(f, Xs, base, view_of)
    assert len(rows_all) == len(Xs)

    # ---------- 视图级：题项 phi 之和，再取 mean|phi| ----------
    absphi = np.abs(phi)
    view_summary = {}
    for v in VIEWS:
        idx = [i for i, vv in enumerate(view_of) if vv == v]
        view_summary[v] = {
            "mean_abs_shap_summed": float(absphi[:, idx].sum(axis=1).mean()),
            "mean_abs_shap_per_item": float(absphi[:, idx].mean()),
            "n_items": len(idx),
            "share_of_total_pct": None,
        }
    tot = sum(v["mean_abs_shap_summed"] for v in view_summary.values())
    for v in view_summary:
        view_summary[v]["share_of_total_pct"] = round(100.0 * view_summary[v]["mean_abs_shap_summed"] / tot, 1)

    ordered = sorted(view_summary.items(), key=lambda kv: -kv[1]["mean_abs_shap_summed"])
    print("\nView-level mean|phi| (summed within view):")
    for v, s in ordered:
        print("  %-7s %8.4f  (per item %.4f, %d items, share %.1f%%)"
              % (v, s["mean_abs_shap_summed"], s["mean_abs_shap_per_item"], s["n_items"],
                 s["share_of_total_pct"]))

    # ---------- 题项级 ----------
    item_mean = absphi.mean(axis=0)
    item_rank = np.argsort(-item_mean)
    print("\nTop 12 items:")
    for i in item_rank[:12]:
        print("  %-9s %.4f" % (names[i], item_mean[i]))

    # ---------- 84 人亚组：与主协议一致（未校准的 OOF 软标签风险，双阴性前 10%） ----------
    z = np.load(os.path.join(OUT, "main_nested_oof.npz"))
    soft = z["soft"]
    import pyreadstat
    d2, _ = pyreadstat.read_sav(os.path.join(ROOT, "data", "梦美.sav"),
                                usecols=["SASbz"], output_format="dict")
    sasbz = np.array([np.nan if v is None else float(v) for v in d2["SASbz"]])
    neg_both = (sds < 53) & (sasbz < 50)
    thr = np.quantile(soft[neg_both], 0.90)
    flag = neg_both & (soft >= thr)
    flag_idx = np.where(flag)[0]
    print("\nneg_both n=%d | flagged n=%d | threshold=%.4f" % (neg_both.sum(), flag.sum(), thr))

    phi_flag = phi[flag_idx]
    # 视图净 phi（保留符号，按视图求和）
    net = np.zeros((len(flag_idx), len(VIEWS)))
    vnames = list(VIEWS)
    for j, v in enumerate(vnames):
        idx = [i for i, vv in enumerate(view_of) if vv == v]
        net[:, j] = phi_flag[:, idx].sum(axis=1)
    dom = np.argmax(net, axis=1)
    dom_counts = {v: int((dom == j).sum()) for j, v in enumerate(vnames)}
    print("dominant view among flagged:", dom_counts)
    print("share %%: " + " ".join("%s=%.1f%%" % (v, 100.0 * c / len(flag_idx))
                                  for v, c in dom_counts.items()))

    # ---------- 三个代表案例（与旧脚本同一选取逻辑：主视图净正、其余净负） ----------
    cases = []
    for want in ["SAS", "EPQ", "CDRISC"]:
        j = vnames.index(want)
        cand = []
        for r, gi in enumerate(flag_idx):
            others = [k for k in range(len(vnames)) if k != j]
            if net[r, j] > 0 and all(net[r, k] < 0 for k in others):
                cand.append((abs(net[r, j]) - sum(abs(net[r, k]) for k in others), r, gi))
        cand.sort(reverse=True)
        if not cand:
            continue
        _, r, gi = cand[0]
        top_items = sorted(
            [(names[i], float(phi[gi, i]), view_of[i]) for i in range(len(names))],
            key=lambda t: -abs(t[1]))[:6]
        cases.append({
            "tag": {"SAS": "A", "EPQ": "B", "CDRISC": "C"}[want],
            "dominant_view": want,
            "row_index": int(gi),
            "SDSbz": float(sds[gi]),
            "SASbz": float(sasbz[gi]),
            "model_risk_oof_soft": float(soft[gi]),
            "view_net_shapley": {v: float(net[r, k]) for k, v in enumerate(vnames)},
            "top_items": [{"item": a, "shapley": b, "view": c} for a, b, c in top_items],
        })
    for c in cases:
        print("case %s (%s) row=%d SDSbz=%.1f SASbz=%.1f risk=%.3f"
              % (c["tag"], c["dominant_view"], c["row_index"], c["SDSbz"], c["SASbz"],
                 c["model_risk_oof_soft"]))

    res = {
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "purpose": "SHAP recomputed for the FINAL stacked ensemble (replaces the 2026-07-22 "
                   "XGBoost-proxy values); R2-7 / R3 consistency.",
        "method": {
            "estimator_explained": "final StackingRegressor (RF + linear regression base "
                                   "learners -> unregularized linear regression meta-learner), "
                                   "refitted on the full cohort",
            "algorithm": "permutation-sampling Shapley values (Lundberg & Lee 2017), "
                         "median-imputation reference distribution",
            "n_permutations": M,
            "value_scale": "continuous risk score produced by the stacked ensemble, clipped to [0,1]",
            "view_aggregation": "item-level Shapley values summed within each view, then "
                                "mean absolute value across observations",
            "seed": SEED,
        },
        "n": int(len(Xs)),
        "views": view_summary,
        "view_order": [v for v, _ in ordered],
        "item_top": [{"item": names[i], "mean_abs_shapley": float(item_mean[i]),
                      "view": view_of[i]} for i in item_rank],
        "flagged": {
            "n": int(flag.sum()),
            "threshold_oof_soft": float(thr),
            "dominant_view_counts": dom_counts,
            "dominant_view_pct": {v: round(100.0 * c / len(flag_idx), 1)
                                  for v, c in dom_counts.items()},
        },
        "cases": cases,
    }
    json.dump(res, open(os.path.join(OUT, "shap_rev2.json"), "w"), ensure_ascii=False, indent=2)

    with open(os.path.join(OUT, "shap_view_rev2.csv"), "w") as fh:
        fh.write("view,mean_abs_shapley_summed,mean_abs_shapley_per_item,n_items,share_pct\n")
        for v, s in ordered:
            fh.write("%s,%.6f,%.6f,%d,%.1f\n" % (v, s["mean_abs_shap_summed"],
                                                 s["mean_abs_shap_per_item"], s["n_items"],
                                                 s["share_of_total_pct"]))
    with open(os.path.join(OUT, "shap_item_rev2.csv"), "w") as fh:
        fh.write("item,view,mean_abs_shapley\n")
        for i in item_rank:
            fh.write("%s,%s,%.6f\n" % (names[i], view_of[i], item_mean[i]))

    np.save(os.path.join(OUT, "shap_phi_rev2.npy"), phi)
    print("\nwrote shap_rev2.json / shap_view_rev2.csv / shap_item_rev2.csv / shap_phi_rev2.npy")


if __name__ == "__main__":
    main()
