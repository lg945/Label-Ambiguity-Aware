import pyreadstat, pandas as pd, numpy as np, re, warnings
warnings.filterwarnings("ignore")
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.sav"
df, _ = pyreadstat.read_sav(path)
scales = ["CDRISC","APNI","EPQ","SAS","SDS"]
item_cols = {s: sorted([c for c in df.columns if re.fullmatch(s+r"\d+", c)],
                       key=lambda x: int(re.findall(r"\d+", x)[0])) for s in scales}
y = (df["SDSbz"] >= 53).astype(int).values

def cv_auc(Xmat, y, cv=5, seed=42):
    xgb = XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.05,
                        subsample=0.8, colsample_bytree=0.8, reg_lambda=1.0,
                        use_label_encoder=False, eval_metric="logloss", random_state=42)
    skf = StratifiedKFold(n_splits=cv, shuffle=True, random_state=seed)
    sc = cross_val_score(xgb, StandardScaler().fit_transform(Xmat.astype(float)), y, cv=skf, scoring="roc_auc", n_jobs=-1)
    return sc.mean(), sc.std()

# A) non-SDS scales (4 views) predicting SDS case -- NON-CIRCULAR
non_sds_items = item_cols["CDRISC"]+item_cols["APNI"]+item_cols["EPQ"]+item_cols["SAS"]
Xa = df[non_sds_items].values
a,sa = cv_auc(Xa, y)
print(f"[NON-CIRCULAR] 4 scales (91 items, excl SDS) -> SDS case : AUC={a:.4f} ± {sa:.4f}")

# B) SDS items only -> SDS case (pure circular ceiling)
Xb = df[item_cols["SDS"]].values
b,sb = cv_auc(Xb, y)
print(f"[CIRCULAR]    SDS 20 items -> SDS case            : AUC={b:.4f} ± {sb:.4f}")

# C) 4 scale TOTALS (compute APNI/EPQ sums; CDRISC/SAStotal exist)
apni_sum = df[item_cols["APNI"]].sum(axis=1)
epq_sum  = df[item_cols["EPQ"]].sum(axis=1)
tot4 = pd.DataFrame({
    "CDRISCtotal": df["CDRISCtotal"],
    "APNItotal": apni_sum,
    "EPQtotal": epq_sum,
    "SAStotal": df["SAStotal"],
})
Xc = tot4.values
c,sc = cv_auc(Xc, y)
print(f"[NON-CIRCULAR] 4 scale TOTALS (4 feats) -> SDS case  : AUC={c:.4f} ± {sc:.4f}")

# D) anxiety(SAS) total alone -> SDS case
d,sd = cv_auc(df[["SAStotal"]].values, y)
print(f"[NON-CIRCULAR] SAS total ONLY -> SDS case            : AUC={d:.4f} ± {sd:.4f}")

# E) best non-SDS single scale total
for s,col in [("CDRISC","CDRISCtotal"),("APNI","APNIsum"),("EPQ","EPQsum")]:
    xx = apni_sum if s=="APNI" else (epq_sum if s=="EPQ" else df[col])
    ee,se = cv_auc(np.array(xx).reshape(-1,1), y)
    print(f"   {s} total alone -> SDS case : AUC={ee:.4f}")
