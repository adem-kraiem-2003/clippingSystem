# Catalogue de références motion (version 2)

> **Version 2, 12 nov. 2026.** Copie intégrale de `motion-library/CATALOGUE_REFERENCES.md` (R01 à R37, inchangées), suivie de R38 à R72 en fin de fichier (R38 à R65 : Prompt Motion ; R66 à R72 : œuvres faites par des humains). L'original n'a pas été touché. Si tu valides, cette version peut remplacer l'original ; sinon elle reste ici.
> Les liens relatifs de la partie copiée (`evidence/…`, `tools/…`, `RAPPORT_2026-11-05.md`) pointent vers `motion-library/` : depuis ce dossier, ils ne s'ouvrent pas d'un clic. Chemin de base : `D:\clippingsystem\hyperframes-clipping\motion-library\`.

Mémoire de recherche, partagée par toutes les campagnes. Une entrée n'est pas une demande d'implémentation.
Première passe : 5 nov. 2026. Rapport associé : [RAPPORT_2026-11-05.md](RAPPORT_2026-11-05.md).
Deuxième et troisième passes (Prompt Motion) : 12 nov. 2026, campagne Social Media Justice.

## Comment lire ce catalogue

**Classement** : `améliorer` (une animation existante), `créer` (nouvelle animation), `zoom` (système de zoom), `caméra` (mouvement réutilisable), `rejeter`.
**Priorité** : P1 à P3, ou « — » si rejetée. **Coût** : S (moins d'une demi-journée), M (environ une journée), L (plusieurs jours), hors temps de validation.
**Preuve** : `mesurée` (chiffre sorti d'un outil), `vue` (suite d'images regardée), `texte` (documentation lue, pas de mouvement observé).

**Limites à garder en tête**
- Je n'ai rien écouté : les captures sont muettes, donc aucun avis sonore ici. Les idées de son sont dans le rapport.
- Je n'ai pas vu les vidéos en continu. J'ai regardé des images prises à 4 à 24 par seconde, et lu les durées et courbes quand elles sont publiées.
- Échantillon petit : 7 Shorts, seulement leurs 20 à 24 premières secondes. Ce sont des tendances, pas des règles.
- `measure_motion.py` n'est fiable que sur une image riche et stable (capture d'écran). Sur une personne qui bouge il se trompe. Voir R02.
- `face_scale.py` (taille du visage) ne voit pas les profils : le taux de visage détecté est donné quand il est bas.

**Droits** : les images de `evidence/` sont des captures d'œuvres de tiers, pour étude interne. Ne pas les publier ni les réutiliser dans un clip.

---

## Shorts et podcasts réels

### R01. Screen Studio, zoom automatique
- **URL** : https://screen.studio/ (`landing/hero/hero-recording.mp4`)
- **Preuve** : mesurée, [planche](evidence/refs/01_screen_studio_hero/strip.jpg), [courbe](evidence/refs/01_screen_studio_hero/motion.json)
- **Mouvement** : le cadre fonce vers la zone utile, ralentit longuement, reste, puis ressort de la même façon.
- **Technique** : entrée 1,00 → 1,39 en 0,17 s, puis 1,39 → 1,50 en 0,25 s. Pic de vitesse à environ 30 % du mouvement. Sortie à environ 38 %. Tenue de 4 s avec très peu de déplacement.
- **Pourquoi ça marche** : l'arrivée est lente, donc l'œil a le temps de se poser. Une courbe symétrique n'a pas ce repos.
- **Usage** : passage vers un détail, punch-in sur un mot, recadrage.
- **Implémentation** : ajouter une courbe asymétrique à côté de `_smoothstep` et de `ease`, sans remplacer les réglages actuels.
- **Compatibilité** : bonne. **Classement** : `zoom`. **Priorité** : P2. **Coût** : S.

### R02. Diary of a CEO, « Can America be fixed? » : pile de texte cinétique
- **URL** : https://www.youtube.com/shorts/k-ldMhfIuJE
- **Preuve** : vue et mesurée, [planche](evidence/refs/08_yt_doac_a/sheet.jpg)
- **Mouvement** : les mots s'empilent sur la poitrine en 2 ou 3 tailles. Grosses capitales pour le mot fort, serif pour le lien, flou d'entrée sur certains mots (« spiritual sickness »).
- **Technique** : 17,5 changements de cadre par minute sur 24 s. Pas de panneau derrière le texte. Le texte reste dans la moitié basse, le visage reste libre.
- **Correction de mesure** : une première lecture donnait un zoom de 1,00 à 1,22. La mesure à 24 images/s ne le confirme pas : c'était une erreur de l'outil sur un visage. Je ne retiens aucun zoom animé ici.
- **Usage** : phrase forte, citation, conclusion. Sujet grave aussi, car le mouvement reste doux.
- **Implémentation** : nouveau gabarit HTML/CSS, mots posés sur leurs instants alignés. Tailles et couleurs fournies par le style de campagne.
- **Compatibilité** : excellente, mais interdite sur LHM (typographie verrouillée). **Classement** : `créer`. **Priorité** : P1. **Coût** : M.

### R03. Diary of a CEO, même clip : scène d'insert sur plateau sombre
- **URL** : https://www.youtube.com/shorts/k-ldMhfIuJE (5 à 8 s)
- **Preuve** : vue
- **Mouvement** : personnes détourées sur un plateau noir, barres de richesse, logos réels.
- **Technique** : plein écran, le visage disparaît 2 à 4 s.
- **Pourquoi rejeter** : images et logos sans licence pour une promotion payante, et Raw Law veut garder le focus sur l'interview.
- **Classement** : `rejeter`. **Priorité** : —. **Coût** : L.

### R04. Diary of a CEO, même clip : carte d'objet et plaque de nom
- **URL** : https://www.youtube.com/shorts/k-ldMhfIuJE (19 à 23 s)
- **Preuve** : vue
- **Mouvement** : polaroid incliné à côté du visage, profondeur de champ conservée. Plaque de nom en très grandes capitales sur photo.
- **Technique** : pas de panneau, une image posée près de la personne.
- **Usage** : personne, objet ou lieu cité.
- **Implémentation** : améliorer `K.card` et `halo_image` (ombre douce, inclinaison, entrée sans rebond). Plaque de nom : nouvelle variante du cartouche.
- **Compatibilité** : carte oui si l'image a une licence. **Classement** : `améliorer`. **Priorité** : P2. **Coût** : S.

### R05. Diary of a CEO, « Every entrepreneur makes this mistake! » (Mark Cuban) : écran partagé et contraste de cadre
- **URL** : https://www.youtube.com/shorts/fbesn7XrRGY
- **Preuve** : vue et mesurée, [planche](evidence/refs/11_yt_doac_c/sheet.jpg)
- **Mouvement** : plan moyen, plan serré par coupe franche, puis écran partagé haut/bas pour la question de l'hôte, sous-titres sur la couture.
- **Technique** : 16,4 changements de cadre par minute. Le visage occupe de 16 à 39 % de la hauteur, soit un rapport de 2,4 entre le plan le plus large et le plus serré. Sous-titres d'un à deux mots en blanc. Petite vignette « Serial Entrepreneur » et pouce « Like ».
- **Pourquoi ça marche** : le changement vient de la coupe, pas d'un zoom animé. Un grand écart de cadre se sent sans effet visible.
- **Usage** : tout podcast à deux caméras, donc directement Raw Law.
- **Implémentation** : réglage de cadrage, pas d'animation. Voir Z1 du rapport.
- **Compatibilité** : excellente. Confirme le choix de l'écran partagé. **Classement** : `zoom`. **Priorité** : P1. **Coût** : S.

### R06. Diary of a CEO, « Don't make this interview mistake »
- **URL** : https://www.youtube.com/shorts/Eisgc6cyBRQ
- **Preuve** : vue, [planche](evidence/refs/10_yt_doac_b/sheet.jpg) (visage détecté sur 57 % des images)
- **Mouvement** : presque rien. Profil, plan fixe, sous-titres jaunes, bloc blanc de titre qui revient.
- **Pourquoi ça compte** : une grande chaîne publie aussi des clips sans aucune motion. C'est l'argument pour « rien ».
- **Classement** : `rejeter` comme technique, à garder comme repère. **Priorité** : —.

### R07. Alex Hormozi, « 6 Sales Fixes » : schéma au niveau des mains
- **URL** : https://www.youtube.com/shorts/QC1yYIYQVhI
- **Preuve** : vue et mesurée, [planche](evidence/refs/09_yt_hormozi_a/sheet.jpg)
- **Mouvement** : le cadre ne change jamais (0 changement sur 24 s). Tout vient de petits schémas au trait fin, posés devant les mains : cases M T W T F S S qui se remplissent, « 45 MIN » qui passe à « 15 MIN », étiquette « FIX #3 ».
- **Technique** : graphiques de 300 à 500 px de large, jamais de panneau, mis à jour sur le mot dit.
- **Pourquoi ça marche** : l'information bouge, la personne reste entière. La vidéo suit la structure du discours.
- **Usage** : chiffres, durées, comparaisons, étapes.
- **Implémentation** : nouveau gabarit à zone `chest`. Il demande une nouvelle zone dans `motions.yaml`, à côté de `upper` et `band`.
- **Compatibilité** : très bonne sur plan fixe, moyenne sur l'écran partagé (zone plus petite). **Classement** : `créer`. **Priorité** : P1. **Coût** : M.

### R08. Ali Abdaal, « Skip, read or study » : tableau de suivi persistant
- **URL** : https://www.youtube.com/shorts/AMZ0uEmXXAk
- **Preuve** : vue, [planche](evidence/refs/25_yt_abdaal/sheet.jpg)
- **Mouvement** : trois colonnes restent en haut pendant tout le clip. Chaque livre cité apparaît à côté du visage, puis file dans sa colonne.
- **Technique** : bandeau fixe en haut, mis à jour à chaque élément. Sous-titres en pastille claire.
- **Pourquoi ça marche** : le spectateur voit où il en est et reste pour la suite.
- **Usage** : toute liste racontée sur plusieurs dizaines de secondes (trois types de chance, A/B/C).
- **Implémentation** : nouveau gabarit, un état par élément, durée du clip entier.
- **Compatibilité** : très bonne, mais à placer sous le logo Raw Law, pas sur lui. **Classement** : `créer`. **Priorité** : P1. **Coût** : M.

### R09. Colin and Samir, « How to Win on Instagram in 2027 »
- **URL** : https://www.youtube.com/shorts/qgEGgPlpD80
- **Preuve** : vue, [planche](evidence/refs/24_yt_colin_samir/sheet.jpg)
- **Mouvement** : bloc de titre jaune environ 4 s, sous-titres d'un mot, plans fixes, deux insertions d'un autre plan.
- **Technique** : environ 3 changements de cadre par minute d'après l'outil, mais la planche en montre plus : chiffre sous-estimé. Visage autour de 23 %.
- **Pourquoi ça compte** : sobre et crédible. Repère pour un ton d'expert comme Raw Law.
- **Classement** : `rejeter` comme technique, à garder comme repère. **Priorité** : —.

### R10. Vox, « Data centers… » : zoom de carte et bloc de nom
- **URL** : https://www.youtube.com/shorts/_D7cWaUoERw
- **Preuve** : vue, [planche](evidence/refs/23_yt_vox/sheet.jpg)
- **Mouvement** : carte qui plonge par étapes de la région à la ville, repère rouge. Bloc jaune très lisible pour le nom de la journaliste.
- **Technique** : 3 paliers en 3 s environ. Visage à 35-40 % de la hauteur quand elle parle.
- **Pourquoi rejeter la carte** : aucune carte sous licence dans nos actifs, et c'est visiblement un fond de carte commercial. Raw Law n'en a pas besoin.
- **À garder** : le gabarit de nom (voir R04).
- **Classement** : `rejeter` (carte). **Priorité** : —. **Coût** : L.

## Exemples HyperFrames

### R11. HyperFrames, « Top 5 plugins » : texte derrière la tête, carte sur la poitrine
- **URL** : https://hyperframes.heygen.com/examples (`aiwithsachi-result.mp4`)
- **Preuve** : vue, [planche](evidence/refs/05_hf_aroll_aiwithsachi/sheet.jpg)
- **Mouvement** : titre géant derrière la personne détourée, puis cartes d'écran posées sur la poitrine pendant plusieurs secondes.
- **Technique** : couches derrière et devant le sujet. La carte reste longtemps à la même place et finit par ressembler à un gabarit.
- **Usage** : accroche forte. Pas la carte longue durée.
- **Implémentation** : c'est `couch_wall`, en version accroche. Nos gabarits le font déjà avec u2net.
- **Compatibilité** : bonne sur Raw Law (mur à gauche de l'hôte), à tester sur les cheveux. **Classement** : `améliorer`. **Priorité** : P2. **Coût** : M.

### R12. HyperFrames, « Reference video » (clone Ali Abdaal) : alternance personne et écran plein
- **URL** : https://hyperframes.heygen.com/examples (`ali-abdaal-workflow-result.mp4`)
- **Preuve** : vue, [planche](evidence/refs/07_hf_clone_abdaal_workflow/sheet.jpg)
- **Mouvement** : personne, puis carte plein écran 3 s, et ainsi de suite.
- **Pourquoi rejeter** : la personne quitte l'écran. Le brief Raw Law veut l'interview au centre, et la règle Juvon interdirait ce format.
- **Classement** : `rejeter`. **Priorité** : —.

### R13. HyperFrames, « Best transitions 2026 » : écran partagé avec décor animé
- **URL** : https://hyperframes.heygen.com/examples (`mattfarmerai-result.mp4`)
- **Preuve** : vue, [planche](evidence/refs/06_hf_aroll_mattfarmer/sheet.jpg)
- **Pourquoi rejeter** : démonstration d'effets, sans rapport avec le propos. C'est ce qu'il faut éviter.
- **Classement** : `rejeter`. **Priorité** : —.

### R14. HyperFrames, Camera Punch-In
- **URL** : https://hyperframes.heygen.com/catalog/components/yt-camera-move
- **Preuve** : vue et texte, [planche](evidence/refs/14_hf_camera_punch/sheet.jpg)
- **Mouvement** : zoom de base de +11 % pour un talking head, courbe cubique, léger voile sur les bords.
- **Technique** : la valeur +11 % est dans le commentaire du code. Elle est du même ordre que nos plans MS/MCU (1,00 et 1,13).
- **Pourquoi c'est utile** : confirme notre amplitude, n'apporte rien de nouveau.
- **Classement** : `zoom`, sans action. **Priorité** : P3. **Coût** : S.

### R15. HyperFrames, Whip Pan Cut
- **URL** : https://hyperframes.heygen.com/catalog/components/whip-pan-cut
- **Preuve** : vue et texte, [planche](evidence/refs/15_hf_whip_pan/sheet.jpg)
- **Mouvement** : l'image A part sur le côté et B entre à la même vitesse. Les deux sont collées sur une seule bande.
- **Technique** : transit visible d'environ 0,3 s. Courbe `power3.inOut`. Flou directionnel plafonné à 16 px, au maximum à mi-course et nul aux deux bouts.
- **Usage** : passage d'une personne à l'autre, changement de sujet.
- **Implémentation** : version clipping : vrai déplacement dans le plan large 4K de l'hôte vers John, voir C1 du rapport.
- **Compatibilité** : bonne si le plan large existe. **Classement** : `caméra`. **Priorité** : P1. **Coût** : M.

### R16. HyperFrames, Camera Shake
- **URL** : https://hyperframes.heygen.com/catalog/components/camera-shake
- **Preuve** : texte, [planche](evidence/refs/16_hf_camera_shake/sheet.jpg)
- **Technique** : 9 profils (main, grand angle, téléobjectif, rig), réglage d'intensité et de fréquence, déterministe.
- **Pourquoi rejeter ici** : une interview posée sur trépied qui tremble paraît fausse. La doc HyperFrames elle-même dit qu'une « respiration » ajoutée se lit comme généré.
- **Classement** : `rejeter` pour les podcasts. À revoir pour un autre format. **Priorité** : —.

### R17. HyperFrames, Vox Annotate
- **URL** : https://hyperframes.heygen.com/catalog/components/vox-annotate
- **Preuve** : vue, [planche](evidence/refs/17_hf_vox_annotate/sheet.jpg)
- **Mouvement** : un trait à la main entoure un mot, un fil fin monte vers une petite note. Marque, fil et note forment un seul geste.
- **Technique** : ordre visible sur 0,8 s environ : marque, puis fil, puis note.
- **Usage** : préciser un terme, ajouter un contexte court.
- **Implémentation** : ajouter un fil et une note à `doodle_boil`.
- **Compatibilité** : bonne, à condition que la note soit un mot dit. **Classement** : `améliorer`. **Priorité** : P3. **Coût** : S.

### R18. HyperFrames, Background Emphasis Type
- **URL** : https://hyperframes.heygen.com/catalog/components/mk-emphasis-type
- **Preuve** : vue, [planche](evidence/refs/18_hf_bg_emphasis/sheet.jpg)
- **Mouvement** : mot géant, très peu contrasté, qui dérive lentement derrière le sujet.
- **Usage** : idée de fond sur un passage long et calme.
- **Implémentation** : variante de `couch_wall` sans mur à détecter.
- **Compatibilité** : à tester, le contraste devra rester lisible sur la fenêtre très claire de Raw Law. **Classement** : `améliorer`. **Priorité** : P3. **Coût** : S.

### R19. HyperFrames, Feathered Spotlight
- **URL** : https://hyperframes.heygen.com/catalog/components/yt-feather-highlight
- **Preuve** : vue, [planche](evidence/refs/19_hf_feather_spot/sheet.jpg)
- **Mouvement** : le cadre s'assombrit sauf une ellipse douce, qui glisse d'une cible à l'autre.
- **Usage** : désigner qui réagit sur un plan large.
- **Compatibilité** : moyenne, peut sembler artificiel sur une vraie image. **Classement** : `caméra`. **Priorité** : P3. **Coût** : S.

### R20. HyperFrames, Text Match Cut
- **URL** : https://hyperframes.heygen.com/catalog/components/text-match-cut
- **Preuve** : vue, [planche](evidence/refs/20_hf_text_match_cut/sheet.jpg)
- **Pourquoi rejeter** : effet conçu pour des titres de lancement. L'aperçu ne montre rien d'utile sur une interview.
- **Classement** : `rejeter`. **Priorité** : —.

### R21. HyperFrames, Focus Rack
- **URL** : https://hyperframes.heygen.com/catalog/components/focus-rack
- **Preuve** : texte, [planche](evidence/refs/21_hf_focus_rack/sheet.jpg)
- **Technique** : le flou, le voile et l'échelle changent ensemble entre deux éléments.
- **Compatibilité** : faible : nos deux panneaux n'ont pas de vraie profondeur, un faux flou se verrait.
- **Classement** : `rejeter`. **Priorité** : —.

### R22. Règles de mouvement de HyperFrames
- **URL** : https://hyperframes.heygen.com/prompting/motion
- **Preuve** : texte
- **Contenu** : ce qui arrive s'arrête et tient ; seul ce qui change vraiment continue de bouger ; la caméra doit aller quelque part ; une seule idée par mouvement ; le rebond est réservé aux objets physiques, jamais au texte, à l'interface ou aux chiffres ; les couches proches vont plus vite.
- **Nuance** : ces règles parlent de graphismes. Sur une vraie personne, la poussée lente reste un outil de cinéma reconnu (R27).
- **Usage** : grille de relecture des 16 animations.
- **Classement** : `améliorer`. **Priorité** : P1. **Coût** : S.

### R23. HyperFrames, flou de mouvement
- **URL** : https://hyperframes.heygen.com/guides/motion-blur
- **Preuve** : texte
- **Contenu** : `data-motion-blur="on"`, obturateur à 240° par défaut.
- **Compatibilité** : introuvable dans notre version 0.8.141 (dernière 0.9.16). Passer de version est une décision à part. Le flou manuel reste possible (recette `motion-blur-streak`).
- **Classement** : `zoom`. **Priorité** : P3. **Coût** : M.

## Transitions

### R24. Remotion, zoom blur et cross zoom
- **URL** : https://www.remotion.dev/docs/transitions/presentations/
- **Preuve** : vue, [zoom blur](evidence/refs/12_remotion_zoom_blur/sheet.jpg), [cross zoom](evidence/refs/13_remotion_cross_zoom/sheet.jpg)
- **Technique** : passage visible de 0,6 à 0,7 s, du même ordre que notre `zoom_through` (0,26 + 0,34 s).
- **Pourquoi c'est utile** : notre réglage est déjà au bon niveau. Rien à changer.
- **Classement** : `améliorer`, sans action. **Priorité** : —.

## Systèmes de mouvement et de caméra

### R25. IBM Carbon, mouvement productif et expressif
- **URL** : https://carbondesignsystem.com/elements/motion/overview/
- **Preuve** : texte
- **Contenu** : deux styles. Productif : discret et efficace. Expressif : rare, pour les grands moments. Courbes lues sur la page : `cubic-bezier(0.2, 0, 0.38, 0.9)` et `cubic-bezier(0.4, 0.14, 0.3, 1)`.
- **Usage** : nommer deux familles de courbes dans la bibliothèque. C'est l'équivalent de « accent rare ».
- **Classement** : `améliorer`. **Priorité** : P2. **Coût** : S.

### R26. Material Design 3, courbes accentuées
- **URL** : https://m3.material.io/styles/motion/easing-and-duration/tokens-specs
- **Preuve** : texte
- **Contenu** : décélération `cubic-bezier(0.05, 0.7, 0.1, 1.0)`, accélération `cubic-bezier(0.3, 0, 0.8, 0.15)`. La page précise que ce système n'est plus maintenu au profit de ressorts.
- **Usage** : la décélération est proche du profil mesuré sur Screen Studio.
- **Classement** : `zoom`. **Priorité** : P2. **Coût** : S.

### R27. Langage de caméra au cinéma
- **URL** : https://nofilmschool.com/must-know-camera-movements, https://www.indepthcine.com/videos/4-camera-moves-every-filmmaker-needs-to-know
- **Preuve** : texte (extraits de recherche, sans vidéo observée)
- **Contenu** : poussée lente pour un moment intérieur ou une prise de conscience. Le recul éloigne et révèle. Un mouvement non motivé perd son effet s'il revient souvent.
- **Usage** : confirme la grammaire de `camera_lhm.py`.
- **Classement** : `zoom`, sans action. **Priorité** : —.

### R28. Google AutoFlip, recadrage automatique
- **URL** : https://research.google/blog/autoflip-an-open-source-framework-for-intelligent-video-reframing/
- **Preuve** : texte
- **Contenu** : un mode par plan : fixe, panoramique ou suivi. Le mode fixe imite un trépied. Le cadre n'est pas calé directement sur les boîtes, car elles tremblent.
- **Usage** : choisir un mode par plan au lieu d'un suivi continu. Une interview assise devrait être en mode fixe.
- **Classement** : `zoom`. **Priorité** : P2. **Coût** : S.

### R29. Unity Cinemachine, compositeur de cadre
- **URL** : https://docs.unity3d.com/Packages/com.unity.cinemachine@3.1/manual/CinemachineRotationComposer.html
- **Preuve** : texte
- **Contenu** : zone morte où la caméra ignore le sujet, zone souple où elle le ramène selon un amortissement. Anticipation possible, mais elle amplifie le bruit.
- **Usage** : ajouter une zone souple à `follow_with_deadzone` et à `head_follow`, et ne pas faire d'anticipation (notre suivi est à 2 images/s, donc bruité).
- **Classement** : `zoom`. **Priorité** : P3. **Coût** : M.

## Références fournies par l'utilisateur

### R33. Ref 1, vidéo fournie par l'utilisateur : la référence à viser
- **URL** : fichier fourni, `Video_by_viashaan.mp4`
- **Preuve** : vue et transcrite, [panneau monté](evidence/refs/33_ref1_viashaan/panel_edite.jpg), [fiche de style](STYLE_REF1.md)
- **Mouvement** : chaque groupe de mots change l'image : mots derrière la tête, monde papier en silhouette, ruban, cadre de suivi, chiffre géant derrière le sujet.
- **Technique** : grand changement toutes les 1 à 2 s, texte toutes les 0,3 à 0,6 s, transitions de 2 à 4 images.
- **Usage** : tous les clips des campagnes libres.
- **Classement** : `créer`. **Priorité** : P1. **Coût** : L.

### R34. Ref 2, reel fourni par l'utilisateur : mot chromé, verre et chemin lumineux

- **Source :** [eightsenses.media](https://www.instagram.com/reel/DfN1SHaPOVQ/), 7,8 s, lu le 6 nov. 2026.
- **À retenir :** sous-titres à deux niveaux, mot chromé derrière la tête, puces et cartes de verre, panneau strié avec chemin de nœuds.
- **Fiche :** [STYLE_REF2.md](STYLE_REF2.md). À utiliser avec Ref 1, voir [STYLE_MIXTE.md](STYLE_MIXTE.md).

### R35. Ref 3, reel fourni par l'utilisateur : la typo choisie par le sens du mot

- **Source :** [instagram.com/reel/DbL2b25tVqV](https://www.instagram.com/reel/DbL2b25tVqV/), 23,7 s, lu le 8 nov. 2026 via l'analyse scène par scène de vidIQ (démonstration d'un projet After Effects, « brut » contre « monté »).
- **Ce qu'on voit :**
  - Mots de liaison en petit sans-serif blanc. Chaque mot d'emphase a sa forme selon son sens : « perfect » en serif fin espacé qui s'écarte, « hard » en capitales rouges abîmées qui tremblent avec un décalage de couleurs, « getting up » qui monte en rebond, « on your craft » en capitales condensées géantes en bas.
  - Couleur selon l'émotion : vert pâle pour « easy », rouge sombre pour « hard ».
  - Personnes détourées posées dans des décors graphiques : bleu cobalt vu de dessus, papier déchiré, chemins en pointillés, cibles qui pulsent.
  - Zooms de 10 à 15 % sur les syllabes accentuées.
  - Un petit son par apparition : déclic, papier qui glisse, coup sourd.
  - Un changement visible toutes les 0,6 à 1,1 s.
- **Pourquoi ça ne fait pas modèle :** aucun mot n'entre comme son voisin ; la forme, la place et la couleur viennent du sens. Les courbes d'animation varient (amorti lent, rebond sec).
- **Repris :** styles de sous-titre `brut` (mot dur) et `espace` (mot calme ou précieux), à choisir par le sens du mot dans la carte (`tools/variete_rl.py`).
- **Fiche :** [STYLE_REF3.md](STYLE_REF3.md) (lecture indirecte via vidIQ, la vidéo n'est pas dans la collection).
- **Classement :** `créer`. **Priorité :** P1. **Coût :** S pour la typo, L pour les décors détourés.

### R36. Ref 4, vidéo fournie par l'utilisateur : typographie calme sur cartes blanches et marine

- **Source :** fichier `Video by ner.oprime.mp4`, 12,0 s, 720x1280, lu le 8 nov. 2026, copié dans [source](evidence/refs/36_ref4_neroprime/source_neroprime.mp4).
- **Preuve :** [planche](evidence/refs/36_ref4_neroprime/sheet_001.jpg), [carte seule 0-6 s](evidence/refs/36_ref4_neroprime/inner/sheet_001.jpg), [6-12 s](evidence/refs/36_ref4_neroprime/inner/sheet_031.jpg), [fuite de lumière](evidence/refs/36_ref4_neroprime/glitch_sheet.jpg).
- **Ce qu'on voit :** des cartes pleines blanches ou bleu marine, un mot à la fois, qui alternent avec la vidéo. Deux niveaux dans le même mot (« the » minuscule au-dessus du mot fort en gras bleu marine, serif italique minuscule dessous), icône grise qui illustre un mot, mots espacés sur la carte marine, mot flou avant la coupe, texte tapé, fuite de lumière orange de 1 à 2 images sur la coupe carte vers vidéo. Sur la vidéo : un seul mot blanc gras, centré, qui remplace le précédent.
- **Technique :** changement toutes les 0,2 à 0,6 s, un seul accent de couleur (`#082571`).
- **Fiche :** [STYLE_REF4.md](STYLE_REF4.md).
- **Usage :** réserve. À sortir pour une phrase calme ou abstraite, pas pour de l'humour. Le mot centré sur la vidéo entre en conflit avec les sous-titres a14s_v1 que l'utilisateur a gardés : on ne prendrait que les cartes et la fuite de lumière.
- **Classement :** `créer` si un clip le demande. **Priorité :** P3 (à la demande). **Coût :** S à M.

