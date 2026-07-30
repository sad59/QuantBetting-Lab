# -*- coding: utf-8 -*-
"""OPUS — test SANS cote_pmu (reponse a la critique de Kimi)."""
import os, glob, json, re, unicodedata
from collections import defaultdict
import numpy as np, xgboost as xgb, requests

DOSSIER="./mes_courses_final"; CACHE="./rapports_pmu_cache.json"
AE=set('ABCDE'); H={'User-Agent':'Mozilla/5.0'}
BASE="https://offline.turfinfo.api.pmu.fr/rest/client/1/programme"
ELITE=["raffin","abrivard","nivard","gelormini","rochard","verva","mottier","ouvrie",
"thomain","bazire","lagadeuc","collette","lebourgeois","duvaldestin","ploquin","barrier",
"bekaert","wiels","locqueneux","derieux","lamy","baudouin","goetz","marmion","frecelle",
"guzzinati","armellini","dubois","leblanc","bridault","allard","terry","david","ricart",
"boisnard","dollion","rocher","levesque"]

def is_elite_driver(d): return int(bool(d and any(e in d.lower() for e in ELITE)))
def has_recent_dai(m,nb=3):
    if not m: return True
    t=re.findall(r'\d+[amdhp]|D[a-z]*',str(m).lower()); r=t[:nb] if len(t)>=nb else t
    return any(p.startswith('d') for p in r)
def score_forme_decay(m,lam=0.85,max_c=6):
    if not m: return 0.,0.,0.
    toks=re.findall(r'(\d+)([amdhp])|d([a-z]*)',str(m).lower()); perfs=[]
    for x in toks:
        ps=x[0] if x[0] else 'D'
        perfs.append(99 if ps=='D' else int(ps) if ps.isdigit() else 99)
    perfs=perfs[:max_c]; sp=sv=sr=0.; w=1.
    for pl in perfs:
        if pl in (1,2,3): sp+=w
        if pl==1: sv+=w
        if pl<99 and pl<=5: sr+=w*(1-(pl-1)*0.15)
        elif pl<99 and pl>5: sr-=w*((pl-5)*0.15)
        elif pl==99: sr-=w*0.5
        w*=lam
    return sp,sv,sr

def build_features(partants, avec_cote=True):
    base=[]
    for p in partants:
        cote=float(p.get('cote_pmu',100))
        if cote>=99 or cote<=0.1: cote=10.0
        m=str(p.get('musique','')); toks=m.split()
        mc=' '.join(toks[1:]) if len(toks)>1 else m
        pod,vic,reg=score_forme_decay(mc)
        base.append({'cote':cote,'elite':is_elite_driver(p.get('driver','')),
                     'zdai':int(not has_recent_dai(mc,3)),'pod':pod,'vic':vic,'reg':reg})
    cm=np.mean([b['cote'] for b in base]); pm=np.mean([b['pod'] for b in base])
    X=[]
    for b in base:
        if avec_cote:
            X.append([b['cote'],b['elite'],b['zdai'],b['pod'],b['vic'],b['reg'],
                      b['cote']-cm,b['cote']/(cm+1e-5),b['pod']-pm])
        else:
            X.append([b['elite'],b['zdai'],b['pod'],b['vic'],b['reg'],b['pod']-pm])
    return np.array(X)

def normalize(s):
    s=unicodedata.normalize('NFD',(s or '').upper()); s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    return re.sub(r'[^A-Z]','',s)
def load_cache():
    if os.path.exists(CACHE):
        try: return json.load(open(CACHE,encoding='utf-8'))
        except: pass
    return {}
prog_cache={}
def get_programme(dp):
    if dp in prog_cache: return prog_cache[dp]
    try: d=requests.get(f"{BASE}/{dp}",headers=H,timeout=15).json(); prog_cache[dp]=d; return d
    except: prog_cache[dp]=None; return None
