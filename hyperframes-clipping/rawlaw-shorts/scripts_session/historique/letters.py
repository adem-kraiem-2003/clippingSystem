import sys, json
sys.path.insert(0,"tools")
import numpy as np
import align_lhm as A, check_words_lhm as C
lp = np.load("review/lhm_01_emissions.npy", mmap_mode="r")
print(lp.shape, A.FRAME)
for lo,hi in [(111.2,112.4),(115.3,116.6),(1948.6,1950.6),(2624.2,2625.3),(2961.0,2963.2),(2556.0,2556.8),(1225.0,1226.8),(241.0,242.6)]:
    print(lo,hi,repr(C.read_letters(np.asarray(lp[int(lo/A.FRAME):int(hi/A.FRAME)],dtype=np.float32))))
AL=json.load(open("assets/source/lhm_01_words_aligned.json",encoding="utf-8")); W=json.load(open("assets/source/lhm_01_words.json",encoding="utf-8"))
sh=lambda L,lo,hi:' '.join(f"{w['text']}[{w['start']:.2f}-{w['end']:.2f}{'*' if w.get('interpolated') else ''}]" for w in L if w['end']>lo and w['start']<hi)
print('WH g',sh(W,1948.4,1950.6)); print('WH o',sh(W,2960.8,2962.4)); print('AL o',sh(AL,2960.8,2962.4)); print('AL f5',sh(AL,240.6,241.7))
i=[k for k,w in enumerate(AL) if w['text'].lower().startswith('getting') and 2580<w['start']<2594]
print('k2',[sh(AL,AL[k]['start']-.05,AL[k]['end']+1.0) for k in i])
