# -*- coding: utf-8 -*-
"""个体化 SHAP 案例（#101）——对真实的 84 名"双亚阈"个体做 per-instance 解释。

诚实要点：
  - 模型输入只有 91 个心理量表题项（CDRISC/APNI/EPQ/SAS）。居住地/性别等**不是**
    模型特征，绝不进 SHAP 解释（此前用户草图里的"城市"是硬伤，已剔除）。
  - "双亚阈"= SDS 阴性(SDSbz<53) 且 SAS 阴性(SASbz<50) 且 软标签集成风险处于
    阴性人群前 10%。这些人两条临床线都没过，却被模型判为高风险——正是要解释的对象。
  - 案例按 per-instance 各视图 SHAP 贡献占比自动挑选，画像来自数据本身，不是先入为主。

产出：
  - analysis/out/shap_cases.json  （每个案例的量表总分 + top 贡献题项 + 视图占比）
  - analysis/figures/fig8_cases.(png|pdf)  2-3 个个体 waterfall 小panel（组合图）
  - analysis/figures/fig8_cases_A/B/C.(png|pdf) 各案例独立单图（供编辑重排）
"""
import os, json, numpy as np, pandas as pd, openpyxl
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, StackingClassifier
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import roc_auc_score
import xgboost as xgb, shap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"C:\Users\abcli\WorkBuddy\sci_cs_paper"
DATA = os.path.join(ROOT, "data", "梦美.xlsx")
OUT  = os.path.join(ROOT, "analysis", "out")
FIG  = os.path.join(ROOT, "analysis", "figures")
os.makedirs(FIG, exist_ok=True)
C = {"blue":"#0072B2","orange":"#E69F00","green":"#009E73","red":"#D55E00",
     "purple":"#CC79A7","grey":"#999999","black":"#222222"}
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":10,
    "axes.spines.top":False,"axes.spines.right":False,
    "figure.dpi":300,"savefig.dpi":300})
vcol = {"SAS":C["red"],"CDRISC":C["blue"],"APNI":C["orange"],"EPQ":C["green"]}

# ---------- data ----------
wb = openpyxl.load_workbook(DATA, read_only=True, data_only=True)
ws = wb.worksheets[0]
rows = list(ws.iter_rows(values_only=True))
header = [("" if c is None else str(c)) for c in rows[0]]
df = pd.DataFrame(rows[1:], columns=header)
def num(c): return pd.to_numeric(df[c], errors="coerce")
y = (num("SDSbz") >= 53).astype(int).values
N = len(y)
views = {"CDRISC":["CDRISC%d"%i for i in range(1,26)],
         "APNI":["APNI%d"%i for i in range(1,23)],
         "EPQ":["EPQ%d"%i for i in range(1,25)],
         "SAS":["SAS%d"%i for i in range(1,21)]}
def colmat(cols): return np.column_stack([num(c).fillna(num(c).median()).values for c in cols]).astype(float)
X4 = np.hstack([colmat(c) for c in views.values()]).astype(float)
feat_names = sum(views.values(), [])
Xs = StandardScaler().fit_transform(np.nan_to_num(X4))
view_of = {c: next(v for v in views if c.startswith(v)) for c in feat_names}

# ---------- soft-label OOF risk (align via oof.npz) ----------
oof = np.load(os.path.join(OUT, "oof.npz"))
order = np.argsort(oof["idx"]); soft = oof["soft"][order]

SDS = num("SDSbz").values; SAS = num("SASbz").values
neg_both = (SDS < 53) & (SAS < 50)
thr = np.quantile(soft[neg_both], 0.90)
flag = neg_both & (soft >= thr)
idx_flag = np.where(flag)[0]
print("neg_both n=%d | double-subthreshold flagged n=%d (thr risk=%.3f)"
      % (neg_both.sum(), flag.sum(), thr))

# ---------- SHAP (XGBoost + TreeExplainer on full 91 items, same as c1_ext D) ----------
xgb_clf = xgb.XGBClassifier(n_estimators=300, max_depth=4, random_state=42,
                            n_jobs=1, verbosity=0).fit(Xs, y)
expl = shap.TreeExplainer(xgb_clf)
sv_all = expl.shap_values(Xs)
if isinstance(sv_all, list): sv_all = sv_all[1]
base_val = float(expl.expected_value if np.ndim(expl.expected_value)==0 else np.ravel(expl.expected_value)[-1])

# per-flagged 视图级"净"SHAP（同视图题项求和，保留正负号）——回答"哪个量表把这人推高"
def view_net(i):
    sv = sv_all[i]
    return {v: float(sv[[feat_names.index(c) for c in cols]].sum()) for v, cols in views.items()}

rows_net = []
for i in idx_flag:
    s = view_net(i)
    dom = max(views, key=lambda v: s[v])          # 净贡献最高（最推高风险）的视图
    rows_net.append({"i": int(i), **{("net_"+k): s[k] for k in views}, "dominant": dom,
                     "SDSbz": float(SDS[i]), "SASbz": float(SAS[i]), "risk": float(soft[i])})
shdf = pd.DataFrame(rows_net)

# ---------- 84 人主导视图分布（先看异质性是否真实存在，避免 cherry-picking）----------
dist = shdf["dominant"].value_counts().to_dict()
print("\n=== 84 名双亚阈个体：net-SHAP 主导视图分布 ===")
for v in ["SAS","EPQ","CDRISC","APNI"]:
    print("  %-7s dominant in %d / %d" % (v, dist.get(v,0), len(shdf)))

