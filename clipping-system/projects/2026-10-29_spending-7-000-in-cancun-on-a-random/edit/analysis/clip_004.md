# clip_004 : It's not about financial freedom for me anymore

Clip brut : clips_raw/clip_004_source.mp4 · 23.8 s · 1920x1080 23.976 i/s
Plan : accroche « Financial freedom isn't the goal for him anymore » · texte prévu « IT'S NOT FOR ME »
Pourquoi ce clip : Le passage le plus émouvant : retournement « pas pour moi, pour le fils de mon fils ». Zone chaude 6 (chaleur 0.91). Juvon à l'écran presque tout le temps. Risque image négative FAIBLE à MOYEN : « cut everybody off, your best friend, don't talk to them » peut sembler froid hors contexte ; c'est présenté comme une discipline. Sous-titres incrustés dans la source.
Contexte nécessaire : aucun
Signaux d'audience : chaleur 0.91 (0 = rien, 1 = le moment le plus fort du live)
Planche d'images à regarder : edit/analysis/clip_004_frames.jpg

## Image

Visage détecté sur 99% des échantillons (5 par seconde) ; deux visages ou plus sur 14%.
Taille médiane du visage : 6% de la largeur de l'image.
Position horizontale du visage (0 = gauche, 1 = droite ; – = aucun) : 0-5 s 0.51 · 5-10 s 0.50 · 10-15 s 0.50 · 15-20 s 0.48 · 20-24 s 0.54
Changements de plan détectés : 0.4 s, 13.2 s, 14.8 s, 17.4 s, 18.8 s, 19.0 s, 19.2 s, 19.4 s, 20.4 s, 23.6 s

## Plans de caméra

Changements de plan mesurés à l'image près ; ancres `t=` calées pour que le cadrage change sur la première image du nouveau plan :
- 0.00-20.40 s : gros plan (suivi du visage)
- 20.40-23.82 s : plan large (image entière sur fond flou)

Cadrage proposé pour `reframe` (le suivi du visage se trompe de personne sur un plan large) :

```json
"reframe": {
  "layout": "track_face",
  "no_face": "fit_blur",
  "shots": [
    {
      "at": "t=20.3745",
      "layout": "fit_blur",
      "reason": "plan large : les deux personnes à l'image"
    }
  ]
}
```

## Voix

79 mots, 3.3 mots/s en moyenne. Par tranche de 5 s :
- 0-5 s : 3.4 mots/s, énergie -15 dB
- 5-10 s : 3.8 mots/s, énergie -17 dB
- 10-15 s : 3.4 mots/s, énergie -17 dB
- 15-20 s : 2.8 mots/s, énergie -17 dB
- 20-24 s : 3.1 mots/s, énergie -17 dB

Silences mesurés de plus de 0.4 s entre deux mots (id à mettre dans pauses.keep_after pour garder un silence qui porte l'émotion) :
- aucun

## Transcription (temps dans le clip brut)

[0.08-1.44] w_002068…w_002074 : So what do I got to do?
[1.50-2.02] w_002075…w_002076 : Go, Ghost.
[2.36-3.92] w_002077…w_002080 : Literally cut everybody off.
[4.10-5.88] w_002081…w_002087 : Anybody you're cool with your best friend,
[6.04-6.96] w_002088…w_002092 : just don't talk to them.
[7.28-10.04] w_002093…w_002103 : For 90 days, so as hard as you can and grind,
[10.36-13.12] w_002104…w_002115 : I go in monk mode, I go in ground mode, like, right?
[13.12-16.26] w_002116…w_002124 : The main goal is not financial freedom for me.
[16.38-17.32] w_002125…w_002128 : I already achieved that.
[17.42-19.68] w_002129…w_002134 : Financial freedom for my son's son.
[20.20-23.22] w_002135…w_002145 : Sorry, I wanted to take care of my family for generations.
[23.66-23.79] w_002146…w_002146 : All

## Mots (pour les ancres)

w_002068   0.08   0.48 So
w_002069   0.48   0.80 what
w_002070   0.80   0.90 do
w_002071   0.90   0.98 I
w_002072   0.98   1.10 got
w_002073   1.10   1.24 to
w_002074   1.24   1.44 do?
w_002075   1.50   1.66 Go,
w_002076   1.74   2.02 Ghost.
w_002077   2.36   2.66 Literally
w_002078   2.66   3.12 cut
w_002079   3.12   3.52 everybody
w_002080   3.52   3.92 off.
w_002081   4.10   4.46 Anybody
w_002082   4.46   4.72 you're
w_002083   4.72   4.92 cool
w_002084   4.92   5.12 with
w_002085   5.12   5.24 your
w_002086   5.24   5.56 best
w_002087   5.56   5.88 friend,
w_002088   6.04   6.16 just
w_002089   6.16   6.40 don't
w_002090   6.40   6.62 talk
w_002091   6.62   6.80 to
w_002092   6.80   6.96 them.
w_002093   7.28   7.36 For
w_002094   7.36   7.70 90
w_002095   7.70   8.12 days,
w_002096   8.30   8.36 so
w_002097   8.36   8.50 as
w_002098   8.50   8.72 hard
w_002099   8.72   8.88 as
w_002100   8.88   8.98 you
w_002101   8.98   9.28 can
w_002102   9.28   9.52 and
w_002103   9.52  10.04 grind,
w_002104  10.36  10.42 I
w_002105  10.42  10.58 go
w_002106  10.58  10.78 in
w_002107  10.78  10.98 monk
w_002108  10.98  11.30 mode,
w_002109  11.64  11.66 I
w_002110  11.66  11.74 go
w_002111  11.74  11.88 in
w_002112  11.88  12.18 ground
w_002113  12.18  12.52 mode,
w_002114  12.76  12.88 like,
w_002115  13.00  13.12 right?
w_002116  13.12  13.34 The
w_002117  13.34  13.64 main
w_002118  13.64  14.02 goal
w_002119  14.02  14.68 is
w_002120  14.68  15.10 not
w_002121  15.10  15.58 financial
w_002122  15.58  15.88 freedom
w_002123  15.88  16.08 for
w_002124  16.08  16.26 me.
w_002125  16.38  16.44 I
w_002126  16.44  16.64 already
w_002127  16.64  17.12 achieved
w_002128  17.12  17.32 that.
w_002129  17.42  17.74 Financial
w_002130  17.74  18.08 freedom
w_002131  18.08  18.30 for
w_002132  18.30  18.50 my
w_002133  18.50  19.20 son's
w_002134  19.20  19.68 son.
w_002135  20.20  20.38 Sorry,
w_002136  20.38  20.60 I
w_002137  20.60  20.76 wanted
w_002138  20.76  20.92 to
w_002139  20.92  21.14 take
w_002140  21.14  21.40 care
w_002141  21.40  21.78 of
w_002142  21.78  21.90 my
w_002143  21.90  22.34 family
w_002144  22.34  22.60 for
w_002145  22.60  23.22 generations.
w_002146  23.66  23.79 All
