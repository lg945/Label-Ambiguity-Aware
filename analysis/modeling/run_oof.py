# -*- coding: utf-8 -*-
"""Step 1: compute leak-free teacher OOF (p_oof) via proven 5-fold RF300.
Step 2: drive oof_worker.py for 5 outer folds as separate processes; combine to oof.npz."""
import subprocess, os, numpy as np, pandas as pd, openpyxl, warnings
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold
warnings.filterwarnings("ignore")
ROOT=r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
OUT=os.path.join(ROOT,"analysis","out")
PY=r"C:\Users\abcli\.workbuddy\binaries\python\versions\3.13.12\python.exe"
DATA=os.path.join(ROOT,"data","梦美.xlsx")

# ---- Step 1: teacher OOF (single RF300, 5-fold) ----
wb=openpyxl.load_workbook(DATA,read_only=True,data_only=True); ws=wb.worksheets[0]
rows=list(ws.iter_rows(values_only=True))
header=[("" if c is None else str(c)) for c in rows[0]]
df=pd.DataFrame(rows[1:],columns=header)
def num(c): return pd.to_numeric(df[c],errors="coerce")
y=(num("SDSbz")>=53).astype(int).values
cdrisc=["CDRISC%d"%i for i in range(1,26)]; apni=["APNI%d"%i for i in range(1,23)]
epq=["EPQ%d"%i for i in range(1,25)]; sas=["SAS%d"%i for i in range(1,21)]
views={"CDRISC":cdrisc,"APNI":apni,"EPQ":epq,"SAS":sas}
def colmat(cols): return np.column_stack([num(c).fillna(num(c).median()).values for c in cols]).astype(float)
X4=np.hstack([colmat(c) for c in views.values()]).astype(float)
Xs=StandardScaler().fit_transform(np.nan_to_num(X4))
skf=StratifiedKFold(n_splits=5,shuffle=True,random_state=42)
p_oof=np.zeros(len(y))
for tr,te in skf.split(Xs,y):
    p_oof[te]=RandomForestClassifier(n_estimators=300,random_state=42,n_jobs=1).fit(Xs[tr],y[tr]).predict_proba(Xs[te])[:,1]
np.save(os.path.join(OUT,"oof_p_oof.npy"),p_oof)
print("teacher p_oof done", flush=True)

# ---- Step 2: per-fold ensemble OOF ----
for i in range(5):
    r=subprocess.run([PY,"-u",os.path.join(ROOT,"analysis","modeling","oof_worker.py"),str(i)],
                     capture_output=True,text=True)
    print(r.stdout.strip())
    if r.returncode!=0:
        print("WORKER %d FAILED:\n%s"%(i,r.stderr)); raise SystemExit(1)
hard=soft=prf=plr=psas=hard_teacher=None; idx=None
for i in range(5):
    d=np.load(os.path.join(OUT,"oof_slice_%d.npz"%i))
    idx=d["idx"] if idx is None else np.concatenate([idx,d["idx"]])
    hard=d["hard"] if hard is None else np.concatenate([hard,d["hard"]])
    soft=d["soft"] if soft is None else np.concatenate([soft,d["soft"]])
    prf=d["prf"] if prf is None else np.concatenate([prf,d["prf"]])
    plr=d["plr"] if plr is None else np.concatenate([plr,d["plr"]])
    hard_teacher=d["hard_teacher"] if hard_teacher is None else np.concatenate([hard_teacher,d["hard_teacher"]])
    psas=d["psas"] if psas is None else np.concatenate([psas,d["psas"]])
np.savez(os.path.join(OUT,"oof.npz"),idx=idx,hard=hard,soft=soft,hard_teacher=hard_teacher,prf=prf,plr=plr,psas=psas)
print("COMBINED oof.npz  N=%d"%len(idx))