def get_rapports(dp,R,C,cache):
    k=f"{dp}_R{R}_C{C}"
    if k in cache: return cache[k]
    try: d=requests.get(f"{BASE}/{dp}/R{R}/C{C}/rapports-definitifs",headers=H,timeout=15).json(); cache[k]=d; return d
    except: cache[k]=None; return None
def find_R(prog,hippo):
    if not prog: return None
    hn=normalize(hippo)
    for r in prog.get('programme',{}).get('reunions',[]):
        if normalize(r['hippodrome']['libelleCourt'])==hn: return r['numOfficiel']
    for r in prog.get('programme',{}).get('reunions',[]):
        pn=normalize(r['hippodrome']['libelleCourt'])
        if hn and (hn in pn or pn in hn): return r['numOfficiel']
    return None
def parse_sp(rap):
    sp={}
    if not rap: return sp
    for pari in rap:
        if pari.get('typePari')=='SIMPLE_PLACE':
            for rb in pari.get('rapports',[]):
                try: sp[int(rb['combinaison'])]=rb['dividendePourUnEuro']/100
                except: pass
    return sp

cache=load_cache(); courses=[]
for fp in glob.glob(os.path.join(DOSSIER,"*.json")):
    try: d=json.load(open(fp,encoding='utf-8'))
    except: continue
    if not d.get('data_quality',{}).get('utilisable_retrotest'): continue
    arr=d.get('resultats',{}).get('arrivee',[])
    if not arr: continue
    part=d.get('partants',[])
    if len(part)<7: continue
    c=d.get('course',{})
    if c.get('type_course','').strip().upper()[:1] not in AE: continue
    date=c.get('date',''); y,m,dd=date.split('-'); dp=f"{dd}{m}{y}"
    R=find_R(get_programme(dp),c.get('hippodrome',''))
    sp=parse_sp(get_rapports(dp,R,c.get('race_number',0),cache)) if R is not None else {}
    if not sp: continue
    courses.append({'mois':date[:7],'date':date,'partants':part,'arrivee':arr,'sp':sp})
courses.sort(key=lambda c:c['date'])
print(f"{len(courses)} courses A-E avec rapports\n")

def run(avec_cote):
    def train(liste):
        Xa,ya,g=[],[],[]
        for c in liste:
            X=build_features(c['partants'],avec_cote); pos={n:i+1 for i,n in enumerate(c['arrivee'])}
            Xa.append(X); ya.extend([int(16/pos.get(p['numero'],99)) for p in c['partants']]); g.append(len(c['partants']))
        m=xgb.XGBRanker(objective='rank:pairwise',eval_metric='ndcg',tree_method='hist',max_depth=5,
                        eta=0.05,n_estimators=100,subsample=0.8,colsample_bytree=0.8,verbosity=0,random_state=42)
        m.fit(np.vstack(Xa),np.array(ya),group=g); return m
    par=defaultdict(list)
    for c in courses: par[c['mois']].append(c)
    mois=sorted(par.keys()); mise=gain=win=0; tc=[]
    for i,mo in enumerate(mois):
        if i==0: tc+=par[mo]; continue
        model=train(tc)
        for c in par[mo]:
            X=build_features(c['partants'],avec_cote); order=np.argsort(-model.predict(X))
            top0=c['partants'][order[0]]['numero']; mise+=1
            if top0 in c['arrivee'][:3] and top0 in c['sp']: gain+=c['sp'][top0]; win+=1
        tc+=par[mo]
    roi=(gain-mise)/mise*100 if mise else 0; taux=win/mise*100 if mise else 0
    return mise,taux,roi

print("="*60); print("COMPARAISON AVEC vs SANS cote_pmu (walk-forward identique)"); print("="*60)
for ac in [True,False]:
    n,t,r=run(ac)
    tag="AVEC cote (9 features)" if ac else "SANS cote (6 features)"
    print(f"   {tag:<26} n={n} | Place={t:.0f}% | ROI={r:+.1f}%")
print("="*60)
print("Si SANS cote ~ -18%  -> tout venait de la cote (marche efficient)")
print("Si SANS cote ~ -8%   -> vrai signal (ferrure/musique/driver)")