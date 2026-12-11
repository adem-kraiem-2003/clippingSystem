# Conception technique — OllamaChat

> **Le code est écrit, avec une pile simplifiée** : voir `06_code_java.md`. Ce document décrit la première version (Room, Retrofit, ViewModel/LiveData, ViewBinding, Markwon) ; le code final utilise à la place `SQLiteOpenHelper`, `HttpURLConnection` + `org.json`, de simples Activities avec `Thread` + `Handler`, et `findViewById`. Écrans, données, règles d'authentification et parcours restent valables.

Complète `01_cahier_des_charges.md`. Les palettes de couleurs détaillées sont dans `03_prompts_stitch.md` ; elles seront **figées ici (§10)** après le choix du thème.

---

## 1. Architecture : MVVM en couches

```mermaid
flowchart LR
  subgraph UI["ui/ (Activities + XML)"]
    A[Activity / BottomSheet] --> VM[ViewModel]
  end
  VM --> R[Repository]
  R --> DB[(Room / SQLite)]
  R --> API[Retrofit + OkHttp]
  API --> O[(Serveur Ollama :11434)]
  R --> P[SettingsStore\nSharedPreferences]
  R --> AU[AuthRepository\n+ SessionManager]
  AU --> DB
  VM -. LiveData .-> A
```

Règles :
- L'**Activity** n'affiche que l'état du ViewModel (LiveData) et transmet les actions de l'utilisateur.
- Le **ViewModel** (`AndroidViewModel`, pas de fabrique à écrire) ne connaît ni les vues ni Retrofit.
- Le **Repository** est le seul à parler à Room, à l'API et aux préférences.
- Tout accès réseau / base passe par un `ExecutorService` ; les résultats reviennent par `LiveData.postValue()`.

## 2. Pile technique

| Besoin | Choix | Pourquoi |
|---|---|---|
| Langage / UI | Java 17, XML, ViewBinding | Imposé par la matière |
| Composants UI | Material Components (M3), ConstraintLayout, RecyclerView | Correspond aux composants des maquettes |
| État | ViewModel + LiveData | Survit à la rotation |
| Réseau | Retrofit 2 + OkHttp 4 + Gson | `@Streaming` pour lire le NDJSON ligne par ligne |
| Base locale | Room | Historique persistant |
| Réglages | SharedPreferences (`SettingsStore`) | Simple, suffisant |
| Authentification | Comptes locaux : Room + PBKDF2 (`javax.crypto`) + `SessionManager` | Aucune dépendance ni serveur ; l'interface `AuthRepository` permet de basculer vers Firebase Auth (§5 bis) |
| Markdown | Markwon (RF-12) | Rendu du gras, listes, code |

