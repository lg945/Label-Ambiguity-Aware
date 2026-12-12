import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT=os.path.join("analysis","figures")
os.makedirs(OUT,exist_ok=True)
rows=json.load(open("analysis/out/subgroup_robustness.json"))

# keep the 5 chosen subgroups (drop Education); mark small cells
chosen={"Sex","Residence","Age","Academic","Ethnicity"}
small=set()  # (subgroup,level) with n<100
plot=[]
for r in rows:
    if r["subgroup"] not in chosen: continue
    if r["n"]<100: small.add((r["subgroup"],r["level"]))
    plot.append(r)

# order: keep family order; within each family use explicit logical order
level_order={
    "Sex":["Male","Female"],
    "Residence":["Urban","Rural"],
    "Age":["<=18","19-20",">=21"],
    "Academic":["High(优/良)","Low(中/差)"],
    "Ethnicity":["Han","Other"]
}
order=list(level_order.keys())
plot.sort(key=lambda r:(order.index(r["subgroup"]), level_order[r["subgroup"]].index(r["level"])))
labels=[f"{r['subgroup']} · {r['level']}" for r in plot]
# strip Chinese parentheticals for the English journal figure
disp=[ (l.split("(")[0].strip() if "(" in l else l) for l in labels]
disp=[d.replace("<=","\u2264").replace(">=","\u2265") for d in disp]  # <= />= -> ≤ / ≥ (journal format)
auc=[r["auc"] for r in plot]
lo=[r["auc_lo"] for r in plot]
hi=[r["auc_hi"] for r in plot]
rate=[r["flag_rate"] for r in plot]
ns=[r["n"] for r in plot]

colors={"Sex":"#4C72B0","Residence":"#DD8452","Age":"#55A868","Academic":"#C44E52","Ethnicity":"#8172B3"}
col=[colors[r["subgroup"]] for r in plot]

fig,axes=plt.subplots(1,2,figsize=(11.5,5.2))
# ---- Panel A: forest plot ----
ax=axes[0]
y=np.arange(len(plot))[::-1]  # top-to-bottom
for yi,a,l,h,c in zip(y,auc,lo,hi,col):
    ax.plot([l,h],[yi,yi],color=c,lw=2,solid_capstyle="butt")
    ax.plot(a,yi,marker="o",color=c,ms=5)
ax.axvline(0.941,color="black",ls="--",lw=1.2)
ax.text(0.96,0.02,"overall 0.941",color="black",fontsize=8,ha="right",va="bottom",transform=ax.transAxes)
ax.set_yticks(y); ax.set_yticklabels(disp,fontsize=8)
ax.set_xlim(0.82,1.005); ax.set_xlabel("AUC (95% CI)",fontsize=10)
ax.text(0.02,0.98,"(a)",transform=ax.transAxes,fontsize=11,fontweight="bold",va="top",ha="left",bbox=dict(fc="white",ec="none",alpha=0.75,pad=2.0))
ax.grid(axis="x",ls=":",alpha=0.5)
# ---- Panel B: recovery bar ----
ax=axes[1]
x=np.arange(len(plot))
bars=ax.bar(x,rate,color=col,edgecolor="white")
ax.axhline(10.0,color="black",ls="--",lw=1.2)
ax.text(10.3,10.4,"target 10%",color="black",fontsize=8,ha="right")
ax.set_xticks(x); ax.set_xticklabels([l.split(" · ")[1] for l in disp],rotation=45,ha="right",fontsize=8)
ax.set_ylabel("Subthreshold recovery rate (%)",fontsize=10)
ax.text(0.02,0.98,"(b)",transform=ax.transAxes,fontsize=11,fontweight="bold",va="top",ha="left",bbox=dict(fc="white",ec="none",alpha=0.75,pad=2.0))
ax.set_ylim(0,max(rate)+5)
for xi,r,n,lb in zip(x,rate,ns,labels):
    tag=f"{r:.1f}%\n(n={n})"
    dy = 1.2
    if "Han" in lb:   # lift the Han bar's label clear of the "target 10%" marker at the right end
        dy = 4.0
    ax.text(xi,r+dy,tag,ha="center",fontsize=7)
ax.grid(axis="y",ls=":",alpha=0.5)
def export_panel(ax, name, w=6.0, h=5.2):
    ax.remove()
    f = plt.figure(figsize=(w, h))
    ax.figure = f
    ax.set_position([0.14, 0.12, 0.80, 0.82])
    f.add_axes(ax)
    f.savefig(os.path.join(OUT, name + ".png"), dpi=300, bbox_inches="tight")
    f.savefig(os.path.join(OUT, name + ".pdf"), bbox_inches="tight")
    plt.close(f)

fig.tight_layout()
fig.savefig(os.path.join(OUT,"fig8_subgroup.png"),dpi=300,bbox_inches="tight")
fig.savefig(os.path.join(OUT,"fig8_subgroup.pdf"),bbox_inches="tight")
export_panel(axes[0], "fig8_subgroup_A", 6.2, 5.6)
export_panel(axes[1], "fig8_subgroup_B", 6.0, 5.2)
plt.close(fig)
print("saved fig8_subgroup + panels; rows:",len(plot),"small cells:",small)
