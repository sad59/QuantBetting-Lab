# -*- coding: utf-8 -*-
"""NBA — inspection des donnees (colonnes, cotes, annees)."""
import glob, pandas as pd

files=glob.glob('./nba_data/*.csv')
print(f"{len(files)} fichiers : {[f.split(chr(92))[-1] for f in files]}\n")
if not files: print("Aucun fichier dans ./nba_data/ . Telecharge d'abord."); raise SystemExit

df=pd.concat([pd.read_csv(f,encoding='utf-8',on_bad_lines='skip',low_memory=False) for f in files],ignore_index=True)
print(f"{len(df)} lignes | {len(df.columns)} colonnes\n")
print(f"Colonnes :\n{list(df.columns)}\n")

# colonnes date
dc=[c for c in df.columns if 'date' in c.lower()]
for c in dc:
    d=pd.to_datetime(df[c],errors='coerce')
    if d.notna().sum()>0: print(f"Date '{c}' : {d.min()} -> {d.max()}")

# colonnes cotes
odds=[c for c in df.columns if any(k in c.lower() for k in ['odds','line','money','ml','spread','total','pin','bet','close','open','book'])]
print(f"\nColonnes cotes probables : {odds}")
print(f"\nApercu :\n{df.head(3).to_string()}")