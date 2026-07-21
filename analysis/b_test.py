import pyreadstat, pandas as pd, numpy as np, re, warnings
warnings.filterwarnings("ignore")
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.inspection import permutation_importance
from xgboost import XGBClassifier

path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.sav"
df, _ = pyreadstat.read_sav(path)

# ---- item columns per scale (prefix + digits only) ----
scales = ["CDRISC","APNI","EPQ","SAS","SDS"]
item_cols = {}
for s in scales:
    cols = [c for c in df.columns if re.fullmatch(s + r"\d+", c)]
    item_cols[s] = sorted(cols, key=lambda x: int(re.findall(r"\d+", x)[0]))
    print(f"{s}: {len(item_cols[s])} items  e.g. {item_cols[s][:3]} .. {item_cols[s][-2:]}")
all_items = [c for s in scales for c in item_cols[s]]
print("TOTAL items:", len(all_items))

# ---- label: SDS standard score >= 53 ----
y = (df["SDSbz"] >= 53).astype(int).values
print("Label prevalence (SDSbz>=53):", y.mean().round(4), " n_case=", int(y.sum()), "/", len(y))

X = df[all_items].astype(float).values
Xs = StandardScaler().with_params(copy=True).fit_transform(X) if False else StandardScaler().fit_transform(X)

def cv_auc(Xmat, y, model, cv=5, seed=42):
    skf = StratifiedKFold(n_splits=cv, shuffle=True, random_state=seed)
    sc = cross_val_score(model, Xmat, y, cv=skf, scoring="roc_auc", n_jobs=-1)
    return sc.mean(), sc.std()

xgb = XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.05,
                    subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
                    use_label_encoder=False, eval_metric="logloss", random_state=42)

# 1) full model
full_auc, full_sd = cv_auc(Xs, y, xgb)
print(f"\n[FULL 111 items] XGB CV AUC = {full_auc:.4f} ± {full_sd:.4f}")

# 2) baseline: 5 scale TOTAL scores only (relevant to revised A)
tot_cols = ["CDRISCtotal","APNItotal" if "APNItotal" in df else None,
            "EPQtotal" if "EPQtotal" in df else None,"SAStotal","SDStotal"]
tot_cols = [c for c in tot_cols if c and c in df.columns]
print("total cols available:", tot_cols)
if len(tot_cols) >= 4:
    Xt = StandardScaler().fit_transform(df[tot_cols].astype(float).values)
    tauc, tsd = cv_auc(Xt, y, xgb)
    print(f"[5 TOTALS only] XGB CV AUC = {tauc:.4f} ± {tsd:.4f}")

# 3) selection methods on full data
# 3a LASSO logistic
Xs_full = StandardScaler().fit_transform(X)
lasso = LogisticRegression(penalty="l1", C=0.05, solver="liblinear", max_iter=2000)
lasso.fit(Xs_full, y)
lasso_nonzero = np.where(lasso.coef_[0] != 0)[0]
print(f"\n[LASSO] nonzero items = {len(lasso_nonzero)} / {len(all_items)}")
lasso_rank = np.argsort(-np.abs(lasso.coef_[0]))

# 3b permutation importance from XGB fitted on full
xgb.fit(Xs, y)
perm = permutation_importance(xgb, Xs, y, n_repeats=5, random_state=42, scoring="roc_auc", n_jobs=-1)
perm_rank = np.argsort(-perm.importances_mean)

# 4) reduced-set CV AUC for each K
Ks = [3,5,8,10,12,15,20,30,50,80,111]
print("\nK | LASSO-top-K AUC | PermImp-top-K AUC")
rows=[]
for K in Ks:
    K=min(K,len(all_items))
    idx_l = lasso_rank[:K]
    idx_p = perm_rank[:K]
    al, _ = cv_auc(Xs[:,idx_l], y, XGBClassifier(**xgb.get_params()))
    ap, _ = cv_auc(Xs[:,idx_p], y, XGBClassifier(**xgb.get_params()))
    rows.append((K,al,ap))
    print(f"{K:3d} | {al:.4f}          | {ap:.4f}")

# 5) min K for non-inferiority (within 0.02 of full)
print(f"\nFull AUC baseline = {full_auc:.4f}; non-inferior threshold = {full_auc-0.02:.4f}")
for method,name in [(lambda r:r[1],"LASSO"),(lambda r:r[2],"PermImp")]:
    for K,al,ap in rows:
        val = al if name=="LASSO" else ap
        if val >= full_auc-0.02:
            print(f"  min K ({name}) reaching non-inferior: {K} (AUC={val:.4f})")
            break

# 6) show top-10 items by permutation importance (the "insight" candidates)
print("\nTop-10 items by permutation importance (candidate short-screen items):")
for i in perm_rank[:10]:
    print(f"   {all_items[i]:12s}  imp={perm.importances_mean[i]:.4f}")
