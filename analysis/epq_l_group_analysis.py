import pyreadstat, numpy as np, pandas as pd, warnings
from scipy.stats import chi2_contingency, mannwhitneyu, spearmanr, ttest_ind
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import cross_val_predict, StratifiedKFold
from sklearn.metrics import roc_auc_score
warnings.filterwarnings("ignore")

path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.sav"
df, meta = pyreadstat.read_sav(path)
N = len(df)

# ---------- 标签 ----------
sdsbz = df['SDSbz'].astype(float)
sasbz = df['SASbz'].astype(float)
label = (sdsbz >= 53).astype(int)          # 抑郁
anx   = (sasbz >= 50).astype(int)          # 焦虑
print(f"N={N}  抑郁(SDS>=53)={label.sum()} ({label.mean()*100:.1f}%)  焦虑(SAS>=50)={anx.sum()} ({anx.mean()*100:.1f}%)")

# ---------- 修正版 L(0-6) ----------
L_items = {6:'yes',7:'no',8:'no',11:'yes',15:'no',20:'no'}
L = np.zeros(N)
for i,d in L_items.items():
    c = df[f'EPQ{i}'].fillna(0).values
    L += (c==1).astype(float) if d=='yes' else (c==2).astype(float)
print(f"\nL(0-6) 均值={L.mean():.2f}  与抑郁标签 r={spearmanr(L,label).correlation:.3f}  与焦虑 r={spearmanr(L,anx).correlation:.3f}")

# ---------- 高/低 L 分组（上四分位 vs 下四分位） ----------
q75, q25 = np.quantile(L,[0.75,0.25])
hiL = L >= q75
loL = L <= q25
print(f"\n高L组(>= {q75:.0f}) n={hiL.sum()}  低L组(<= {q25:.0f}) n={loL.sum()}")

def rate(mask, y):
    return y[mask].mean()*100, y[mask].sum()

print("\n=== 各组'自报'患病率对比（检验病耻感/伪装的悖论） ===")
for name, y in [('抑郁 SDS>=53',label),('焦虑 SAS>=50',anx)]:
    rh, nh = rate(hiL,y); rl, nl = rate(loL,y)
    # chi2 高L vs 低L
    tbl = np.array([[nh, hiL.sum()-nh],[nl, loL.sum()-nl]])
    chi,p = chi2_contingency(tbl)[:2]
    print(f"  {name:14s}: 高L={rh:.1f}%  低L={rl:.1f}%  chi2 p={p:.2e}")
# 全样本率作参照
print(f"  (全样本参照: 抑郁 {label.mean()*100:.1f}%  焦虑 {anx.mean()*100:.1f}%)")
print("  >> 若高L组率显著低于低L组+全样本，说明'装好'压低了自报——病耻感/伪装存在的可能证据")

# ---------- 非循环多量表模型（排除SDS题项） ----------
non_sds = [c for c in df.columns if
           (any(p in c for p in ['CDRISC','APNI','EPQ']) and c[-1].isdigit())
           or (c.startswith('SAS') and c[3:].isdigit())]
X = df[non_sds].fillna(df[non_sds].mean()).values
skf = StratifiedKFold(5, shuffle=True, random_state=0)
model = GradientBoostingClassifier(random_state=0)
risk = cross_val_predict(model, X, label, cv=skf, method='predict_proba')[:,1]
print(f"\n[模型] 非循环多量表 AUC={roc_auc_score(label,risk):.3f}")

# ---------- 关键检验：模型能否'看穿'高伪装者？ ----------
print("\n=== 模型对高L组的判定（核心卖点检验） ===")
print(f"  高L组 模型风险均值={risk[hiL].mean():.3f}  低L组={risk[loL].mean():.3f}  MWU p={mannwhitneyu(risk[hiL],risk[loL])[1]:.2e}")
# 模型判高危(prob>=0.5) 比例
for grp,mask in [('高L',hiL),('低L',loL)]:
    print(f"  {grp}组 模型判高危(>=0.5)比例={ (risk[mask]>=0.5).mean()*100:.1f}%  (标签实际抑郁={label[mask].mean()*100:.1f}%)")
# 背离：模型高危 但 SDS阴性
diverge = (risk>=0.5) & (label==0)
print(f"\n  背离者(模型高危&SDS阴性) 占全样本 {diverge.mean()*100:.1f}%")
print(f"  高L组 背离率={diverge[hiL].mean()*100:.1f}%   低L组 背离率={diverge[loL].mean()*100:.1f}%")
# 在SDS阴性内，模型top10%风险者中高L占比 vs 总体高L占比
sds_neg = (label==0)
top = sds_neg & (risk >= np.quantile(risk[sds_neg],0.90))
print(f"\n  SDS阴性中被模型捞回top10%高风险 {top.sum()}人; 其中高L占比={L[top].mean()>=q75 and (top&hiL).sum() or (top&hiL).sum()} / {top.sum()} = {(top&hiL).mean()/max(top.mean(),1e-9)*100:.1f}%? 重算:")
hiL_in_top = (top & hiL).sum()
print(f"    top高风险亚组中 高L人数={hiL_in_top} ({hiL_in_top/top.sum()*100:.1f}%)  vs 全样本高L占比={hiL.mean()*100:.1f}%")

# ---------- 替代思路：用'诚实应答者'训练，看能否捞回高L ----------
# 训练集剔除高L，测试高L（模拟：模型没见过伪装模式）
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score as auc
rng = np.random.RandomState(0)
tr, te = train_test_split(np.arange(N), test_size=0.3, stratify=label, random_state=0)
te = te[~hiL[te]]  # 测试集只看低L，先跳过
# 简化：报告高L组模型 AUC 是否仍>0.5（判别力）
auc_hiL = roc_auc_score(label[hiL], risk[hiL]) if hiL.sum()>0 else float('nan')
auc_loL = roc_auc_score(label[loL], risk[loL]) if loL.sum()>0 else float('nan')
print(f"\n  模型在'高L组内部'区分真假抑郁的 AUC={auc_hiL:.3f}  在'低L组内部' AUC={auc_loL:.3f}")

# ---------- '装好'一致性：高L是否在所有量表都偏低（整体伪装 vs 单点） ----------
print("\n=== 高L组在各量表总分/标准分上的均值（看是否'全面装好'） ===")
for c in ['CDRISCtotal','APNIbz' if 'APNIbz' in df else 'APNItotal','EPQtotal','SAStotal','SDStotal','SASbz']:
    if c in df.columns:
        h = df[c][hiL].mean(); l = df[c][loL].mean()
        p = ttest_ind(df[c][hiL].dropna(), df[c][loL].dropna())[1]
        print(f"   {c:12s}: 高L={h:.2f}  低L={l:.2f}  t p={p:.2e}")
