# Le code Java d'OllamaChat

Écrit le 21/11/2026 : 64 fichiers Java dans `app/src/main/java/com/example/ollamachat/` (≈ 4 800 lignes, commentaires inclus) + 10 classes de test dans `app/src/test/java/`. Il suit `02_conception.md` ; les écarts sont listés au §3.

> **Statut honnête** : le code n'a **jamais été compilé par Gradle/Android Studio** ni lancé sur un appareil. Ce qui a été vérifié, et comment : §4.

## 1. Carte du code

```
com.example.ollamachat
├── OllamaChatApp                 thème enregistré ; réponses « en cours » d'une session tuée → « interrompues »
├── util/                         AppExecutors · Event · Result · ResultCallback · ErrorMapper* · ErrorMessages
│                                 DateFormatter · TitleHelper* · UrlNormalizer* · MarkdownSplitter* · ModelFormat*
│                                 ThemeHelper · Navigation · SimpleTextWatcher · ClipboardHelper
├── data/auth/                    Validators* · PasswordHasher* · SessionManager · AuthRepository (interface)
│                                 LocalAuthRepository · AuthCallback · AuthError
├── data/local/                   AppDatabase · UserDao · ConversationDao · MessageDao · ConversationPreview
│   └── entity/                   UserEntity · ConversationEntity · MessageEntity
├── data/prefs/                   SettingsStore
├── data/remote/                  OllamaApi · ApiClient · ApiException · InvalidUrlException · StreamAccumulator*
│   └── dto/                      ChatRequest · ChatMessage · ChatOptions · ChatResponse · ModelInfo · ModelDetails
│                                 TagsResponse · VersionResponse
├── data/repository/              ChatRepository · ModelRepository · ChatContextBuilder*
└── ui/
    ├── auth/                     WelcomeActivity · SignInActivity · SignUpActivity · AuthViewModel
    ├── server/                   ServerSetupActivity · ServerSetupViewModel · ServerStatus
    ├── chat/                     ChatActivity · ChatViewModel · MessageAdapter · ModelPickerBottomSheet
    ├── history/                  HistoryActivity · HistoryViewModel · ConversationAdapter
    └── settings/                 SettingsActivity · SettingsViewModel
```
`*` = classe pure, sans dépendance Android, couverte par un test JUnit.

## 2. Comment ça marche

**Lancement.** `WelcomeActivity` est l'activité de lancement. Si une session est ouverte (`SessionManager`), elle redirige **avant** `setContentView` (pas de flash) vers S1 (serveur non configuré) ou S2. Sinon : S6 → S7 / S8.

**Inscription / connexion.** `AuthViewModel` valide les champs (`Validators`) → messages sous les champs via `TextInputLayout.setError`. `LocalAuthRepository` travaille sur un fil d'arrière-plan : sel aléatoire + PBKDF2-HMAC-SHA256 (120 000 itérations), comparaison en temps constant, un seul message « E-mail ou mot de passe incorrect. » (e-mail inconnu et mot de passe faux sont indiscernables, y compris par la durée du calcul). Le résultat revient sur le fil principal.

**Envoi d'un message** (`ChatRepository`).
1. Création de la conversation au **premier** message (titre = 40 premiers caractères) ; une conversation vide n'est jamais enregistrée.
2. Le message de l'utilisateur et une ligne « assistant » vide (statut `STREAMING`) sont écrits en base.
3. La requête reprend les 20 derniers messages utiles (`ChatContextBuilder` : on saute les erreurs, la réponse en cours, les messages vides ; on ne renvoie jamais la « réflexion ») + le prompt système.
4. `think:false` par défaut ; `think:true` seulement si le réglage est activé **et** que `/api/tags` annonce « thinking » pour ce modèle (sinon Ollama répond par une erreur).
5. La réponse est lue ligne par ligne (`@Streaming`, `StreamAccumulator`). Le texte partiel est écrit en base au plus toutes les 120 ms. L'écran observe la base (LiveData) : il se met à jour seul, survit à la rotation, et le début de réponse est déjà sauvegardé si l'application est fermée.
6. Fin : `COMPLETE`. Bouton **Arrêter** : `Call.cancel()`, texte partiel gardé (`STOPPED`) ou ligne supprimée s'il n'y a rien. Échec sans texte : bulle rouge (`ERROR`) avec **Réessayer** ; échec après un début de texte : le début est gardé et un Toast prévient.

**Historique.** Liste observée en base, filtrée par `userId` (RF-33) ; recherche dans les titres **et** le texte des messages ; renommer / supprimer par le menu ⋮ ; le choix d'une conversation revient au chat par `ActivityResultLauncher` (identifiant, ou -1 pour une nouvelle).

