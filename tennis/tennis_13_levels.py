# -*- coding: utf-8 -*-
"""TENNIS — value betting segmente par NIVEAU de tournoi (2010-2019)."""
import pandas as pd, numpy as np

df=pd.read_csv('./tennis_data/df_atp.csv',encoding='utf-8',on_bad_lines='skip',low_memory=False)
for c in ['PSW','PSL','MaxW','MaxL']:
    df[c]=pd.to_numeric(df[c],errors='coerce')
df=df.dropna(subset=['PSW','PSL','MaxW','MaxL'])
df['Date']=pd.to_datetime(df['Date'],errors='coerce')
df['annee']=df['Date'].dt.year
df=df[(df['annee']>=2010)&(df['annee']<=2019)]
print(f"{len(df)} matchs 2010-2019 avec cotes\n")

invW,invL=1/df['PSW'],1/df['PSL']; m=invW+invL
df['pW']=invW/m; df['pL']=invL/m
df['EW']=df['MaxW']*df['pW']; df['EL']=df['MaxL']*df['pL']

SEUIL=1.05
rows=[]
for _,r in df.iterrows():
    if r['EW']>SEUIL: rows.append({'Series':r.get('Series'),'annee':r['annee'],'gain':r['MaxW']-1})
    if r['EL']>SEUIL: rows.append({'Series':r.get('Series'),'annee':r['annee'],'gain':-1})
b=pd.DataFrame(rows)
print(f"Value betting seuil>{SEUIL} : {len(b)} paris\n")

print("="*55); print("ROI par NIVEAU de tournoi"); print("="*55)
res=[]
for s in sorted(b['Series'].dropna().unique(), key=lambda x: -len(b[b['Series']==x])):
    sub=b[b['Series']==s]
    if len(sub)>=50:
        roi=sub['gain'].mean()*100
        res.append((s,len(sub),roi))
        print(f"   {str(s):<22} n={len(sub):<5} ROI={roi:+.1f}%  {'🟢' if roi>0 else '🔴'}")

# validation par annee du meilleur niveau
if res:
    best=max(res,key=lambda x:x[2])
    print(f"\n>>> Meilleur niveau : {best[0]} (ROI {best[2]:+.1f}%)")
    print(f"    Validation par annee sur ce niveau :")
    sb=b[b['Series']==best[0]]
    for y in sorted(sb['annee'].unique()):
        s2=sb[sb['annee']==y]
        print(f"       {y:.0f}: n={len(s2):<4} ROI={s2['gain'].mean()*100:+.0f}%")

print("\nVerdict : si un niveau mineur a ROI eleve ET stable -> edge LOCALISE.")