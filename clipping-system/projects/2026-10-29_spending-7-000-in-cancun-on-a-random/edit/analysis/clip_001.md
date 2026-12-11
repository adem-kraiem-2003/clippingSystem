# clip_001 : Everything you see came from believing in myself

Clip brut : clips_raw/clip_001_source.mp4 · 31.7 s · 1920x1080 23.976 i/s
Plan : accroche « He looked at this view and realized where it all came from » · texte prévu « WHERE IT ALL STARTED »
Pourquoi ce clip : Moment sentimental le plus net de la vidéo : réflexion, message, chute « grind every single day ». Juvon à l'écran presque tout le temps (parfois de dos). Risque image négative MOYEN : 3 gros mots (« that motherfucker hip » à 5:05.6, « give one fuck », « give a fuck ») ; la phrase de 5:05.6 peut être coupée, les autres censurées F***. Attention : la source a des sous-titres incrustés non censurés, à masquer au montage.
Contexte nécessaire : aucun
Signaux d'audience : chaleur 0.80 (0 = rien, 1 = le moment le plus fort du live)
Planche d'images à regarder : edit/analysis/clip_001_frames.jpg

## Image

Visage détecté sur 37% des échantillons (5 par seconde) ; deux visages ou plus sur 6%.
Taille médiane du visage : 9% de la largeur de l'image.
Position horizontale du visage (0 = gauche, 1 = droite ; – = aucun) : 0-5 s – · 5-10 s 0.51 · 10-15 s 0.53 · 15-20 s 0.54 · 20-25 s 0.67 · 25-30 s 0.55 · 30-32 s –
Changements de plan détectés : 4.8 s, 8.4 s, 11.2 s, 16.6 s, 22.4 s, 24.2 s, 25.6 s

## Plans de caméra

Changements de plan mesurés à l'image près ; ancres `t=` calées pour que le cadrage change sur la première image du nouveau plan :
- 0.00-8.47 s : plan large (image entière sur fond flou)
- 8.47-11.22 s : gros plan (suivi du visage)
- 11.22-22.40 s : plan large (image entière sur fond flou)
- 22.40-24.23 s : gros plan (suivi du visage)
- 24.23-31.70 s : plan large (image entière sur fond flou)

Cadrage proposé pour `reframe` (le suivi du visage se trompe de personne sur un plan large) :

```json
"reframe": {
  "layout": "fit_blur",
  "no_face": "fit_blur",
  "shots": [
    {
      "at": "t=8.4459",
      "layout": "track_face",
      "reason": "retour au gros plan"
    },
    {
      "at": "t=11.1987",
      "layout": "fit_blur",
      "reason": "plan large : les deux personnes à l'image"
    },
    {
      "at": "t=22.3765",
      "layout": "track_face",
      "reason": "retour au gros plan"
    },
    {
      "at": "t=24.2117",
      "layout": "fit_blur",
      "reason": "plan large : les deux personnes à l'image"
    }
  ]
}
```

## Voix

98 mots, 3.1 mots/s en moyenne. Par tranche de 5 s :
- 0-5 s : 3.4 mots/s, énergie -20 dB
- 5-10 s : 2.6 mots/s, énergie -24 dB
- 10-15 s : 2.8 mots/s, énergie -20 dB
- 15-20 s : 3.4 mots/s, énergie -20 dB
- 20-25 s : 3.2 mots/s, énergie -19 dB
- 25-30 s : 3.8 mots/s, énergie -20 dB
- 30-32 s : 1.2 mots/s, énergie -22 dB