`app/build.gradle` (versions **indicatives**, à aligner sur ce qu'Android Studio propose) :
```groovy
android {
    namespace 'com.example.ollamachat'
    compileSdk 35
    defaultConfig { applicationId "com.example.ollamachat"; minSdk 26; targetSdk 35 }
    buildFeatures { viewBinding true }
    compileOptions { sourceCompatibility JavaVersion.VERSION_17; targetCompatibility JavaVersion.VERSION_17 }
}
dependencies {
    implementation 'androidx.appcompat:appcompat:1.7.0'
    implementation 'com.google.android.material:material:1.12.0'
    implementation 'androidx.constraintlayout:constraintlayout:2.2.0'
    implementation 'androidx.recyclerview:recyclerview:1.3.2'
    implementation 'androidx.lifecycle:lifecycle-viewmodel:2.8.7'
    implementation 'androidx.lifecycle:lifecycle-livedata:2.8.7'
    implementation 'androidx.room:room-runtime:2.6.1'
    annotationProcessor 'androidx.room:room-compiler:2.6.1'
    implementation 'com.squareup.retrofit2:retrofit:2.11.0'
    implementation 'com.squareup.retrofit2:converter-gson:2.11.0'
    implementation 'com.squareup.okhttp3:okhttp:4.12.0'
    implementation 'com.squareup.okhttp3:logging-interceptor:4.12.0'
    implementation 'io.noties.markwon:core:4.6.2'
}
```

`AndroidManifest.xml` : `<uses-permission android:name="android.permission.INTERNET"/>` et, sur `<application>`, `android:usesCleartextTraffic="true"` (HTTP en clair, **développement uniquement**).

## 3. Structure des packages

```
app/src/main/java/com/example/ollamachat/
├── OllamaChatApp.java                 Application : thème, singletons
├── data/
│   ├── local/        AppDatabase · UserDao · ConversationDao · MessageDao
│   │   └── entity/   UserEntity · ConversationEntity · MessageEntity
│   ├── remote/       OllamaApi (interface Retrofit) · ApiClient
│   │   └── dto/      ChatRequest · ChatMessage · ChatOptions · ChatResponse · TagsResponse · ModelInfo · VersionResponse
│   ├── auth/         AuthRepository (interface) · LocalAuthRepository · PasswordHasher · SessionManager · Validators
│   ├── prefs/        SettingsStore
│   └── repository/   ChatRepository · ModelRepository
├── ui/
│   ├── auth/         WelcomeActivity · SignInActivity · SignUpActivity · AuthViewModel
│   ├── server/       ServerSetupActivity · ServerSetupViewModel
│   ├── chat/         ChatActivity · ChatViewModel · MessageAdapter · ModelPickerBottomSheet · ChatUiState
│   ├── history/      HistoryActivity · HistoryViewModel · ConversationAdapter
│   └── settings/     SettingsActivity · SettingsViewModel
└── util/             AppExecutors · Event<T> · ErrorMapper · DateFormatter
```

## 4. Navigation

```mermaid
flowchart TD
  L((Lancement)) --> W[S6 Bienvenue]
  W -->|session active| CHK{Serveur configuré ?}
  W -->|Créer un compte| S8[S8 Inscription]
  W -->|Se connecter| S7[S7 Connexion]
  S8 <-->|lien en bas de page| S7
  S8 -->|compte créé| CHK
  S7 -->|identifiants valides| CHK
  CHK -->|non| S1[S1 Configuration du serveur]
  CHK -->|oui| S2[S2 Chat]
  S1 -->|Test OK + Commencer| S2
  S2 -->|icône historique| S3[S3 Historique]
  S3 -->|clic conversation / Nouvelle| S2
  S2 -->|menu ⋮ → Paramètres| S4[S4 Paramètres]
  S2 -->|puce du modèle| S5[S5 Bottom sheet modèles]
  S4 -->|Se déconnecter| W
```
`WelcomeActivity` est l'activité de lancement (`MAIN/LAUNCHER`). Dans `onCreate`, **avant** `setContentView`, elle consulte `SessionManager` : si une session existe, elle redirige vers `ServerSetupActivity` (flag `server_configured` absent) ou vers `ChatActivity`, puis appelle `finish()` ; sinon elle affiche la page de bienvenue (pas de flash d'écran). À la déconnexion : `SessionManager.clear()` puis retour à `WelcomeActivity` avec `FLAG_ACTIVITY_NEW_TASK | FLAG_ACTIVITY_CLEAR_TASK`. `ChatActivity`, `HistoryActivity` et `SettingsActivity` vérifient aussi la session dans `onCreate` et renvoient vers `WelcomeActivity` si elle a disparu.

## 5. Modèle de données (Room)

```mermaid
erDiagram
  USER ||--o{ CONVERSATION : possède
  CONVERSATION ||--o{ MESSAGE : contient
  USER {
    long id PK
    string displayName
    string email UK
    string passwordHash
    string salt
    long createdAt
  }
  CONVERSATION {
    long id PK
    long userId FK
    string title
    string modelName
    long createdAt
    long updatedAt
  }
  MESSAGE {
    long id PK
    long conversationId FK
    string role
    string content
    string thinking
    string status
    long createdAt
  }
```
- `role` : `user` | `assistant` | `system`. `status` : `COMPLETE` | `STREAMING` | `STOPPED` | `ERROR`.
- `MESSAGE.conversationId` : clé étrangère avec `onDelete = CASCADE` (supprimer une conversation supprime ses messages).
- `CONVERSATION.userId` : clé étrangère vers `USER` avec `onDelete = CASCADE` (supprimer un compte supprime ses conversations et leurs messages) ; index sur `userId`.
- `USER.email` : **index unique**, stocké en minuscules. `passwordHash` et `salt` : chaînes Base64 ; le mot de passe en clair n'est jamais stocké.
- DAO : `UserDao` → `insert`, `findByEmail(email)`, `findById(id)`, `observeById(id)`, `delete` · `ConversationDao` → `insert`, `update`, `delete`, `observeAll(userId)` (trié par `updatedAt DESC`), `search(userId, query)`, `deleteAllForUser(userId)` — **toute requête sur les conversations est filtrée par `userId`** (RF-33) · `MessageDao` → `insert`, `update`, `observeByConversation(id)`, `getByConversation(id)` (synchrone, pour construire la requête).
- Titre automatique : 40 premiers caractères du premier message utilisateur.

