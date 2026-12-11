# 01 — Architecture

## 1. Objectif

OllamaChat est un client Android qui dialogue avec un serveur **Ollama** installé sur un ordinateur du
réseau local. L'application ne possède pas de serveur à elle : les comptes, les conversations et les
réglages sont stockés **sur l'appareil**.

Le code est découpé en trois couches pour qu'une évolution (nouvel écran, autre backend) ne casse pas
le reste.

## 2. Les trois couches

```
┌─────────────────────────────────────────────────────────────┐
│ ui/          Activities, Adapters, BottomSheetDialog         │
│              affiche et capte les actions de l'utilisateur   │
└───────────────────────────┬─────────────────────────────────┘
                            │ appels de méthodes
┌───────────────────────────▼─────────────────────────────────┐
│ data/        AuthManager, ModelManager, ChatManager         │
│              AppDatabase, Settings, OllamaApi               │
│              règles métier et accès aux données              │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│ util/        threads, erreurs, formats, vues, animations     │
│              code utilitaire sans logique métier             │
└─────────────────────────────────────────────────────────────┘
```

| Couche | Package | Responsabilité | Ne doit pas |
|---|---|---|---|
| Présentation | `ui.*` | afficher, valider les champs, naviguer | appeler HTTP ou SQL directement |
| Métier / données | `data.*` | compter, lire/écrire, appeler Ollama | toucher aux `View` |
| Outils | `util.*` | aider les deux autres couches | dépendre de `ui` |

## 3. Packages

| Package | Rôle | Classes principales |
|---|---|---|
| `data.auth` | comptes et session | `AuthManager`, `PasswordHasher`, `Validators` |
| `data.local` | base SQLite | `AppDatabase` |
| `data.model` | objets transportés | `User`, `Conversation`, `ChatMessage`, `ModelInfo` |
| `data.prefs` | réglages `SharedPreferences` | `Settings` |
| `data.remote` | réseau et flux | `OllamaApi`, `StreamAccumulator`, `ApiException` |
| `data.manager` | orchestration | `ChatManager`, `ModelManager`, `ChatContextBuilder` |
| `ui.auth` | entrée dans l'app | `WelcomeActivity`, `SignInActivity`, `SignUpActivity` |
| `ui.server` | configuration Ollama | `ServerSetupActivity` |
| `ui.chat` | écran principal | `ChatActivity`, `MessageAdapter`, `ModelPickerDialog` |
| `ui.history` | conversations | `HistoryActivity`, `ConversationAdapter` |
| `ui.settings` | réglages | `SettingsActivity` |
| `util` | outils transverses | `Threads`, `ErrorMapper`, `Formats`, `MarkdownSplitter`, `UiKit`, `Callback` |

## 4. Flux de dépendances

```
ChatActivity ──► ChatManager ──► AppDatabase
     │              │
     │              ├──► OllamaApi ──► HttpURLConnection
     │              ├──► ChatContextBuilder
     │              └──► Settings
     ├──► MessageAdapter ──► MarkdownSplitter / Formats
     └──► ModelPickerDialog ──► ModelManager ──► OllamaApi
```

Aucune flèche ne remonte de `data` vers `ui`. C'est ce qui permet de tester `ChatContextBuilder`,
`StreamAccumulator` ou `ErrorMapper` sans lancer Android.

## 5. Modèle de threads

