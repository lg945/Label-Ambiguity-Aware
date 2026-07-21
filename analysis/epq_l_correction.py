import pyreadstat, numpy as np, pandas as pd, warnings
from scipy.stats import spearmanr
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import cross_val_predict, StratifiedKFold
from sklearn.metrics import roc_auc_score
from sklearn.linear_model import LinearRegression
warnings.filterwarnings("ignore")

path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.sav"
df, _ = pyreadstat.read_sav(path)
N = len(df)
sdsbz = df['SDSbz'].astype(float); sasbz = df['SASbz'].astype(float)
label = (sdsbz >= 53).astype(int)

# ---- L(0-6) ----
L_items = {6:'yes',7:'no',8:'no',11:'yes',15:'no',20:'no'}
L = np.zeros(N)
for i,d in L_items.items():
    c = df[f'EPQ{i}'].fillna(0).values
    L += (c==1).astype(float) if d=='yes' else (c==2).astype(float)
q75 = np.quantile(L,0.75); hiL = L >= q75

# =====================================================================
# Q1: 他真的所有量表都"装好"了吗？ —— 逐量表看 L 的关联
# =====================================================================
print("=== Q1: 各量表与 L(伪装)的相关——是否'全面装好'？ ===")
scales_score = {'CDRISCtotal':'韧性(正面特质)','SAStotal':'焦虑总分(负面)','SDStotal':'抑郁总分(负面)',
                'EPQtotal':'人格总分','APNItotal':'注意偏向总分'}
for c,nm in scales_score.items():
    if c in df.columns:
        r = spearmanr(L, df[c].astype(float))[0]
        print(f"  {nm:16s}({c}): r(L,score)={r:+.3f}")

# =====================================================================
# Q2: 用 L 校正(经典做法：把各量表对 L 回归取残差)能否让模型更准？
# =====================================================================
non_sds = [c for c in df.columns if
           (any(p in c for p in ['CDRISC','APNI','EPQ']) and c[-1].isdigit())
           or (c.startswith('SAS') and c[3:].isdigit())]
Xraw = df[non_sds].fillna(df[non_sds].mean()).values.astype(float)

# (B) L-残差校正：每个特征对 L 线性回归取残差（经典 social-desirability correction）
Xcorr = np.zeros_like(Xraw)
for j in range(Xraw.shape[1]):
    lr = LinearRegression().fit(L.reshape(-1,1), Xraw[:,j])
    Xcorr[:,j] = Xraw[:,j] - lr.predict(L.reshape(-1,1)) + Xraw[:,j].mean()

skf = StratifiedKFold(5, shuffle=True, random_state=0)
def auc_cv(Xmat):
    m = GradientBoostingClassifier(random_state=0)
    p = cross_val_predict(m, Xmat, label, cv=skf, method='predict_proba')[:,1]
    return roc_auc_score(label, p), p

a_raw, p_raw = auc_cv(Xraw)
a_corr, p_corr = auc_cv(Xcorr)
# (C) 把 L 当协变量加进模型
Xcov = np.column_stack([Xraw, L])
a_cov, p_cov = auc_cv(Xcov)

print("\n=== Q2: 校正/加协变量 vs 原始，AUC 对比 ===")
print(f"  原始(原始特征)            AUC={a_raw:.3f}")
print(f"  L残差校正(经典做法)       AUC={a_corr:.3f}")
print(f"  L作协变量(加入模型)       AUC={a_cov:.3f}")

# 在高伪装组内分别看 AUC（校正是否专门帮到伪装者？）
def auc_in(mask, pa, pb, pc):
    return (roc_auc_score(label[mask],pa[mask]) if mask.sum()>1 else float('nan'),
            roc_auc_score(label[mask],pb[mask]) if mask.sum()>1 else float('nan'),
            roc_auc_score(label[mask],pc[mask]) if mask.sum()>1 else float('nan'))
ar,br,cr = auc_in(hiL, p_raw, p_corr, p_cov)
print(f"\n  高伪装组内部 AUC: 原始={ar:.3f}  残差校正={br:.3f}  L协变量={cr:.3f}")
al,bl,cl = auc_in(~hiL, p_raw, p_corr, p_cov)
print(f"  低伪装组内部 AUC: 原始={al:.3f}  残差校正={bl:.3f}  L协变量={cl:.3f}")

# 结论判读
print("\n=== 判读 ===")
if a_corr >= a_raw - 0.005:
    print("  L残差校正 未显著提升(AUC 变化<0.005) → 模型已对伪装稳健，无需人为调权重")
else:
    print("  L残差校正 提升了 AUC → 可作'社会赞许校正'卖点")
