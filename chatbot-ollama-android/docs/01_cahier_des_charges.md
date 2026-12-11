# Cahier des charges — OllamaChat

| | |
|---|---|
| **Projet** | Application Android de chatbot connectée à l'API Ollama |
| **Matière** | Développement Android |
| **Technologies imposées** | Java + XML (système de vues, pas de Compose) — Android Studio |
| **Version du document** | 1.1 — 20 novembre 2026 (ajout de l'authentification : bienvenue, inscription, connexion) |
| **Statut** | À valider avant la conception des maquettes |

> « OllamaChat » et le package `com.example.ollamachat` sont des noms **provisoires** : change-les ici avant la conception si tu veux.

---

## 1. Contexte et objectif

Dans le cadre de la matière *Développement Android*, il s'agit de réaliser une application mobile **native** qui permet de discuter avec un modèle de langage (LLM) exécuté par **Ollama** sur un PC (ou un serveur du réseau local), via son **API HTTP**.

**Objectifs pédagogiques** : maîtriser les layouts XML (ConstraintLayout, RecyclerView, Material Components), l'architecture MVVM (ViewModel + LiveData), la persistance locale (Room), l'authentification (formulaires, validation, hachage de mot de passe, session), les appels réseau (Retrofit / OkHttp) avec lecture d'un **flux** (streaming), et la gestion des threads.

**Objectif produit** : une application de chat claire et fluide, qui affiche la réponse du modèle **au fur et à mesure** de sa génération, conserve l'historique des conversations, et permet de choisir le modèle et ses réglages. L'accès se fait par un **compte** (page de bienvenue, inscription, connexion) : chaque utilisateur ne voit que ses propres conversations.

## 2. Périmètre

**Dans le périmètre**
- Authentification locale : page de bienvenue, inscription, connexion, déconnexion ; conversations séparées par compte.
- Chat texte avec un modèle Ollama (réponse en streaming).
- Configuration du serveur, choix du modèle, réglages (température, prompt système, thème).
- Historique local des conversations (création, consultation, suppression).
- Mode clair / sombre.

**Hors périmètre (version 1.0)**
- Comptes en ligne (serveur d'authentification, Firebase…), synchronisation cloud, vérification de l'adresse e-mail, récupération du mot de passe par e-mail, publication sur le Play Store.
- Envoi d'images / fichiers (le modèle `qwen3.5` est multimodal, mais ce n'est pas exigé).
- Appels d'outils (*tool calling*), RAG, voix (micro / synthèse vocale).
- Téléchargement ou suppression de modèles depuis l'application (`ollama pull` reste manuel sur le PC).

## 3. Environnement constaté (vérifié le 20/11/2026)

| Élément | Constat |
|---|---|
| Ollama | Installé, **v0.40.16**, serveur actif sur `localhost:11434` |
| Modèles installés | `qwen3.5:4b` (3,3 Go — capacités : completion, vision, tools, **thinking**) · `qwen2.5-coder:7b` (4,7 Go) |
| Android Studio | **Non détecté** aux emplacements par défaut → à installer ou à confirmer (SDK + émulateur Pixel, API 34 ou plus) |
| Conséquence technique | `qwen3.5:4b` est un modèle « réflexif » : il émet d'abord des jetons dans `message.thinking` avec `content` vide. L'application doit gérer ce champ (voir RF-27 et §7). Le paramètre `"think": false` a été testé : il désactive la réflexion sur `qwen3.5` et est sans effet (sans erreur) sur `qwen2.5-coder`. |
| Latence | Le premier chargement d'un modèle en mémoire peut prendre plusieurs secondes → timeouts réseau longs et indicateur de chargement obligatoires. |

## 4. Acteurs

- **Visiteur** — non connecté : ne voit que la page de bienvenue, l'inscription et la connexion.
- **Utilisateur** — connecté à un compte local ; utilise l'application sur émulateur ou téléphone et ne voit que ses propres conversations.
- **Serveur Ollama** — système externe, joint par HTTP (aucune authentification en local).

## 5. Besoins fonctionnels

Priorités MoSCoW : **M** = indispensable · **S** = important · **C** = si le temps le permet.

### 5.1 Connexion et modèles
| ID | Besoin | Prio |
|---|---|---|
| RF-01 | Saisir et modifier l'adresse du serveur Ollama (défaut : `http://10.0.2.2:11434`) | M |
| RF-02 | Tester le serveur (`GET /api/version`) et afficher le résultat (version ou erreur) | M |
| RF-03 | Récupérer la liste des modèles installés (`GET /api/tags`) | M |
| RF-04 | Choisir le modèle actif depuis un sélecteur (bottom sheet) | M |
| RF-26 | Clé API optionnelle (en-tête `Authorization: Bearer …`) pour un serveur protégé | C |

### 5.2 Chat
| ID | Besoin | Prio |
|---|---|---|
| RF-05 | Envoyer un message texte | M |
| RF-06 | Afficher la réponse **en streaming**, jeton par jeton | M |
| RF-07 | Bulles distinctes utilisateur / assistant, avec l'heure | M |
| RF-08 | Indicateur « l'assistant écrit… » (trois points) avant le premier jeton | M |
| RF-09 | Bouton **Arrêter** pendant la génération ; le texte partiel est conservé | S |
| RF-10 | Le contexte est conservé : l'historique de la conversation est renvoyé à chaque requête (l'API est sans état) | M |
| RF-11 | Copier un message (appui long) | S |
| RF-12 | Rendu Markdown des réponses (gras, listes, blocs de code) | S |
| RF-13 | Régénérer la dernière réponse | C |
| RF-14 | Suggestions de démarrage (chips) sur l'écran vide | C |
| RF-27 | Modèles réflexifs : option « Afficher la réflexion » (désactivée par défaut → l'application envoie `think:false`) | C |

### 5.3 Historique
| ID | Besoin | Prio |
|---|---|---|
| RF-15 | Sauvegarde automatique locale de chaque message (Room) | M |
| RF-16 | Liste des conversations : titre automatique, aperçu, date | M |
| RF-17 | Rouvrir une conversation et la poursuivre | M |
| RF-18 | Créer une nouvelle conversation | M |
| RF-19 | Supprimer une conversation (avec confirmation) | M |
| RF-20 | Renommer une conversation | C |
| RF-21 | Rechercher dans l'historique | C |

### 5.4 Paramètres
| ID | Besoin | Prio |
|---|---|---|
| RF-22 | Régler la température (0,0 à 2,0) | S |
| RF-23 | Définir un prompt système | S |
| RF-24 | Thème : système / clair / sombre | S |
| RF-25 | Supprimer toutes mes conversations (celles du compte connecté) | S |

### 5.5 Authentification et compte

Les comptes sont **locaux** : stockés sur l'appareil avec Room, sans serveur à installer, utilisables hors ligne. Un compte n'existe que sur l'appareil (ou l'émulateur) où il a été créé. L'accès aux comptes est isolé derrière une interface (`AuthRepository`) pour pouvoir passer à Firebase Authentication si la matière l'exige (voir `02_conception.md`, §5 bis).