### R37. Ref 5, vidéo fournie par l'utilisateur : le deuxième reel d'eightsenses.media (« Claude can't edit »)

- **Source :** fichier `Video by eightsenses.media.mp4`, 10,0 s, 1080x1920, lu le 8 nov. 2026, copié dans [source](evidence/refs/37_ref5_eightsenses2/source_eightsenses2.mp4). Autre reel du même compte que la Ref 2.
- **Preuve :** [planche](evidence/refs/37_ref5_eightsenses2/sheet_001.jpg), [vidéo montée 0-5 s](evidence/refs/37_ref5_eightsenses2/inner/sheet_001.jpg), [5-10 s](evidence/refs/37_ref5_eightsenses2/inner/sheet_018.jpg), [image pleine résolution](evidence/refs/37_ref5_eightsenses2/full_2.4.png).
- **Ce qu'on voit :** la recette de la Ref 2 confirmée (mot chromé condensé derrière la tête, panneau strié avec diagonale, puces de verre, point lumineux), plus des éléments nouveaux : cadran gradué avec secteur de radar derrière la personne, infographie calendrier dont les lignes se barrent une à une, tampon « NEW LIFE », puces penchées, scène « écran » en perspective où la caméra s'éloigne, titre vert-jaune rogné qui entre par le bas, point qui devient une puce de statut.
- **La liste de l'IA dans la vidéo** (Cut the pauses, Room graded, Word behind the head, Captions on words, Infographics, Sound) correspond à notre propre chaîne.
- **Fiche :** [STYLE_REF5.md](STYLE_REF5.md), avec le tableau « déjà chez nous / à construire ».
- **Usage :** réserve. Le HUD (cadran), le calendrier barré et la scène écran en perspective ne sont pas construits ; on les construit seulement si un clip parle de temps, de cycle ou d'outil.
- **Classement :** `créer` si un clip le demande. **Priorité :** P3 (à la demande). **Coût :** S pour le HUD et le titre rogné, M pour le calendrier, L pour la scène écran 3D.