**SharedPreferences** (`SettingsStore`) : `server_url`, `api_key`, `default_model`, `temperature` (0.7), `system_prompt`, `theme_mode` (`system|light|dark`), `think_enabled` (false), `server_configured`. Ces réglages sont **communs à l'appareil** (partagés entre les comptes) ; la session (`current_user_id`) est gérée à part par `SessionManager` (§5 bis).

## 5 bis. Authentification et comptes (locale)

**Choix** : comptes **locaux** dans Room. Avantages : aucun serveur ni projet Firebase à créer, fonctionne hors ligne, entièrement testable. Limite : un compte n'existe que sur l'appareil où il a été créé. Tout passe par une interface : si la matière impose Firebase Authentication, on remplace `LocalAuthRepository` par un `FirebaseAuthRepository` **sans modifier les écrans** (les maquettes S6 à S8 restent identiques ; seul « Mot de passe oublié » devient possible).

```java
public interface AuthRepository {
    void signUp(String displayName, String email, String password, AuthCallback cb);
    void signIn(String email, String password, AuthCallback cb);
    void signOut();
    long currentUserId();                        // -1 si personne n'est connecté
    LiveData<UserEntity> observeCurrentUser();
}
// AuthCallback : onSuccess(UserEntity user) · onError(AuthError error)
// AuthError    : EMAIL_TAKEN · INVALID_CREDENTIALS · UNKNOWN
```

**Validation** (`Validators`, appelée par `AuthViewModel`, messages affichés avec `TextInputLayout.setError`) :

| Champ | Règle | Message |
|---|---|---|
| Nom affiché | 2 à 40 caractères après `trim()` | « Entrez un nom de 2 à 40 caractères. » |
| E-mail | `Patterns.EMAIL_ADDRESS`, converti en minuscules | « Adresse e-mail invalide. » |
| E-mail (inscription) | absent de la base | « Cette adresse e-mail est déjà utilisée. » |
| Mot de passe | ≥ 8 caractères, ≥ 1 lettre, ≥ 1 chiffre | « 8 caractères minimum, avec une lettre et un chiffre. » |
| Confirmation | identique au mot de passe | « Les mots de passe ne correspondent pas. » |
| Connexion | e-mail inconnu **ou** mot de passe faux | « E-mail ou mot de passe incorrect. » (message unique, pour ne pas révéler quels e-mails existent) |

Les champs sont validés à la perte du focus et à la soumission. Pendant la requête, le bouton est désactivé et affiche un indicateur de progression.

