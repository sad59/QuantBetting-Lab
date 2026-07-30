# -*- coding: utf-8 -*-
"""NBA — test d'efficience : FLB moneyline + spread + total."""
import glob, pandas as pd, numpy as np

files=glob.glob('./nba_data/*.csv')
df=pd.concat([pd.read_csv(f,encoding='utf-8',on_bad_lines='skip',low_memory=False) for f in files],ignore_index=True)
for c in ['moneyline_away','moneyline_home','spread','total','score_away','score_home']:
    df[c]=pd.to_numeric(df[c],errors='coerce')
df=df.dropna(subset=['moneyline_away','moneyline_home','score_away','score_home'])

# conversion americain -> decimal
def am2dec(ml): return np.where(ml>0, ml/100+1, 100/np.abs(ml)+1)
df['dec_away']=am2dec(df['moneyline_away']); df['dec_home']=am2dec(df['moneyline_home'])
df['home_win']=(df['score_home']>df['score_away']).astype(int)
df['fav_home']=(df['whos_favored']=='home')

# TEST 1 : FLB moneyline
df['gain_fav']=np.where(df['fav_home'],
    np.where(df['home_win']==1,df['dec_home']-1,-1),
    np.where(df['home_win']==0,df['dec_away']-1,-1))
df['gain_out']=np.where(df['fav_home'],
    np.where(df['home_win']==0,df['dec_away']-1,-1),
    np.where(df['home_win']==1,df['dec_home']-1,-1))
print(f"{len(df)} matchs NBA | {df['season'].min()}-{df['season'].max()}\n")
print("="*55); print("[1] FLB MONEYLINE"); print("="*55)
print(f"  Parier FAVORI   : ROI={df['gain_fav'].mean()*100:+.1f}%")
print(f"  Parier OUTSIDER : ROI={df['gain_out'].mean()*100:+.1f}%")

# TEST 2 : efficience spread (favori doit couvrir ~50%)
df['margin']=df['score_home']-df['score_away']
df['fav_covers']=np.where(df['fav_home'],df['margin']>df['spread'],-df['margin']>df['spread'])
print(f"\n[2] SPREAD : favori couvre {df['fav_covers'].mean()*100:.1f}%  (efficient=50%)")

# TEST 3 : efficience total
df['over']=(df['score_home']+df['score_away'])>df['total']
print(f"[3] TOTAL  : over {df['over'].mean()*100:.1f}%  (efficient=50%)")

# validation par saison (FLB favori)
print("\n[4] Par saison (parier FAVORI moneyline) :")
for s in sorted(df['season'].unique())[-8:]:
    sub=df[df['season']==s]
    print(f"   {s}: n={len(sub):<5} ROI={sub['gain_fav'].mean()*100:+.0f}%")

print("\nVerdict : ROI proche de 0 partout + spread/total ~50% -> marche NBA EFFICIENT.")
print("Si ROI favori/outsider >0 stable -> edge (comme le steam foot).")