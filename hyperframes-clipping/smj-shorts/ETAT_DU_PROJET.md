# État du projet Social Media Justice (SMJ) — à lire en premier

Mis à jour le 12 nov. 2026. Ce fichier sert à reprendre sans repartir de zéro, dans une nouvelle session ou avec un autre modèle.

## 1. Le projet en une minute

- **Campagne** : Reach × Social Media Justice (cabinet d'avocats, litige MDL 3047 sur l'addiction des mineurs aux réseaux sociaux). Payée 2 $ / 1 000 vues par plateforme, seuil 5 000 vues, plafond 750 $ par vidéo. Détails : `BRIEF_SMJ.md`.
- **Source** : `C:\Users\Gigabyte\Downloads\Anthony Johnson Interview.mp4` (48,5 min, Mindful Podcast, AJ = Anthony Johnson).
- **But** : des Shorts 9:16 (TikTok, Reels, YouTube Shorts) qui portent clairement le message de l'addiction aux réseaux sociaux.
- **Dossier** : `D:\clippingsystem\hyperframes-clipping\smj-shorts\` ; moteur de rendu HyperFrames ; outils Python dans `tools/`.
- **Utilisateur** : parle français ; tout ce qui est publié est en anglais (US). L'utilisateur publie et soumet lui-même ; je ne publie, ne soumets et ne crée aucun compte.

## 2. Règles qui ne se discutent pas

| Règle | D'où |
|---|---|
| **Aucun contenu généré par IA** (image, voix, vidéo) : « one strike » = exclusion de toutes les campagnes Reach | brief, règle 15. L'utilisateur a proposé des images IA (« si besoin pour éviter la licence ») : je l'ai déconseillé, **décision toujours en attente** |
| Aucun logo d'aucune sorte | brief, règle 12 (les logos du micro dans la source restent une question ouverte) |
| `#SocialMediaJustice` dans chaque légende ; lien `https://socialmediajusticereview.com/` dans la bio | brief |
| Public jeune : pas de moquerie, pas de honte, pas d'automutilation, pas de « hate farming », pas d'appât | brief |
| Aucune promesse d'argent ni de résultat juridique ; seulement ce qui est dit dans le clip | brief + prudence |
| Soumettre le lien dans Content Rewards **dans les 30 minutes** après la publication | brief |
| Fichiers neufs seulement : ne jamais écraser un master, une carte ou un module existant ; garder une version avant toute refonte (`*_v1_note7.mp4`, `archive_*.py`) | utilisateur (« keep a version ») |
| Ordre des phases : plan → recherche → références → code ; bibliothèque et animations open source d'abord | utilisateur |
| Je ne donne pas de note : la note de l'utilisateur fait foi. Je ne peux pas écouter : je liste les points à écouter | utilisateur |
| Téléchargement : accord explicite fichier par fichier (nom, source, licence, taille) ; aucune installation sans accord | utilisateur + sécurité |

## 3. État des clips (12 nov. 2026)