## Rejets techniques

### R30. DepthFlow, parallaxe depuis une image
- **URL** : https://github.com/BrokenSource/DepthFlow
- **Preuve** : vue et texte, [planche](evidence/refs/04_depthflow/sheet.jpg)
- **Contenu** : carte de profondeur, puis déplacement 2,5D d'une image fixe.
- **Pourquoi rejeter** : dépendance nouvelle, licence AGPL ou commerciale à vérifier, et pensé pour des images fixes. Sur un visage en mouvement, le résultat serait faux.
- **Classement** : `rejeter`. **Priorité** : —. **Coût** : L.

### R31. Ordinary Folk, showreel
- **URL** : https://www.ordinaryfolk.co/
- **Preuve** : vue, [planche](evidence/refs/26_ordinary_folk_reel/sheet.jpg)
- **Pourquoi rejeter** : excellent travail 3D et illustration, sans image filmée. Repère de qualité, pas une technique transférable.
- **Classement** : `rejeter`. **Priorité** : —.

### R32. Submagic, vidéo de démonstration
- **URL** : https://www.submagic.co/
- **Preuve** : vue, [planche](evidence/refs/02_submagic_v7/strip.jpg)
- **Pourquoi rejeter** : présentation d'un produit, pas un montage à étudier.
- **Classement** : `rejeter`. **Priorité** : —.

