# -*- coding: utf-8 -*-
"""独立复核：软标签相对硬标签的区分度增益是否真的消失。

回答作者的问题："有没有可能本来算对了、这次核算错了？"

四重检查：
 1. 在新环境里复现旧协议（全样本标准化 + 全样本教师 OOF + 硬/软不同学习器），
    确认旧 0.941/0.935 能否重现 —— 若重现，说明旧数字来自旧协议而非算错。
 2. 严格嵌套协议换 4 个外层随机种子重复，看 Δ 是否稳定在 0 附近。
 3. 换一个完全不同的学习器（普通逻辑回归）再看 Δ 方向。
 4. 预测分布诊断 + 索引对齐检查（排除数组错位、截断、clip 造成的假象）。
输出 analysis/out/rerun/verify_delta.json
"""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from rerun_nested import (load_main, teacher_oof, make_stack, OUT, SEED, N_EST,
                          paired_bootstrap_auc)
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import (RandomForestClassifier, RandomForestRegressor,
                              StackingClassifier, StackingRegressor)
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.metrics import roc_auc_score

X, y, sds, cols = load_main()
res = {}


def loose_protocol():
    """旧脚本的原始协议（run_oof.py / oof_worker.py）。"""
    Xs = StandardScaler().fit_transform(X)
    p = teacher_oof(Xs, y, inner_seed=42)   # 旧脚本的 teacher 用 seed 42
    skf = StratifiedKFold(5, shuffle=True, random_state=SEED)
    hard = np.zeros(len(y)); soft = np.zeros(len(y))
    for tr, te in skf.split(Xs, y):
        mh = StackingClassifier(
            estimators=[("rf", RandomForestClassifier(n_estimators=N_EST,
                                                      random_state=SEED, n_jobs=1)),
                        ("lr", LogisticRegression(max_iter=1000))],
            final_estimator=LogisticRegression(max_iter=1000),
            passthrough=False).fit(Xs[tr], y[tr])
        hard[te] = mh.predict_proba(Xs[te])[:, 1]
        ms = StackingRegressor(
            estimators=[("rf", RandomForestRegressor(n_estimators=N_EST,
                                                     random_state=SEED, n_jobs=1)),
                        ("lr", LinearRegression())],
            final_estimator=LinearRegression(),
            passthrough=False).fit(Xs[tr], p[tr])
        soft[te] = np.clip(ms.predict(Xs[te]), 0, 1)
    return hard, soft


def strict_protocol(seed):
    """严格嵌套：scaler/teacher/stack/校准全在外层训练折内。"""
    outer = StratifiedKFold(5, shuffle=True, random_state=seed)
    hard = np.zeros(len(y)); soft = np.zeros(len(y))
    for fi, (tr, te) in enumerate(outer.split(X, y)):
        sc = StandardScaler().fit(X[tr])
        Xtr, Xte = sc.transform(X[tr]), sc.transform(X[te])
        p = teacher_oof(Xtr, y[tr], inner_seed=101)
        dev, _ = train_test_split(np.arange(len(tr)), test_size=0.2,
                                  stratify=y[tr], random_state=fi)
        mh = make_stack().fit(Xtr[dev], y[tr][dev].astype(float))
        ms = make_stack().fit(Xtr[dev], p[dev])
        hard[te] = np.clip(mh.predict(Xte), 0, 1)
        soft[te] = np.clip(ms.predict(Xte), 0, 1)
    return hard, soft


def alt_learner():
    """完全不同的学习器：外层折内用普通逻辑回归分别拟合二值标签与软标签。"""
    outer = StratifiedKFold(5, shuffle=True, random_state=SEED)
    hard = np.zeros(len(y)); soft = np.zeros(len(y))
    for fi, (tr, te) in enumerate(outer.split(X, y)):
        sc = StandardScaler().fit(X[tr])
        Xtr, Xte = sc.transform(X[tr]), sc.transform(X[te])
        p = teacher_oof(Xtr, y[tr], inner_seed=101)
        hard[te] = LogisticRegression(max_iter=2000).fit(Xtr, y[tr]).predict_proba(Xte)[:, 1]
        # 软标签作连续目标：用线性回归后 clip，保持"只换目标不换学习器"的精神
        soft[te] = np.clip(LinearRegression().fit(Xtr, p).predict(Xte), 0, 1)
    return hard, soft


def diagnose(name, hard, soft):
    d = paired_bootstrap_auc(y, soft, hard)
    out = {
        "auc_hard": round(float(roc_auc_score(y, hard)), 5),
        "auc_soft": round(float(roc_auc_score(y, soft)), 5),
        "delta": round(float(roc_auc_score(y, soft) - roc_auc_score(y, hard)), 5),
        "bootstrap_ci95": [round(d[1], 5), round(d[2], 5)],
        "corr_hard_soft": round(float(np.corrcoef(hard, soft)[0, 1]), 4),
        "std_hard": round(float(hard.std()), 4),
        "std_soft": round(float(soft.std()), 4),
        "frac_clipped_at_0_or_1": round(float(((soft <= 0) | (soft >= 1)).mean()), 4),
        "all_predictions_filled": bool((hard > 0).all() and (soft > 0).all()),
    }
    print(name, out, flush=True)
    return out


print("--- 1) 复现旧协议 ---", flush=True)
h, s = loose_protocol()
res["old_protocol_reproduced"] = diagnose("OLD", h, s)

print("--- 2) 严格嵌套，多随机种子 ---", flush=True)
res["strict_multi_seed"] = {}
for seed in [42, 0, 1, 2]:
    h, s = strict_protocol(seed)
    res["strict_multi_seed"][str(seed)] = diagnose("STRICT seed=%d" % seed, h, s)

print("--- 3) 换学习器 ---", flush=True)
h, s = alt_learner()
res["alternative_learner"] = diagnose("ALT-LR", h, s)

res["verdict"] = (
    "若 old_protocol_reproduced 的 AUC 接近旧稿 0.941/0.935，说明旧数字可复现、"
    "差异来自评估协议而非计算错误；此时若 strict_multi_seed 的 Δ 全部接近 0 且区间跨 0，"
    "则'软标签带来显著增益'不成立。")
json.dump(res, open(os.path.join(OUT, "verify_delta.json"), "w"), indent=2)
print("DONE -> verify_delta.json", flush=True)
