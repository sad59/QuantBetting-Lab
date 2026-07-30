# -*- coding: utf-8 -*-
"""MLB — BATTERIE COMPLETE d'hypotheses (comme les 16 du turf)."""
import glob, pandas as pd, numpy as np

dfs=[]
for f in glob.glob('./mlb_data/mlb_*.xlsx'):
    d=pd.read_excel(f); d['year']=int(f.split('_')[-1].split('.')[0]); dfs.append(d)
alldf=pd.concat(dfs,ignore_index=True)
for c in ['Final','Close','Open','RunLine','Unnamed: 18','CloseOU','OpenOU','Unnamed: 22']:
    if c in alldf.columns: alldf[c]=pd.to_numeric(alldf[c],errors='coerce')

def am2dec(ml):
    ml=np.array(ml,float); return np.where(ml>0,ml/100+1,100/np.abs(ml)+1)

v=alldf[alldf['VH']=='V'].reset_index(drop=True)
h=alldf[alldf['VH']=='H'].reset_index(drop=True)
n=min(len(v),len(h)); v=v.iloc[:n]; h=h.iloc[:n]
m=pd.DataFrame({'year':v['year'].values,
    'fv':v['Final'].astype(float).values,'fh':h['Final'].astype(float).values,
    'ov':v['Open'].astype(float).values,'oh':h['Open'].astype(float).values,
    'cv':v['Close'].astype(float).values,'ch':h['Close'].astype(float).values,
    'rlv':v['RunLine'].astype(float).values,'rlh':h['RunLine'].astype(float).values,
    'rlcv':v['Unnamed: 18'].astype(float).values,'rlch':h['Unnamed: 18'].astype(float).values,
    'ouv':v['CloseOU'].astype(float).values,'ouh':h['CloseOU'].astype(float).values,
    'pv':v['Pitcher'].astype(str).values,'ph':h['Pitcher'].astype(str).values})
m=m[m['fv'].notna()&m['cv'].notna()&m['ch'].notna()]
m['hw']=(m['fh']>m['fv']).astype(int)
m['dv']=am2dec(m['cv']); m['dh']=am2dec(m['ch'])
m['dov']=am2dec(m['ov']); m['doh']=am2dec(m['oh'])
m['tot']=m['fv']+m['fh']; m['ou']=m['ouv'].fillna(m['ouh'])
N=len(m)
def roi(g): g=np.array(g); return f"ROI={g.mean()*100:+.1f}% (n={len(g)})" if len(g)>0 else "n=0"
print(f"{N} matchs | {m['year'].min()}-{m['year'].max()}\n")
print("="*62)

# 1-2 FLB moneyline
fav_h=m['dh']<m['dv']
gf=np.where(fav_h,np.where(m['hw']==1,m['dh']-1,-1),np.where(m['hw']==0,m['dv']-1,-1))
go=np.where(fav_h,np.where(m['hw']==0,m['dv']-1,-1),np.where(m['hw']==1,m['dh']-1,-1))
print(f"[1] Parier FAVORI moneyline    : {roi(gf)}")
print(f"[2] Parier OUTSIDER moneyline  : {roi(go)}")

# 3-4 Home advantage
gh=np.where(m['hw']==1,m['dh']-1,-1); gv=np.where(m['hw']==0,m['dv']-1,-1)
print(f"[3] Parier HOME                : {roi(gh)}")
print(f"[4] Parier VISITOR             : {roi(gv)}")

# 5 Steam moneyline
sv=m['dov']-m['dv']; sh=m['doh']-m['dh']; soh=sh>sv
gs=np.where(np.maximum(sv,sh)>0.05,
    np.where(soh,np.where(m['hw']==1,m['dh']-1,-1),np.where(m['hw']==0,m['dv']-1,-1)),np.nan)
print(f"[5] STEAM moneyline (>0.05)    : {roi(gs[~np.isnan(gs)])}")

# 6-7 Run line (favori -1.5 / outsider +1.5)
m['rl_dec_v']=am2dec(m['rlcv']); m['rl_dec_h']=am2dec(m['rlch'])
favrl_h=m['rlh']<0   # home favori run line (-1.5)
cover_h=m['fh']-m['fv']>1.5; cover_v=m['fv']-m['fh']>1.5
grl_fav=np.where(favrl_h,np.where(cover_h,m['rl_dec_h']-1,-1),np.where(cover_v,m['rl_dec_v']-1,-1))
grl_out=np.where(favrl_h,np.where(~cover_h,m['rl_dec_v']-1,-1),np.where(~cover_v,m['rl_dec_h']-1,-1))
print(f"[6] Parier FAVORI run line     : {roi(grl_fav)}")
print(f"[7] Parier OUTSIDER run line   : {roi(grl_out)}")
print(f"    (efficience: favori couvre {cover_h.where(favrl_h,cover_v).mean()*100:.1f}%, ideal=50%)")

# 8-9 Over/Under (cote standard -110 = 1.909)
OU=1.909
ovr=m['tot']>m['ou']
gov=np.where(ovr,OU-1,-1); gun=np.where(~ovr,OU-1,-1)
print(f"[8] Parier OVER                : {roi(gov)}  (over {ovr.mean()*100:.1f}%)")
print(f"[9] Parier UNDER               : {roi(gun)}  (under {(~ovr).mean()*100:.1f}%)")

# 10 Steam total (mouvement OpenOU->CloseOU : si total baisse, under ?)
m['ou_open']=m['ouv']  # proxy
# on teste : parier under si CloseOU < OpenOU (total qui baisse)
# (pas de colonne OpenOU fiable partout -> on saute si absent)

# 11-13 Tranches de cotes (favori)
m['cfav']=np.where(fav_h,m['dh'],m['dv'])
print(f"\n[11-13] Parier FAVORI par tranche de cote :")
for lo,hi in [(1,1.4),(1.4,1.8),(1.8,2.5),(2.5,10)]:
    sub=m[(m['cfav']>=lo)&(m['cfav']<hi)]
    g=np.where(sub['dh']<sub['dv'],np.where(sub['hw']==1,sub['dh']-1,-1),np.where(sub['hw']==0,sub['dv']-1,-1))
    print(f"      cote [{lo},{hi}): {roi(g)}")

# 14 Effet pitcher gaucher (nom contient '-L')
m['ph_L']=m['ph'].str.contains('-L',na=False); m['pv_L']=m['pv'].str.contains('-L',na=False)
# parier home si pitcher home gaucher
gL=m[(m['ph_L'])&(m['dh']<2.5)]
gg=np.where(gL['hw']==1,gL['dh']-1,-1)
print(f"\n[14] HOME avec pitcher gaucher : {roi(gg)}")

print("\n"+"="*62)
print("Verdict : si UNE hypothese a ROI>0 stable -> piste MLB. Si toutes ~0/- -> efficient.")