Android interdit le réseau et les calculs longs sur le **fil principal** (sinon l'interface se fige).

`util/Threads` centralise la règle :

| Méthode | Effet |
|---|---|
| `Threads.io(Runnable)` | démarre un nouveau `Thread` |
| `Threads.postMain(Runnable)` | `Handler(Looper.getMainLooper()).post(...)` |

Conséquences :

- `OllamaApi` est **bloquant** : il est toujours appelé depuis `Threads.io`.
- Les callbacks (`AuthManager.Callback`, `ModelManager`, `ChatManager.Listener`) reviennent
  **toujours** sur le fil principal.
- Une génération de chat occupe **un seul** fil d'arrière-plan du début à la fin.

Limite assumée : un thread par tâche (pas de pool). Pour ce PFA, le volume est faible ; un
`ExecutorService` serait la première amélioration.

## 6. Singletons

| Classe | Pourquoi un singleton |
|---|---|
| `AppDatabase` | une seule connexion SQLite pour toute l'application |
| `Settings` | un seul accès aux `SharedPreferences` |
| `AuthManager` | une seule session courante |
| `ChatManager` | la génération doit survivre à la rotation et à la navigation |

`ModelManager` est créé par écran : il ne porte aucun état durable. `AuthManager` porte la session courante et reste un singleton.

## 7. Navigation

```
WelcomeActivity
   │ session ouverte ?
   ├── oui ──► UiKit.openMain()
   │              ├── serveur configuré ? ChatActivity
   │              └── sinon            ServerSetupActivity ──► ChatActivity
   └── non ──► SignInActivity / SignUpActivity
                  └── succès ──► UiKit.openMain()
```

`ChatActivity` ouvre `HistoryActivity` avec `startActivityForResult` : l'historique renvoie un
`conversation_id` (ou `-1` pour une nouvelle conversation). `SettingsActivity` est ouverte par un
simple `startActivity`.

`UiKit.openMain` et `UiKit.restartAtWelcome` utilisent
`FLAG_ACTIVITY_NEW_TASK | FLAG_ACTIVITY_CLEAR_TASK` : après une connexion ou une déconnexion, la pile
d'écrans est vidée pour éviter de revenir en arrière sur un écran interdit.

## 8. Cycle de vie d'un écran

Exemple de `ChatActivity` :

1. `onCreate` : vérifie la session (`AuthManager`), sinon `UiKit.restartAtWelcome`.
2. `setContentView` puis `UiKit.insets(...)` pour passer sous les barres système.
3. `findViewById` de toutes les vues, installation des listeners.
4. `onStart` : `ChatManager.setListener(this)`, `bindUser()`, `renderAll()`.
5. `onResume` : relit le réglage « afficher la réflexion », vérifie que la conversation existe encore.
6. `onStop` : `ChatManager.setListener(null)` — le service continue mais n'envoie plus d'événements.
7. `onSaveInstanceState` : sauvegarde `conversationId` et `model` pour la rotation.

La génération n'est pas interrompue par une rotation : `ChatManager` est un singleton, seul le
listener change.

## 9. Principes appliqués

1. **Séparation des responsabilités** : une Activity ne fait qu'afficher et déléguer.
2. **Classes pures** : `Formats`, `Validators`, `PasswordHasher`, `MarkdownSplitter`,
   `ErrorMapper`, `ChatContextBuilder` sont testables sans Android.
3. **Un seul chemin réseau** : tout passe par `OllamaApi`.
4. **Un seul écrivain SQL** : `AppDatabase`.
5. **Callbacks sur le fil principal** : les écrans n'ont pas à connaître les threads.
6. **Pas de dépendance lourde** : `HttpURLConnection`, `SQLiteOpenHelper`, `SharedPreferences`,
   `RecyclerView`. Pas de Retrofit, Room, Hilt ou ViewModel.

## 10. Ce que l'architecture ne fait pas (et pourquoi)

| Absent | Raison | Amélioration possible |
|---|---|---|
| MVVM / ViewModel | taille du projet, pas de logique d'état complexe | `ViewModel` + `LiveData`/`Flow` |
| Injection de dépendances | une dizaine de classes | Hilt ou fabrique manuelle |
| Room | schéma simple, visible dans `AppDatabase` | Room + migrations |
| Retrofit/OkHttp | streaming ligne par ligne contrôlé à la main | OkHttp + `ResponseBody.source()` |
| Cache hors ligne | Ollama répond en local | cache des réponses |