**Hachage** (`PasswordHasher`) : sel de 16 octets (`SecureRandom`) · `PBKDF2WithHmacSHA256` · clé de 256 bits · `120_000` itérations (compromis de TP : l'OWASP recommande davantage, à signaler dans le rapport) · encodage `java.util.Base64` · vérification avec `MessageDigest.isEqual` (temps constant). Exécuté sur le thread d'arrière-plan. Ne jamais écrire un mot de passe dans `Log`.

**Session** (`SessionManager`) : `signIn` / `signUp` réussis → `current_user_id` écrit dans les SharedPreferences ; `signOut` → clé supprimée. C'est un repère local, pas un jeton de sécurité.

```mermaid
sequenceDiagram
  actor U as Utilisateur
  participant A as SignUpActivity
  participant VM as AuthViewModel
  participant R as LocalAuthRepository
  participant DB as Room (UserDao)
  U->>A: remplit le formulaire, appuie sur « Créer mon compte »
  A->>VM: signUp(nom, e-mail, mot de passe, confirmation)
  VM->>VM: Validators (sinon erreurs sous les champs)
  VM->>R: signUp(…) [thread executor]
  R->>DB: findByEmail(email)
  alt e-mail déjà présent
    R-->>VM: EMAIL_TAKEN
  else e-mail libre
    R->>R: sel + PBKDF2
    R->>DB: insert(UserEntity)
    R->>R: SessionManager.save(userId)
    R-->>VM: succès
  end
  VM-->>A: LiveData → navigation ou message d'erreur
```

**Limites à présenter honnêtement dans le rapport** : pas de vérification d'e-mail, pas de récupération de mot de passe, pas de limite d'essais (option : 5 échecs → blocage 30 s), base lisible sur un appareil rooté (le mot de passe, lui, reste protégé par le hachage), comptes perdus à la désinstallation.

## 6. DTO réseau (JSON → Java, Gson)

| Classe | Champs (nom JSON) |
|---|---|
| `ChatRequest` | `model`, `messages: List<ChatMessage>`, `stream: boolean`, `think: Boolean` (null = absent), `options: ChatOptions` |
| `ChatOptions` | `temperature: Double` |
| `ChatMessage` | `role`, `content`, `thinking` (peut être absent) |
| `ChatResponse` | `model`, `created_at`, `message: ChatMessage`, `done: boolean`, `done_reason`, `total_duration`, `eval_count` |
| `TagsResponse` | `models: List<ModelInfo>` |
| `ModelInfo` | `name`, `size: long`, `modified_at`, `details { parameter_size, quantization_level }`, `capabilities: List<String>` |
| `VersionResponse` | `version` |

Points d'attention :
- Les noms avec underscore s'écrivent avec `@SerializedName("created_at")`.
- Gson **n'envoie pas** les champs `null` → `think` n'est transmis que s'il est défini.
- L'URL de base de Retrofit doit finir par `/` : la normaliser dans `SettingsStore` (ajouter `http://` si absent, `/` final). Si l'URL change dans les paramètres, **reconstruire** l'instance Retrofit (`ApiClient.rebuild(url)`).
- OkHttp : `connectTimeout 10 s`, `readTimeout 120 s` (chargement à froid d'un modèle), `writeTimeout 30 s`. Ajouter l'en-tête `Authorization: Bearer …` via un intercepteur si `api_key` n'est pas vide.

## 7. Envoi d'un message (streaming)

```mermaid
sequenceDiagram
  actor U as Utilisateur
  participant A as ChatActivity
  participant VM as ChatViewModel
  participant R as ChatRepository
  participant DB as Room
  participant API as OllamaApi
  U->>A: appuie sur Envoyer
  A->>VM: sendMessage(texte)
  VM->>R: send(conversationId, texte)
  R->>DB: insert message user + message assistant vide (STREAMING)
  R->>API: POST /api/chat (stream:true) [thread executor]
  loop une ligne NDJSON
    API-->>R: {"message":{"content":"…"},"done":false}
    R-->>VM: append(token)  — postValue()
    VM-->>A: LiveData → met à jour la dernière bulle
  end
  API-->>R: {"done":true,…}
  R->>DB: update message assistant (COMPLETE)
  U->>A: appuie sur Arrêter (option)
  A->>VM: stop()
  VM->>R: call.cancel() → message STOPPED, texte partiel conservé
```

Détails d'implémentation :
- Requête : `@Streaming @POST("api/chat") Call<ResponseBody> chat(@Body ChatRequest r)` ; lecture avec `body.source().readUtf8Line()` jusqu'à `null` ou `done == true`.
- **Contexte** : envoyer le prompt système (s'il existe) + les `N = 20` derniers messages `COMPLETE`/`STOPPED` de la conversation.
- **Réflexion** : si `think_enabled == false` → envoyer `think:false`. Si `true` → accumuler `thinking` à part et l'afficher dans un bloc repliable ; tant que `content` est vide et que `thinking` arrive, afficher « Réflexion… » plutôt que les trois points.
- **Fluidité** : n'écrire en base qu'à la fin (ou toutes les ~2 s) ; mettre à jour l'écran au plus ~15 fois/s (regrouper les jetons) ; `MessageAdapter` en `ListAdapter` + `DiffUtil`, avec *payload* pour ne rafraîchir que le texte de la dernière bulle.
- **Titre** : défini à l'envoi du premier message.

## 8. États de l'écran de chat (`ChatUiState`)

| État | Affichage |
|---|---|
| `EMPTY` | Écran vide : message d'accueil + puces de suggestions |
| `IDLE` | Liste des messages, bouton Envoyer actif si le champ n'est pas vide |
| `WAITING` | Bulle assistant avec trois points (aucun jeton reçu) |
| `STREAMING` | Texte qui s'allonge ; bouton Envoyer remplacé par **Arrêter** |
| `ERROR` | Bannière ou bulle d'erreur + **Réessayer** |

Correspondance des erreurs (`ErrorMapper`) :

| Cause | Message affiché |
|---|---|
| `UnknownHostException`, `ConnectException` | « Serveur injoignable. Vérifiez l'adresse dans les paramètres. » |
| `SocketTimeoutException` | « Le serveur met trop de temps à répondre. » |
| HTTP 404 sur `/api/chat` | « Modèle introuvable sur le serveur. » |
| HTTP 401 / 403 | « Accès refusé : vérifiez la clé API. » |
| `CLEARTEXT not permitted` | Configuration manifeste (voir §2) — erreur développeur |
| Autre | « Une erreur est survenue. » + détail technique en `Log.e` |

## 9. Joindre Ollama depuis l'application

| Cas | URL à saisir | Préparation |
|---|---|---|
| Émulateur Android Studio | `http://10.0.2.2:11434` | Rien (c'est l'alias du PC hôte) |
| Téléphone en USB | `http://localhost:11434` | `adb reverse tcp:11434 tcp:11434` |
| Téléphone en Wi-Fi | `http://<IP du PC>:11434` | Voir ci-dessous |

Pour le Wi-Fi (le PC et le téléphone sur le même réseau) :
```powershell
# 1. Ollama écoute sur toutes les interfaces (puis quitter/relancer Ollama)
[Environment]::SetEnvironmentVariable("OLLAMA_HOST","0.0.0.0:11434","User")
# 2. Autoriser le port sur les réseaux privés (PowerShell administrateur)
New-NetFirewallRule -DisplayName "Ollama 11434" -Direction Inbound -Protocol TCP -LocalPort 11434 -Action Allow -Profile Private
# 3. Trouver l'IP du PC
ipconfig | Select-String "IPv4"
```
⚠ Ollama n'a pas d'authentification : ne jamais l'ouvrir sur un réseau public.

## 10. Design system (à figer après le choix du thème)

Les couleurs sont définies **une fois** dans `res/values/colors.xml` (clair) et `res/values-night/colors.xml` (sombre) **avec les mêmes noms** : Android choisit le bon fichier automatiquement.

| Token (`colors.xml`) | Rôle |
|---|---|
| `color_primary` / `color_on_primary` | Boutons, accents, curseur, liens |
| `color_background` | Fond d'écran |
| `color_surface` | Barres, cartes, champ de saisie |
| `color_bubble_user` / `color_on_bubble_user` | Bulle de l'utilisateur et son texte |
| `color_bubble_assistant` / `color_on_bubble_assistant` | Bulle de l'assistant et son texte |
| `color_on_surface` / `color_on_surface_muted` | Texte principal / secondaire |
| `color_outline` | Séparateurs, contours |
| `color_error` | Erreurs, suppression |

**Thème choisi** : **B — Clean Mint** (maquettes Stitch reçues le 21/11/2026), police **Plus Jakarta Sans**. Les valeurs exactes sont dans `app/src/main/res/values/colors.xml` (clair) et `values-night/colors.xml` (sombre). Au-delà des tokens ci-dessus, la conversion a ajouté : `color_primary_strong` (liens, texte sur fond tonal), `color_tonal` / `color_tonal_soft` (pastilles, boutons tonals), `color_container_low` (lignes et champs secondaires), `color_error_container(_soft)`, `color_stop_button`, `color_code_*` (blocs de code). Détail des choix et écarts : `04_ecarts_maquettes.md`.

Formes : bulles 18 dp (coin côté émetteur 4 dp), champ de saisie 24 dp, cartes 16 dp. Espacement sur grille de 8 dp. Parent de thème : `Theme.Material3.DayNight.NoActionBar`.

## 11. Ressources XML à produire

| Dossier | Fichiers |
|---|---|
| `layout/` | `activity_welcome` · `activity_sign_in` · `activity_sign_up` · `activity_server_setup` · `activity_chat` · `item_message_user` · `item_message_assistant` · `layout_empty_chat` (état vide) · `activity_history` · `item_conversation` · `activity_settings` · `bottom_sheet_model_picker` · `item_model` |
| `drawable/` | `bg_bubble_user` · `bg_bubble_assistant` · `bg_input` · `bg_code_block` · `ic_*.xml` (send, stop, history, more, copy, refresh, settings, delete, search, check, error, sparkle, mail, lock, person, logout, bolt…) |
| `values/` | `colors` · `themes` · `strings` · `dimens` · `styles` (shapes, text appearances) |
| `values-night/` | `colors` · `themes` |
| `menu/` | `menu_chat` · `menu_message` |
| `xml/` | *(optionnel)* `network_security_config` |

**Conventions** : identifiants préfixés par le type de vue — `btn_`, `et_`, `tv_`, `iv_`, `rv_`, `chip_`, `til_`, `sw_`, `sl_` (ex. `btn_send`, `rv_messages`, `tv_model_name`). Chaque texte → `strings.xml` (`chat_input_hint`, `settings_title`…). Chaque dimension répétée → `dimens.xml`.

## 12. Passage maquette Stitch → XML

| Élément Stitch | Vue Android |
|---|---|
| Top app bar | `AppBarLayout` + `MaterialToolbar` |
| Bulle de message | `TextView` + `@drawable/bg_bubble_*` dans `ConstraintLayout` ; largeur max ~80 % via `Guideline` + `layout_constrainedWidth="true"` |
| Champ de saisie arrondi + bouton envoi | `EditText` (fond `bg_input`, `maxLines="5"`) + `MaterialButton` icône circulaire |
| Puces de suggestions / badge de modèle | `ChipGroup` + `Chip` |
| Liste (historique, modèles) | `RecyclerView` + `item_*.xml` |
| Bouton flottant | `ExtendedFloatingActionButton` |
| Bottom sheet | `BottomSheetDialogFragment` + `bottom_sheet_model_picker.xml` |
| Sélecteur déroulant | `TextInputLayout` (exposed dropdown) + `MaterialAutoCompleteTextView` |
| Curseur de température | `com.google.android.material.slider.Slider` |
| Interrupteur | `MaterialSwitch` |
| Choix du thème (3 segments) | `MaterialButtonToggleGroup` |
| Champ de formulaire avec icône (e-mail, mot de passe) | `TextInputLayout` (outlined) + `TextInputEditText` ; `app:startIconDrawable` pour l'icône de gauche, `app:endIconMode="password_toggle"` pour l'œil ; erreur sous le champ via `setError()` |
| Bouton plein / contouré (Créer un compte / Se connecter) | `MaterialButton` (style par défaut / `OutlinedButton`), hauteur 56 dp |
| Avatar à initiale (paramètres) | `TextView` rond (`bg_avatar`) avec la première lettre du nom |
| Bandeau d'erreur de connexion | `LinearLayout` arrondi (fond `color_error` teinté) + `ImageView` + `TextView`, `visibility="gone"` par défaut |
| Icônes | Vector Asset (Material Symbols) en `drawable/` |
| Bloc de code | `TextView` monospace + `bg_code_block` (Markwon) |
| Trois points « écrit… » | 3 `View` ronds + `ObjectAnimator` (ou `TypingDotsView` perso) |

Règles de conversion : **1 px de la maquette = 1 dp** (canvas mobile ≈ 390–412 px de large) ; polices en `sp` ; couleurs **jamais en dur** dans les layouts, uniquement `@color/…` ; prévisualisation avec des attributs `tools:text` / `tools:listitem` pour voir le rendu sans code Java.

## 13. Plan de test

Voir la recette du cahier des charges (T-01 à T-13). En complément, tests unitaires JUnit simples : `ErrorMapper`, normalisation d'URL (`SettingsStore`), découpage NDJSON (une ligne → `ChatResponse`), `Validators` (chaque règle du §5 bis), `PasswordHasher` (le hachage diffère du mot de passe ; deux hachages du même mot de passe diffèrent grâce au sel ; vérification vraie / fausse). Ajouter les scénarios T-14 à T-22 de la recette (inscription, connexion, session, isolation).
