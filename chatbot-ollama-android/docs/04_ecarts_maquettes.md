# Conversion des maquettes Stitch en XML — écarts et limites

Reçu le 21/11/2026 : 12 archives Stitch (écrans en **mode clair uniquement**), thème **B — Clean Mint**, police **Plus Jakarta Sans**.
Sources conservées : `maquettes/*.png` + `*.html` (copies nommées) et `maquettes/_brut/zip_NN/` (extraction d'origine, intacte).

## 1. Correspondance maquette → fichiers XML

| Maquette | Écran | Layouts produits |
|---|---|---|
| `S6_bienvenue_clair` | S6 Bienvenue | `activity_welcome.xml` |
| `S7_connexion_clair` + `S7b_connexion_erreur_clair` | S7 Connexion (+ erreur) | `activity_sign_in.xml` (bandeau d'erreur `ll_error_banner`, masqué par défaut) |
| `S8_inscription_clair` | S8 Inscription | `activity_sign_up.xml` (erreurs via `TextInputLayout.setError`) |
| `S1_config_serveur_clair` | S1 Configuration du serveur | `activity_server_setup.xml` |
| `S2_chat_clair` | S2 Chat | `activity_chat.xml`, `item_message_user.xml`, `item_message_assistant.xml`, `item_message_typing.xml`, `item_date_separator.xml`, `view_code_block.xml` |
| `S2b_chat_vide_clair` | S2b Chat vide | `layout_empty_chat.xml` (inclus dans `activity_chat.xml`) |
| `S2c_chat_erreur_clair` | S2c Chat erreur | `item_message_error.xml` |
| `S3_historique_clair` + `S3b_historique_vide_clair` | S3 Historique (+ vide) | `activity_history.xml`, `item_conversation.xml` |
| `S4_parametres_clair` | S4 Paramètres | `activity_settings.xml` |
| `S5_selecteur_modele_clair` | S5 Sélecteur de modèle | `bottom_sheet_model_picker.xml`, `item_model.xml` |

Ressources partagées : `values/` (colors, dimens, strings, styles, themes, bools), `values-night/` (colors, bools), 37 icônes `ic_*.xml`, 25 formes et fonds (`bg_*.xml`, `divider_list.xml`), 5 sélecteurs dans `color/`, `animator/dot_pulse.xml`, 3 menus.

## 2. Ce que j'ai retiré des maquettes (et pourquoi)

| Élément Stitch | Où | Décision |
|---|---|---|
| Barre de navigation du bas « Chat · Modèles · Prompts · Historique » | S2, S2b, S2c, S3, S3b | **Retirée** : les écrans Modèles et Prompts n'existent pas. L'historique s'ouvre par l'icône de l'en-tête, le modèle par la puce. |
| En-tête du chat + zone de saisie visibles derrière l'historique | S3, S3b | **Artefact Stitch** (deux écrans superposés) : S3 est implémenté comme demandé, avec sa propre barre. |
| Filtres « Tous (5) · Android · Java & Kotlin · Cuisine » | S3 | **Retirés** : le modèle de données n'a pas de catégories. |
| Badge « Chiffrement de bout en bout » | S7, S8 | **Retiré : affirmation fausse.** L'application ne chiffre rien de bout en bout (comptes locaux, HTTP vers Ollama). Ne pas l'afficher. |
| Liens « Oublié ? » / « Mot de passe oublié ? » | S7, S7b | **Retirés** : pas de récupération de mot de passe avec des comptes locaux (RF-38, uniquement avec Firebase). |
| Pastilles « Espace Personnel », « Ollama Local Node », « NOUVEAU COMPTE » (avec glyphe « RK ») et icône feuille | S7, S8 | **Retirées** : décoratives, sans fonction ; la dernière contenait une icône invalide (`spark`) qui s'affiche mal. |
| Doubles coches « lu » sous les messages | S2 | **Retirées** : Ollama n'a pas d'accusé de lecture, la coche mentirait. |
| Avatar du compte dans l'en-tête des paramètres | S4 | **Retiré** : doublon avec la section Compte (conservé dans l'en-tête du chat). |
| Flèche retour + anneau autour du logo | S1 | **Retirés** : S1 est une étape unique après la connexion ; revenir en arrière ramènerait à un écran déjà passé. |

## 3. Ce que j'ai modifié

| Sujet | Maquette Stitch | XML produit |
|---|---|---|
| Avatar de l'assistant | Rond vide ou icône « chevron » (bug d'icône) | Étincelle, comme dans la spécification |
| Titre du chat | « Chat Session » (S2, S2c, S3) / « OllamaChat » (S2b) | « OllamaChat » ; le code peut y mettre le titre de la conversation (`tv_title`) |
| Champs de saisie | Rectangles arrondis gris (S1, S4), pilules blanches à ombre (S7, S8) | Une seule forme : pilule 26 dp, contour 1 dp (1,5 dp au focus), conforme à `DESIGN.md`. Hauteur 56 dp (défaut Material) |
| Marges latérales des écrans de compte | 40, 24 ou 20 dp selon l'écran | 24 dp partout |
| Couleur de la bulle assistant | `#F1F4F3` dans le HTML | `#E9F1EE` (valeur écrite dans `DESIGN.md`) |
| Bouton « Créer mon compte » | `#00644D` (plus foncé que les autres) | `#0A7F63` comme les autres boutons |
| Taille du texte des messages | 14 sp dans le HTML | 16 sp (`DESIGN.md` : « 16 px, interligne 24 px pour les messages ») |
| Lien vers l'inscription | « S'inscrire » (S7b) / « Créer un compte » (S7) | « Créer un compte » partout ; titre « Bon retour ! » conservé |
| Cartes des paramètres | Ombre douce | Contour 1 dp (`DESIGN.md` : « Cards : border 1px ») |
| Sélecteur Système / Clair / Sombre | Trois segments tous arrondis | Segments reliés (coins intérieurs droits : comportement de `MaterialButtonToggleGroup`) |
| Icônes de puces et de pied de page | `psychology` (idées), `terminal` (pied) | `star_border` et `code` (tracés simples, vérifiés visuellement) |
| Police | Plus Jakarta Sans (le rendu Stitch retombe en serif sur plusieurs captures : police non chargée) | **Police système en attendant** : voir `05_integration_android_studio.md` §5 |
| Couleurs sombres manquantes | Absentes de `DESIGN.md` : `container_low`, `tonal`, `tonal_soft`, `error_container` | **Dérivées** (marquées « dérivé » dans `values-night/colors.xml`), contraste ≥ 4,5:1 calculé |

