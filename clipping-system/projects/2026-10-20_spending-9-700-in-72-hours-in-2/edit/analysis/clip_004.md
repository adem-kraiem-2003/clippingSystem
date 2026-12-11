# clip_004 : Honest Review of Dominican Food

Clip brut : clips_raw/clip_004_source.mp4 · 19.0 s · 1920x1080 23.976 i/s
Plan : accroche « Six out of ten overall. The oxtail was a seven. The other stuff was a three. » · texte prévu « HONEST FOOD REVIEW 🍽️ »
Pourquoi ce clip : Avis net et drôle en trois notes (6, 7, puis la chute « three »). Se comprend sans contexte. Court, sans signal d'audience : retenu pour la phrase citable.
Contexte nécessaire : Aucun.
Signaux d'audience : chaleur 0.43 (0 = rien, 1 = le moment le plus fort du live)
Planche d'images à regarder : edit/analysis/clip_004_frames.jpg

## Image

Visage détecté sur 73% des échantillons (5 par seconde) ; deux visages ou plus sur 0%.
Taille médiane du visage : 15% de la largeur de l'image.
Position horizontale du visage (0 = gauche, 1 = droite ; – = aucun) : 0-5 s 0.59 · 5-10 s 0.35 · 10-15 s 0.39 · 15-19 s 0.40
Changements de plan détectés : 2.2 s, 2.4 s, 3.8 s, 4.0 s, 4.2 s, 4.4 s, 5.4 s, 8.0 s

## Plans de caméra

Changements de plan mesurés à l'image près ; ancres `t=` calées pour que le cadrage change sur la première image du nouveau plan :
- 0.00-4.40 s : plan large (image entière sur fond flou)
- 4.40-18.98 s : gros plan (suivi du visage)

Cadrage proposé pour `reframe` (le suivi du visage se trompe de personne sur un plan large) :

```json
"reframe": {
  "layout": "fit_blur",
  "no_face": "fit_blur",
  "shots": [
    {
      "at": "t=4.3585",
      "layout": "track_face",
      "reason": "retour au gros plan"
    }
  ]
}
```

## Voix

57 mots, 3.0 mots/s en moyenne. Par tranche de 5 s :
- 0-5 s : 2.4 mots/s, énergie -20 dB
- 5-10 s : 4.0 mots/s, énergie -26 dB
- 10-15 s : 3.4 mots/s, énergie -24 dB
- 15-19 s : 2.0 mots/s, énergie -29 dB

Silences mesurés de plus de 0.4 s entre deux mots (id à mettre dans pauses.keep_after pour garder un silence qui porte l'émotion) :
- après w_003278 « gang. » : 1.92 s (2.04-3.96)
- après w_003320 « seven. » : 0.58 s (15.19-15.77)
- après w_003327 « a » : 0.42 s (17.65-18.07)

## Transcription (temps dans le clip brut)

[0.17-1.83] w_003272…w_003278 : Oh, y 'all got real oxtails, gang.
[3.69-6.41] w_003279…w_003289 : Food wasn't all my style, but that's a part of traveling.
[6.75-7.89] w_003290…w_003295 : You gotta try it for yourself.
[7.99-10.07] w_003296…w_003303 : I'm not a Dominican food type of guy,
[10.23-13.37] w_003304…w_003314 : but I'd probably say like a six out of 10 overall.
[13.89-15.01] w_003315…w_003320 : Oxtail was probably like a seven.
[15.67-18.87] w_003321…w_003328 : The other shit was probably like a three.

## Mots (pour les ancres)

w_003272   0.17   0.27 Oh,
w_003273   0.37   0.45 y
w_003274   0.45   0.47 'all
w_003275   0.47   0.61 got
w_003276   0.61   0.93 real
w_003277   0.93   1.51 oxtails,
w_003278   1.69   1.83 gang.
w_003279   3.69   4.09 Food
w_003280   4.09   4.45 wasn't
w_003281   4.45   4.61 all
w_003282   4.61   4.79 my
w_003283   4.79   5.15 style,
w_003284   5.17   5.43 but
w_003285   5.43   5.73 that's
w_003286   5.73   5.77 a
w_003287   5.77   5.93 part
w_003288   5.93   6.05 of
w_003289   6.05   6.41 traveling.
w_003290   6.75   6.85 You
w_003291   6.85   7.03 gotta
w_003292   7.03   7.33 try
w_003293   7.33   7.47 it
w_003294   7.47   7.55 for
w_003295   7.55   7.89 yourself.
w_003296   7.99   8.15 I'm
w_003297   8.15   8.35 not
w_003298   8.35   8.61 a
w_003299   8.61   8.99 Dominican
w_003300   8.99   9.41 food
w_003301   9.41   9.65 type
w_003302   9.65   9.83 of
w_003303   9.83  10.07 guy,
w_003304  10.23  10.51 but
w_003305  10.51  11.09 I'd
w_003306  11.09  11.23 probably
w_003307  11.23  11.41 say
w_003308  11.41  11.55 like
w_003309  11.55  11.71 a
w_003310  11.71  11.95 six
w_003311  11.95  12.17 out
w_003312  12.17  12.35 of
w_003313  12.35  12.67 10
w_003314  12.67  13.37 overall.
w_003315  13.89  14.17 Oxtail
w_003316  14.17  14.31 was
w_003317  14.31  14.43 probably
w_003318  14.43  14.59 like
w_003319  14.59  14.75 a
w_003320  14.75  15.01 seven.
w_003321  15.67  15.87 The
w_003322  15.87  16.03 other
w_003323  16.03  16.33 shit
w_003324  16.33  16.61 was
w_003325  16.61  16.93 probably
w_003326  16.93  17.21 like
w_003327  17.21  17.47 a
w_003328  17.47  18.87 three.
