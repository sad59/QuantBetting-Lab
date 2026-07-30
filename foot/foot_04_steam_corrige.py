# -*- coding: utf-8 -*-
"""FOOT — backtest steam CORRIGE : pari a la cote de FERMETURE (realiste)."""
import glob, pandas as pd
files=glob.glob('./foot_data/*.csv')
df=pd.concat([pd.read_csv(f,encoding='utf-8',on_bad_lines='skip') for f in files],ignore_index=True)
cols=['PSH','PSD','PSA','PSCH','PSCD','PSCA','MaxH','MaxD','MaxA']
df=df.dropna(subset=cols+['FTR']); df=df[df['FTR'].isin(['H','D','A'])]
for c in cols: df[c]=pd.to_numeric(df[c],errors='coerce')
df=df.dropna(subset=cols)
df['mvH']=(df['PSCH']-df['PSH'])/df['PSH']; df['mvA']=(df['PSCA']-df['PSA'])/df['PSA']
print(f"{len(df)} matchs\n")

def test(seuil):
    rows=[]
    for _,r in df.iterrows():
        if r['mvH']<r['mvA'] and r['mvH']<-seuil: pick='H'; ouv,ferm,mx=r['PSH'],r['PSCH'],r['MaxH']
        elif r['mvA']<-seuil: pick='A'; ouv,ferm,mx=r['PSA'],r['PSCA'],r['MaxA']
        else: continue
        w=1 if r['FTR']==pick else 0
        rows.append({'S':r.get('Saison'),'ouv':ouv*w,'ferm':ferm*w,'mx':mx*w})
    return pd.DataFrame(rows)

print("="*70); print("STEAM corrige : OUVERTURE(biaise) vs FERMETURE(realiste) vs MAX"); print("="*70)
for seuil in [0.05,0.10,0.15]:
    vb=test(seuil); m=len(vb)
    if m==0: print(f"  seuil>{seuil:.0%} : aucun pari"); continue
    roi=lambda col:(vb[col].sum()-m)/m*100
    print(f"  seuil>{seuil:.0%} n={m:<5} | OUVERTURE={roi('ouv'):+.0f}%  FERMETURE={roi('ferm'):+.0f}%  MAX={roi('mx'):+.0f}%")
    # detail par saison en FERMETURE (le chiffre realiste)
    sais=" ".join(f"{s}:{(vb[vb.S==s]['ferm'].sum()-len(vb[vb.S==s]))/len(vb[vb.S==s])*100:+.0f}%"
                  for s in sorted(vb['S'].dropna().unique()))
    print(f"        FERMETURE par saison : {sais}")
print("="*70)
print("Le chiffre REALISTE = FERMETURE (tu paries apres le steam, cote baissee).")
print("Si FERMETURE>0 stable -> edge reel mais plus faible. Si ~0 -> +14% etait un artefact.")