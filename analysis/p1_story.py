import pyreadstat, numpy as np, pandas as pd, re
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score, confusion_matrix
from xgboost import XGBClassifier

PATH = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.sav"
df, meta = pyreadstat.read_sav(PATH)
cols = list(df.columns)

lab_col = 'SDSbz'
y = (df[lab_col] >= 53).astype(int).values
print(f"label={lab_col}  N={len(y)}  positive(抑郁)={y.sum()} ({y.mean()*100:.1f}%)")

def items_of(prefix):
    return [c for c in cols if re.fullmatch(prefix+r'\d+', c)
            and str(df[c].dtype).startswith(('int','float'))]

sas_items  = items_of('SAS')            # 20 anxiety items
four_items = items_of('CDRISC') + items_of('APNI') + items_of('EPQ') + items_of('SAS')  # 91 items

def oof_proba(feat_cols):
    X = df[feat_cols].astype(float).values
    skf = StratifiedKFold(5, shuffle=True, random_state=42)
    proba = np.zeros(len(y))
    for tr, te in skf.split(X, y):
        clf = XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.05,
                            subsample=0.9, colsample_bytree=0.9,
                            eval_metric='logloss', random_state=42, n_jobs=-1)
        clf.fit(X[tr], y[tr])
        proba[te] = clf.predict_proba(X[te])[:,1]
    return proba

p_sas = oof_proba(sas_items)
p_fus = oof_proba(four_items)
print(f"AUC  SAS-items(20)={roc_auc_score(y,p_sas):.3f}   4-scale-items(91)={roc_auc_score(y,p_fus):.3f}   lift=+{roc_auc_score(y,p_fus)-roc_auc_score(y,p_sas):.3f}")

def youden(proba):
    ts = np.unique(proba); best, bt = -1, 0.5
    for t in ts:
        pred=(proba>=t).astype(int); tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
        sens=tp/(tp+fn) if tp+fn else 0; spec=tn/(tn+fp) if tn+fp else 0
        if sens+spec-1>best: best,bt=sens+spec-1,t
    pred=(proba>=bt).astype(int); tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return bt, tp/(tp+fn), tn/(tn+fp), fp/(fp+tn)

print("\n-- Youden thr / sens / spec / FPR --")
for name,p in [("SAS-only(20)",p_sas),("4-scale(91)",p_fus)]:
    bt,sens,spec,fpr=youden(p)
    print(f"{name:12s} thr={bt:.3f}  sens={sens:.3f}  spec={spec:.3f}  FPR={fpr:.3f}")

def nb(proba,pt):
    pred=(proba>=pt).astype(int); tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return tp/len(y)-(fp/len(y))*(pt/(1-pt))

print("\n-- Decision Curve (net benefit) --")
print(f"{'p_t':>5} {'SAS-only':>9} {'4-fusion':>9} {'treat-all':>9}")
for pt in [0.05,0.10,0.15,0.20,0.30,0.40,0.50]:
    ta = y.mean()-pt/(1-pt)*(1-y.mean())
    print(f"{pt:>5.2f} {nb(p_sas,pt):>9.4f} {nb(p_fus,pt):>9.4f} {ta:>9.4f}")
