# Fiche express — expliquer le code en 2 minutes

## 1. La phrase à retenir

> **`ui` affiche, `data` décide et stocke, `util` outille.**

- `ui/` = Activities, Adapters, Dialog. Elle affiche et transmet les actions.
- `data/` = managers + sources (SQLite, préférences, Ollama). Elle applique les règles.
- `util/` = boîte à outils commune. Elle ne contient **aucune** règle métier.

## 2. Le schéma à dessiner au tableau

```
Utilisateur
    │ touche un bouton
    ▼
ui/            ChatActivity, SignInActivity, SettingsActivity…
    │ appelle une méthode
    ▼
data/          ChatManager, AuthManager, ModelManager
    ├── AppDatabase   (SQLite)
    ├── Settings      (SharedPreferences)
    └── OllamaApi     (HTTP vers Ollama)
    │
    ▼
util/          Threads, ErrorMapper, Formats, UiKit, MarkdownSplitter, Callback
```

Règle d'or : **aucune flèche ne remonte de `data` vers `ui`**.

## 3. Ce qu'est `util/` (6 classes, 4 familles)

| Famille | Classes | Rôle |
|---|---|---|
| Threads | `Threads` | réseau hors du fil principal, retour sur l'UI |
| Erreurs / callbacks | `Callback`, `ErrorMapper` | exception → catégorie → message français |
| Formats | `Formats`, `MarkdownSplitter` | adresse, nom, titre, dates, découpage texte/code |
| Aides Android | `UiKit` | vues, animations, marges système, navigation, thème, presse-papiers, `TextWatcher` |

`util` ne connaît ni SQLite, ni HTTP, ni les écrans. Les classes pures sont testées sans émulateur.

## 4. Un message, de bout en bout

1. `ChatActivity` lit le champ et appelle `ChatManager.sendMessage()`.
2. `ChatManager` crée la conversation si besoin et insère le message utilisateur.
3. `ChatContextBuilder` prépare les 20 derniers messages + le prompt système.
4. `OllamaApi` envoie `POST /api/chat` en streaming.
5. `StreamAccumulator` assemble les lignes JSON (`content`, `thinking`, `done`).
6. Toutes les 120 ms, `ChatManager` écrit le texte en base et prévient l'écran.
7. `MessageAdapter` affiche le texte et les blocs de code.

## 5. Les 10 classes à connaître par cœur

| Classe | Une phrase |
|---|---|
| `ChatManager` | orchestre la génération et le streaming |
| `StreamAccumulator` | assemble le NDJSON d'Ollama |
| `OllamaApi` | fait les appels HTTP |
| `ChatContextBuilder` | construit le contexte envoyé |
| `AppDatabase` | crée et interroge SQLite |
| `AuthManager` | inscription, connexion, session, déconnexion |
| `PasswordHasher` | PBKDF2 + sel, jamais de mot de passe en clair |
| `Threads` | gère les threads |
| `ErrorMapper` | traduit les exceptions et produit le message français |
| `MessageAdapter` | affiche messages, dates, code, réflexion |

## 6. Huit questions probables, réponses en une ligne

1. **Pourquoi trois couches ?** Pour séparer affichage, règles et outils, et pouvoir tester sans Android.
2. **Où est le mot de passe ?** Nulle part en clair : sel + PBKDF2-HMAC-SHA256, 120 000 itérations.
3. **Pourquoi SQLite ?** Trois tables simples, schéma visible, aucune génération de code.
4. **Pourquoi `SharedPreferences` ?** Quelques réglages seulement, lus au démarrage.
5. **Comment marche le streaming ?** Ollama répond en NDJSON, on lit ligne par ligne et on affiche au fur et à mesure.
6. **Pourquoi pas Retrofit ?** Un seul `POST` avec lecture ligne par ligne ; `HttpURLConnection` suffit.
7. **Comment l'UI ne fige pas ?** Tout appel réseau part dans `Threads.io`, le résultat revient par `Threads.postMain`.
8. **Que fait `util` ?** C'est la boîte à outils : threads, erreurs, formats, aides Android. Aucune règle métier.

## 7. Où regarder pendant la démo

| Sujet | Fichier | Méthode |
|---|---|---|
| Streaming | `data/manager/ChatManager.java` | `generate` |
| NDJSON | `data/remote/StreamAccumulator.java` | `feed` |
| HTTP | `data/remote/OllamaApi.java` | `openChat`, `buildChatBody` |
| Contexte | `data/manager/ChatContextBuilder.java` | `build` |
| SQL | `data/local/AppDatabase.java` | `onCreate` |
| Auth | `data/auth/AuthManager.java` | `signIn`, `signUp` |
| Threads | `util/Threads.java` | `io`, `postMain` |

## 8. Formule de conclusion

> « L'application est un client Ollama : l'interface délègue aux managers, les managers
> utilisent SQLite, les préférences et l'API Ollama, et `util` fournit les outils communs. Le tout
> reste testable, sans backend et sans secret stocké en clair. »

## 9. Tableau de correspondance (ancien → nouveau)

| Ancien nom | Nouveau nom |
|---|---|
| `DatabaseHelper` | `AppDatabase` |
| `SettingsStore` | `Settings` |
| `OllamaClient` | `OllamaApi` |
| `AuthRepository` + `SessionManager` | `AuthManager` |
| `ChatService` | `ChatManager` |
| `ModelRepository` | `ModelManager` |
| `AppExecutors` | `Threads` |
| `ErrorMessages` + `ErrorMapper` | `ErrorMapper` |
| `UrlNormalizer`, `ModelFormat`, `NameFormat`, `TitleHelper`, `DateFormatter` | `Formats` |
| `Views`, `Motion`, `InsetsHelper`, `Navigation`, `ThemeHelper`, `ClipboardHelper`, `SimpleTextWatcher` | `UiKit` |