## 4. Ajouts nécessaires absents des maquettes

- Bandeau d'erreur de connexion masqué par défaut, indicateurs de progression (connexion, inscription, test du serveur, liste des modèles), état d'erreur du test du serveur (`bg_status_error`).
- Bloc « réflexion du modèle » repliable (`ll_thinking`), pour RF-27.
- Bouton Envoyer ↔ Arrêter : `bg_send_button` / `bg_stop_button` et `ic_arrow_upward` / `ic_stop` (la maquette montrait l'état Arrêter dans la même capture que les trois points).
- Message « Aucune conversation trouvée » (résultat de recherche vide), présent dans le HTML de S3 mais pas dans la capture.

## 5. Maquettes manquantes dans l'export Stitch

- **Tous les modes sombres** (les 12 captures sont en mode clair). Le XML sombre vient de `DESIGN.md` + valeurs dérivées ; il n'a jamais été vu.
- **S8b** (inscription avec erreurs) et **S2d** (réponse en cours de génération avec texte partiel). Sans impact : les erreurs de formulaire sont dessinées par Material, et le texte partiel utilise `item_message_assistant.xml`.

## 6. Ce qui est vérifié, ce qui ne l'est pas

**Vérifié (script statique)** : 96 fichiers XML bien formés · aucune référence cassée (`@color`, `@dimen`, `@string`, `@style`, `@drawable`, `@layout`, `@id`) · mêmes noms de couleurs en clair et en sombre · aucune apostrophe mal échappée dans `strings.xml` · aucun texte en dur dans les layouts · aucun identifiant en double · les 37 icônes affichées sur une planche (tracés corrects).

**Non vérifié** :
- **Jamais compilé** (Android Studio absent de cette machine) : le build peut révéler une erreur d'attribut Material que le script ne connaît pas (viser Material ≥ 1.12).
- **Jamais rendu** : aucune comparaison visuelle layout ↔ maquette. À faire dans l'éditeur *Design* d'Android Studio, écran par écran, avec les PNG de `maquettes/` à côté.
- Mode sombre : jamais vu (voir §5).
- Largeurs des bulles (85 % / 95 %), alignement des puces de suggestion (alignées à gauche dans leur groupe centré) : à juger à l'écran.
