# -*- coding: utf-8 -*-
"""FOOT ETAPE 3 (corrige) — STEAM : cote qui baisse (ouverture -> closing Pinnacle)."""
import glob
import pandas as pd

files=glob.glob('./foot_data/*.csv')
df=pd.concat([pd.read_csv(f,encoding='utf-8',on_bad_lines='skip') for f in files],ignore_index=True)
num_cols=['PSH','PSD','PSA','PSCH','PSCD','PSCA','MaxH','MaxD','MaxA']   # FTR reste a part
df=df.dropna(subset=num_cols+['FTR'])
df=df[df['FTR'].isin(['H','D','A'])]
for c in num_cols: df[c]=pd.to_numeric(df[c],errors='coerce')
df=df.dropna(subset=num_cols)
print(f"{len(df)} matchs\n")

df['mvH']=(df['PSCH']-df['PSH'])/df['PSH']   # steam domicile (negatif = baisse)
df['mvA']=(df['PSCA']-df['PSA'])/df['PSA']   # steam exterieur

def test_steam(seuil, src):
    rows=[]
    for _,r in df.iterrows():
        if r['mvH']<r['mvA'] and r['mvH']<-seuil:
            pick='H'; cote=r['MaxH'] if src=='max' else r['PSH']
        elif r['mvA']<-seuil:
            pick='A'; cote=r['MaxA'] if src=='max' else r['PSA']
        else:
            continue
        gain=cote if r['FTR']==pick else 0.
        rows.append({'Saison':r.get('Saison'),'gain':gain})
    return pd.DataFrame(rows)

print("="*64); print("STEAM — cote qui baisse (ouverture -> closing Pinnacle)"); print("="*64)
for seuil in [0.05,0.10,0.15]:
    for src in ['max','pinnacle']:
        vb=test_steam(seuil,src)
        if len(vb)==0:
            print(f"   baisse>{seuil:.0%} cote={src:<8} : aucun pari"); continue
        m=len(vb); g=vb['gain'].sum(); roi=(g-m)/m*100
        saisons=" ".join(f"{s}:{(vb[vb.Saison==s]['gain'].sum()-len(vb[vb.Saison==s]))/len(vb[vb.Saison==s])*100:+.0f}%"
                        for s in sorted(vb['Saison'].dropna().unique()))
        print(f"   baisse>{seuil:.0%} cote={src:<8} n={m:<5} ROI={roi:+.0f}%  | {saisons}")

print("\nVerdict : ROI>0 stable -> steam = signal reel. Negatif -> marche efficient.")