| ID | Besoin | Prio |
|---|---|---|
| RF-28 | **Page de bienvenue** : présentation de l'application et deux actions, « Créer un compte » et « Se connecter » | M |
| RF-29 | **Inscription** : nom affiché, e-mail, mot de passe, confirmation ; validation avec messages sous les champs ; refus si l'e-mail existe déjà | M |
| RF-30 | **Connexion** : e-mail + mot de passe ; message d'erreur unique « E-mail ou mot de passe incorrect. » | M |
| RF-31 | **Session persistante** : l'utilisateur reste connecté après fermeture de l'application et ne repasse pas par la page de bienvenue | M |
| RF-32 | **Déconnexion** depuis les paramètres, retour à la page de bienvenue | M |
| RF-33 | **Isolation des données** : un compte ne voit jamais les conversations d'un autre compte | M |
| RF-34 | Le mot de passe n'est **jamais stocké en clair** (sel aléatoire + hachage) | M |
| RF-35 | Afficher / masquer le mot de passe (icône œil) | S |
| RF-36 | Modifier le nom affiché et le mot de passe | C |
| RF-37 | Supprimer mon compte (et toutes ses conversations) | C |
| RF-38 | Mot de passe oublié par e-mail — **uniquement si** le choix technique passe par Firebase | C |