**Réponses de l'assistant.** `MarkdownSplitter` découpe en segments texte / blocs de code ; le texte passe par Markwon, chaque bloc a sa vue (`view_code_block.xml`, bouton Copier). Un bloc non refermé (en plein streaming) s'affiche déjà comme du code.

**Déconnexion.** Paramètres → `SessionManager.clear()` puis retour à S6 avec `FLAG_ACTIVITY_NEW_TASK | CLEAR_TASK`. Chaque écran protégé revérifie la session dans `onCreate`.

## 3. Écarts avec `02_conception.md`

| Conception | Code | Pourquoi |
|---|---|---|
| Base écrite à la fin ou toutes les ~2 s | Toutes les **120 ms** | La liste est observée en base : l'écran ne bouge que si la base bouge. |
| `ChatUiState` (EMPTY / IDLE / WAITING / STREAMING / ERROR) | Supprimé | L'état se lit dans les données : liste vide, statut du dernier message, `generating`. |
| `ErrorMapper` produit le texte | `ErrorMapper` (pur) → catégorie ; `ErrorMessages` → texte | Testable sur la JVM sans Android. |
| `Transformations.switchMap` | `MediatorLiveData` + `addSource` / `removeSource` | Évite l'ambiguïté des surcharges de `Transformations` en Java selon la version de lifecycle. |
| Écran S1 avec flèche retour | Aucune | Décision prise à la conversion (voir `04_ecarts_maquettes.md`). |
| `logging-interceptor` OkHttp | Retiré | Il aurait écrit la clé API dans les logs. |

## 4. Vérifications effectuées

| Vérification | Résultat | Portée |
|---|---|---|
| **54 tests JUnit** (10 classes) sur la JVM : Validators, PasswordHasher (PBKDF2 réel), MarkdownSplitter, ErrorMapper, TitleHelper, UrlNormalizer, ModelFormat, StreamAccumulator (lignes réelles d'Ollama, y compris la « réflexion »), ApiException, ChatContextBuilder | ✅ 54 / 54 | La logique pure uniquement. Un test a d'abord échoué : c'était mon attendu qui était faux, pas le code. |
| **Compilation de substitution** de tout le code (170 fichiers) avec `javac` contre de vrais JAR AndroidX / Gson, des **doublures** écrites par moi pour `android.*`, Material, Retrofit, OkHttp, Markwon, et un `R.java` + des classes ViewBinding **générés depuis les vrais XML** | ✅ 0 erreur dans le code (1 fausse alerte attendue : RecyclerView 1.1.0 du cache ne connaît pas `getBindingAdapterPosition()`, présent dans la 1.3.2 du projet) | Cohérence **interne** : appels entre mes classes, génériques, lambdas, noms `R.*` et `binding.*`, usage réel de lifecycle / recyclerview / room / appcompat / activity. Ne valide **pas** mes doublures. |
| 96 fichiers XML de ressources (`outils_verif/check_res.py`) | ✅ 0 référence cassée | Voir `04_ecarts_maquettes.md` |

**Non vérifié (à surveiller au premier build) :**
- Compilation réelle (AGP, Android SDK) : l'API exacte d'**Android, Material, Retrofit, OkHttp, Markwon** vient de ma connaissance, pas d'un compilateur.
- **Room** : le processeur d'annotations n'a pas tourné ; les requêtes SQL (notamment `ConversationDao.PREVIEW_SELECT` et `search`) sont validées par Room à la compilation.
- **Rien n'a été exécuté** : ni sur émulateur, ni sur téléphone, ni contre Ollama via l'application (l'API a été sondée à la main avec `curl`, voir `01_cahier_des_charges.md` §3).
- Rendu des layouts et mode sombre (voir `04_ecarts_maquettes.md` §6).

## 5. Limites connues

- Une seule génération à la fois (le chat, pas de multi-requêtes). Un **Arrêter** tapé à la milliseconde où la génération démarre peut être ignoré.
- Contexte limité aux 20 derniers messages ; pas de comptage de jetons.
- Clé API stockée en clair dans les SharedPreferences privées ; HTTP en clair autorisé (développement).
- Comptes locaux : pas de récupération de mot de passe, pas de limite d'essais (voir `02_conception.md` §5 bis).
- Non implémentés : régénérer une réponse (RF-13), renommer depuis le chat (seulement depuis l'historique), supprimer le compte (RF-37), modifier le profil (RF-36), version anglaise.
- Le sélecteur de modèle recharge la liste à chaque ouverture (pas de cache d'affichage).

## 6. Lancer les tests

Android Studio : clic droit sur `app/src/test/java` › *Run Tests*, ou
```powershell
.\gradlew testDebugUnitTest
```
(les dépendances de test `junit` et `gson` sont déjà dans `app/build.gradle`).
