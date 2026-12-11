# clip_007 : Worst Hot Chocolate vs Best French Toast

Clip brut : clips_raw/clip_007_source.mp4 · 18.6 s · 1920x1080 23.976 i/s
Plan : accroche « That is the worst hot chocolate I ever had in my life. » · texte prévu « BREAKFAST DEBATE 🥞 »
Pourquoi ce clip : Dispute à deux voix : « pire chocolat chaud de ma vie », puis un 10/10 sur le pain perdu que l'autre déteste, puis « best French toast I ever had ». Rythme vif, ton franc. Contient des gros mots (non masqués).
Contexte nécessaire : Aucun. On ne voit pas qui répond sans l'image.
Signaux d'audience : chaleur 0.31 (0 = rien, 1 = le moment le plus fort du live)
Planche d'images à regarder : edit/analysis/clip_007_frames.jpg

## Image

Visage détecté sur 85% des échantillons (5 par seconde) ; deux visages ou plus sur 1%.
Taille médiane du visage : 19% de la largeur de l'image.
Position horizontale du visage (0 = gauche, 1 = droite ; – = aucun) : 0-5 s 0.48 · 5-10 s 0.45 · 10-15 s 0.57 · 15-19 s 0.48
Changements de plan détectés : 6.8 s, 8.0 s, 9.8 s, 10.8 s, 11.0 s, 11.6 s, 17.2 s

## Plans de caméra

Changements de plan mesurés à l'image près ; ancres `t=` calées pour que le cadrage change sur la première image du nouveau plan :
- 0.00-11.00 s : gros plan (suivi du visage)
- 11.00-11.64 s : plan large (image entière sur fond flou)
- 11.64-18.56 s : gros plan (suivi du visage)

Cadrage proposé pour `reframe` (le suivi du visage se trompe de personne sur un plan large) :

```json
"reframe": {
  "layout": "track_face",
  "no_face": "fit_blur",
  "shots": [
    {
      "at": "t=10.9902",
      "layout": "fit_blur",
      "reason": "plan large : les deux personnes à l'image"
    },
    {
      "at": "t=11.6158",
      "layout": "track_face",
      "reason": "retour au gros plan"
    }
  ]
}
```

## Voix

78 mots, 4.2 mots/s en moyenne. Par tranche de 5 s :
- 0-5 s : 3.4 mots/s, énergie -21 dB
- 5-10 s : 3.4 mots/s, énergie -24 dB
- 10-15 s : 5.4 mots/s, énergie -21 dB
- 15-19 s : 4.8 mots/s, énergie -24 dB

Silences mesurés de plus de 0.4 s entre deux mots (id à mettre dans pauses.keep_after pour garder un silence qui porte l'émotion) :
- après w_003766 « bad. » : 0.61 s (5.21-5.81)

## Transcription (temps dans le clip brut)

[0.00-3.44] w_003750…w_003762 : That is the worst hot chocolate I ever had in my fucking life.
[3.68-4.92] w_003763…w_003766 : That shit was bad.
[5.70-6.58] w_003767…w_003768 : That's undrinkable.
[6.76-7.88] w_003769…w_003772 : Breakfast probably like a...
[7.88-9.60] w_003773…w_003781 : That was a 10 out of 10 French toast.
[9.60-11.56] w_003782…w_003790 : I don't like French toast, it's just not right.
[11.78-12.16] w_003791…w_003792 : That shit?
[12.44-13.68] w_003793…w_003802 : I'm not going to tell by the way it looked.
[13.80-15.22] w_003803…w_003811 : I knew it was going to taste like that.
[15.34-16.96] w_003812…w_003820 : It was the best French Toasters I ever had.
[17.24-18.46] w_003821…w_003827 : I'll tap in with this place, bro.

## Mots (pour les ancres)

w_003750   0.00   0.28 That
w_003751   0.28   0.44 is
w_003752   0.44   0.62 the
w_003753   0.62   0.98 worst
w_003754   0.98   1.20 hot
w_003755   1.20   1.60 chocolate
w_003756   1.60   1.80 I
w_003757   1.80   2.06 ever
w_003758   2.06   2.32 had
w_003759   2.32   2.44 in
w_003760   2.44   2.64 my
w_003761   2.64   3.02 fucking
w_003762   3.02   3.44 life.
w_003763   3.68   4.02 That
w_003764   4.02   4.18 shit
w_003765   4.18   4.38 was
w_003766   4.38   4.92 bad.
w_003767   5.70   6.14 That's
w_003768   6.14   6.58 undrinkable.
w_003769   6.76   7.08 Breakfast
w_003770   7.08   7.38 probably
w_003771   7.38   7.64 like
w_003772   7.64   7.88 a...
w_003773   7.88   8.08 That
w_003774   8.08   8.18 was
w_003775   8.18   8.34 a
w_003776   8.34   8.52 10
w_003777   8.52   8.70 out
w_003778   8.70   8.78 of
w_003779   8.78   8.96 10
w_003780   8.96   9.30 French
w_003781   9.30   9.60 toast.
w_003782   9.60   9.94 I
w_003783   9.94  10.12 don't
w_003784  10.12  10.32 like
w_003785  10.32  10.54 French
w_003786  10.54  10.84 toast,
w_003787  11.00  11.12 it's
w_003788  11.12  11.18 just
w_003789  11.18  11.36 not
w_003790  11.36  11.56 right.
w_003791  11.78  11.82 That
w_003792  11.82  12.16 shit?
w_003793  12.44  12.68 I'm
w_003794  12.68  12.76 not
w_003795  12.76  12.86 going
w_003796  12.86  12.90 to
w_003797  12.90  13.06 tell
w_003798  13.06  13.22 by
w_003799  13.22  13.38 the
w_003800  13.38  13.38 way
w_003801  13.38  13.52 it
w_003802  13.52  13.68 looked.
w_003803  13.80  13.86 I
w_003804  13.86  14.04 knew
w_003805  14.04  14.18 it
w_003806  14.18  14.22 was
w_003807  14.22  14.36 going
w_003808  14.36  14.46 to
w_003809  14.46  14.70 taste
w_003810  14.70  15.02 like
w_003811  15.02  15.22 that.
w_003812  15.34  15.34 It
w_003813  15.34  15.46 was
w_003814  15.46  15.54 the
w_003815  15.54  15.72 best
w_003816  15.72  16.00 French
w_003817  16.00  16.32 Toasters
w_003818  16.32  16.58 I
w_003819  16.58  16.76 ever
w_003820  16.76  16.96 had.
w_003821  17.24  17.40 I'll
w_003822  17.40  17.58 tap
w_003823  17.58  17.78 in
w_003824  17.78  17.88 with
w_003825  17.88  18.02 this
w_003826  18.02  18.28 place,
w_003827  18.36  18.46 bro.