**Règles de validation**
- Nom affiché : 2 à 40 caractères.
- E-mail : format valide, unique (insensible à la casse).
- Mot de passe : 8 caractères minimum, avec au moins une lettre et un chiffre.
- Confirmation : identique au mot de passe.

## 6. Besoins non fonctionnels

| ID | Catégorie | Exigence |
|---|---|---|
| RNF-01 | Performance | Aucun appel réseau ni accès base sur le thread principal. Premier jeton affiché en moins de 2 s quand le modèle est déjà chargé ; chargement à froid signalé à l'utilisateur. |
| RNF-02 | Compatibilité | `minSdk 26` (Android 8.0, requis pour le hachage PBKDF2-HMAC-SHA256) ; `targetSdk` = valeur proposée par Android Studio. Portrait uniquement. |
| RNF-03 | Ergonomie | Material Design 3 ; zones tactiles ≥ 48 dp ; contraste texte/fond ≥ 4,5:1 ; mode sombre soigné. |
| RNF-04 | Robustesse | Pas de plantage sur : serveur éteint, modèle absent, timeout, perte de réseau, rotation d'écran. Messages d'erreur clairs et actionnables (bouton Réessayer). |
| RNF-05 | Confidentialité | Données stockées uniquement sur l'appareil ; aucune télémétrie. HTTP en clair toléré (réseau local de développement) — limite à documenter dans le rapport. |
| RNF-06 | Maintenabilité | Architecture MVVM, packages par fonctionnalité, **aucun texte en dur** (tout dans `strings.xml`), couleurs et dimensions en ressources. |
| RNF-07 | Accessibilité | `contentDescription` sur toutes les icônes ; textes en `sp` ; navigation possible avec TalkBack. |
| RNF-08 | Langue | Interface en français (`values/strings.xml`), prête pour l'anglais (`values-en/`). |
| RNF-09 | Sécurité des comptes | Mots de passe hachés (PBKDF2 + sel aléatoire) ; message de connexion identique pour « e-mail inconnu » et « mauvais mot de passe » ; aucun mot de passe dans les logs ; comparaison des hachages en temps constant. |

## 7. Interface avec l'API Ollama

Base : `http://<hôte>:11434` — les trois points d'accès utilisés :

| Méthode | Chemin | Usage |
|---|---|---|
| GET | `/api/version` | Test de connexion → `{"version":"0.40.16"}` |
| GET | `/api/tags` | Liste des modèles → `{"models":[{"name","size","details":{"parameter_size","quantization_level"},"capabilities":[…]}]}` |
| POST | `/api/chat` | Chat, réponse en **NDJSON** (une ligne JSON par fragment) |

**Requête de chat**
```json
{
  "model": "qwen3.5:4b",
  "messages": [
    {"role": "system",    "content": "Tu es un assistant utile et concis."},
    {"role": "user",      "content": "Bonjour !"}
  ],
  "stream": true,
  "think": false,
  "options": {"temperature": 0.7}
}
```

**Réponse en streaming** (observée sur ce poste) — une ligne par fragment :
```json
{"model":"qwen3.5:4b","created_at":"…","message":{"role":"assistant","content":"Hello"},"done":false}
{"model":"qwen3.5:4b","created_at":"…","message":{"role":"assistant","content":"!"},"done":false}
…
{"model":"…","message":{"role":"assistant","content":""},"done":true,"done_reason":"stop","total_duration":…,"eval_count":…}
```
Avec la réflexion activée, les premières lignes contiennent `"content":""` et `"thinking":"…"`.