---

## Pistes à vérifier plus tard

- **Lower Third, Mask Reveal** : mon échantillon est quasi blanc, je n'ai rien pu juger. La famille `lt-*` du catalogue HyperFrames contient 12 cartouches pour podcasts à revoir.
- **Images à 12 par seconde pour les graphismes** (style Vox) : affirmé par des blogs, à vérifier sur de vraies vidéos.
- **Instagram et TikTok** : non étudiés, ils demandent une connexion.
- **Catalogue HyperFrames complet** : environ 450 entrées. Je n'ai lu que celles qui concernent caméra, texte, annotation, cartouche et transition.

## Comment ajouter une référence

1. Capturer les images avec le code de [`tools/sample_video.js`](tools/sample_video.js), sans télécharger de fichier.
2. `python -X utf8 tools/sheet.py evidence/refs/<nom> <fps>`, puis regarder la planche.
3. Sur une capture d'écran : `tools/measure_motion.py`. Sur une personne : `tools/face_scale.py`.
4. Ajouter une entrée avec les mêmes champs, en disant ce qui est mesuré, vu ou seulement lu.

---

## Prompt Motion (ajout du 12 nov. 2026)

Source : https://prompt-motion.com, vidéos faites par des personnes avec Claude à partir d'un prompt, donc **générées par une IA**. On en retient des principes de composition et de mouvement ; aucune image n'est reprise (le brief Social Media Justice interdit le contenu généré). Analyse complète : `smj-shorts/plans_v7_redesign/01_REFERENCES_PROMPT_MOTION.md` (R38 à R57) et `04_REFERENCES_COMPLEMENT.md` (R58 à R65).

