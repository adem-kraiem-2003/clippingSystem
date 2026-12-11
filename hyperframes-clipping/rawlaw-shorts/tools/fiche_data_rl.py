"""Données brutes des 16 moments du guide : phrases minutées, part du plan large, mots à surveiller."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
W = json.loads((ROOT/"source/words_aligned.json").read_text(encoding="utf-8"))
S = json.loads((ROOT/"review/shots.json").read_text())
G = {1:(154,202),2:(234,308),3:(359,471),4:(487,564),5:(750,809),6:(809,924),7:(1118,1168),8:(1263,1340),
     9:(1529,1604),10:(1702,1772),11:(1813,1903),12:(2096,2154),13:(2924,3013),14:(3124,3153),15:(3264,3368),16:(3487,3543)}
PROF = re.compile(r"\b(fuck\w*|shit\w*|bullshit|motherfuck\w*|ass|damn|hell|dumb)\b", re.I)
DATED = re.compile(r"\b(million|billion|vegas|grow|june|tickets?|ebitda|spent|spend|hire|hiring|\d{3,}|percent|year|years)\b", re.I)
for n,(a,b) in G.items():
    ws = [w for w in W if a-8 <= w["start"] < b+8]
    two = sum(max(0,min(b,s["end"])-max(a,s["start"])) for s in S if s["group"]!=1)
    print(f"\n=== {n:02d} {a}-{b} ({b-a}s) large={two/(b-a):.0%}")
    sent=[];cur=[]
    for w in ws:
        cur.append(w)
        if re.search(r"[.?!]$", w["text"]) and len(cur)>=2:
            sent.append(cur);cur=[]
    if cur: sent.append(cur)
    for s in sent:
        t=" ".join(x["text"] for x in s)
        flag=("P" if PROF.search(t) else "")+("D" if DATED.search(t) else "")
        print(f"{s[0]['start']:8.2f}-{s[-1]['end']:8.2f} {flag:2} {t[:150]}")
    sh=[(s["start"],"W" if s["group"]!=1 else "J") for s in S if s["end"]>a and s["start"]<b]
    print("plans:", " ".join(f"{t:.0f}{k}" for t,k in sh))