Silences mesurés de plus de 0.4 s entre deux mots (id à mettre dans pauses.keep_after pour garder un silence qui porte l'émotion) :
- après w_000822 « view. » : 1.44 s (8.76-10.20)
- après w_000863 « if » : 0.67 s (23.06-23.73)
- après w_000871 « not. » : 0.45 s (25.37-25.81)

## Transcription (temps dans le clip brut)

[0.00-4.39] w_000794…w_000807 : not gonna lie moments like this make you really stop and think everything you're
[4.39-6.89] w_000808…w_000815 : seeing right now came from believing in myself.
[7.11-8.55] w_000816…w_000822 : I mean, just look at this view.
[9.83-10.93] w_000823…w_000825 : That motherfucker hip.
[11.15-13.57] w_000826…w_000832 : You can achieve anything in the world
[13.57-14.51] w_000833…w_000836 : you believe in yourself.
[14.73-18.09] w_000837…w_000847 : You can't give one fuck what nobody else thinks at all.
[18.27-20.95] w_000848…w_000857 : The moment you give a fuck what anybody else think,
[21.05-22.21] w_000858…w_000860 : you lost immediately.
[22.39-25.29] w_000861…w_000871 : No matter if the whole world go against you or not.
[25.79-27.13] w_000872…w_000878 : Ain't nothing gonna be handed to you.
[27.25-28.19] w_000879…w_000882 : You just gotta grind.
[28.31-31.59] w_000883…w_000891 : You gotta grind your ass off every single day.

## Mots (pour les ancres)

w_000794   0.00   0.29 not
w_000795   0.29   0.49 gonna
w_000796   0.49   0.79 lie
w_000797   0.79   1.33 moments
w_000798   1.33   1.57 like
w_000799   1.57   1.87 this
w_000800   1.87   2.45 make
w_000801   2.45   2.59 you
w_000802   2.59   2.81 really
w_000803   2.81   3.09 stop
w_000804   3.09   3.25 and
w_000805   3.25   3.51 think
w_000806   3.51   4.07 everything
w_000807   4.07   4.39 you're
w_000808   4.39   4.63 seeing
w_000809   4.63   4.93 right
w_000810   4.93   5.23 now
w_000811   5.23   5.65 came
w_000812   5.65   5.85 from
w_000813   5.85   6.29 believing
w_000814   6.29   6.49 in
w_000815   6.49   6.89 myself.
w_000816   7.11   7.33 I
w_000817   7.33   7.53 mean,
w_000818   7.67   7.77 just
w_000819   7.77   7.93 look
w_000820   7.93   8.05 at
w_000821   8.05   8.29 this
w_000822   8.29   8.55 view.
w_000823   9.83  10.27 That
w_000824  10.27  10.61 motherfucker
w_000825  10.61  10.93 hip.
w_000826  11.15  11.43 You
w_000827  11.43  11.55 can
w_000828  11.55  11.95 achieve
w_000829  11.95  12.65 anything
w_000830  12.65  13.09 in
w_000831  13.09  13.21 the
w_000832  13.21  13.57 world
w_000833  13.57  13.81 you
w_000834  13.81  14.07 believe
w_000835  14.07  14.21 in
w_000836  14.21  14.51 yourself.
w_000837  14.73  15.03 You
w_000838  15.03  15.27 can't
w_000839  15.27  15.41 give
w_000840  15.41  16.05 one
w_000841  16.05  16.41 fuck
w_000842  16.41  16.61 what
w_000843  16.61  16.93 nobody
w_000844  16.93  17.13 else
w_000845  17.13  17.41 thinks
w_000846  17.41  17.81 at
w_000847  17.81  18.09 all.
w_000848  18.27  18.55 The
w_000849  18.55  18.73 moment
w_000850  18.73  18.99 you
w_000851  18.99  19.23 give
w_000852  19.23  19.37 a
w_000853  19.37  19.65 fuck
w_000854  19.65  20.05 what
w_000855  20.05  20.45 anybody
w_000856  20.45  20.71 else
w_000857  20.71  20.95 think,
w_000858  21.05  21.23 you
w_000859  21.23  21.57 lost
w_000860  21.57  22.21 immediately.
w_000861  22.39  22.55 No
w_000862  22.55  22.83 matter
w_000863  22.83  23.79 if
w_000864  23.79  23.91 the
w_000865  23.91  24.07 whole
w_000866  24.07  24.35 world
w_000867  24.35  24.51 go
w_000868  24.51  24.77 against
w_000869  24.77  24.91 you
w_000870  24.91  25.03 or
w_000871  25.03  25.29 not.
w_000872  25.79  25.97 Ain't
w_000873  25.97  26.15 nothing
w_000874  26.15  26.31 gonna
w_000875  26.31  26.47 be
w_000876  26.47  26.69 handed
w_000877  26.69  26.93 to
w_000878  26.93  27.13 you.
w_000879  27.25  27.33 You
w_000880  27.33  27.45 just
w_000881  27.45  27.63 gotta
w_000882  27.63  28.19 grind.
w_000883  28.31  28.37 You
w_000884  28.37  28.49 gotta
w_000885  28.49  28.93 grind
w_000886  28.93  29.17 your
w_000887  29.17  29.59 ass
w_000888  29.59  29.89 off
w_000889  29.89  30.47 every
w_000890  30.47  31.07 single
w_000891  31.07  31.59 day.