**Correspondance des classements.** Ces entrées utilisent `adopter` / `réserve` / `repère` / `éviter`. Dans le vocabulaire de ce catalogue : `adopter` = `créer` P1 pour la campagne SMJ ; `réserve` = `créer` P3 ; `repère` = principe, sans implémentation ; `éviter` = `rejeter`.
**Preuve** : `vue` pour toutes (12 images par vidéo + prompt lu). Captures dans le dossier de travail de la session, non conservées dans `evidence/` : à refaire avec `tools/sample_video.js` si une entrée passe en production.
**Codes M1 à M12** : gestes de la direction « Le point rouge », `smj-shorts/plans_v7_redesign/02_DIRECTION_VISUELLE.md` §3.

### Les références qui fondent la direction v7

| Id | Entrée | Lien | Ce qu'on retient | Classement | Geste |
|---|---|---|---|---|---|
| R38 | Orange dot motion system (@ultimaxbt) | https://prompt-motion.com/ultimaxbt-bbebf5 | un seul point relie toutes les scènes ; aucun mouvement sans lien avec un élément déjà là | adopter | M1–M4 |
| R39 | Speech built as architecture (@gdgtify) | https://prompt-motion.com/gdgtify-287ddf | chaque mot a un rôle physique ; la forme vient du sens | adopter | M6, M7 |
| R40 | Blue editorial motion showreel (@fionntobin) | https://prompt-motion.com/fionntobin-97b7af | grille visible, deux voix typographiques, point final | adopter | M5, M6 |
| R41 | Swiss-style motion showreel (@levabashidze) | https://prompt-motion.com/levabashidze-2d713a | règle graduée avec point curseur, précision d'instrument | adopter | M5, M8 |
| R42 | Paper-style product launch film (@ik_builds) | https://prompt-motion.com/ik-builds-b8bdcf | bascule clair / sombre franche ; un mouvement principal par transition ; rien d'inventé | adopter | M10 |
| R43 | Token bucket rate limiter (@ParkerRex) | https://prompt-motion.com/parkerrex-1a54fe | un schéma qui fonctionne sous les yeux ; le texte nomme l'état | adopter | M9 |

