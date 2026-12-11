# Le code Java d'OllamaChat (version 2 — outils de base d'Android)

Réécrit le 21/11/2026 à la demande : **« utiliser des choses basiques »** et que ça **fonctionne dans Android Studio**. 45 fichiers Java dans `app/src/main/java/com/example/ollamachat/` + 12 classes de test.
La version 1 (Room, Retrofit, ViewModel…) est conservée telle quelle dans `archive_v1_room_retrofit/`.

> **Statut honnête** : le code n'a **jamais été compilé par Gradle/Android Studio** (absent de cette machine) ni lancé sur un appareil. Ce qui a été vérifié, et comment : §5.

## 1. Pile technique

| Besoin | Version 1 | **Version 2 (actuelle)** |
|---|---|---|
| Appels à Ollama | Retrofit + OkHttp + Gson | **`HttpURLConnection`** (fourni par Java) + **`org.json`** (fourni par Android) |
| Base de données | Room (annotations, DAO, générateur de code) | **`SQLiteOpenHelper`** : tables créées en SQL, requêtes en texte |
| Architecture | ViewModel + LiveData + Repository | **Activities simples**, un `Thread` pour le travail long, un `Handler` pour revenir à l'écran |
| Accès aux vues | ViewBinding (classes générées) | **`findViewById`** |
| Texte de l'assistant | Markdown (Markwon) | **Texte brut** (les blocs de code gardent leur cadre et leur bouton Copier) |
| Fenêtre des modèles | Fragment `BottomSheetDialogFragment` | **`BottomSheetDialog`** (une simple boîte de dialogue) |
| Retour de l'historique | `ActivityResultLauncher` | **`startActivityForResult`** |

**Dépendances Gradle restantes** : `appcompat`, `material`, `constraintlayout` (déjà dans un projet « Empty Views Activity») + `recyclerview` (liste des messages). C'est tout. Pour les tests : `junit` et `org.json`.

## 2. Carte du code

```
com.example.ollamachat
├── OllamaChatApp                 thème enregistré ; réponses « en cours » d'une session tuée → « interrompues »
├── util/                         AppExecutors (Thread + Handler) · Result · ResultCallback · ErrorMapper* · ErrorMessages
│                                 DateFormatter · TitleHelper* · UrlNormalizer* · MarkdownSplitter* · ModelFormat*
│                                 ThemeHelper · Navigation · SimpleTextWatcher · ClipboardHelper
├── data/model/                   User · Conversation · ChatMessage · ModelInfo
├── data/local/                   DatabaseHelper (SQLiteOpenHelper : comptes, conversations, messages)
├── data/prefs/                   SettingsStore (SharedPreferences)
├── data/auth/                    Validators* · PasswordHasher* · SessionManager · AuthRepository (interface)
│                                 LocalAuthRepository · AuthCallback · AuthError
├── data/remote/                  OllamaClient* (HttpURLConnection) · StreamAccumulator* · ApiException · InvalidUrlException
├── data/repository/              ChatService (envoi + streaming) · ModelRepository · ChatContextBuilder*
└── ui/
    ├── auth/                     WelcomeActivity · SignInActivity · SignUpActivity
    ├── server/                   ServerSetupActivity
    ├── chat/                     ChatActivity · MessageAdapter · ModelPickerDialog
    ├── history/                  HistoryActivity · ConversationAdapter
    └── settings/                 SettingsActivity
```
`*` = classe sans dépendance Android, couverte par un test JUnit sur ordinateur.

## 3. Comment ça marche

**Lancement.** `WelcomeActivity` est l'activité de lancement. Si une session est ouverte (`SessionManager`), elle redirige **avant** `setContentView` vers S1 (serveur non configuré) ou S2. Sinon : S6 → S7 / S8.

**Inscription / connexion.** L'activité valide les champs (`Validators`) et affiche les messages sous les champs (`TextInputLayout.setError`). `LocalAuthRepository` travaille dans un `Thread` : sel aléatoire + PBKDF2-HMAC-SHA256 (120 000 itérations), comparaison en temps constant, un seul message « E-mail ou mot de passe incorrect. ». Le résultat revient sur l'écran par un `Handler`.

**Envoi d'un message** (`ChatService`, un seul exemplaire pour toute l'application).
1. La conversation est créée au **premier** message (titre = 40 premiers caractères) ; une conversation vide n'est jamais enregistrée.
2. Le message est écrit en base, ainsi qu'une ligne « assistant » vide (statut `STREAMING`).
3. La requête reprend les 20 derniers messages utiles (`ChatContextBuilder`) + le prompt système ; `think:false` par défaut ; `think:true` seulement si le réglage est activé **et** que `/api/tags` annonce « thinking » pour ce modèle.
4. `OllamaClient.openChat` envoie la requête ; la réponse est lue **ligne par ligne** (`BufferedReader.readLine`) et assemblée par `StreamAccumulator`. Le texte partiel est écrit en base au plus toutes les 120 ms.
5. À chaque écriture, `ChatService` prévient l'écran de chat (`Listener`, sur le fil principal) qui **relit les messages dans la base** et met la liste à jour. Si l'écran est fermé ou recréé pendant ce temps, le travail continue ; à son retour l'écran relit simplement la base.
6. Fin : `COMPLETE`. Bouton **Arrêter** : la connexion est coupée (`disconnect()` dans un fil à part), texte partiel gardé (`STOPPED`). Échec sans texte : bulle rouge (`ERROR`) avec **Réessayer** ; échec après un début de texte : le début est gardé et un Toast prévient.

