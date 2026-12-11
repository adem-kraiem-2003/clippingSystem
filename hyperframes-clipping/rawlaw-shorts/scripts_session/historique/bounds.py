import sys, json
sys.path.insert(0, "tools")
import build_lhm as B
AL = json.loads((B.SOURCE / "lhm_01_words_aligned.json").read_text(encoding="utf-8"))
def show(segs, label):
    for a, b in segs:
        ins = [i for i, w in enumerate(AL) if w["end"] > a and w["start"] < b]
        if not ins:
            print(f"   {label} {a:.2f}-{b:.2f} (vide)"); continue
        i, j = ins[0], ins[-1]
        def t(k):
            return AL[k]["text"] if 0 <= k < len(AL) else "-"
        cutf = max(0, a - AL[i]["start"]); cute = max(0, AL[j]["end"] - b)
        flag = ""
        if cutf > .02: flag += f" DEBUT-ROGNE {cutf:.2f}"
        if cute > .02: flag += f" FIN-ROGNEE {cute:.2f}"
        print(f"   {label} {a:8.2f}-{b:8.2f} | {t(i-2)} {t(i-1)} [{AL[i]['text']} {t(i+1)} {t(i+2)} ... {t(j-2)} {t(j-1)} {AL[j]['text']}] {t(j+1)} {t(j+2)}{flag}")
for k in sys.argv[1:]:
    cold, main = B.segments(k)
    print(f"== {k}  durée {sum(b-a for a,b in cold+main):.1f}")
    show(cold, "cold"); show(main, "main")
