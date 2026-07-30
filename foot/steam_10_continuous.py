import os
# -*- coding: utf-8 -*-
"""STEAM production — surveillance CONTINUE 24/7 + robustesse."""
import requests, time, csv, os
from datetime import datetime

API_KEY=os.environ.get("ODDS_API_KEY","")
BASE="https://api.the-odds-api.com/v4"
COMPETS=['soccer_epl','soccer_france_ligue_one','soccer_spain_la_liga',
         'soccer_germany_bundesliga','soccer_italy_serie_a']
SEUIL=0.10; INTERVALLE=180
BANKROLL=1000.0; FRACTION=0.25
HIST="steam_history.csv"; ALERTES="steam_alertes.csv"

def kelly(c_pin,c_max):
    p=1.0/c_pin; edge=c_max*p-1
    return (edge,edge/(c_max-1)) if edge>0 else (edge,0.0)

def odds(m):
    pin=None; mx={}
    for bk in m['bookmakers']:
        mk=[x for x in bk['markets'] if x['key']=='h2h']
        if not mk: continue
        for o in mk[0]['outcomes']:
            mx[o['name']]=max(mx.get(o['name'],0),o['price'])
            if bk['key']=='pinnacle': pin=pin or {}; pin[o['name']]=o['price']
    return pin,mx

def load():
    ref={}
    if os.path.exists(HIST):
        with open(HIST,encoding='utf-8') as f:
            for r in csv.DictReader(f):
                ref[(r['match_id'],r['outcome'])]={'first':float(r['first_price']),
                    'last':float(r['last_price']),'home':r['home'],'away':r['away'],
                    'commence':r['commence'],'time':r['last_time']}
    return ref

def save(ref):
    with open(HIST,'w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['match_id','home','away','commence','outcome',
                                       'first_price','last_price','last_time'])
        w.writeheader()
        for (mid,out),d in ref.items():
            w.writerow({'match_id':mid,'home':d['home'],'away':d['away'],'commence':d['commence'],
                        'outcome':out,'first_price':d['first'],'last_price':d['last'],'last_time':d['time']})

def log_alerte(row):
    new=not os.path.exists(ALERTES)
    with open(ALERTES,'a',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['time','match','outcome','old','new','baisse','cmax','edge','mise'])
        if new: w.writeheader()
        w.writerow(row)

ref=load(); cycle=0
print(f"🚀 Capteur CONTINU | seuil -{SEUIL:.0%} | {len(COMPETS)} ligues | bankroll {BANKROLL:.0f}€ | Ctrl+C pour stopper")
while True:
    cycle+=1
    try:
        print(f"\n=== CYCLE {cycle}  ({datetime.now():%H:%M:%S}) | {len(ref)} refs ===")
        for compet in COMPETS:
            r=requests.get(f"{BASE}/sports/{compet}/odds",
                params={"apiKey":API_KEY,"regions":"eu","markets":"h2h","odds_format":"decimal"},timeout=30)
            if r.status_code!=200: print(f"  [{compet}] err {r.status_code}"); continue
            print(f"  [{compet}] credits:{r.headers.get('x-requests-remaining','?')}")
            for m in r.json():
                pin,mx=odds(m)
                if not pin: continue
                mid,home,away,comm=m['id'],m['home_team'],m['away_team'],m['commence_time']
                for out,price in pin.items():
                    key=(mid,out)
                    if key not in ref:
                        ref[key]={'first':price,'last':price,'home':home,'away':away,'commence':comm,'time':datetime.now().isoformat()}
                    else:
                        old=ref[key]['first']; baisse=(old-price)/old
                        ref[key]['last']=price; ref[key]['time']=datetime.now().isoformat()
                        if baisse>=SEUIL:
                            cmax=mx.get(out,price); edge,k=kelly(price,cmax)
                            mise=BANKROLL*k*FRACTION if edge>0 else 0
                            print(f"    🚨 STEAM {home} vs {away} | {out} | {old}->{price} (-{baisse*100:.0f}%) | edge={edge*100:+.0f}% | MISE={mise:.0f}€")
                            log_alerte({'time':datetime.now().isoformat(),'match':f"{home} vs {away}",'outcome':out,
                                'old':old,'new':price,'baisse':f"{baisse*100:.0f}%",'cmax':cmax,'edge':f"{edge*100:.1f}%",'mise':f"{mise:.0f}"})
        save(ref)
    except KeyboardInterrupt: print("\n⏹ Arret manuel."); save(ref); break
    except Exception as e: print(f"  ⚠ erreur cycle : {str(e)[:80]}")
    time.sleep(INTERVALLE)