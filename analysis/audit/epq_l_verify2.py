import pyreadstat, numpy as np, pandas as pd
from scipy.stats import mannwhitneyu, spearmanr
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import cross_val_predict
from sklearn.metrics import roc_auc_score

path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.sav"
df, meta = pyreadstat.read_sav(path)
N = len(df)

# ---- 标签：抑郁 (SDS 标准分 >=53) ----
sdsbz = df['SDSbz'].astype(float)
label = (sdsbz >= 53).astype(int)
print(f"N={N}  抑郁标签(SDS>=53)={label.sum()} ({label.mean()*100:.1f}%)")

# ---- 焦虑锚点 (SAS 标准分>=50 通用焦虑 cutoff) ----
sasbz = df['SASbz'].astype(float)
anx = (sasbz >= 50).astype(int)
print(f"焦虑(SAS>=50)={anx.sum()} ({anx.mean()*100:.1f}%)")

# ---- 修正版 L：只保留明确的"社会赞许/装好"题项（剔除原22神经质题）----
# 题面判断：6 习惯都好(是=装好)、7 拿过别人东西(否=装好)、8 不懂装懂(否=装好)、
#          11 童年全听话(是=装好)、15 对父母粗暴(否=装好)、20 不会逃税(否=装好)
L_items = {6: 'yes', 7: 'no', 8: 'no', 11: 'yes', 15: 'no', 20: 'no'}
L = np.zeros(N)
for i, d in L_items.items():
    c = df[f'EPQ{i}'].fillna(0).values
    L += (c == 1).astype(float) if d == 'yes' else (c == 2).astype(float)
print(f"\n修正版 L(0-6) 均值={L.mean():.2f}  与抑郁标签相关 r={spearmanr(L,label).correlation:.3f}")

# ======================================================================
# 验证一：模型"捞回"的 SDS 阴性者，是否真的多域痛苦更重？（个体层面 Design A）
# ======================================================================
non_sds_items = [c for c in df.columns if
                 (any(p in c for p in ['CDRISC','APNI','EPQ']) and c[-1].isdigit())
                 or (c.startswith('SAS') and c[3:].isdigit())]
X = df[non_sds_items].fillna(df[non_sds_items].mean()).values
model = GradientBoostingClassifier(random_state=0)
risk = cross_val_predict(model, X, label, cv=5, method='predict_proba')[:, 1]
print(f"\n[模型] 非循环多量表 AUC={roc_auc_score(label, risk):.3f}")

sds_neg = (label == 0)
# SDS 阴性里，模型风险最高的 10% 作为"被模型捞回的高危亚组"
thr = np.quantile(risk[sds_neg], 0.90)
rescued = sds_neg & (risk >= thr)
rest_neg = sds_neg & (risk < thr)
print(f"SDS阴性 {sds_neg.sum()} 人中，模型捞回高危亚组 {rescued.sum()} 人 (风险>= {thr:.2f})")

def grp_mean(mask, cols):
    return {c: df[c][mask].mean() for c in cols}

# 用各量表总分/标准分比较（SDS 标准分除外，避免循环）
compare = {'SASbz':'焦虑标准分', 'CDRISCtotal':'韧性总分', 'APNIbz':'注意偏向标准分' if 'APNIbz' in df else None}
cmp_cols = [c for c in ['SASbz','CDRISCtotal','APNIbz'] if c in df.columns]
print("\n  SDS阴性内：被捞回组 vs 其余组的多域特征均值")
for c in cmp_cols:
    r = df[c][rescued].mean(); o = df[c][rest_neg].mean()
    u, p = mannwhitneyu(df[c][rescued].dropna(), df[c][rest_neg].dropna())
    print(f"   {c:14s}: 捞回组={r:.2f}  其余={o:.2f}  MWU p={p:.2e}")

# ======================================================================
# 验证二：替代锚点——SDS 阴性但高焦虑者，模型风险是否更高？(Design B)
# ======================================================================
# "疑似被SDS漏判的隐匿痛苦"代理 = SDS阴性 且 SAS>=50
hidden_proxy = sds_neg & (anx == 1)
print(f"\n[替代锚点] SDS阴性且高焦虑(SAS>=50) = {hidden_proxy.sum()} 人 (隐匿痛苦代理)")
auc_hidden = roc_auc_score(hidden_proxy[sds_neg], risk[sds_neg])  # 在SDS阴性内区分高焦虑
print(f"  在SDS阴性内部，模型风险区分'高焦虑'的 AUC={auc_hidden:.3f}")
print(f"  高焦虑者模型风险均值={risk[hidden_proxy].mean():.3f}  vs 非高焦虑={risk[sds_neg & (anx==0)].mean():.3f}")

# ======================================================================
# 验证三：L 是否调节 SDS vs 模型的背离（直接检验你的"病耻感"假设）
# ======================================================================
# 背离 = 模型判高危(prob>=0.5) 但 SDS 判阴性
diverge = (risk >= 0.5) & sds_neg
print(f"\n[病耻感直接检验] 模型高危但SDS阴性的背离者={diverge.sum()}人")
print(f"   背离者 L 均值={L[diverge].mean():.2f}  vs 非背离者 L 均值={L[~diverge].mean():.2f}")
hiL = L >= np.median(L)
print(f"   高L组 背离率={diverge[hiL].mean()*100:.1f}%  低L组 背离率={diverge[~hiL].mean()*100:.1f}%")
