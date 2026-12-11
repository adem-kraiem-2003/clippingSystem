# Comprendre le code d'OllamaChat

Guide pour **lire** et **expliquer** le code (version 2, outils de base d'Android). À lire avec les fichiers ouverts à côté. Les noms de méthodes sont donnés plutôt que des numéros de ligne, qui bougent.

## 1. L'application en une phrase

Un écran de chat où l'utilisateur écrit un message ; l'application l'envoie par le réseau à **Ollama** (un programme qui fait tourner une IA sur le PC) ; la réponse revient **morceau par morceau** et s'affiche en direct ; tout est sauvegardé dans une base **SQLite** sur le téléphone, séparée par compte.

## 2. Les 8 notions Android à connaître

| Notion | En clair | Où la voir dans le code |
|---|---|---|
| **Activity** | Un écran. Android l'ouvre, la met en pause, la détruit : `onCreate` (création), `onStart` (visible), `onStop` (plus visible). | `ui/*/…Activity.java` (7 écrans) |
| **Layout XML** | Le dessin de l'écran (boutons, textes). Le Java ne dessine rien : il le **remplit**. | `res/layout/*.xml` |
| **`findViewById`** | Retrouver, dans le Java, un élément du XML par son identifiant (`R.id.btn_send`). | Début de chaque `onCreate` |
| **Intent** | Un message pour ouvrir un autre écran : `startActivity(new Intent(this, SignInActivity.class))`. | `Navigation.java`, boutons de `WelcomeActivity` |
| **Thread + Handler** | Android **interdit** le réseau sur le fil principal (l'écran se figerait). Le travail long part dans un `Thread` ; le résultat revient sur l'écran par un `Handler`. | `util/AppExecutors.java` (10 lignes) |
| **SQLite** | Une petite base de données dans le téléphone. On écrit les tables en SQL. | `data/local/DatabaseHelper.java` |
| **SharedPreferences** | Un petit carnet clé→valeur pour les réglages (adresse du serveur, thème, session). | `SettingsStore.java`, `SessionManager.java` |
| **RecyclerView + Adapter** | Une longue liste qui ne crée que les lignes visibles. L'**Adapter** dit « ligne n° 5 = ce message », le **ViewHolder** garde les vues d'une ligne. | `MessageAdapter.java`, `ConversationAdapter.java` |

## 3. Le plan du projet : 3 couches

```
ui/        Les ÉCRANS         → affichent et réagissent aux clics
data/      Les SERVICES       → base de données, réseau, comptes, réglages
util/      Les OUTILS         → petites fonctions réutilisables (dates, erreurs, URL…)
```
**Règle d'or** : un écran ne parle jamais directement au réseau. Il appelle un service (`ChatService`, `LocalAuthRepository`, `ModelRepository`) qui fait le travail. C'est ce qui permet de changer la base ou le réseau sans toucher aux écrans.

## 4. Le parcours d'un utilisateur, fichier par fichier

### A. Au lancement
`WelcomeActivity.onCreate` demande à `SessionManager` « y a-t-il déjà quelqu'un de connecté ? ». Oui → `Navigation.openMain` ouvre le chat (ou l'écran de configuration du serveur la toute première fois). Non → elle affiche la page de bienvenue.

### B. Créer un compte
1. `SignUpActivity.submit` vérifie les 4 champs avec `Validators` (nom, e-mail, mot de passe, confirmation) et affiche les erreurs sous les champs.
2. Si tout est bon : `LocalAuthRepository.signUp` démarre un `Thread`.
3. Dans le thread : on cherche si l'e-mail existe déjà (`DatabaseHelper.findUserByEmail`), on **hache** le mot de passe (`PasswordHasher.hash`), on enregistre (`insertUser`), on mémorise la session (`SessionManager.saveUserId`).
4. Le résultat revient sur l'écran (`AppExecutors.postMain`) → `Navigation.openMain`.

> Le mot de passe n'est **jamais** stocké : seulement son *hachage* (`PasswordHasher` : sel aléatoire + PBKDF2, 120 000 tours). Pour se connecter, on re-calcule le hachage et on compare.

### C. Envoyer un message (le cœur du projet)
```
ChatActivity.send()                     lit le texte, appelle le service
   └─ ChatService.sendMessage()         [fil principal] « je suis occupé », puis démarre un Thread
        └─ dans le Thread :
           1. crée la conversation si c'est un nouveau chat (titre = début du message)
           2. écrit le message de l'utilisateur dans SQLite
           3. generate() :
                écrit une ligne « assistant » VIDE (statut STREAMING)
                OllamaClient.openChat()      envoie la requête POST /api/chat
                boucle : reader.readLine()   une ligne de JSON = un morceau de texte
                         StreamAccumulator.feed(ligne)   colle les morceaux
                         toutes les 120 ms : updateMessage() en base + prévient l'écran
                à la fin : statut COMPLETE (ou STOPPED / ERROR)
```
Et côté écran : `ChatService` appelle `ChatActivity.onMessagesChanged` → `refreshMessages()` **relit la base** → `MessageAdapter.setMessages()` → la bulle grandit à l'écran.

**Idée à retenir** : l'écran ne reçoit jamais le texte directement. Le service **écrit dans la base**, l'écran **relit la base**. Avantages : si l'écran est recréé, rien n'est perdu ; si l'application est fermée, le début de la réponse est déjà sauvegardé.

### D. Arrêter, réessayer
- **Arrêter** : `ChatService.cancel()` coupe la connexion ; le texte déjà reçu est gardé (statut `STOPPED`).
- **Échec** (serveur éteint…) : `ErrorMapper.classify` transforme l'exception en catégorie, `ErrorMessages` en phrase française ; la bulle rouge a un bouton **Réessayer** (`ChatService.retry`).

## 5. Pourquoi un `Listener` ?

Le service travaille dans un thread et ne connaît pas l'écran. `ChatService.Listener` est une « prise » : l'écran s'y branche dans `onStart` (`service.setListener(this)`) et se débranche dans `onStop`. Si l'écran n'est pas là, le service continue quand même et écrit dans la base.

## 6. Comment la liste de messages se dessine

`MessageAdapter` connaît **5 types de lignes** : séparateur de jour, bulle utilisateur, bulle assistant, bulle d'erreur, trois points « l'assistant écrit… ». `typeOf(message)` choisit le type selon le rôle et le statut. Dans une réponse, `MarkdownSplitter` sépare le texte et les blocs de code (```…```) : le texte va dans la bulle, chaque bloc de code a sa propre vue avec un bouton **Copier**.

## 6 bis. Les animations et le « bord à bord »

| Quoi | Comment | Où |
|---|---|---|
| **Écran sous la barre d'état** | Depuis Android 15, l'app est dessinée sous l'heure (en haut) et sous la barre de gestes (en bas). Android donne la taille de ces barres (les *insets*) ; on l'ajoute en marge intérieure (padding) à l'en-tête et à la zone de saisie, et le clavier est traité pareil. | `util/InsetsHelper.java`, appelé juste après `setContentView` dans chaque écran |
| **Accueil du chat en cascade** | L'icône grandit légèrement (92 % → 100 %), son halo s'élargit une fois, puis la salutation, la question et les 4 cartes montent l'une après l'autre (« fade-up », 50 ms d'écart). Uniquement `alpha` et `translationY` : rien n'est recalculé dans la mise en page. | `util/Motion.java` (`View.animate()`), `ChatActivity.playEmptyIntro` |
| **« Bonjour, prénom »** | Le prénom est colorié avec une `SpannableString` + `ForegroundColorSpan`. | `ChatActivity.bindUser`, `util/NameFormat.java` |
| **Nouvelle bulle** | L'adaptateur signale l'ajout avec `notifyItemRangeInserted` : la RecyclerView fait apparaître la ligne en fondu pendant que les autres remontent (son `ItemAnimator`). Ne pas animer soi-même les lignes d'une RecyclerView : elle les recycle et l'app plante. | `MessageAdapter.setMessages`, `ChatActivity.setupList` |
| **Appui sur un bouton** | L'élément s'enfonce à 97 % pendant l'appui : un `StateListAnimator` en XML, posé dans les styles des boutons et sur les cartes. | `res/animator/press_scale.xml`, `res/values/styles.xml` |
| **Passage d'un écran à l'autre** | Le nouvel écran arrive de la droite en apparaissant ; au retour il repart vers la droite. Déclaré une fois dans le thème (`android:windowAnimationStyle`). | `res/anim/activity_*.xml`, `res/values/themes.xml` |
| **Courbe d'animation** | Une seule courbe « ease-out » (part vite, se pose doucement) partout, en XML et en Java. | `res/interpolator/ease_out.xml`, `Motion.EASE_OUT` |

Si l'utilisateur désactive les animations dans les paramètres d'Android (accessibilité), Android les termine instantanément : rien à coder en plus.

## 7. Dans quel ordre lire les fichiers (≈ 1 heure)

1. `util/AppExecutors.java` — Thread + Handler (10 lignes).
2. `data/model/*.java` — les 4 classes de données (`User`, `Conversation`, `ChatMessage`, `ModelInfo`).
3. `data/local/DatabaseHelper.java` — les tables et les requêtes.
4. `ui/auth/WelcomeActivity.java` puis `SignUpActivity.java` — un écran complet, simple.
5. `data/auth/LocalAuthRepository.java` et `PasswordHasher.java` — un service avec Thread.
6. `data/remote/OllamaClient.java` et `StreamAccumulator.java` — parler à Ollama.
7. `data/repository/ChatService.java` — **le plus important** : lire `sendMessage` puis `generate`.
8. `ui/chat/ChatActivity.java` — comment l'écran se branche au service.
9. `ui/chat/MessageAdapter.java` — la liste.
10. Les `*Test.java` dans `app/src/test/` — chaque test montre un exemple concret de ce que fait une classe.

## 8. Exercices pour s'approprier le code

| Exercice | Où |
|---|---|
| Changer la couleur du bouton envoyer | `res/values/colors.xml` → `color_primary` |
| Envoyer 6 messages d'historique au lieu de 20 | `ChatService.MAX_CONTEXT_MESSAGES` |
| Rafraîchir la réponse plus souvent | `ChatService.FLUSH_INTERVAL_MS` (120 ms) |
| Changer le texte d'accueil du chat | `res/values/strings.xml` → `chat_empty_title` |
| Afficher dans Logcat chaque morceau reçu | `Log.d("TEST", line)` dans la boucle de `ChatService.generate` |
| Ajouter un réglage « taille du texte » | `SettingsStore` + `SettingsActivity` + `activity_settings.xml` |

## 9. Questions qu'un professeur peut poser

- **Pourquoi un `Thread` ?** Android interdit le réseau sur le fil principal (`NetworkOnMainThreadException`) et un calcul long figerait l'écran.
- **Pourquoi SQLite plutôt que SharedPreferences ?** Il y a beaucoup de messages, liés entre eux (compte → conversations → messages) : il faut des tables, des requêtes, des suppressions en cascade.
- **Pourquoi hacher le mot de passe avec un sel ?** Même si quelqu'un lit la base, il ne retrouve pas les mots de passe ; le sel empêche que deux mêmes mots de passe donnent le même hachage.
- **Pourquoi l'écran relit la base au lieu de recevoir le texte ?** Pour survivre à la rotation, à la fermeture de l'écran ou de l'application.
- **Qu'est-ce que `think:false` ?** `qwen3.5` « réfléchit » avant de répondre (champ `thinking`) ; on le désactive par défaut pour une réponse rapide et sans bulle vide.
- **Que veut dire `usesCleartextTraffic` ?** Autoriser `http://` (non chiffré) : nécessaire pour parler à Ollama sur le réseau local.
- **Pourquoi `minSdk 26` ?** `PBKDF2WithHmacSHA256` et `java.util.Base64` exigent Android 8.0.
