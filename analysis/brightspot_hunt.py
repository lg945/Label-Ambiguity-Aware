# -*- coding: utf-8 -*-
"""P1 亮点/卖点探查：不依赖伪装假设，强化 CS 方法主轴。
测：非线性增益、APNI增量、韧性悖论(反直觉)、91亚组画像、校准、性别稳健、最小特征集。
"""
import pyreadstat, numpy as np, pandas as pd, re, warnings
warnings.filterwarnings("ignore")
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, StackingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.inspection import permutation_importance
from scipy.stats import ttest_ind
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

RNG = 42
path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.sav"
df, _ = pyreadstat.read_sav(path)
N = len(df)
label = (df['SDSbz'] >= 53).astype(int).values
sasbz = df['SASbz'].astype(float).values
sdstot = df['SDStotal'].astype(float).values if 'SDStotal' in df else None

print("N=", N, " 抑郁率(SDSbz>=53)=", round(label.mean(),4))

# ---------- 4 视图(非循环，排除SDS题项) ----------
scales = ["CDRISC", "APNI", "EPQ", "SAS"]
item_cols = {}
for s in scales:
    cols = [c for c in df.columns if re.fullmatch(s + r"\d+", c)]
    item_cols[s] = sorted(cols, key=lambda x: int(re.findall(r"\d+", x)[0]))
    print(f"  {s}: {len(item_cols[s])} items")
all_items = [c for s in scales for c in item_cols[s]]
Xraw = df[all_items].fillna(df[all_items].mean()).values.astype(float)
Xs = StandardScaler().fit_transform(Xraw)

skf = StratifiedKFold(5, shuffle=True, random_state=RNG)
def cv_pred(Xmat, est):
    return cross_val_predict(est, Xmat, label, cv=skf, method='predict_proba')[:, 1]

# ---------- 模型 ----------
lr  = LogisticRegression(max_iter=3000, C=1.0)
rf  = RandomForestClassifier(n_estimators=400, random_state=RNG, n_jobs=-1)
gb  = GradientBoostingClassifier(random_state=RNG)
xgb = XGBClassifier(n_estimators=400, max_depth=3, learning_rate=0.05,
                    subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
                    eval_metric="logloss", random_state=RNG, n_jobs=-1)
lgb = LGBMClassifier(n_estimators=400, learning_rate=0.05, max_depth=3,
                    subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
                    random_state=RNG, n_jobs=-1, verbose=-1)
estimators = [('rf', rf), ('gb', gb), ('xgb', xgb), ('lgb', lgb)]
stack = StackingClassifier(estimators=estimators, final_estimator=LogisticRegression(max_iter=2000),
                           cv=skf, stack_method='predict_proba', n_jobs=-1)

print("\n=== H1: 非线性增益 (线性加法 vs 集成) ===")
p_lr   = cv_pred(Xs, lr)
p_rf   = cv_pred(Xs, rf)
p_gb   = cv_pred(Xs, gb)
p_xgb  = cv_pred(Xs, xgb)
p_lgb  = cv_pred(Xs, lgb)
p_stk  = cv_pred(Xs, stack)
auc = lambda p: roc_auc_score(label, p)
print(f"  LR(线性加法)      AUC={auc(p_lr):.4f}  Brier={brier_score_loss(label,p_lr):.4f}")
print(f"  RF               AUC={auc(p_rf):.4f}")
print(f"  GB               AUC={auc(p_gb):.4f}")
print(f"  XGB              AUC={auc(p_xgb):.4f}")
print(f"  LGB              AUC={auc(p_lgb):.4f}")
print(f"  STACKING(集成)   AUC={auc(p_stk):.4f}  Brier={brier_score_loss(label,p_stk):.4f}")
print(f"  >> 集成 - 线性 = {auc(p_stk)-auc(p_lr):+.4f}  (非线性/交互增益)")

# ---------- H2: 单视图 vs 融合 (各视图独立Stacking vs 全融合) ----------
print("\n=== H2: 各视图独立 AUC vs 全融合 (多视角增益) ===")
for s in scales:
    idx = [all_items.index(c) for c in item_cols[s]]
    p_v = cv_pred(Xs[:, idx], stack)
    print(f"  仅 {s:6s} 视图  AUC={auc(p_v):.4f}")
print(f"  全 4 视图融合   AUC={auc(p_stk):.4f}")

# ---------- H2b: 消融(去掉某视图) ----------
print("\n=== H2b: 消融——去掉一个视图后融合 AUC ===")
for drop in scales:
    keep = [c for c in all_items if not c.startswith(drop)]
    idx = [all_items.index(c) for c in keep]
    p_d = cv_pred(Xs[:, idx], stack)
    print(f"  去掉 {drop:6s}  AUC={auc(p_d):.4f}  (Δ={auc(p_stk)-auc(p_d):+.4f})")