### Compléments, première passe

| Id | Entrée | Lien | Ce qu'on retient | Classement |
|---|---|---|---|---|
| R44 | Engraving-style Claude ad (@LexnLin) | https://prompt-motion.com/lexnlin-038035 | le vide est une décision ; un mot à la fois | repère |
| R45 | Parenting app hype video (@francoxavier33) | https://prompt-motion.com/francoxavier33-d2dfd2 | ton doux : serif, mot-clé en italique | adopter (ton, clips 5 et 6) |
| R46 | Shadow theatre home story (@x4b47x) | https://prompt-motion.com/x4b47x-9cc84f | continuité d'un seul décor | repère |
| R47 | History of AI timeline (@kloss_xyz) | https://prompt-motion.com/kloss-xyz-fe0c31 | frise avec curseur, dater sans image | adopter (M8) |
| R48 | What happens in one second (@nolkeeg) | https://prompt-motion.com/nolkeeg-bf062e | grand chiffre + ligne en serif italique | réserve |
| R49 | Bold typographic showreel (@motiondsgnr) | https://prompt-motion.com/motiondsgnr-9dcfa6 | aplats vifs, décoratif | réserve |
| R50 | Type, form, space (@Web3Wesley) | https://prompt-motion.com/web3wesley-7bb108 | mot qui change de famille de police | réserve |
| R51 | Poster breaking its frame (@pankajkumar_dev) | https://prompt-motion.com/pankajkumar-dev-0bee87 | une lettre devient une forme | adopter (M7) |
| R52 | Risograph studio intro (@rneayan) | https://prompt-motion.com/rneayan-474bcf | deux encres, grain d'impression | réserve |
| R53 | Synced lyrics motion video (@samaote) | https://prompt-motion.com/samaote-5e2fc2 | serif italique fin contre slab lourd | repère |
| R54 | Animated business explainer (@alex_prompter) | https://prompt-motion.com/alex-prompter-1ea044 | gabarit générique (icône en carré arrondi, trois cartes) | éviter |
| R55 | Talking-head clip edit (@sab8a) | https://prompt-motion.com/sab8a-364a5a | une idée visuelle par phrase, sans lien | éviter |
| R56 | Deliberately terrible motion showreel (@HenkPoley) | https://prompt-motion.com/henkpoley-3d3407 | catalogue de fautes : liste de contrôle négative | repère |
| R57 | First & 10 yellow line explainer (@blueoctopusai) | https://prompt-motion.com/blueoctopusai-dd17bd | 3D explicative, hors sujet | réserve |

