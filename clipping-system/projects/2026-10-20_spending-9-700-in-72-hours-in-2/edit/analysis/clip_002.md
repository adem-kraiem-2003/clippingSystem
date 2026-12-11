# clip_002 : A 6.5/10 Pina Colada and a Life Lesson

Clip brut : clips_raw/clip_002_source.mp4 · 18.5 s · 1920x1080 23.976 i/s
Plan : accroche « If they got pina coladas, I gotta have one. » · texte prévu « RATING: 6.5/10 🍹 »
Pourquoi ce clip : Il note une piña colada « 6,5 sur 10 » puis enchaîne sur « il faut parfois sauter dans le vide » alors qu'il est perdu au milieu de Porto Rico. Zone chaude 2. Le glissement comique vers la morale est le ressort ; clip léger, plus court que la cible.
Contexte nécessaire : Aucun. L'image du verre aide mais n'est pas nécessaire.
Signaux d'audience : chaleur 0.99 (0 = rien, 1 = le moment le plus fort du live)
Planche d'images à regarder : edit/analysis/clip_002_frames.jpg

## Image

Visage détecté sur 100% des échantillons (5 par seconde) ; deux visages ou plus sur 23%.
Taille médiane du visage : 14% de la largeur de l'image.
Position horizontale du visage (0 = gauche, 1 = droite ; – = aucun) : 0-5 s 0.52 · 5-10 s 0.39 · 10-15 s 0.38 · 15-18 s 0.39
Changements de plan détectés : 1.8 s, 2.0 s, 2.8 s, 3.8 s, 6.0 s

## Plans de caméra

Changements de plan mesurés à l'image près ; ancres `t=` calées pour que le cadrage change sur la première image du nouveau plan :
- 0.00-18.48 s : gros plan (suivi du visage)

Cadrage proposé pour `reframe` (le suivi du visage se trompe de personne sur un plan large) :

```json
"reframe": {
  "layout": "track_face",
  "no_face": "fit_blur",
  "shots": []
}
```

## Voix

76 mots, 4.1 mots/s en moyenne. Par tranche de 5 s :
- 0-5 s : 3.6 mots/s, énergie -16 dB
- 5-10 s : 4.4 mots/s, énergie -13 dB
- 10-15 s : 4.2 mots/s, énergie -13 dB
- 15-18 s : 4.3 mots/s, énergie -14 dB

Silences mesurés de plus de 0.4 s entre deux mots (id à mettre dans pauses.keep_after pour garder un silence qui porte l'émotion) :
- après w_000637 « though, » : 0.45 s (2.65-3.09)
- après w_000687 « know? » : 1.25 s (14.26-15.51)

## Transcription (temps dans le clip brut)

[0.00-2.00] w_000627…w_000635 : If they got pina coladas, I gotta have one.
[2.06-3.70] w_000636…w_000640 : Smooth though, not the best.
[3.88-5.72] w_000641…w_000647 : It's like a six and a half.
[5.98-8.34] w_000648…w_000658 : Sometimes you gotta just jump off the ledge and do it.
[8.70-10.00] w_000659…w_000666 : Like, I'm in the middle of Puerto Rico,
[10.04-10.94] w_000667…w_000672 : I don't know where I'm at.
[11.10-13.32] w_000673…w_000684 : I just say, fuck it, I'm about to get up and go.
[13.58-14.06] w_000685…w_000687 : Like, you know?
[15.32-16.82] w_000688…w_000694 : Sometimes you gotta take that little faith.
[16.98-18.36] w_000695…w_000702 : You don't know where life's gonna take you.

## Mots (pour les ancres)

w_000627   0.00   0.24 If
w_000628   0.24   0.36 they
w_000629   0.36   0.52 got
w_000630   0.52   0.76 pina
w_000631   0.76   1.10 coladas,
w_000632   1.24   1.30 I
w_000633   1.30   1.54 gotta
w_000634   1.54   1.82 have
w_000635   1.82   2.00 one.
w_000636   2.06   2.28 Smooth
w_000637   2.28   2.52 though,
w_000638   3.06   3.20 not
w_000639   3.20   3.36 the
w_000640   3.36   3.70 best.
w_000641   3.88   4.08 It's
w_000642   4.08   4.24 like
w_000643   4.24   4.40 a
w_000644   4.40   5.24 six
w_000645   5.24   5.40 and
w_000646   5.40   5.52 a
w_000647   5.52   5.72 half.
w_000648   5.98   6.34 Sometimes
w_000649   6.34   6.60 you
w_000650   6.60   6.78 gotta
w_000651   6.78   7.02 just
w_000652   7.02   7.26 jump
w_000653   7.26   7.38 off
w_000654   7.38   7.54 the
w_000655   7.54   7.82 ledge
w_000656   7.82   7.94 and
w_000657   7.94   8.12 do
w_000658   8.12   8.34 it.
w_000659   8.70   8.92 Like,
w_000660   9.00   9.08 I'm
w_000661   9.08   9.20 in
w_000662   9.20   9.24 the
w_000663   9.24   9.46 middle
w_000664   9.46   9.64 of
w_000665   9.64   9.76 Puerto
w_000666   9.76  10.00 Rico,
w_000667  10.04  10.18 I
w_000668  10.18  10.18 don't
w_000669  10.18  10.28 know
w_000670  10.28  10.54 where
w_000671  10.54  10.74 I'm
w_000672  10.74  10.94 at.
w_000673  11.10  11.24 I
w_000674  11.24  11.40 just
w_000675  11.40  11.52 say,
w_000676  11.70  11.86 fuck
w_000677  11.86  12.04 it,
w_000678  12.32  12.40 I'm
w_000679  12.40  12.50 about
w_000680  12.50  12.60 to
w_000681  12.60  12.76 get
w_000682  12.76  12.94 up
w_000683  12.94  13.06 and
w_000684  13.06  13.32 go.
w_000685  13.58  13.68 Like,
w_000686  13.86  13.96 you
w_000687  13.96  14.06 know?
w_000688  15.32  15.68 Sometimes
w_000689  15.68  15.86 you
w_000690  15.86  15.98 gotta
w_000691  15.98  16.18 take
w_000692  16.18  16.32 that
w_000693  16.32  16.48 little
w_000694  16.48  16.82 faith.
w_000695  16.98  17.08 You
w_000696  17.08  17.20 don't
w_000697  17.20  17.34 know
w_000698  17.34  17.54 where
w_000699  17.54  17.88 life's
w_000700  17.88  17.94 gonna
w_000701  17.94  18.14 take
w_000702  18.14  18.36 you.