## 8. Écrans

| # | Écran | Rôle |
|---|---|---|
| S1 | **Configuration du serveur** (une seule fois, après la première connexion au compte) | URL, clé API optionnelle, test du serveur |
| S2 | **Chat** (écran principal) | Conversation, saisie, sélecteur de modèle ; variantes : écran vide, erreur |
| S3 | **Historique** | Liste des conversations, recherche, nouvelle conversation |
| S4 | **Paramètres** | Compte (déconnexion), serveur, modèle par défaut, température, prompt système, thème, données |
| S5 | **Sélecteur de modèle** (bottom sheet) | Liste des modèles, choix, actualisation |
| S6 | **Bienvenue** (écran de lancement des visiteurs) | Présentation + « Créer un compte » / « Se connecter » |
| S7 | **Connexion** | E-mail, mot de passe ; variante : erreur d'identifiants |
| S8 | **Inscription** | Nom, e-mail, mot de passe, confirmation ; variante : erreurs de validation |

*S6 à S8 ont été ajoutés après S1 à S5 : la numérotation existante est conservée pour ne pas casser les maquettes déjà générées.*

Navigation : S6 → S8 (ou S7) → S1 (seulement si le serveur n'est pas encore configuré) → S2 ; S2 ↔ S3 ; S2 → S4 (→ déconnexion → S6) ; S2 → S5. Un utilisateur déjà connecté arrive directement sur S1 ou S2. Détails dans `02_conception.md`.

## 9. Livrables

1. Ce cahier des charges + la conception (`docs/`).
2. Les maquettes Stitch (PNG + code exporté) dans `maquettes/`.
3. Les layouts XML et ressources (`res/`) convertis depuis les maquettes.
4. Le code Java et le projet Android Studio complet.
5. Un APK de démonstration (`app-debug.apk`).

## 10. Planning par jalons

| Jalon | Contenu | Livrable |
|---|---|---|
| J0 | Cadrage | Ce document |
| J1 | Conception + choix du thème | `02_conception.md`, thème figé |
| J2 | Maquettes Stitch (S1 à S8, clair + sombre) | `maquettes/` |
| J3 | Conversion en XML avec données factices | `res/layout/*.xml`, `drawable`, `values` |
| J4 | Couche données : Room (comptes, conversations, messages), authentification locale, DTO, Retrofit | Classes Java, tests manuels |
| J5 | Intégration : ViewModel, streaming, historique | Application fonctionnelle |
| J6 | Tests, finitions, accessibilité | Fiche de recette remplie |
| J7 | Rendu | APK + rapport |

*Les dates restent à fixer selon la date de rendu de la matière.*

## 11. Recette (scénarios de test)

| ID | Scénario | Résultat attendu |
|---|---|---|
| T-01 | Premier lancement (aucun compte) | Page de bienvenue S6 ; après connexion au compte, écran S1 avec URL par défaut préremplie |
| T-02 | Test du serveur, serveur actif | « Serveur joignable · Ollama 0.40.16 · 2 modèles » |
| T-03 | Test du serveur, serveur éteint ou URL fausse | Message d'erreur clair + Réessayer, aucun plantage |
| T-04 | Envoi d'un message | Points « écrit… » puis texte qui apparaît progressivement |
| T-05 | Modèle réflexif (`qwen3.5:4b`) | Pas de bulle vide prolongée ; réponse lisible |
| T-06 | Bouton Arrêter en cours de génération | Génération stoppée, texte partiel conservé |
| T-07 | Rotation / mise en arrière-plan en pleine génération | Aucune perte ni doublon de message |
| T-08 | Fermer puis rouvrir l'application | Conversations restaurées |
| T-09 | Supprimer une conversation | Confirmation, puis disparition de la liste |
| T-10 | Mode sombre | Tous les écrans lisibles, pas de texte noir sur fond sombre |
| T-11 | Mode avion | Erreur réseau explicite ; historique toujours consultable |
| T-12 | Changer de modèle en cours de conversation | Le message suivant utilise le nouveau modèle |
| T-13 | Appui long sur une bulle | Message copié dans le presse-papiers |
| T-14 | Inscription valide | Compte créé, utilisateur connecté, redirigé vers S1 (ou S2 si le serveur est déjà configuré) |
| T-15 | Inscription avec un e-mail déjà utilisé | Erreur sous le champ e-mail, aucun doublon en base |
| T-16 | Inscription : mot de passe trop court, sans chiffre, ou confirmation différente | Message d'erreur sous le champ concerné |
| T-17 | Connexion correcte | Accès à l'application |
| T-18 | Connexion avec mauvais mot de passe, puis avec e-mail inconnu | Même message dans les deux cas : « E-mail ou mot de passe incorrect. » |
| T-19 | Fermer puis rouvrir l'application en étant connecté | Arrivée directement dans l'application, sans page de bienvenue |
| T-20 | Déconnexion | Retour à S6 ; le bouton Retour ne ramène pas dans l'application |
| T-21 | Deux comptes sur le même appareil | Chacun ne voit que ses propres conversations |
| T-22 | Inspection de la base (App Inspection d'Android Studio) | Aucun mot de passe en clair : seulement `passwordHash` et `salt` |

## 12. Risques

| Risque | Impact | Parade |
|---|---|---|
| Android Studio / SDK non installés | Blocage total du développement | Installer en priorité (J1) ; créer un AVD Pixel |
| Le téléphone ne joint pas le PC (pare-feu, `OLLAMA_HOST`) | Pas de test sur appareil réel | Émulateur (`10.0.2.2`) ou `adb reverse tcp:11434 tcp:11434` (voir conception §9) |
| Latence du modèle sur CPU / GPU modeste | Application perçue comme figée | Streaming + indicateur + timeout de lecture à 120 s |
| Modèle réflexif → bulle vide | Mauvaise expérience | `think:false` par défaut + gestion du champ `thinking` |
| HTTP en clair refusé par Android | Erreur `CLEARTEXT not permitted` | `usesCleartextTraffic="true"` (usage développement) |
| Maquettes Stitch trop « web » pour être converties en XML | Retard à J3 | Règles « XML-friendly » imposées dans les prompts (`03_prompts_stitch.md`) |
| Comptes locaux : perdus si l'application est désinstallée, aucune récupération de mot de passe | Utilisateur bloqué | Assumé en v1 et documenté dans le rapport ; bascule possible vers Firebase via `AuthRepository` |
| Sécurité limitée d'un compte local (pas de limite d'essais, base lisible sur un appareil rooté) | Faux sentiment de sécurité si présenté comme robuste | Hachage + sel ; présenter honnêtement les limites ; blocage 30 s après 5 échecs en option |

## 13. Glossaire

- **Ollama** : logiciel qui exécute des LLM en local et les expose par une API HTTP.
- **LLM** : grand modèle de langage.
- **Streaming / NDJSON** : réponse envoyée en continu, un objet JSON par ligne.
- **Jeton (token)** : fragment de texte produit par le modèle.
- **MVVM** : Model-View-ViewModel, séparation entre interface, logique d'écran et données.
- **Room** : bibliothèque Android d'accès à SQLite.
- **Stitch** : outil Google de génération de maquettes d'interface à partir d'un prompt.
- **Hachage (PBKDF2) / sel** : transformation à sens unique du mot de passe ; le sel est une valeur aléatoire propre à chaque compte, qui fait que deux mots de passe identiques donnent des hachages différents.
- **Session** : mémorisation du compte connecté pour ne pas redemander le mot de passe à chaque ouverture.
