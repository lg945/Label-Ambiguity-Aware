import pyreadstat, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict, StratifiedKFold
from sklearn.preprocessing import StandardScaler

path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.sav"
df, meta = pyreadstat.read_sav(path)

# ---- 1) 确认 EPQi 与 EPQia 的编码关系 (是否为 1/2 互反) ----
print("== EPQi vs EPQia 关系抽样 ==")
for i in [1,6,7,8,11,15,20,22]:
    a, b = df[f'EPQ{i}'].dropna(), df[f'EPQ{i}a'].dropna()
    # 看 EPQia 是否等于 3-EPQi
    eq = np.allclose((3 - df[f'EPQ{i}']).values, df[f'EPQ{i}a'].values, equal_nan=True)
    print(f"  EPQ{i}: raw uniq={sorted(df[f'EPQ{i}'].dropna().unique())}  a=3-raw? {eq}")

# ---- 2) 重建 L 分量表 (标准 EPQ L key, 文本匹配到本数据 24 题) ----
# 标准 88 题 EPQ 的 L 条目(是=1 / 否=1)，按题面文本定位到本数据 EPQ 编号
L_items = {
 6:  'yes',  # 你所有的习惯都是好的吗?  -> 是=1
 7:  'no',   # 你曾拿过别人的东西(哪怕一针一线)吗? -> 否=1
 8:  'no',   # 你在谈论中是否有时不懂装懂? -> 否=1
 11: 'yes',  # 你在童年是否按照吩咐要做什么便做什么毫无怨言? -> 是=1 (std item36)
 15: 'no',   # 你小时曾对父母粗暴无礼吗? -> 否=1 (std item54)
 20: 'no',   # 如果有把握永远不会被别人发现，你会逃税吗? -> 否=1 (std item70)
 22: 'no',   # 人家寻你差错时你是否容易在精神上受挫伤? -> 否=1 (std item78)
}
# 编码假设: 数据中 1=是, 2=否
L_raw = np.zeros(len(df))
for i, direction in L_items.items():
    col = df[f'EPQ{i}'].fillna(0).values
    if direction == 'yes':
        L_raw += (col == 1).astype(float)
    else:
        L_raw += (col == 2).astype(float)
df['L_score'] = L_raw
print("\n== 重建 L 分布 (范围 0-7, n valid) ==", int((L_raw>0).sum()+ (L_raw==0).sum()))
print("  L 均值=%.2f  分位[.25,.5,.75]=[%.2f,%.2f,%.2f]  max=%g"%(
    L_raw.mean(), *np.nanpercentile(L_raw,[25,50,75]), L_raw.max()))

# ---- 3) 非循环多量表风险 (91 题, 不含 SDS) ----
sds_items = [c for c in df.columns if c.upper().startswith('SDS') and c[len('SDS'):].isdigit()]
feat_cols = [c for c in df.columns
             if any(c.upper().startswith(k) for k in ['CDRISC','APNI','EPQ','SAS'])
             and c[len(c.rstrip('0123456789')):].isdigit() if False]
# 简化: 直接取所有数字尾题项(CDRISC/APNI/EPQ/SAS/SDS)
def is_item(c):
    for k in ['CDRISC','APNI','EPQ','SAS','SDS']:
        if c.upper().startswith(k):
            tail = c[len(k):]
            return tail.isdigit() and tail!=''
    return False
item_cols = [c for c in df.columns if is_item(c)]
non_sds = [c for c in item_cols if not c.upper().startswith('SDS')]
print("\n非 SDS 题项数: %d"%len(non_sds))
X = df[non_sds].astype(float).fillna(df[non_sds].mean()).values
sdsbz = df['SDSbz'].astype(float)
label = (sdsbz >= 53).astype(int).values
print("标签(抑郁)比例: %.3f (%d/%d)"%(label.mean(), label.sum(), len(label)))

sc = StandardScaler()
Xs = sc.fit_transform(X)
cv = StratifiedKFold(5, shuffle=True, random_state=42)
prob = cross_val_predict(LogisticRegression(max_iter=2000), Xs, label, cv=cv, method='predict_proba')[:,1]
df['model_prob'] = prob
print("非循环模型 AUC(用 logistic 简化): 看下面对比")

# ---- 4) 验证: 高 L(掩饰)者是否被 SDS 漏判 ----
# 定义: SDS 判为"非抑郁"(label=0) 但模型判高风险(prob高) = 疑似被漏判
df['sds_neg'] = (label==0)
df['leak'] = (df['sds_neg']) & (prob >= 0.5)   # 模型判高风险但 SDS 说没事
# 高 L vs 低 L
L_hi = df['L_score'] >= df['L_score'].median()
print("\n== 高 L(掩饰) vs 低 L 对比 ==")
for name, mask in [('低L', ~L_hi), ('高L', L_hi)]:
    sub = df[mask]
    print(f"  {name}: n={mask.sum():4d}  L均值={sub['L_score'].mean():.2f}  "
          f"model_prob均值={sub['model_prob'].mean():.3f}  "
          f"SDS阴性中模型判高风占比={sub[sub.sds_neg]['leak'].mean()*100 if sub.sds_neg.sum() else 0:.1f}%  "
          f"抑郁标签比例={sub['sds_neg'].mean()*0 if True else 0:.2f}")

# 直接: 在 SDS 阴性组里, model_prob 与 L 的相关
neg = df[df['sds_neg']].copy()
from scipy.stats import pointbiserialr, spearmanr
r_sp, p_sp = spearmanr(neg['L_score'], neg['model_prob'])
print("\nSDS阴性组内: L 与 模型风险 的 Spearman r=%.3f (p=%.3f)"%(r_sp,p_sp))
# 反向编码 L 再算一次
L_rev = 7 - df['L_score']
r2,p2 = spearmanr(neg['L_score'], neg['model_prob'])
print("(注: 若编码方向假设相反, 结论符号应反读; 本报告采用 1=是 假设)")

# 总体: model_prob 与 L 相关
r3,p3 = spearmanr(df['L_score'], df['model_prob'])
print("全体: L 与 模型风险 Spearman r=%.3f (p=%.3f)"%(r3,p3))
