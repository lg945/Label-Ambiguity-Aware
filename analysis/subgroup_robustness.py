import numpy as np, pandas as pd, pyreadstat, json, os
from sklearn.metrics import roc_auc_score

np.random.seed(42)
OUT='analysis/out'
d=np.load(os.path.join(OUT,'oof.npz'))
idx=d['idx']; soft=d['soft']
df,meta=pyreadstat.read_sav('data/梦美.sav')
# verify overall AUC via positional idx
y_all=((df['SDSbz'].values>=53).astype(int))[idx]
print('OVERALL AUC check:', round(roc_auc_score(y_all, soft),4), '(expect ~0.941)')

SDSbz=df['SDSbz'].values[idx]; SASbz=df['SASbz'].values[idx]
y=y_all
pool=(SDSbz<53)&(SASbz<50)
# global top-decile risk within pool = double-subthreshold flags
pool_soft=soft[pool]
thr=np.quantile(pool_soft,0.90)
flags=pool&(soft>=thr)
n_flags=int(flags.sum())
print('double-subthreshold flags:',n_flags)

def auc_ci(yv,sv,nb=2000):
    if len(np.unique(yv))<2: return (np.nan,np.nan,np.nan)
    a=roc_auc_score(yv,sv); 
    idxs=np.arange(len(yv))
    bs=[]
    for _ in range(nb):
        s=np.random.choice(idxs,len(idxs),replace=True)
        if len(np.unique(yv[s]))<2: continue
        bs.append(roc_auc_score(yv[s],sv[s]))
    lo,hi=np.percentile(bs,[2.5,97.5])
    return (a,lo,hi)

def sub_table(col, mapping, name):
    raw=df[col].values[idx]
    out=[]
    for lab,vals in mapping.items():
        m=np.isin(raw,vals) if isinstance(vals,list) else (raw==vals)
        if m.sum()==0: continue
        yy=y[m]; ss=soft[m]
        a,lo,hi=auc_ci(yy,ss)
        pn=int(pool[m].sum()); fn=int((flags&m).sum()); fr=fn/pn*100 if pn>0 else np.nan
        brier=np.mean((ss-yy)**2)
        out.append(dict(subgroup=name,level=lab,n=int(m.sum()),dep_rate=round(yy.mean()*100,1),
                        auc=round(a,3) if not np.isnan(a) else None,
                        auc_lo=round(lo,3),auc_hi=round(hi,3),
                        brier=round(brier,4),pool_n=pn,flag_n=fn,flag_rate=round(fr,1)))
    return out

# age bins (Q2 has stray text entries -> coerce)
age=pd.to_numeric(df['Q2'].values[idx],errors='coerce')
ageb=np.where(age<=18,'<=18',np.where(age<=20,'19-20','>=21'))
df['_ageb']=ageb

results=[]
results+=sub_table('Q3',{ 'Male':[1],'Female':[2]},'Sex')
results+=sub_table('Q4',{ 'Urban':[1],'Rural':[2]},'Residence')
results+=sub_table('_ageb',{ '<=18':['<=18'],'19-20':['19-20'],'>=21':['>=21']},'Age')
results+=sub_table('Q11',{ 'High(优/良)':[1,2],'Low(中/差)':[3,4]},'Academic')
results+=sub_table('Q5',{ 'Han':[1],'Other':[2]},'Ethnicity')
results+=sub_table('Q10',{ 'Grad':[1],'Bachelor':[2],'College':[3]},'Education')

for r in results:
    print(f"{r['subgroup']:10s} {str(r['level']):14s} n={r['n']:4d} dep={r['dep_rate']:5.1f}% AUC={r['auc']}({r['auc_lo']}-{r['auc_hi']}) Brier={r['brier']} pool={r['pool_n']} flag={r['flag_n']} rate={r['flag_rate']}%")

json.dump(results,open(os.path.join(OUT,'subgroup_robustness.json'),'w'),ensure_ascii=False,indent=2)
print('saved subgroup_robustness.json')