**Historique.** Liste lue dans la base, filtrée par `userId` (isolation des comptes) ; recherche dans les titres **et** le texte des messages ; renommer / supprimer par le menu ⋮ ; le choix d'une conversation revient au chat par `setResult` (identifiant, ou -1 pour une nouvelle).

**Réponses de l'assistant.** `MarkdownSplitter` découpe en segments texte / blocs de code ; chaque bloc a sa vue (`view_code_block.xml`, bouton Copier). Un bloc non refermé (en plein streaming) s'affiche déjà comme du code.

**Déconnexion.** Paramètres → `SessionManager.clear()` puis retour à S6 (`FLAG_ACTIVITY_NEW_TASK | CLEAR_TASK`). Chaque écran protégé revérifie la session dans `onCreate`.

## 4. Écarts avec `02_conception.md`

La conception décrivait la pile de la version 1 (Room, Retrofit, ViewModel). Ce qui change : tout le tableau du §1. Pour le reste elle reste valable (écrans, données, règles d'authentification, parcours). En plus :
- base écrite toutes les 120 ms pendant le streaming, l'écran relit la base ;
- pas de `ChatUiState` : l'état se lit dans les données (liste vide, statut du dernier message, `service.isGenerating()`) ;
- orientation verrouillée en portrait ; l'état utile (conversation ouverte, modèle) est conservé dans `onSaveInstanceState` pour les changements de thème clair/sombre.

## 5. Vérifications effectuées (avec Python et le Java de VS Code, sans Android Studio)

| Vérification | Résultat | Ce qu'elle garantit |
|---|---|---|
| **60 tests JUnit** (12 classes) : hachage PBKDF2 réel, validation, découpage Markdown, flux Ollama (lignes réelles, réflexion comprise), corps JSON de la requête, lecture de `/api/tags`, erreurs, URL, contexte | ✅ 60 / 60 | La logique pure. |
| **Compilation de substitution** de tout le code (116 fichiers) : `javac` contre de vrais JAR AndroidX et des **doublures** de l'API Android / Material / `org.json` (exceptions vérifiées comme sur Android), `R.java` généré depuis les vrais XML | ✅ 0 erreur | Appels entre mes classes, types, lambdas, noms `R.*`. Ne valide pas mes doublures. |
| **`findViewById` vs XML** (`outils_verif/check_views.py`) | ✅ 106 appels, 0 erreur (test de mutation : une faute volontaire est bien détectée) | Chaque identifiant existe et le type Java est compatible avec la balise XML (sinon `ClassCastException` au lancement). |
| **SQL avec le vrai moteur SQLite** (`outils_verif/check_sql.py`) : le schéma s'exécute, les 6 requêtes se compilent, scénarios | ✅ | E-mail unique, tri / aperçu / recherche de l'historique, suppression en cascade, isolation entre comptes, « en cours » → « interrompu ». |
| 96 fichiers XML de ressources (`check_res.py`) | ✅ 0 référence cassée | Voir `04_ecarts_maquettes.md`. |

**Non vérifié :**
- **La compilation réelle** (Android SDK + Gradle) : l'API exacte d'Android et de Material vient de ma connaissance, pas d'un compilateur.
- **Les attributs XML Material** (styles, `app:…`) : jamais lus par les outils d'Android.
- **Rien n'a été exécuté** : ni sur émulateur ou téléphone, ni contre Ollama depuis l'application (l'API a été sondée à la main avec `curl`, voir `01_cahier_des_charges.md` §3). En particulier le streaming avec `HttpURLConnection` sur Android.
- Le rendu des layouts et le mode sombre (voir `04_ecarts_maquettes.md` §6).

## 6. Limites connues

- Une seule génération à la fois ; un **Arrêter** tapé à la milliseconde où la génération démarre peut être ignoré.
- Contexte limité aux 20 derniers messages ; pas de comptage de jetons.
- Texte de l'assistant en texte brut : `**gras**` et listes Markdown s'affichent tels quels.
- Les lectures de la base se font sur le fil principal (requêtes courtes) ; une très longue conversation pourrait ralentir légèrement l'écran.
- Clé API en clair dans les SharedPreferences privées ; HTTP en clair autorisé (développement).
- Comptes locaux : pas de récupération de mot de passe, pas de limite d'essais.
- Non implémentés : régénérer une réponse, supprimer le compte, modifier le profil, version anglaise.
- `startActivityForResult` est marqué « obsolète » par Android Studio (simple avertissement, ça fonctionne).

## 7. Lancer les tests

Android Studio : clic droit sur `app/src/test/java` › *Run Tests*, ou `.\gradlew testDebugUnitTest`. Les dépendances `junit` et `org.json` (obligatoire : sur ordinateur, `org.json` d'Android n'existe pas) sont dans `app/build.gradle`.
