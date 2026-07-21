import openpyxl, numpy as np, pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
from sklearn.decomposition import PCA
from scipy.stats import pearsonr, f_oneway
import numpy.linalg as la

np.random.seed(42)
path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.xlsx"
wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
header = [("" if c is None else str(c)) for c in rows[0]]
df = pd.DataFrame(rows[1:], columns=header)

def num(c):
    return pd.to_numeric(df[c], errors="coerce")

# labels
y = (num("SDSbz") >= 53).astype(int).values
print("N=%d  dep rate=%.3f" % (len(y), y.mean()))
anx = (num("SASbz") >= 50).astype(int).values

# feature groups (non-circular: exclude SDS items; anxiety is optional)
cdrisc = ["CDRISC%d" % i for i in range(1,26)]
apni = ["APNI%d" % i for i in range(1,23)]
epq = ["EPQ%d" % i for i in range(1,25)]
sas = ["SAS%d" % i for i in range(1,21)]
sds_items = ["SDS%d" % i for i in range(1,21)]

def colmat(cols):
    return np.column_stack([num(c).fillna(num(c).median()).values for c in cols]).astype(float)

X_cd = colmat(cdrisc); X_ap = colmat(apni); X_ep = colmat(epq); X_sa = colmat(sas)

def auc_cv(X, y, model=None, folds=5):
    Xs = StandardScaler().fit_transform(np.nan_to_num(X))
    skf = StratifiedKFold(n_splits=folds, shuffle=True, random_state=42)
    if model is None:
        model = LogisticRegression(max_iter=1000)
    preds = np.zeros(len(y))
    for tr, te in skf.split(Xs, y):
        model.fit(Xs[tr], y[tr]); preds[te] = model.predict_proba(Xs[te])[:,1]
    return roc_auc_score(y, preds)

print("\n=== AUC (5-fold) ===")
print("SAS only (anxiety):        %.4f" % auc_cv(X_sa, y))
print("CDRISC only:               %.4f" % auc_cv(X_cd, y))
print("APNI only:                 %.4f" % auc_cv(X_ap, y))
print("EPQ only:                  %.4f" % auc_cv(X_ep, y))
print("3-view excl anxiety(SAS):  %.4f" % auc_cv(np.hstack([X_cd,X_ap,X_ep]), y))
print("full 4-view (excl SDS):    %.4f" % auc_cv(np.hstack([X_cd,X_ap,X_ep,X_sa]), y))

# ---------- EPQ empirical 4-factor (varimax on keyed 0/1 items) ----------
Xepq_a = colmat(["EPQ%da" % i for i in range(1,25)])
R = np.corrcoef(Xepq_a.T)
# PCA then varimax
pca = PCA(n_components=4).fit(Xepq_a)
L = pca.components_[:4].T  # 24 x 4 loadings
def varimax(Phi, gamma=1.0, q=100, tol=1e-6):
    p,k = Phi.shape; R = np.eye(k); d=0
    for _ in range(q):
        d_old=d
        Lambda = Phi @ R
        u,s,vt = la.svd(Phi.T @ np.power(Lambda,3) - gamma*Phi.T@Lambda)
        R = u@vt; d=np.sum(s)
        if d_old!=0 and d/d_old < 1+tol: break
    return Phi@R
Lr = varimax(L)
assign = np.argmax(np.abs(Lr), axis=1)
print("\n=== EPQ item->factor assignment (empirical) ===")
for f in range(4):
    its = [i+1 for i in range(24) if assign[i]==f]
    print("Factor%d (var=%.2f): items %s" % (f+1, pca.explained_variance_[f], its))
# name factors by classic content of top items
factor_items = {f:[i+1 for i in range(24) if assign[i]==f] for f in range(4)}
# score each factor = sum of keyed items
epq_scores = np.column_stack([Xepq_a[:, [i-1 for i in factor_items[f]]].sum(1) for f in range(4)])
epq_names = ["EPQf1","EPQf2","EPQf3","EPQf4"]

# ---------- APNI positive/negative bias ----------
api = num("API").values; ani = num("ANI").values
print("\n=== APNI bias vs depression ===")
for name,sc in [("API(正偏向)",api),("ANI(负偏向)",ani)]:
    r,p = pearsonr(sc, y); print("%s  r=%.3f p=%.1e" % (name, r, p))

# ---------- CDRISC factors ----------
print("\n=== CDRISC factor vs depression ===")
for c in ["CDRISCTtenacity","CDRISCTpower","CDRISCToptimistic"]:
    r,p = pearsonr(num(c).values, y); print("%s  r=%.3f p=%.1e" % (c, r, p))