### Compléments, deuxième passe

| Id | Entrée | Lien | Ce qu'on retient | Classement |
|---|---|---|---|---|
| R58 | Morphing UI states loop (@demonugc) + Shape morphing (@twoclipping) | https://prompt-motion.com/demonugc-4c5753 · https://prompt-motion.com/twoclipping-5cba86 | un objet, jamais de coupe ; une propriété change à la fois ; la dernière image est la première | adopter (principe) |
| R59 | Overthinking motion study (@gizakdag) | https://prompt-motion.com/gizakdag-cf4ae6 | mots en orbite pour la rumination ; ouverture point → cercle, fin en un mot italique ; milieu en collage à éviter | repère |
| R60 | Supademo launch (@jhylee95) | https://prompt-motion.com/jhylee95-e1152f | mot + point de couleur comme signature ; flou horizontal pour un mot qui en remplace un autre | adopter |
| R61 | Oscilloscope style (@rneayan) | https://prompt-motion.com/rneayan-ea6129 | une ligne continue qui réagit au mot (onde, pic, marche) | adopter (clip 7) |
| R62 | Code-only motion reel (@johnsavage-ai) | https://prompt-motion.com/johnsavage-ai-b091c0 | grotesque grasse + serif italique sur une ligne ; dix styles sans auteur | repère / éviter |
| R63 | Motion is all timing (@blue-clarity) | https://prompt-motion.com/blue-clarity-ef56d0 | une ligne de capitales en contour dans une pile pleine | réserve |
| R64 | Matra caption app (@gautam-mer1) | https://prompt-motion.com/gautam-mer1-2ae354 | style par défaut des applis de sous-titres (pilule, dégradé) : contrôle négatif | éviter |

