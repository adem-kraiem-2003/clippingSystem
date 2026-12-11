# Passation de session, 10 nov. 2026

Session d'origine : `dd208aca-2008-4dd9-8fd1-d9ac1f128436`, du 3 nov. (22 h 31) au 10 nov. 2026. Elle est devenue trop longue ; ce document contient tout ce qui a été demandé, décidé et produit, pour reprendre dans une session neuve sans rien perdre. Il complète la skill `rawlaw-campagne-4` (campagne Raw Law, 5 au 8 nov.) en couvrant aussi LHM (3 au 4 nov.), la bibliothèque de motions, les skills, la nouvelle campagne Social Media Justice (10 nov.) et le dossier de transfert.

## A. Pour démarrer la prochaine session

Coller ceci dans la nouvelle session :

> Reprends le travail à partir de `D:\clippingsystem\docs\HANDOFF_SESSION_2026-11-10.md`. Lis-le en entier, puis la section « Par où commencer ». Réponds en français. Ne publie, ne commite, ne télécharge rien et ne supprime ni n'écrase aucun fichier sans mon accord explicite.

Par où commencer :
1. La campagne la plus récente est **Social Media Justice (Reach)** : lire `D:\clippingsystem\hyperframes-clipping\smj-shorts\BRIEF_SMJ.md` puis `packaging\PACKAGING_CHAINE.md`. La vidéo à clipper se télécharge depuis le Drive de la campagne : chercher le fichier fini dans `C:\Users\Gigabyte\Downloads\` (le 10 nov. il était encore en `Non confirmé 792634.crdownload`, 816 Mo). Ne pas y toucher tant que le téléchargement n'est pas terminé.
2. Pour Raw Law : skill `rawlaw-campagne-4`, puis `rawlaw-shorts\PLAYBOOK_RAWLAW.md` §0 et §9.
3. Pour LHM : `lhm-shorts\PLAYBOOK_LHM.md` et la note mémoire `lhm_recipe_archive.md`.
4. La transcription complète de la session est dans `C:\Users\Gigabyte\.claude\projects\C--Users-Gigabyte-Desktop-amezwear--claude-worktrees-automated-shorts-creation-system-cb45c1\dd208aca-2008-4dd9-8fd1-d9ac1f128436.jsonl` (199 Mo ; chercher avec grep).

## 1. Règles permanentes de l'utilisateur

- Réponses en **français** ; l'utilisateur se désigne par « they/them » quand on parle de lui.
- **Rien n'est publié, commité, téléchargé ou soumis sans accord explicite.** Seule exception de téléchargement déjà accordée : les animations open source (Noto).
- **Ne supprimer, déplacer ou écraser aucun fichier existant.** Garder une copie `_vN_avant_...` avant tout rendu qui écrase un master. Jamais `rm -rf`. Pas de `reveal_path`.
- L'assistant **n'entend pas le son** : les écoutes (f02, f08 de Raw Law, légendes LHM) reviennent à l'utilisateur.
- **Jamais « 9/10 » parce que les contrôles passent** : la note est celle de l'utilisateur.
- Les références de style forment une **bibliothèque cumulative** ; une nouvelle référence va en réserve et n'est construite que si un clip la demande.
- Ne pas modifier les skills, les vidéos finales ni les animations existantes sans autorisation (l'autorisation d'enregistrer le travail dans les skills a été donnée le 8 nov.).
- Pas de miniature générée sans accord. Pas de contenu généré par IA quand la campagne l'interdit (Social Media Justice).
- Crédits **vidIQ** : 4 restants au 8 nov., renouvellement le 1er déc. (recherche de mots-clés et notation de titre : 5 crédits chacune). Les tags YouTube doivent venir de mots-clés mesurés, jamais de phrases inventées (reproche fait sur les tags Juvon le 4 nov.).
- L'utilisateur est souvent **hors de la maison** et suit la session depuis un autre appareil (10 nov. : « je suis hors la maison »). Il alterne `/model claude-opus-5-5` (gros prompts de planification) et `/model claude-sonnet-5-5`.
- Les commandes Bash de plus de ~8 Ko sont tronquées : écrire les fichiers avec l'outil d'écriture ou par morceaux de moins de 5 Ko.

## 2. Chronologie des demandes de l'utilisateur

### 3 au 4 nov. : LHM (Let Him Mansplain)
- « contunier » (3 nov., 22 h 31) : version 3 des 19 clips LHM (alignement forcé des sous-titres), déployée le 4 nov. à 01 h 18.
- 4 nov. : « c'est quoi Frame.io » (réponse donnée : plateforme de partage de vidéos où la campagne met les sources pleine qualité ; l'utilisateur la téléchargera lui-même).
- 4 nov., 09 h 54 : **le clip a été fait sur le mauvais épisode** → tout mémoriser et archiver pour la prochaine vidéo : dossier `lhm-recette_archive_2026-11-04\`, guide `lhm-shorts\PLAYBOOK_LHM.md`, note mémoire `lhm_recipe_archive.md`.
- 4 nov., 10 h : créer le fichier de publication de toutes les vidéos clippées : rendus de qualité maximale, titres et descriptions TikTok et Instagram avec recherches, **ajouter la skill GitHub « Insta Agents »**, relire le fichier de requirements, car les publications précédentes étaient très faibles (tags Juvon notés bas par vidIQ), utiliser l'extension vidIQ ; puis il enverra la deuxième vidéo.
- 4 nov., 10 h 17 : préparer aussi titre, description et le reste de la **page TikTok et Instagram**, et mettre les vidéos dans un dossier nommé `pret`.
- 4 nov., 10 h 18 : le **brief Notion** de la campagne LHM (lien Let-Him-Mansplain-Clipping-Full-Rules-Brief) → `BRIEF_LHM.md`.
- 4 nov., 10 h 35 : « où se trouve cette vidéo / les fichiers » (chemins donnés).
- 4 nov., 10 h 38 : créer **une image de profil ou de clip, avec un prompt pour l'éditer** → dossier `profil\` (deux photos réelles recadrées de 1080×1080 et `PROMPTS_IMAGE.md` avec trois prompts) + `photo_de_profil.jpg`.
- Produit ce jour-là : 13 skills `ig-*` installées, `tools\publish_lhm_pro.py`, `LHM_PUBLICATION_episode_01\` (`pret\` avec 19 vidéos dans l'ordre de publication, `PUBLICATION.md` et `.csv` avec titres notés vidIQ et tags mesurés aux USA, `PAGE_TIKTOK_INSTAGRAM.md`, `BRIEF_LHM.md`), note mémoire `publication_tags_vidiq.md`.

### 5 nov. : motions, skill, Raw Law
- « peut-on utiliser anime.js ou GSAP avec HyperFrames ? » : oui, GSAP est le moteur par défaut de HyperFrames et Anime.js est l'un de ses adaptateurs (skill `hyperframes-animation`). Puis : « on veut intégrer des graphiques de design avancé ».
- « créer une skill nommée **choisir-motion** » pour décider à chaque séquence quelle motion utiliser, avec recherche web et lecture des skills existantes (skill-creator utilisé) → `~/.claude/skills/choisir-motion/`, testée sur LHM 01n (`lhm-shorts\review\feuille_motions_01n.md`).
- **Brief Raw Law Media × John Morgan** collé (clips verticaux de 20 à 90 s ; logo et @rawlawmedia visibles tout le clip à 50-60 % d'opacité ; John Morgan identifié à l'écran ; l'hôte seulement « Raw Law Media podcast host », jamais son nom ; l'hôte présent dans chaque clip ; divulgation de promotion payante ; aucun faux ; interview de mai 2026 non présentée comme actuelle ; musique et médias sous licence ; comptes légitimes, pas de bots). Pack de la campagne dans `C:\Users\Gigabyte\Downloads\0ba4165e-4a72-4bbf-9e8d-d59f51afbd37\` (master 4K, `START-HERE.txt`, `Podcast-Moment-Guide.txt`, logo). Demande : **une fiche par moment avant le montage**, et « les motion graphics sont-ils permis ? » (oui : visuels de soutien pertinents, médias sous licence, texte = mots dits) → `BRIEF_RAWLAW.md`, `FICHES_RAWLAW.md`, `CLIP_PLAN_RAWLAW.md`.
- **« FOURTH CAMPAIGN: MOTION LIBRARY EVOLUTION »** : audit des 16 animations et du système de zoom, recherche de références avec Playwright, catalogue persistant, recherche et diagnostic seulement, attendre l'approbation → `motion-library\RAPPORT_2026-11-05.md` et `CATALOGUE_REFERENCES.md`. Puis « commencer le travail » (phases 0 et 1 : HyperFrames 0.8.141 copié dans `D:\tools\hyperframes-0.8.141\`, prototype a14z, outils `framing_rl.py` et `check_zones_rl.py`).
- **Note 4/10** sur le montage (« rythme et vie »), plan rejeté avec « It shall not be boring at all » → règle « jamais ennuyeux », carte mot à mot par clip (note mémoire `never_boring_word_card.md`).

### 6 nov. : le style se construit
- **Ref 1** (vidéo viashaan) : exemple de style avec motions et images → a14s, **noté 8,5/10** (« le style est attirant mais des animations ne sont pas à leur place ; les images sont dans le dossier ») ; « fais pareil aux autres vidéos ».
- **Ref 2** (reel Instagram DfN1SHaPOVQ, eightsenses.media) : extraire le style, **mélanger les deux styles** de façon durable, a14s master = barre de qualité à 8/10, **3 clips à la fois** (note `style_mixte_ref1_ref2.md`).
- Résultat visé **9,5/10** : y a-t-il des images à générer, ou tout est-il dessiné en code ? (tout est dessiné en code ; ComfyUI sans modèle ; vidIQ ne fait que des miniatures). Audit `AUDIT_V2.md` appliqué aussi à la première vidéo.
- Transition vidéo → images « très faible » → **transition fluide** (balayage diagonal) ; bibliothèque de sons des campagnes passées autorisée sauf « faah » (note `transitions_sons_bibliotheque.md`).
- « Next videos », « Continue » : lots 2 et 3 (f03, f06, f07, puis f08, f09, f10). Plusieurs captures d'écran envoyées par l'utilisateur pour critiquer des rendus.

### 7 nov. : rapport externe, typographie, open source
- Rapport d'un autre LLM, `D:\clippingsystem\docs\CAMPAIGN_4_ANALYSIS_REPORT.md`, fourni « comme avis » → vérifié dans `AVIS_RAPPORT_CAMPAGNE_4.md`. Règle de son : aucun silence de plus de 4 s, son de fin 1,3 s avant la fin.
- **Typographie d'`a14s_v1` pour tous les clips**, et amélioration de tous les clips ; lots 4 et 5 (f11, f12, f13, f15, f16) → 15 masters.
- L'utilisateur a **déplacé tout sous `D:\clippingsystem\`** (chemins corrigés ; `D:\clippingsystem\AGENTS.md` décrit l'arborescence).
- **« Cherche une animation open source sur Internet et utilise-la telle quelle »** : émojis animés Noto (Google, CC BY 4.0) via lottie-web (note `open_source_animations_first.md`).

### 8 nov. : anti-formule, références, vérification finale, skills
- « Je note ces dernières vidéos **8/10**, jolies mais **ça sent l'IA** » → questions posées : formule répétée + texte générique ; garder l'énergie et varier ; garder les sous-titres et changer le reste ; prototype sur 3 clips (f04, f08, f12) ; plan approuvé (`~/.claude/plans/modular-bubbling-boot.md`, `docs\campaign_4\PLAN_ANTI_FORMULE_2026-11-08.md`). « Continue » → les 12 autres clips refaits.
- **Ref 3** (reel DbL2b25tVqV, projet After Effects) → tailles de mots `brut`, `espace`, `gros`.
- **Refs 4 et 5** (`Video by ner.oprime.mp4`, `Video by eightsenses.media.mp4`) : « BONNES, AJOUTEZ-LES À LA COLLECTION, À COMBINER AVEC NOTRE STYLE SEULEMENT SI BESOIN » → réserve (note `refs_reserve_when_needed.md`).
- **« FOURTH CAMPAIGN: FINAL VERIFICATION, YOUTUBE PACKAGING & REFERENCE LIBRARY INTEGRATION »** : audit des vidéos réellement exportées, intégration cumulative des deux références, sélection contextuelle des techniques (« rien » est un choix valide), statut APPROVED / MINOR FIX / BLOCKED, packaging YouTube (5 titres + 1 recommandé, descriptions, tags, 3 concepts de miniature + prompt), 8 rapports Markdown dans `docs\campaign_4\final_verification\`, règles strictes (rien publié, rien modifié sans accord).
- « Go ahead and » (message coupé) → les 3 corrections f06, f07, f12 (images parasites).
- « Complète le travail et enregistre tout dans les skills pour changer de session sans rien perdre » → skills `rawlaw-campagne-4` (nouvelle), `clipping-playbook` et `choisir-motion` étendues, `PLAYBOOK_RAWLAW.md`, `scripts_session\`, note mémoire `handoff_rawlaw_campagne4.md`.
- « Pour la campagne LHM, crée un dossier de publication comme d'habitude » → le dossier existait déjà : vérifié (19/19 vidéos identiques aux masters v3, textes conformes aux règles LHM) et ajout de `SUIVI_PUBLICATION.csv` (57 lignes, dates vides).

### 9 au 10 nov.
- Cette demande de passation, et : « les vidéos prêtes avec les fichiers md dans un dossier à transférer avec WeTransfer » → `D:\clippingsystem\hyperframes-clipping\LHM_A_TRANSFERER\` (`pret\` avec les 19 vidéos v3 + `PUBLICATION.md`, `PAGE_TIKTOK_INSTAGRAM.md`, `BRIEF_LHM.md`, `photo_de_profil.jpg` ; 23 fichiers, 887 Mo, copies vérifiées par SHA-256 ; la limite gratuite de WeTransfer est 2 Go). **L'envoi lui-même reste à faire par l'utilisateur** (WeTransfer envoie un code de vérification à son e-mail).
- **10 nov. : « next campaign »** : Reach × **Social Media Justice** (https://reachclipping.com/SocialMediaJustice). « Prépare le packaging de la chaîne, pendant que j'installe la vidéo à clipper » → dossier `smj-shorts\` (section 4). Ensuite l'utilisateur colle la bannière Whop de la campagne et demande des **prompts pour créer l'image de profil et la bannière** → `smj-shorts\packaging\PROMPTS_IMAGES.md` (réserve : l'interdiction du contenu IA de Reach, question 8 au Discord ; voie sans IA proposée).

## 3. Autres sujets abordés (pas des tâches)

- Frame.io (source pleine qualité LHM, 1080p à 0,98 Mb/s côté brut) ; l'utilisateur la téléchargera lui-même.
- Disponibilité des outils d'images : aucun modèle d'image local, ComfyUI sans modèle, vidIQ limité aux miniatures ; l'utilisateur génère ses images et les laisse dans `Downloads` (les copier dans `assets\ia\<clip>\`).
- Les pages Notion ne se lisent dans le navigateur intégré qu'après une capture d'écran.
- Publication des 10 premières vidéos LHM depuis le téléphone, VPN américain unique, chauffe de 3 jours (guides du brief LHM).
- L'utilisateur poste OPB via un VPN américain ; Juvon s'est arrêtée le 31 oct. sans soumission.
- Sons : Kenney (CC0) utilisable en campagne payante ; « faah » accepté pour LHM seulement, interdit ailleurs (licence inconnue).

## 4. Campagnes : où en est chacune

| Campagne | Dossier | État au 10 nov. |
|---|---|---|
| **Social Media Justice** (Reach) | `D:\clippingsystem\hyperframes-clipping\smj-shorts\` | brief lu, packaging de la chaîne écrit (identifiant recommandé `@socialmediajusticetalk`, bios, modèles de textes, 7 questions aux organisateurs). Aucun compte créé, rien téléchargé du site, vidéo source en cours de téléchargement. Règles dures : pas d'IA (sortie définitive de Reach), pas de logo, `#SocialMediaJustice`, lien du site dans la bio, 5 000 vues, 2 $ / 1 000 vues, soumission dans les 30 min. Visuel officiel non téléchargé : accord demandé pour `thumb-mw5bl1pq-8bgh0u.jpg` (486 Ko). |
| **Raw Law Media × John Morgan** (campagne 4) | `rawlaw-shorts\` | 15 masters dans `finals\` : 13 APPROVED, f02 MINOR FIX (écoute 1,2-6,2 s), f08 BLOCKED (écoute 9,6-14,8 s, « $100 »). Rien publié. Détail : skill `rawlaw-campagne-4`. |
| **LHM** (ClipLaunch) | `lhm-shorts\` | 19 clips v3 (`finals_lhm\lhm_01?3_master.mp4`), épisode 1 jugé « mauvais » par l'utilisateur le 4 nov. mais publication préparée quand même ; page non créée ; source Frame.io et deuxième vidéo attendues. |
| **OPB** (MasterClass) | `opb-shorts\` | 13 clips dans `publier_opb\`, `PUBLISH_OPB.md`, `SUIVI_OPB.csv` ; l'utilisateur publie lui-même. |
| **Juvon** (Clingman) | `juvon-shorts\` | terminée le 31 oct. sans soumission ; sert de référence de style (Pop). |

## 5. Skills

Globales, dans `C:\Users\Gigabyte\.claude\skills\` :
- **Créées dans cette session :** `choisir-motion` (5 nov., étendue le 8) ; `rawlaw-campagne-4` (8 nov.) ; 13 skills **`ig-*`** installées le 4 nov. depuis GitHub (« Insta Agents », licence MIT, Jake Schincariol) : `ig-audit`, `ig-caption` (linter `caption.py`, utilisé sur les légendes LHM), `ig-carousel`, `ig-comment`, `ig-dm`, `ig-human`, `ig-plan`, `ig-profile` (grille de 12 critères pour une bio), `ig-reel`, `ig-reply`, `ig-repurpose`, `ig-story`, `ig-viral`.
- **Étendue :** `clipping-playbook` (en-tête YAML corrigé le 8 nov. avec `description: >-`).
- **Sauvegardes :** `C:\Users\Gigabyte\.claude\skills-backups\2026-11-08\` (anciennes versions de `choisir-motion` et `clipping-playbook`).
- **Utilisées, pas créées ici :** `hyperframes`, `hyperframes-core`, `hyperframes-animation`, `hyperframes-keyframes`, `hyperframes-audio`, `anthropic-skills:skill-creator`, `yt-*`, `graphify`.
- `kids-sportswear-video-prompts` a été modifiée les 4, 5 et 6 nov. par **une autre session** (aucun message de celle-ci n'en parle) : ne pas l'attribuer à ce travail.

## 6. « Biographies », briefs et identités de pages

- **Briefs de campagne :** LHM (Notion → `lhm-shorts\BRIEF_LHM.md`, copie dans `LHM_PUBLICATION_episode_01\`), Raw Law (`rawlaw-shorts\BRIEF_RAWLAW.md`, copie dans la skill), Social Media Justice (`smj-shorts\BRIEF_SMJ.md`), OPB (`opb-shorts\BRIEF.md`).
- **Bios de pages :** LHM, dans `LHM_PUBLICATION_episode_01\PAGE_TIKTOK_INSTAGRAM.md` : identifiant proposé `@lethimmansplainclips`, nom « Let Him Mansplain Clips » (disponibilité non vérifiée), bio Instagram de 128 caractères, bio TikTok de 74, aucun lien en bio au départ (guide de chauffe), photo réelle ; trois prompts d'image dans `profil\PROMPTS_IMAGE.md`. Social Media Justice : `smj-shorts\packaging\PACKAGING_CHAINE.md` (bios Instagram 129/150, TikTok 64/80 et variante avec l'adresse dans le texte, description YouTube 443/1 000).
- **Bibles de chaîne (BIOVA, AURION) :** non travaillées dans cette session ; elles sont dans l'index mémoire (`biova_channel.md`, `aurion_channel.md`).

## 7. Dossiers

**Créés dans cette session :**
- `D:\clippingsystem\hyperframes-clipping\smj-shorts\` (`BRIEF_SMJ.md`, `packaging\PACKAGING_CHAINE.md`, `SUIVI_SMJ.csv`)
- `D:\clippingsystem\hyperframes-clipping\LHM_A_TRANSFERER\` (à envoyer par WeTransfer)
- `D:\clippingsystem\hyperframes-clipping\LHM_PUBLICATION_episode_01\` (4 nov. ; `SUIVI_PUBLICATION.csv` ajouté le 8)
- `D:\clippingsystem\hyperframes-clipping\lhm-recette_archive_2026-11-04\` (lecture seule, 143 fichiers, `MANIFEST.sha256`)
- `D:\clippingsystem\hyperframes-clipping\rawlaw-shorts\` (projet complet : `cartes\`, `clips\`, `finals\`, `preview\`, `review\`, `tools\`, `scripts_session\`, `PLAYBOOK_RAWLAW.md`, `BRIEF_RAWLAW.md`, `FICHES_RAWLAW.md`, `CLIP_PLAN_RAWLAW.md`, `PUBLICATION_RAWLAW.md`, `AUDIT_V2.md`, `AVIS_RAPPORT_CAMPAGNE_4.md`)
- `D:\clippingsystem\hyperframes-clipping\motion-library\` (`CATALOGUE_REFERENCES.md` R01-R37, `RAPPORT_2026-11-05.md`, `STYLE_REF1` à `STYLE_REF5.md`, `STYLE_MIXTE.md`, `README.md`, `evidence\refs\`)
- `D:\clippingsystem\docs\campaign_4\` (`PLAN_ANTI_FORMULE_2026-11-08.md`, `final_verification\` : 8 rapports + `README.md`)
- `D:\clippingsystem\docs\HANDOFF_SESSION_2026-11-10.md` (ce document)
- `D:\tools\hyperframes-0.8.141\` (copie locale de HyperFrames épinglé)
- `C:\Users\Gigabyte\.claude\skills-backups\2026-11-08\`

**Référencés, jamais déplacés :**
- `D:\clippingsystem\clipping-system\` (moteur Python d'origine, dépôt git, `.venv`, `clipper`) ; `D:\clippingsystem\AGENTS.md` ; `D:\clippingsystem\docs\CAMPAIGN_4_ANALYSIS_REPORT.md`
- `D:\clippingsystem\hyperframes-clipping\lhm-shorts\` (projet LHM, `assets\source\lhm_01.mp4` de 2,8 Go) et `lhm-shorts_sauvegarde_v2_2026-11-03\` (lecture seule)
- `opb-shorts\`, `juvon-shorts\`
- Sources : `C:\Users\Gigabyte\Downloads\0ba4165e-4a72-4bbf-9e8d-d59f51afbd37\` (Raw Law), `Downloads\Video by ner.oprime.mp4` et `Video by eightsenses.media.mp4` (Refs 4 et 5), fichier du Drive Social Media Justice en cours de téléchargement dans `Downloads`
- Mémoire : `C:\Users\Gigabyte\.claude\projects\C--Users-Gigabyte-Desktop-amezwear\memory\` (voir section 8) ; plans : `C:\Users\Gigabyte\.claude\plans\` (`modular-bubbling-boot.md`, `structured-swinging-widget.md`)
- Worktree de départ de la session : `C:\Users\Gigabyte\Desktop\amezwear\.claude\worktrees\automated-shorts-creation-system-cb45c1` (branche `claude/automated-shorts-creation-system-cb45c1`, deux dossiers non suivis `refs\` et `.playwright-mcp\` datant du 27 oct. ; rien commité)

## 8. Notes mémoire de cette session

`lhm_recipe_archive.md`, `clipping_campaign_lhm.md` (mise à jour), `publication_tags_vidiq.md`, `choisir_motion_skill.md`, `motion_library_research.md`, `never_boring_word_card.md`, `transitions_sons_bibliotheque.md`, `open_source_animations_first.md`, `style_mixte_ref1_ref2.md`, `refs_reserve_when_needed.md`, `clipping_campaign_rawlaw.md`, `handoff_rawlaw_campagne4.md`, `clipping_campaign_smj.md`, et la note de cette passation (`handoff_session_2026-11-10.md`).

## 9. En attente de l'utilisateur

**Social Media Justice :** vidéo en téléchargement ; accord pour télécharger `thumb-mw5bl1pq-8bgh0u.jpg` (avatar) ; choix de l'identifiant ; décision sur la divulgation de promotion payante ; création des comptes, adhésion à Reach et Whop, questions du Discord (section 9 du packaging) ; ne remplir le formulaire du site que s'il le concerne vraiment.

**Raw Law :** écoute de f02 (1,2-6,2 s) et de f08 (« $100 » à 10,83, 13,13 et 13,99 s) ; décision sur les gros mots affichés dans 8 clips (a14m 30,13 s, f02 7,99, f03 27,47, f04 7,22 / 11,40 / 15,22, f07 11,95, f08 23,21, f12 13,05 / 31,69, f15 8,29) ; noms COACH K / GRANT / CHRISTIAN dans les bulles de f06 ; ligne d'attribution CC BY 4.0 (Noto) pour f04, f06, f08, f09, f10, f11, f15 ; accord pour générer les miniatures ; note du lot anti-formule ; confirmation que seul a14m représente le moment a14.

**LHM :** envoi de `LHM_A_TRANSFERER` par WeTransfer ; création et chauffe de la page ; source Frame.io et deuxième épisode ; écoute des cinq légendes corrigées par le modèle (01m, 01l, 01f, 01g, 01q) ; faah sur 01d ; durée des clips les plus longs (jusqu'à 56,5 s). Les trois graphiques de chiffres de LHM (01f, 01g, 01i) sont gardés : l'utilisateur l'a dit le 3 nov.

**Rien n'a été publié, soumis ou commité** dans aucune campagne.

## 10. Pièges et faits techniques

- HyperFrames épinglé en **0.8.141** (ne pas mettre à jour) ; outils `hyperframes-clipping` sur le Python global 3.9 (`python -X utf8`), `clipping-system` sur son propre `.venv` 3.12.
- Raw Law : cartes YAML → `render_style.sh` / `render_rows.sh` ; `render_style.sh <id> page` **ne relit pas la carte** (il lit `clips\<id>\state.json`) ; ne jamais éditer à la main `clips\<id>\index.html` (régénéré).
- Une coupe de caméra de la source à moins de 0,15 s d'une coupe du montage produit des images parasites : clé `coupes` dans la carte, correctifs dans `framing_rl.py` et `montage_rl.py`.
- Les animations de transition ne doivent pas écraser `transform` ni `animation` (utiliser `translate`).
- Chemins : plusieurs scripts citent encore `D:\hyperframes-clipping`, qui n'existe plus ; tout est sous `D:\clippingsystem\hyperframes-clipping\`.
- Le dossier `lhm-shorts` n'est pas un dépôt git ; les anciennes versions v1 et v2 sont conservées ; les nouvelles versions prennent une nouvelle clé (`<id>3`).
- Un clip se rend avec `render_lhm.sh` (LHM) ou `render_style.sh` (Raw Law) ; lancer les rendus longs avec `nohup … &` et `disown`.
- Contrôle d'un hashtag ou d'un identifiant : un compte supprimé ou banni peut garder son identifiant ; « libre » n'est donc qu'une lecture des pages publiques.
- Le Drive Social Media Justice est un téléchargement de 816 Mo et plus ; ne pas le copier ni le déplacer.