| Clip | Sujet | Master à publier | Style | Note de l'utilisateur | Statut |
|---|---|---|---|---|---|
| 1 | « users » : drogue et logiciel | `finals/s01_master.mp4` | v6 (émojis Noto) | estimée 6,9 | **déjà publié** ; vérifier en ligne l'attribution Noto, `#SocialMediaJustice`, le lien |
| 2 | le bouton like | `finals/s02s2_master.mp4` | Style 2 | **9/10** (« il manque un peu de finition ») | prêt ; passe de finition possible |
| 3 | les documents internes de Facebook | `finals/s03s2_master.mp4` | Style 2 | **8,5/10** | prêt |
| 4 | les trois cadrans | `finals/s04v7_master.mp4` | Style 1 v7 | série v7 notée 6/10 | à améliorer avant de publier |
| 5 | « it's not your fault » (parents) | `finals/s05v7_master.mp4` | Style 1 v7 | 6/10 (série) | à améliorer |
| 6 | les filles d'AJ, 12 et 13 ans | `finals/s06v7_master.mp4` | Style 1 v7 | 6/10 (série) | à améliorer |
| 7 | un produit, pas la liberté d'expression | `finals/s07v8_master.mp4` (variante `s07v7`) | prototype v8 | pas noté | à noter |
| 8 | YouTube et Meta ont perdu au procès | `finals/s08s2_master.mp4` | Style 2 | scène « damages » refaite, pas de note chiffrée | prêt |
| 9 | « if you get the kids… » | `finals/s09s2_master.mp4` (v2, 9/10) tant que la v3 n'est pas notée ; v3 (son 2026) `finals/s09s3_master.mp4` ; v1 gardée `s09s2_v1_note7.mp4` | Style 2 | v1 = 7/10 ; **v2 = 9/10** (13 nov.) ; v3 : pas encore notée | note reçue ; seul le son devait changer (les « tambours » Kenney étaient datés). **Passe son faite le 13 nov. : `finals/s09s3_master.mp4`** (`sub_hit`, `word_plate`, `word_soft` remplacés par des sons CC0 de `assets/sfx_2026/`, image identique à la v2, −14,5 LUFS) ; **v3 attend l'écoute et la note** (comparatif ancien/nouveau : `review/ecoute_s09_son2026.m4a`) |
| 10 | faire de la pub sur Meta contre Meta | `finals/s10s2_master.mp4` (v1, 13 nov., Style 2 « Le Dossier » + sons 2026) ; **v2 `finals/s10s3_master.mp4`** (13 nov., à la demande « overall » : le fil du téléphone défile en boucle à « addictive » et dans le coin jusqu'à la fin, ouverture plus rapide, douze billets, manette agrandie, téléphone aussi à « digital » ; **le son est identique à la v1**, vérifié par différence nulle : le plan est plafonné à 9 sons, les tics et détails ne passent jamais) ; l'ancien `finals/s10v7_master.mp4` reste intact | Style 2 (v7 : 6/10 en série) | v1 = **8,5/10** (13 nov.) ; v2 : pas encore notée | v1 : **rendu le 13 nov., note reçue : prêt** ; **v2 attend l'écoute et la note** (planche v1/v2 : `review/v7_s10s3/comparaison_s10s2_s10s3.png` ; mêmes contrôles que la v1 : −14,4 LUFS, aucune image noire ni figée, 0,986). Comparatif v1 : `review/ecoute_s10_son2026.m4a`, `review/v7_s10s2/comparaison_s10v7_s10s2.png`). Contrôles : −14,4 LUFS, crête −2,9 dBFS, aucune image noire ni figée, sous-titres contre audio 0,986 (2 mots à écouter : « and » à 15,3 s et « also the » à 22,9 s, issus du montage, identique à la v7). Message d'addiction : une seule phrase (« most addictive », jauge rouge) : risque de rejet Reach à peser avant de publier |
| 11 (N1) | « parents » : une plateforme, un enfant, plus de trois heures par jour, « which is everyone » | `finals/s11s2_master.mp4` (13 nov. ; source 858,88 à 884,30 s, 17,1 s) | Style 2 (nouveau montage, carte `cartes/s11_s2.yaml`) | pas noté | **rendu le 13 nov., attend l'écoute et la note** (planche : `review/v11_s11s2/planche_s11s2.png`). Contrôles : −14,6 LUFS, crête −2,5 dBFS, aucune image noire ni figée, rythme sans échec ; sous-titres contre audio 0,957 (sous le seuil de 0,97, surtout parce que « 5 » et « 17 » sont écrits en chiffres et entendus « five » et « seventeen » ; à écouter : « used » entendu « use » à 2,4 s). Passage choisi sans « sign up by 25 » ni dommages : aucune promesse d'argent ni de résultat ; plateformes citées en texte simple, sans logo ; pas de note de fin (une fin sur quatre est muette) |
| 12 (A) | « conçu pour rendre accro » : récompense variable, likes, notifications, flux, dopamine, avant 15 ans | `finals/s12s2_master.mp4` (13 nov. ; source 438,26 à 481,16 s, 36 s) | Style 2 (nouveau montage, carte `cartes/s12_s2.yaml` ; reprend le cœur du clip 7 avec une accroche plus forte que « first amendment ») | **7/10** (13 nov.) | **rendu le 13 nov., note reçue : à améliorer** (audit et plan : `style2_premium_storytelling/AUDIT_S12_STYLE2.md` ; **version 2 rendue le 13 nov. : `finals/s12s3_master.mp4`**, même montage et même son, objets agrandis, le téléphone traverse deux scènes, grand cœur, règle graduée des 15 ans ; mêmes contrôles que la v1 : −14,6 LUFS, aucune image noire ni figée, rythme dans la cible, 0,993 ; **attend l'écoute et la note** ; planche v1/v2 : `review/v7_s12s3/comparaison_s12s2_s12s3.png`) ; planche v1 : `review/v12_s12s2/planche_s12s2.png`. Contrôles : −14,6 LUFS, crête −2,8 dBFS, aucune image noire ni figée, rythme dans la cible (126,7 événements/min), sous-titres contre audio 0,993 (1 mot à écouter : « where » entendu « whether » à 12,3 s), visage plein environ 40 % de la durée. À regarder : trois scènes de table d'affilée (5,2 à 16,2 s) sans plan serré d'AJ ; le chat et le cadenas sont dessinés en formes simples ; à 10,6 s le nouvel AJ passe devant la bannière pendant la transition. Légende calme : « addictive » et « children » sont dans la même phrase |

Prochains candidats (choisis dans `style2_premium_storytelling/CLIP_SELECTION.md`) : le passage « parents » N1 (838–880 s) en Style 2 ; N2 rejeté, N3 exclu.

## 4. Packaging et publication

- **Dossier prêt à coller** : `D:\clippingsystem\hyperframes-clipping\SMJ_PUBLICATION\` (vidéos copiées et renommées `SMJ_NN_slug.mp4`, `PUBLICATION.md`, `PUBLICATION.csv`). Régénérer : `python -X utf8 tools/publish_smj.py` (ajouter `--no-copy` pour les textes seuls).
- **Tags YouTube** : uniquement des mots-clés **mesurés par vidIQ** (US, 12 nov. 2026, score « overall » ≥ 50 : social media addiction 65, phone addiction 65, mental health 68, dopamine 67, tiktok addiction 61, social media addiction in teens 60, facebook lawsuit 59…), plus « social media justice » et « anthony johnson » (non mesurés). Les mots exacts du litige (« social media lawsuit », « big tech lawsuit », « social media addiction lawsuit ») ont un volume quasi nul (score 15 à 26) : **ne pas les remettre en tags**. Les campagnes précédentes étaient notées 3/10 justement à cause de tags inventés sans volume.
- **Titres** : non notés par vidIQ (crédits : 3 restants, recharge le 1er déc. 2026 ; une note de titre coûte 5). À noter avec l'extension vidIQ avant publication si possible.
- **Légendes** : passées au linter `ig-caption` (tout PASS, « social media addiction » dans les 125 premiers caractères, 5 hashtags, `#SocialMediaJustice` en premier).
- **Chaîne** : identité, bios, réglages, questions aux organisateurs → `packaging/PACKAGING_CHAINE.md`. Identifiant conseillé `@socialmediajusticetalk`.
- **Suivi** : `SUIVI_SMJ.csv` (vide : l'utilisateur doit y noter le clip 1 publié).
- **Questions toujours ouvertes aux organisateurs** : promotion payante / #ad, logos déjà dans la source (micro), portée de « AI-generated », #SocialMediaJustice dans le titre YouTube, lien TikTok sur compte neuf.
- **Couvertures** : seulement pour les anciennes versions des clips 1 à 4 (`finals/s0N_couverture.png`) ; aucune pour les versions Style 2 (à faire si l'utilisateur le demande).

## 5. Les deux styles

- **Style 1 (v7, « Le point rouge »)** : AJ en plein cadre, sous-titres, un mot derrière la tête, point rouge comme personnage. Production rapide. Note : 6/10, « motion graphique pauvre ». Plans : `plans_v7_redesign/`.
- **Style 2 (« Le Dossier », Premium Storytelling)** : réservé aux meilleurs clips. Quatre mondes (Studio, Dossier, Écran, Réel), AJ détouré et réduit sur une table sombre, objets dessinés en code. Documents : `style2_premium_storytelling/` (AUDIT, REFERENCE_ANALYSIS, CREATIVE_DIRECTION, CLIP_SELECTION, PRODUCTION_SHEETS, SONNET_EXECUTION_GUIDE, QUALITY_CONTROL_GUIDE, FINAL_RECOMMENDATIONS, EXECUTION_LOG, AUDIT_S09_STYLE2).
- **Leçons Style 2** (audit du clip 9) : un objet fil rouge par clip qui revient au moins 3 fois ; objets reconnaissables avant les formes abstraites ; texte ≥ 56 px, objet principal ≥ 40 % de la largeur ; ≤ 25 % de vide ; varier la place d'AJ mais garder une seule teinte de table ; « être flexible et varié » d'un clip à l'autre (demande répétée de l'utilisateur).

## 6. Comment produire un clip (pipeline)

```bash
export HYPERFRAMES_SKIP_SKILLS=1 PYTHONPATH="D:/clippingsystem/hyperframes-clipping/smj-shorts/tools;D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"
cd /d/clippingsystem/hyperframes-clipping/smj-shorts
python -X utf8 tools/style_rl.py cartes/<carte>.yaml base          # montage de base
/d/clippingsystem/clipping-system/.venv/Scripts/python.exe tools/matte_rl.py <clipid>   # détourage (PYTHONPATH="")
bash tools/render_smj_v7.sh <carte> snap 1.0,2.5,...                # images fixes pour vérifier
bash tools/render_smj_v7.sh <carte> page                            # rendu final -> finals/<clipid>_master.mp4 + preview/
python -X utf8 scripts_session/controles_master.py <clipid>         # rythme, noir, figé, volume
python -X utf8 scripts_session/verifier_transcription.py <carte>    # Whisper contre sous-titres
python -X utf8 scripts_session/comparer_clip_v7.py <ancien> <nouveau> "t1,t2,..."   # planche avant/après
```

- **Passe son 2026** (13 nov.) : `bash tools/render_smj_son2026.sh s09_s2_son2026` refait seulement la composition, le rendu et le niveau avec les recettes de `tools/signal_smj_v7_son2026.py` (sons de `assets/sfx_2026/`, licences dans son `LICENSES.md`), sans modifier aucun module existant. Il faut un dossier `clips/<clip>` copié du clip d'origine **sans** `assets/sfx/lhm2_*` ni `_levels.json` (le cache de sons traités garderait les anciens). Pour réutiliser sur un autre clip : copier sa carte avec un nouvel id, copier son dossier de la même façon, lancer le script.
- **Cartes** : `cartes/<clip>_<style>.yaml` (lignes de texte, fenêtres de détourage `fx: {type: derriere, mot, etendre}`) et `.md` (carte mot à mot).
- **Histoires Style 2** : `tools/s2_stories.py` (clip 3), `s2_stories_b.py` (8), `s2_stories_c.py` (2), `s2_stories_d.py` (9 v2), `s2_stories_i.py` (clip 12 v2 après l'audit à 7/10 : carte `s12_s3`, dossier `clips/s12s3`, importe les pièces de `s2_stories_h.py`), `s2_stories_h.py` (clip 12 v1 ; fil rouge : le point rouge de notification ; cartes à cœurs, flux et chat, bannière, enfant et anneau, frise des 15 ans et cadenas ; carte `s12_s2`, dossier `clips/s12s2`, rendu `render_smj_son2026_s10b.sh s12_s2` ; table `#221F36`), `s2_stories_g.py` (clip 11 = N1 « parents » ; fil rouge : l'horloge ; silhouettes d'enfant, frise des âges ; carte `s11_s2`, dossier `clips/s11s2`, rendu `render_smj_son2026_s10b.sh s11_s2` ; table `#1B2830`), `s2_stories_f.py` (10 v2, importe les pièces de `s2_stories_e.py` ; carte `s10_s3`, dossier `clips/s10s3`, script `render_smj_son2026_s10b.sh`), `s2_stories_e.py` (10 v1 ; fil rouge : le téléphone et sa carte publicitaire ; billets, manette, jauges ; table `#14171B`, plus sombre que celle du clip 9, pour masquer le trou de découpe de l'hôte devant son micro) ; kits : `s2_kit.py` (table, page, AJ réduit), `s2_ecran.py` (téléphone, cœur, balance…), `s2_formes.py` (silhouettes enfant/adulte, bocal, étiquette, machine à sous). Elles sont importées en bas de `tools/v7_stories.py` (seule modification permise de ce fichier : ajouter une ligne `import`).
- **Pièges connus** : le plan de sons de `signal_smj_v7.py` est plafonné à 9 sons (`MAX_SOUNDS = 9`) et choisit par priorité (scène, mot, puis tic et détail) : dans un clip Style 2 les accents de mots remplissent déjà les 9 places, donc changer les recettes `tick_*` ou `tic` n'a aucun effet audible (le contrôle : différence nulle entre deux masters) ; une `@keyframes` dont une étape dépasse 100 % est ignorée et le téléphone dérive vers l'origine (la dernière étape de `phone_layer` doit tomber à la fin du calque) ; la première scène d'un clip commence à la coupe de caméra du bloc, pas au premier mot de la ligne (lire `windows_of`) ; pas de `var()` dans `@keyframes` ; les animations CSS ne se rejouent que sur des éléments HTML (pas SVG) ; keyframes uniques par instance ; un keyframe défini seulement dans un module v7 doit être redéclaré ; table trop proche du noir = alerte « images noires » (rester ≥ `#1D2229`) ; trous du détourage visibles sur fond clair (garder AJ détouré sur table sombre) ; vérifier la bonne occurrence d'un mot répété (`nth`) ; en Bash, ne pas faire de remplacements Python contenant `\n` dans des f-strings (utiliser l'outil Edit).

## 7. En attente de l'utilisateur

1. ~~Note du clip 9 v2~~ : 9/10 reçue le 13 nov. ; reste la passe son (nouveaux hits depuis Openverse, CC0 seulement, après accord fichier par fichier).
2. Images générées par IA : oui ou non (je déconseille : règle 15).
3. Skill `real-sfx` (Clipwing) : **installé le 13 nov.** dans `C:\Users\Gigabyte\.claude\skills\real-sfx` (dépôt `Clipwing/skills`, commit `edbefcbc`, scripts MIT ; relu : aucun appel réseau hors installations optionnelles qui exigent `--yes`, serveur d'écoute local sur 127.0.0.1 par défaut). Il se charge au prochain démarrage de Claude Code. **Aucune bibliothèque de sons configurée** : il lui faut des enregistrements réels (Freesound CC0, etc.) ; ses 78 « UI cues » (uisfx, CC0) sont synthétisés, pas enregistrés. Openverse bloquait cette machine le 13 nov. (429, défi Cloudflare) : réessayer plus tard.
4. Suite : passe de finition du clip 2 (N1 « parents » = clip 11 fait le 13 nov., attend la note), ou refonte des clips 4 à 7 en Style 2 (clip 10 fait le 13 nov. : 8,5/10). La note du clip 9 v3 (nouveau son, `finals/s09s3_master.mp4`) est toujours attendue (un message « 10 » du 13 nov. n'était finalement pas une note : correction faite).
5. Publication : choix de l'ordre, réponses des organisateurs, ligne du clip 1 dans `SUIVI_SMJ.csv`.

## 8. Ordre de lecture pour reprendre

1. Ce fichier. 2. `BRIEF_SMJ.md`. 3. `style2_premium_storytelling/EXECUTION_LOG.md` (ce qui a été construit, clip par clip). 4. `style2_premium_storytelling/AUDIT_S09_STYLE2.md` (règles de qualité les plus récentes). 5. `SMJ_PUBLICATION/PUBLICATION.md` pour publier.