## Références faites par des humains (ajout du 12 nov. 2026)

Pour équilibrer R38 à R65, toutes générées par IA. **Preuve : `texte`** (articles et documentation lus, aucune vidéo regardée image par image). Analyse : `smj-shorts/plans_v7_redesign/08_REFERENCES_HUMAINES.md`.

| Id | Entrée | Source | Ce qu'on retient | Classement |
|---|---|---|---|---|
| R66 | Saul Bass, générique d'*Anatomy of a Murder* (1959) | https://www.bfi.org.uk/lists/celebrating-saul-basss-centenary-10-essential-title-sequences | une forme qui se décompose et se recompose, pour un film de procès ; l'échelle des mots porte le sens ; trois valeurs | adopter (principe fondateur) |
| R67 | *The Social Dilemma*, graphismes de Mass FX Media | https://www.postmagazine.com/Publications/Post-Magazine/2021/January-February-2021/Graphics-I-The-Social-Dilemma-i-.aspx | l'interface remplit le cadre à mesure que l'emprise grandit ; ne pas refaire leur fil | repère |
| R68 | Apple, « Data Auction » (2022) | https://www.macrumors.com/2022/05/18/apple-data-auction-iphone-privacy-ad/ | rendre physique un sujet abstrait, ironie froide | repère (ton) |
| R69 | Vox, surligneur et graphismes à 12 images/s | https://www.premiumbeat.com/blog/replicating-vox-motion-graphic/ | cadence « fait main » des graphismes ; surligneur sur document | adopter (surligneur, clip 3) ; cadence : réserve |
| R70 | Emil Kowalski, Sonner | https://emilkowal.ski/ui/building-a-toast-component | une notification entre et sort du même côté ; empilement | adopter |
| R71 | Apple, Dynamic Island et Live Activities (WWDC23, 10194) | https://developer.apple.com/videos/play/wwdc2023/10194 | une forme vivante qui grandit quand elle porte quelque chose ; le contenu se serre contre elle | repère |
| R72 | Center for Humane Technology, *Ledger of Harms* | https://ledger.humanetech.com/ | ton sobre, chaque affirmation sourcée ; point d'entrée pour vérifier les faits | repère (ton) |

### Quatre planches vues et enregistrées le 12 nov. 2026 (première passe, oubliées au premier registre)

| Id | Entrée | Lien | Ce qu'on retient | Classement |
|---|---|---|---|---|
| R73 | Crossword ad, tuiles de bois à visage (@anilraok) | https://prompt-motion.com/anilraok-eff262 | 3D et personnages ; seule leçon : titre serif avec un mot en italique | éviter |
| R74 | App « Badges », badge débloqué (@bthreeagency) | https://prompt-motion.com/bthreeagency-b9b8d9 | une « récompense » avec lueurs, particules, dégradés : contre-exemple | éviter |
| R75 | Tableau blanc, modèle de Sherrington-Kirkpatrick (@tak3sh8) | https://prompt-motion.com/tak3sh8-be5012 | un schéma qui se construit sur le même tableau ; récapitulatif final | repère |
| R76 | Showreel « Claude, Motion Designer » (@tolgayhickiran) | https://prompt-motion.com/tolgayhickiran-e90799 | démonstration de style ; repère : « RHYTHM » avec ses barres | éviter |

Note : R65 n'a pas été attribué (la deuxième passe va de R58 à R64). Les 40 planches de Prompt Motion sont conservées dans `../references_visuelles/prompt_motion/`.

### Liste négative cumulée (R54, R55, R56, R59, R62, R63, R64 et nos clips v6)

Émoji posé sur un mot ; pastille arrondie ; mot surligné dans une pilule ; carte de verre ; dégradé ; titre en dégradé ; particules ; sphère de points ; lueur ou phosphore ; reflet d'objectif ; trois cartes alignées avec une icône ; fondu enchaîné ; zoom répété sans raison ; texte flottant sans ancrage ; 3D ; étiquette au-dessus d'un titre qui ne dit rien ; fond remplacé derrière la personne ; fond qui change de couleur à chaque mot ; collage d'images générées ; dix styles dans un même clip.
