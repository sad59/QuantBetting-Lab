# -*- coding: utf-8 -*-
"""MLB — pourquoi l'edge RL a disparu en 2020/2021 ?"""
import glob, pandas as pd, numpy as np
dfs=[]
for f in glob.glob('./mlb_data/mlb_*.xlsx'):
    d=pd.read_excel(f); d['year']=int(f.split('_')[-1].split('.')[0]); dfs.append(d)
alldf=pd.concat(dfs,ignore_index=True)
def am2dec(ml):
    ml=np.array(ml,float); return np.where(ml>0,ml/100+1,100/np.abs(ml)+1)
v=alldf[alldf['VH']=='V'].reset_index(drop=True); h=alldf[alldf['VH']=='H'].reset_index(drop=True)
n=min(len(v),len(h)); v=v.iloc[:n]; h=h.iloc[:n]
def col(df,c): return pd.to_numeric(df[c],errors='coerce').values
m=pd.DataFrame({'year':v['year'].values,'fv':col(v,'Final'),'fh':col(h,'Final'),
    'rlcv':col(v,'Unnamed: 18'),'rlch':col(h,'Unnamed: 18'),'rlh':col(h,'RunLine')})
m=m.dropna(subset=['fv','fh'])
m['margin']=abs(m['fh']-m['fv']); m['tot']=m['fv']+m['fh']
m['favh']=m['rlh']<0
m['cote_out']=np.where(m['favh'],am2dec(m['rlcv']),am2dec(m['rlch']))
m['cov_fav']=np.where(m['favh'],(m['fh']-m['fv'])>1.5,(m['fv']-m['fh'])>1.5)

print(f"{'An':<6}{'Margin':<8}{'>1.5%':<7}{'>3%':<6}{'>5%':<6}{'Pts':<6}{'CoteOut':<9}{'CouvFav%':<9}")
for y in sorted(m['year'].unique()):
    s=m[m['year']==y]
    print(f"{y:<6}{s['margin'].mean():<8.2f}{(s['margin']>1.5).mean()*100:<7.0f}"
          f"{(s['margin']>3).mean()*100:<6.0f}{(s['margin']>5).mean()*100:<6.0f}"
          f"{s['tot'].mean():<6.1f}{s['cote_out'].mean():<9.2f}{s['cov_fav'].mean()*100:<9.0f}")

print("\nLecture :")
print("- Si Margin/'>1.5%' MONTE en 2020/21 -> H1 (plus de blowouts, favori couvre plus)")
print("- Si CoteOut BAISSE sans changement de margin -> H2/H3 (marche ajuste ou artefact)")
print("- Si Pts change brutalement -> H4 (regles COVID)")

# le marche etait-il efficient ? cote implicite vs couverture reelle
print("\n[Efficience] cote implicite outsider (1/cote) vs couverture reelle outsider :")
for y in sorted(m['year'].unique()):
    s=m[m['year']==y].dropna(subset=['cote_out'])
    impl=(1/s['cote_out']).mean()*100      # proba implicite de l'outsider
    reel=(~s['cov_fav']).mean()*100          # couverture reelle outsider
    print(f"   {y}: implicite={impl:.0f}% reel={reel:.0f}% ecart={reel-impl:+.0f}pts")