# ---------- 挑代表性案例：每种真实存在的主导画像取"最典型"（净贡献最大）一名 ----------
def pick(view):
    sub = shdf[shdf["dominant"] == view]
    if not len(sub): return None
    return int(sub.sort_values("net_"+view, ascending=False).iloc[0]["i"])

narr = {"SAS":"Anxiety-item-driven latent risk",
        "EPQ":"Personality-vulnerability (high neuroticism)",
        "CDRISC":"Low-resilience-driven risk",
        "APNI":"Negative-attention-bias driven"}
picked, seen = [], set()
for v in ["SAS","EPQ","CDRISC","APNI"]:          # 按数据中的常见度顺序取，最多3个
    i = pick(v)
    if i is not None and i not in seen:
        picked.append((v, i)); seen.add(i)
    if len(picked) == 3: break
tags = ["A","B","C"]

def top_items(i, k=5):
    sv = sv_all[i]
    ordr = np.argsort(-np.abs(sv))[:k]
    return [(feat_names[j], float(sv[j]), view_of[feat_names[j]]) for j in ordr]

case_records = []
for tag, (dom, i) in zip(tags, picked):
    nets = {v: float(shdf[shdf.i==i]["net_"+v].iloc[0]) for v in views}
    rec = {"tag": tag, "row_index": int(i), "dominant_view": dom, "narrative": narr[dom],
           "SDSbz": float(SDS[i]), "SASbz": float(SAS[i]),
           "model_risk": float(soft[i]), "base_value": base_val,
           "view_net_shap": nets,
           "top_items": [{"item": it, "shap": s, "view": v} for it, s, v in top_items(i)]}
    case_records.append(rec)
    print("\n[Case %s] row=%d dominant=%s (%s)" % (tag, i, dom, narr[dom]))
    print("  SDSbz=%.0f(<53) SASbz=%.0f(<50) model_risk=%.3f" % (SDS[i], SAS[i], soft[i]))
    print("  view net SHAP:", {v: round(nets[v],2) for v in views})
    for it, s, v in top_items(i): print("    %-9s SHAP=%+.3f (%s)" % (it, s, v))

with open(os.path.join(OUT, "shap_cases.json"), "w", encoding="utf-8") as f:
    json.dump({"n_flagged": int(flag.sum()), "risk_threshold": float(thr),
               "dominant_distribution": dist, "cases": case_records}, f, ensure_ascii=False, indent=2)
print("\nsaved shap_cases.json")

# ---------- figure: 每案例视图级净 SHAP（4 根条=SAS/CDRISC/APNI/EPQ 对该个体的净贡献）----------
def draw_waterfall(ax, rec, tag):
    order4 = ["SAS","EPQ","APNI","CDRISC"]
    vals = [rec["view_net_shap"][v] for v in order4]
    cols = [vcol[v] for v in order4]
    ax.barh(range(len(order4)), vals, color=cols, edgecolor="white", linewidth=0.7)
    ax.set_yticks(range(len(order4))); ax.set_yticklabels(order4, fontsize=9)
    ax.axvline(0, color=C["black"], lw=0.8)
    ax.set_xlabel("Net SHAP by scale (→ raises risk)", fontsize=8.5)
    ax.text(0.02, 0.98, "(%s)" % rec["tag"].lower(), transform=ax.transAxes, fontsize=11, weight="bold", va="top", ha="left", bbox=dict(fc="white", ec="none", alpha=0.75, pad=2.0))
    sub = "SDS=%.0f  SAS=%.0f  risk=%.2f" % (rec["SDSbz"], rec["SASbz"], rec["model_risk"])
    ax.text(0.98, 1.03, sub, transform=ax.transAxes, fontsize=7.8, va="bottom", ha="right", color=C["grey"])

fig, axes = plt.subplots(1, 3, figsize=(12.6, 3.6))
for ax, rec in zip(axes, case_records):
    draw_waterfall(ax, rec, "Case "+rec["tag"])
handles=[plt.matplotlib.patches.Patch(color=vcol[v], label=v) for v in ["SAS","CDRISC","APNI","EPQ"]]
axes[-1].legend(handles=handles, fontsize=7.5, loc="lower right", framealpha=0.95)
plt.tight_layout()
fig.savefig(os.path.join(FIG, "fig8_cases.png"), dpi=300, bbox_inches="tight")
fig.savefig(os.path.join(FIG, "fig8_cases.pdf"), bbox_inches="tight")
# 单图导出
for rec in case_records:
    f, ax = plt.subplots(figsize=(4.6, 3.6))
    draw_waterfall(ax, rec, "Case "+rec["tag"])
    if rec["tag"] == "C":
        ax.legend(handles=handles, fontsize=7.5, loc="lower right", framealpha=0.95)
    f.tight_layout()
    f.savefig(os.path.join(FIG, "fig8_cases_%s.png"%rec["tag"]), dpi=300, bbox_inches="tight")
    f.savefig(os.path.join(FIG, "fig8_cases_%s.pdf"%rec["tag"]), bbox_inches="tight")
    plt.close(f)
plt.close(fig)
print("saved fig8_cases.(png|pdf) + singles")
