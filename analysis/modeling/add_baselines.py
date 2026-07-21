# -*- coding: utf-8 -*-
"""建议3：补齐强 ML 扁平基线 (RF/SVM/MLP/XGBoost/LightGBM) 的 OOF AUC。
与框架完全相同的输入(4视图91题, StandardScaler)、5折分层CV(seed=42)。
输出 analysis/out/baseline_ml.csv + 打印 markdown 表格。
"""
import os, json, warnings
import numpy as np, pandas as pd
import openpyxl
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
import xgboost as xgb
import lightgbm as lgb
warnings.filterwarnings("ignore")

np.random.seed(42)
ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
DATA = os.path.join(ROOT, "data", "梦美.xlsx")
OUT  = os.path.join(ROOT, "analysis", "out")
os.makedirs(OUT, exist_ok=True)

wb = openpyxl.load_workbook(DATA, read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
header = [("" if c is None else str(c)) for c in rows[0]]
df = pd.DataFrame(rows[1:], columns=header)
def num(c): return pd.to_numeric(df[c], errors="coerce")

y = (num("SDSbz") >= 53).astype(int).values
N = len(y)
cdrisc = ["CDRISC%d"%i for i in range(1,26)]
apni   = ["APNI%d"%i for i in range(1,23)]
epq    = ["EPQ%d"%i for i in range(1,25)]
sas    = ["SAS%d"%i for i in range(1,21)]
views = {"CDRISC":cdrisc, "APNI":apni, "EPQ":epq, "SAS":sas}
def colmat(cols): return np.column_stack([num(c).fillna(num(c).median()).values for c in cols]).astype(float)
X4 = np.hstack([colmat(c) for c in views.values()]).astype(float)
Xs = StandardScaler().fit_transform(np.nan_to_num(X4))
skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

def oof_auc(model):
    p = np.zeros(N)
    for tr, te in skf.split(Xs, y):
        model.fit(Xs[tr], y[tr])
        p[te] = model.predict_proba(Xs[te])[:, 1]
    return float(roc_auc_score(y, p)), p

models = {
    "Logistic regression": LogisticRegression(max_iter=2000),
    "Random forest": RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=1),
    "SVM (RBF)": SVC(probability=True, C=1.0, gamma="scale", random_state=42),
    "MLP": MLPClassifier(hidden_layer_sizes=(64,32), max_iter=800, early_stopping=True,
                         random_state=42),
    "XGBoost": xgb.XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05,
                                 n_jobs=1, random_state=42, eval_metric="logloss"),
    "LightGBM": lgb.LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=31,
                                   n_jobs=1, random_state=42, verbose=-1),
}

rows_out = []
print("=== Flat single-model baselines (all 91 items, 5-fold OOF AUC) ===")
for name, m in models.items():
    a, _ = oof_auc(m)
    rows_out.append((name, a))
    print("  %-22s AUC = %.4f" % (name, a))

# reference values from c1_ext (proposed framework) for context
ref = {
    "Multi-view, hard labels (baseline)": 0.9349,
    "Multi-view, soft labels (proposed)": 0.9408,
}
print("\n=== Reference (framework, for context) ===")
for k, v in ref.items():
    print("  %-40s AUC = %.4f" % (k, v))

df_out = pd.DataFrame(rows_out, columns=["model","AUC"])
df_out.to_csv(os.path.join(OUT, "baseline_ml.csv"), index=False)

# markdown table grouped
print("\n**Table 1 (flat-baseline block) — markdown**")
print("| Flat baseline (all 91 items) | AUC |")
print("|---|---|")
for name, a in rows_out:
    print("| %s | %.3f |" % (name, a))
