# clip_001 : Best Driver in the World... Until the Exit

Clip brut : clips_raw/clip_001_source.mp4 · 21.6 s · 1920x1080 23.976 i/s
Plan : accroche « I might be the best driver in the world. » · texte prévu « F1 DRIVER MATERIAL 🏎️ »
Pourquoi ce clip : Mise en place et chute : il se vante d'être un pilote de F1, rate la sortie une seconde plus tard (+7 minutes de route), râle sur les sorties de Porto Rico puis conclut qu'il veut quand même y emménager. Zone chaude 3 (énergie audio), rythme rapide, le retournement est dans les mots.
Contexte nécessaire : Aucun : la phrase d'ouverture se comprend seule. Contient des gros mots (non masqués).
Signaux d'audience : chaleur 0.99 (0 = rien, 1 = le moment le plus fort du live)
Planche d'images à regarder : edit/analysis/clip_001_frames.jpg

## Image

Visage détecté sur 70% des échantillons (5 par seconde) ; deux visages ou plus sur 0%.
Taille médiane du visage : 17% de la largeur de l'image.
Position horizontale du visage (0 = gauche, 1 = droite ; – = aucun) : 0-5 s 0.46 · 5-10 s 0.56 · 10-15 s 0.50 · 15-20 s 0.48 · 20-22 s –
Changements de plan détectés : 4.6 s, 9.2 s, 12.2 s, 13.6 s, 16.4 s, 17.0 s, 18.2 s

## Plans de caméra

Changements de plan mesurés à l'image près ; ancres `t=` calées pour que le cadrage change sur la première image du nouveau plan :
- 0.00-9.22 s : gros plan (suivi du visage)
- 9.22-12.18 s : plan large (image entière sur fond flou)
- 12.18-18.27 s : gros plan (suivi du visage)
- 18.27-21.56 s : plan large (image entière sur fond flou)

Cadrage proposé pour `reframe` (le suivi du visage se trompe de personne sur un plan large) :

```json
"reframe": {
  "layout": "track_face",
  "no_face": "fit_blur",
  "shots": [
    {
      "at": "t=9.1967",
      "layout": "fit_blur",
      "reason": "plan large : les deux personnes à l'image"
    },
    {
      "at": "t=12.1580",
      "layout": "track_face",
      "reason": "retour au gros plan"
    },
    {
      "at": "t=18.2474",
      "layout": "fit_blur",
      "reason": "plan large : les deux personnes à l'image"
    }
  ]
}
```

## Voix

75 mots, 3.5 mots/s en moyenne. Par tranche de 5 s :
- 0-5 s : 4.2 mots/s, énergie -15 dB
- 5-10 s : 2.2 mots/s, énergie -15 dB
- 10-15 s : 3.4 mots/s, énergie -14 dB
- 15-20 s : 4.2 mots/s, énergie -13 dB
- 20-22 s : 3.2 mots/s, énergie -17 dB

Silences mesurés de plus de 0.4 s entre deux mots (id à mettre dans pauses.keep_after pour garder un silence qui porte l'émotion) :
- après w_000429 « to. » : 0.74 s (5.53-6.26)

## Transcription (temps dans le clip brut)

[0.00-1.71] w_000409…w_000417 : I might be the best driver in the world.
[1.85-4.45] w_000418…w_000429 : I probably could be an F1 driver if I really wanted to.
[6.07-6.87] w_000430…w_000431 : Oh, fuck.
[6.87-7.31] w_000432…w_000432 : Fuck.
[7.71-9.07] w_000433…w_000437 : Just missed the exit, bruh.
[9.29-10.47] w_000438…w_000441 : 30, oh my God.
[10.81-12.03] w_000442…w_000445 : Just added seven minutes.
[12.23-13.47] w_000446…w_000449 : 37 minutes away now.
[13.77-15.95] w_000450…w_000460 : Puerto Rico, don't tell me y 'all like Miami for real
[15.95-17.03] w_000461…w_000464 : with the exits, bruh.
[17.13-17.93] w_000465…w_000469 : I don't agree as fuck.
[18.37-20.11] w_000470…w_000478 : Nah, I ain't gonna lie, I'm a dead ass
[20.11-21.47] w_000479…w_000483 : thinking about moving out here.

## Mots (pour les ancres)

w_000409   0.00   0.19 I
w_000410   0.19   0.35 might
w_000411   0.35   0.49 be
w_000412   0.49   0.59 the
w_000413   0.59   0.83 best
w_000414   0.83   1.17 driver
w_000415   1.17   1.35 in
w_000416   1.35   1.43 the
w_000417   1.43   1.71 world.
w_000418   1.85   2.09 I
w_000419   2.09   2.29 probably
w_000420   2.29   2.43 could
w_000421   2.43   2.59 be
w_000422   2.59   2.73 an
w_000423   2.73   3.05 F1
w_000424   3.05   3.33 driver
w_000425   3.33   3.61 if
w_000426   3.61   3.67 I
w_000427   3.67   3.95 really
w_000428   3.95   4.23 wanted
w_000429   4.23   4.45 to.
w_000430   6.07   6.47 Oh,
w_000431   6.47   6.87 fuck.
w_000432   6.87   7.31 Fuck.
w_000433   7.71   7.83 Just
w_000434   7.83   8.05 missed
w_000435   8.05   8.19 the
w_000436   8.19   8.65 exit,
w_000437   8.79   9.07 bruh.
w_000438   9.29   9.61 30,
w_000439   9.81   9.99 oh
w_000440   9.99  10.15 my
w_000441  10.15  10.47 God.
w_000442  10.81  10.95 Just
w_000443  10.95  11.19 added
w_000444  11.19  11.63 seven
w_000445  11.63  12.03 minutes.
w_000446  12.23  12.49 37
w_000447  12.49  12.97 minutes
w_000448  12.97  13.27 away
w_000449  13.27  13.47 now.
w_000450  13.77  13.87 Puerto
w_000451  13.87  14.09 Rico,
w_000452  14.15  14.31 don't
w_000453  14.31  14.43 tell
w_000454  14.43  14.59 me
w_000455  14.59  14.75 y
w_000456  14.75  14.77 'all
w_000457  14.77  15.13 like
w_000458  15.13  15.47 Miami
w_000459  15.47  15.73 for
w_000460  15.73  15.95 real
w_000461  15.95  16.11 with
w_000462  16.11  16.23 the
w_000463  16.23  16.61 exits,
w_000464  16.83  17.03 bruh.
w_000465  17.13  17.19 I
w_000466  17.19  17.31 don't
w_000467  17.31  17.43 agree
w_000468  17.43  17.63 as
w_000469  17.63  17.93 fuck.
w_000470  18.37  18.69 Nah,
w_000471  18.87  18.95 I
w_000472  18.95  19.07 ain't
w_000473  19.07  19.17 gonna
w_000474  19.17  19.37 lie,
w_000475  19.47  19.59 I'm
w_000476  19.59  19.73 a
w_000477  19.73  19.91 dead
w_000478  19.91  20.11 ass
w_000479  20.11  20.35 thinking
w_000480  20.35  20.57 about
w_000481  20.57  20.93 moving
w_000482  20.93  21.15 out
w_000483  21.15  21.47 here.
