import pyreadstat, pandas as pd, numpy as np, re, warnings
warnings.filterwarnings("ignore")
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.inspection import permutation_importance
from xgboost import XGBClassifier

path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.sav"
df, _ = pyreadstat.read_sav(path)
scales = ["CDRISC","APNI","EPQ","SAS","SDS"]
item_cols = {s: sorted([c for c in df.columns if re.fullmatch(s+r"\d+", c)],
                       key=lambda x: int(re.findall(r"\d+", x)[0])) for s in scales}
y = (df["SDSbz"] >= 53).astype(int).values
non_sds = item_cols["CDRISC"]+item_cols["APNI"]+item_cols["EPQ"]+item_cols["SAS"]
X = df[non_sds].astype(float).values
Xs = StandardScaler().fit_transform(X)
print("Non-SDS items:", len(non_sds))

def cv_auc(Xmat, y, cv=5, seed=42):
    xgb = XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.05,
                        subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
                        use_label_encoder=False, eval_metric="logloss", random_state=42)
    skf = StratifiedKFold(n_splits=cv, shuffle=True, random_state=seed)
    sc = cross_val_score(xgb, Xmat, y, cv=skf, scoring="roc_auc", n_jobs=-1)
    return sc.mean()

# selection
lasso = LogisticRegression(penalty="l1", C=0.03, solver="liblinear", max_iter=3000)
lasso.fit(Xs, y)
lasso_rank = np.argsort(-np.abs(lasso.coef_[0]))
xgb = XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.05,
                    subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
                    use_label_encoder=False, eval_metric="logloss", random_state=42)
xgb.fit(Xs, y)
perm = permutation_importance(xgb, Xs, y, n_repeats=5, random_state=42, scoring="roc_auc", n_jobs=-1)
perm_rank = np.argsort(-perm.importances_mean)

Ks=[3,5,8,10,12,15,20,30]
print("\nK | LASSO-top-K (non-circ) | PermImp-top-K (non-circ) | top item scales")
for K in Ks:
    il=lasso_rank[:K]; ip=perm_rank[:K]
    al=cv_auc(Xs[:,il],y); ap=cv_auc(Xs[:,ip],y)
    scales_l=[re.match(r"[A-Z]+",non_sds[i]).group() for i in il]
    print(f"{K:3d} | {al:.4f} | {ap:.4f} | {dict(pd.Series(scales_l).value_counts())}")

print("\nFull non-circ AUC (91 items) =", round(cv_auc(Xs,y),4))
print("\nTop-12 non-SDS items by permutation importance (minimal screener candidates):")
for i in perm_rank[:12]:
    print(f"   {non_sds[i]:12s} ({re.match(r'[A-Z]+',non_sds[i]).group()}) imp={perm.importances_mean[i]:.4f}")