# ---------- H3: 91 亚阈值亚组画像 ----------
print("\n=== H3: 91 亚阈值亚组(SDS阴性中模型top10%风险)画像 ===")
neg = label == 0
thr = np.quantile(p_stk[neg], 0.90)
sub = neg & (p_stk >= thr)
print(f"  SDS阴性人数={neg.sum()}, 阈值={thr:.3f}, 亚组n={sub.sum()} (约top10%)")
def grp_mean(mask, col):
    return df[col].astype(float).values[mask].mean()
for c in ['CDRISCtotal','APNItotal','EPQtotal','SASbz','SDStotal']:
    if c in df.columns:
        m_sub = grp_mean(sub, c); m_rest = grp_mean(neg & ~sub, c)
        tp = ttest_ind(df[c].astype(float).values[sub], df[c].astype(float).values[neg & ~sub])[1]
        print(f"  {c:12s}: 亚组={m_sub:7.2f}  vs 其余阴性={m_rest:7.2f}  p={tp:.2e}")
print(f"  亚组实际抑郁率(标签)={label[sub].mean():.3f} (应≈0,因皆SDS阴性); 模型风险均值={p_stk[sub].mean():.3f}")

# ---------- H4: 韧性悖论(反直觉主猎) ----------
print("\n=== H4: 韧性悖论 2x2 (高/低焦虑 × 高/低韧性 → 抑郁率) ===")
anx_hi = sasbz >= 50
resil_med = np.median(df['CDRISCtotal'].astype(float).values)
res_hi = df['CDRISCtotal'].astype(float).values >= resil_med
cells = {'焦虑低-韧性低': (~anx_hi)&(~res_hi), '焦虑低-韧性高': (~anx_hi)&(res_hi),
         '焦虑高-韧性低': (anx_hi)&(~res_hi),  '焦虑高-韧性高': (anx_hi)&(res_hi)}
print(f"  韧性中位数={resil_med:.1f}")
for nm, m in cells.items():
    if m.sum() > 0:
        dep = label[m].mean(); risk = p_stk[m].mean()
        print(f"  {nm:12s} n={m.sum():4d}  抑郁率={dep:.3f}  模型风险均值={risk:.3f}")
# 反直觉判读：高焦虑组内，高韧性 vs 低韧性 抑郁率差
hi_anx = anx_hi
dep_hr = label[hi_anx & res_hi].mean(); dep_lr = label[hi_anx & ~res_hi].mean()
print(f"  >> 高焦虑组内: 高韧性抑郁率={dep_hr:.3f} vs 低韧性={dep_lr:.3f}  (差={dep_hr-dep_lr:+.3f})")
risk_hr = p_stk[hi_anx & res_hi].mean(); risk_lr = p_stk[hi_anx & ~res_hi].mean()
print(f"  >> 高焦虑组内: 模型对该组风险 高韧性={risk_hr:.3f} vs 低韧性={risk_lr:.3f}")

# ---------- H5: 校准(部署可用性) ----------
print("\n=== H5: 校准 Brier (越低越好) ===")
print(f"  LR  Brier={brier_score_loss(label,p_lr):.4f}")
print(f"  STACKING Brier={brier_score_loss(label,p_stk):.4f}")

# ---------- H6: 性别亚组稳健性 ----------
print("\n=== H6: 性别亚组 AUC 稳健性 ===")
gcol = None
for cand in df.columns:
    if re.search(r'gender|sex|xb|性别', cand, re.I):
        gcol = cand; break
if gcol:
    g = df[gcol].astype(float).values
    for v, nm in [(1,'组1'), (2,'组2')]:
        m = g == v
        if m.sum() > 5:
            print(f"  {gcol}={v} ({nm}) n={m.sum()}: AUC={roc_auc_score(label[m],p_stk[m]):.4f}")
else:
    print("  (未找到性别列，跳过)")

# ---------- H7: 最小特征集(部署效率) ----------
print("\n=== H7: 最小特征集 (permutation重要性 top-K 上的LR AUC) ===")
gb.fit(Xs, label)
perm = permutation_importance(gb, Xs, label, n_repeats=5, random_state=RNG, scoring='roc_auc', n_jobs=-1)
rank = np.argsort(-perm.importances_mean)
for K in [5, 10, 15, 20, 30, 50, 91]:
    idx = rank[:K]
    pK = cv_pred(Xs[:, idx], lr)
    print(f"  top-{K:2d} 题项  LR-AUC={auc(pK):.4f}")
print("  Top-8 题项:", [all_items[i] for i in rank[:8]])
print("  (对应量表:", [re.match(r'[A-Z]+', all_items[i]).group() for i in rank[:8]], ")")