# ---------- EPQ factor vs depression ----------
print("\n=== EPQ empirical factor vs depression ===")
for f,name in enumerate(epq_names):
    r,p = pearsonr(epq_scores[:,f], y); print("%s  r=%.3f p=%.1e" % (name, r, p))

# ---------- NON-ANXIOUS subgroup analysis (the 'hidden logic' test) ----------
nonanx = anx==0
print("\n=== NON-ANXIOUS subgroup (SASbz<50), n=%d, dep rate=%.3f ===" % (nonanx.sum(), y[nonanx].mean()))
# 3-view model AUC within non-anxious
X3 = np.hstack([X_cd,X_ap,X_ep]); X3s = StandardScaler().fit_transform(np.nan_to_num(X3))
preds = np.zeros(len(y))
skf = StratifiedKFold(5, shuffle=True, random_state=42)
for tr,te in skf.split(X3s, y):
    LogisticRegression(max_iter=1000).fit(X3s[tr], y[tr]); preds[te]=LogisticRegression(max_iter=1000).fit(X3s[tr], y[tr]).predict_proba(X3s[te])[:,1]
print("3-view AUC in non-anxious:   %.4f" % roc_auc_score(y[nonanx], preds[nonanx]))
# depression rate in non-anxious
print("depression rate non-anxious: %.3f ; anxious: %.3f" % (y[nonanx].mean(), y[~nonanx].mean()))

# Among non-anxious depressed vs non-anxious non-depressed: compare EPQ factors & ANI
nda = nonanx & (y==1); ndn = nonanx & (y==0)
print("\nNon-anx DEP vs NONDEP: means (EPQf / ANI / optimism)")
for f,name in enumerate(epq_names):
    print("  %s: dep=%.2f nondep=%.2f" % (name, epq_scores[nda,f].mean(), epq_scores[ndn,f].mean()))
print("  ANI: dep=%.2f nondep=%.2f" % (ani[nda].mean(), ani[ndn].mean()))
print("  optimism: dep=%.2f nondep=%.2f" % (num('CDRISCToptimistic').values[nda].mean(), num('CDRISCToptimistic').values[ndn].mean()))

# ---------- GENDER stratification (now we HAVE gender) ----------
g = num("Q3").values
print("\n=== Gender (Q3: 1=男,2=女) ===")
for gv,gl in [(1,"男"),(2,"女")]:
    m = g==gv
    Xs = StandardScaler().fit_transform(np.nan_to_num(np.hstack([X_cd,X_ap,X_ep,X_sa])))
    preds=np.zeros(len(y)); skf=StratifiedKFold(5,shuffle=True,random_state=42)
    for tr,te in skf.split(Xs,y):
        LogisticRegression(max_iter=1000).fit(Xs[tr],y[tr]); preds[te]=LogisticRegression(max_iter=1000).fit(Xs[tr],y[tr]).predict_proba(Xs[te])[:,1]
    print("%s n=%d AUC=%.4f dep=%.3f" % (gl, m.sum(), roc_auc_score(y[m],preds[m]), y[m].mean()))

# ---------- Counterintuitive: positive bias vs lie(L) & denial ----------
# use EPQf that maps to L (lowest? we'll detect) -- instead correlate API with EPQatotal-L? simpler: API vs ANI and API vs dep controlling N
print("\n=== Positive bias (API) robustness check ===")
print("API vs ANI r=%.3f" % pearsonr(api,ani)[0])
# API correlation with dep partialled by EPQ factor most predictive
best_f = np.argmax([abs(pearsonr(epq_scores[:,f],y)[0]) for f in range(4)])
print("most predictive EPQ factor is EPQf%d (r=%.3f)" % (best_f+1, pearsonr(epq_scores[:,best_f],y)[0]))
# partial corr API-dep controlling that factor
def partial_corr(a,b,c):
    ra=np.corrcoef(np.column_stack([a,b,c]).T)
    return -ra[0,1]/np.sqrt(ra[0,0]*ra[1,1]) if False else None
# simpler: residualize
import numpy as np
def resid(x,c):
    X=np.column_stack([np.ones(len(c)),c]); beta,_,_,_=la.lstsq(X,x,rcond=None); return x-X@beta
api_res = resid(api, epq_scores[:,best_f])
print("API vs dep partial (control best EPQf): r=%.3f" % pearsonr(api_res, y)[0])
print("API vs dep raw: r=%.3f" % pearsonr(api, y)[0])
print("\nDONE")
