# clip_003 : Simple, not easy

Clip brut : clips_raw/clip_003_source.mp4 · 28.7 s · 1920x1080 30 i/s
Plan : accroche « YouTube is simple. It's not easy » · texte prévu « SIMPLE ≠ EASY »
Pourquoi ce clip : Idée courte et partageable (zone chaude 10). Surtout Gabe qui parle ; Juvon à l'écran.
Contexte nécessaire : aucun
Signaux d'audience : chaleur 0.95 (0 = rien, 1 = le moment le plus fort du live)
Planche d'images à regarder : edit/analysis/clip_003_frames.jpg

## Image

Visage détecté sur 100% des échantillons (5 par seconde) ; deux visages ou plus sur 100%.
Taille médiane du visage : 4% de la largeur de l'image.
Position horizontale du visage (0 = gauche, 1 = droite ; – = aucun) : 0-5 s 0.25 · 5-10 s 0.25 · 10-15 s 0.78 · 15-20 s 0.77 · 20-25 s 0.25 · 25-29 s 0.25
Changements de plan détectés : aucun

## Plans de caméra

Changements de plan mesurés à l'image près ; ancres `t=` calées pour que le cadrage change sur la première image du nouveau plan :
- 0.00-28.73 s : plan large (image entière sur fond flou)

Cadrage proposé pour `reframe` (le suivi du visage se trompe de personne sur un plan large) :

```json
"reframe": {
  "layout": "fit_blur",
  "no_face": "fit_blur",
  "shots": []
}
```

## Voix

64 mots, 2.2 mots/s en moyenne. Par tranche de 5 s :
- 0-5 s : 1.0 mots/s, énergie -27 dB
- 5-10 s : 3.2 mots/s, énergie -20 dB
- 10-15 s : 2.2 mots/s, énergie -24 dB
- 15-20 s : 1.8 mots/s, énergie -21 dB
- 20-25 s : 2.4 mots/s, énergie -17 dB
- 25-29 s : 2.9 mots/s, énergie -28 dB

Silences mesurés de plus de 0.4 s entre deux mots (id à mettre dans pauses.keep_after pour garder un silence qui porte l'émotion) :
- après w_000910 « be » : 0.48 s (0.95-1.43)
- après w_000913 « YouTube » : 2.24 s (3.48-5.72)
- après w_000939 « easy. » : 0.93 s (13.94-14.87)
- après w_000947 « step, » : 0.54 s (17.75-18.29)
- après w_000948 « it's » : 0.67 s (19.19-19.86)

## Transcription (temps dans le clip brut)

[0.18-6.39] w_000909…w_000915 : To be completely honest, YouTube seems simple.
[6.97-7.77] w_000916…w_000920 : I'm not going to lie.
[7.85-11.31] w_000921…w_000932 : It seems simple, but I'm not going to say that it's easy.
[11.65-13.17] w_000933…w_000939 : It's definitely simple, but it's not easy.
[14.87-23.13] w_000940…w_000954 : The way you explained it, step by step, it's hard enough to mess it up.
[23.33-26.19] w_000955…w_000965 : I feel like a lot of people try to overcomplicate it.
[26.91-28.01] w_000966…w_000972 : You don't got to do all that.

## Mots (pour les ancres)

w_000909   0.18   0.60 To
w_000910   0.60   1.56 be
w_000911   1.56   2.26 completely
w_000912   2.26   2.76 honest,
w_000913   2.84   4.28 YouTube
w_000914   5.85   6.07 seems
w_000915   6.07   6.39 simple.
w_000916   6.97   7.39 I'm
w_000917   7.39   7.49 not
w_000918   7.49   7.59 going
w_000919   7.59   7.65 to
w_000920   7.65   7.77 lie.
w_000921   7.85   7.99 It
w_000922   7.99   8.25 seems
w_000923   8.25   8.63 simple,
w_000924   8.69   9.21 but
w_000925   9.21   9.37 I'm
w_000926   9.37   9.47 not
w_000927   9.47   9.57 going
w_000928   9.57   9.65 to
w_000929   9.65  10.03 say
w_000930  10.03  10.91 that
w_000931  10.91  11.09 it's
w_000932  11.09  11.31 easy.
w_000933  11.65  12.07 It's
w_000934  12.07  12.31 definitely
w_000935  12.31  12.59 simple,
w_000936  12.63  12.75 but
w_000937  12.75  12.85 it's
w_000938  12.85  12.95 not
w_000939  12.95  13.17 easy.
w_000940  14.87  15.29 The
w_000941  15.29  15.43 way
w_000942  15.43  15.57 you
w_000943  15.57  16.09 explained
w_000944  16.09  16.35 it,
w_000945  16.55  16.89 step
w_000946  16.89  17.13 by
w_000947  17.13  17.65 step,
w_000948  18.05  19.99 it's
w_000949  19.99  20.23 hard
w_000950  20.23  20.53 enough
w_000951  20.53  20.73 to
w_000952  20.73  22.69 mess
w_000953  22.69  22.91 it
w_000954  22.91  23.13 up.
w_000955  23.33  23.67 I
w_000956  23.67  24.61 feel
w_000957  24.61  24.69 like
w_000958  24.69  24.75 a
w_000959  24.75  24.83 lot
w_000960  24.83  24.89 of
w_000961  24.89  25.01 people
w_000962  25.01  25.15 try
w_000963  25.15  25.45 to
w_000964  25.45  26.09 overcomplicate
w_000965  26.09  26.19 it.
w_000966  26.91  27.33 You
w_000967  27.33  27.45 don't
w_000968  27.45  27.51 got
w_000969  27.51  27.59 to
w_000970  27.59  27.69 do
w_000971  27.69  27.81 all
w_000972  27.81  28.01 that.
