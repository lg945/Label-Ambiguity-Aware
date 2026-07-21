# -*- coding: utf-8 -*-
"""OOF worker: ONE outer fold of the P1 ensemble, using a precomputed leak-free
teacher OOF (p_oof) as the soft-label target. Single short-lived process."""
import sys, os, warnings
import numpy as np, pandas as pd
import openpyxl
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import (RandomForestClassifier, RandomForestRegressor,
                              StackingClassifier, StackingRegressor)
from sklearn.model_selection import StratifiedKFold, cross_val_predict
warnings.filterwarnings("ignore")

ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
DATA = os.path.join(ROOT, "data", "梦美.xlsx")
OUT  = os.path.join(ROOT, "analysis", "out")
fi = int(sys.argv[1])

wb = openpyxl.load_workbook(DATA, read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
header = [("" if c is None else str(c)) for c in rows[0]]
df = pd.DataFrame(rows[1:], columns=header)
def num(c): return pd.to_numeric(df[c], errors="coerce")
y = (num("SDSbz") >= 53).astype(int).values
cdrisc=["CDRISC%d"%i for i in range(1,26)]; apni=["APNI%d"%i for i in range(1,23)]
epq=["EPQ%d"%i for i in range(1,25)]; sas=["SAS%d"%i for i in range(1,21)]
views={"CDRISC":cdrisc,"APNI":apni,"EPQ":epq,"SAS":sas}
def colmat(cols): return np.column_stack([num(c).fillna(num(c).median()).values for c in cols]).astype(float)
X4=np.hstack([colmat(c) for c in views.values()]).astype(float)
Xs=StandardScaler().fit_transform(np.nan_to_num(X4))
Xsas=StandardScaler().fit_transform(np.nan_to_num(colmat(sas)))
p_oof=np.load(os.path.join(OUT,"oof_p_oof.npy"))
skf=StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
tr,te=list(skf.split(Xs,y))[fi]
def clip01(a): return np.clip(a,0,1)
mh=StackingClassifier(estimators=[("rf",RandomForestClassifier(n_estimators=300,random_state=42,n_jobs=1)),
        ("lr",LogisticRegression(max_iter=1000))],
        final_estimator=LogisticRegression(max_iter=1000),passthrough=False).fit(Xs[tr],y[tr])
hard=mh.predict_proba(Xs[te])[:,1]
msd=StackingRegressor(estimators=[("rf",RandomForestRegressor(n_estimators=300,random_state=42,n_jobs=1)),
        ("lr",LinearRegression())],final_estimator=LinearRegression(),passthrough=False).fit(Xs[tr],p_oof[tr])
soft=clip01(msd.predict(Xs[te]))

# Ablation: hard target + teacher probability as a meta-feature (not as the target).
# This isolates the contribution of the soft-label target from the stacking architecture.
rf_base = RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=1)
lr_base = LogisticRegression(max_iter=1000)
meta_rf_tr = cross_val_predict(rf_base, Xs[tr], y[tr], cv=5, method="predict_proba")[:, 1]
meta_lr_tr = cross_val_predict(lr_base, Xs[tr], y[tr], cv=5, method="predict_proba")[:, 1]
X_meta_tr = np.column_stack([meta_rf_tr, meta_lr_tr, p_oof[tr]])
meta_ht = LogisticRegression(max_iter=1000).fit(X_meta_tr, y[tr])
rf_base_te = rf_base.fit(Xs[tr], y[tr]).predict_proba(Xs[te])[:, 1]
lr_base_te = lr_base.fit(Xs[tr], y[tr]).predict_proba(Xs[te])[:, 1]
X_meta_te = np.column_stack([rf_base_te, lr_base_te, p_oof[te]])
hard_teacher = clip01(meta_ht.predict_proba(X_meta_te)[:, 1])

prf=RandomForestClassifier(n_estimators=300,random_state=42,n_jobs=1).fit(Xs[tr],y[tr]).predict_proba(Xs[te])[:,1]
plr=LogisticRegression(max_iter=1000).fit(Xs[tr],y[tr]).predict_proba(Xs[te])[:,1]
psas=LogisticRegression(max_iter=1000).fit(Xsas[tr],y[tr]).predict_proba(Xsas[te])[:,1]
np.savez(os.path.join(OUT,"oof_slice_%d.npz"%fi),
         idx=te, hard=hard, soft=soft, hard_teacher=hard_teacher, prf=prf, plr=plr, psas=psas)
print("fold %d done n_te=%d"%(fi,len(te)), flush=True)
