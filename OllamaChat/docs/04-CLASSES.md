# 04 — Catalogue des classes

Chaque entrée indique le rôle, les dépendances importantes et, le cas échéant, le test associé.

## Racine

| Classe | Rôle |
|---|---|
| `OllamaChatApp` | `Application` : applique le thème enregistré et répare les messages restés en `STREAMING`. |

## `ui.auth`

| Classe | Rôle |
|---|---|
| `WelcomeActivity` | Écran de lancement (LAUNCHER). Redirige si une session existe, sinon propose inscription ou connexion. Anime l'arrivée des éléments. |
| `SignInActivity` | Formulaire de connexion. Valide les champs, appelle `AuthManager.signIn`, affiche une bannière d'erreur. |
| `SignUpActivity` | Formulaire d'inscription. Valide nom/e-mail/mot de passe/confirmation via `Validators`, appelle `AuthManager.signUp`. |

## `ui.server`

| Classe | Rôle |
|---|---|
| `ServerSetupActivity` | Configure l'adresse Ollama et la clé API, teste le serveur avec `ModelManager.probe`, choisit le modèle par défaut, puis ouvre le chat. Mémorise un test réussi pour éviter un doublon. |

## `ui.chat`

| Classe | Rôle |
|---|---|
| `ChatActivity` | Écran principal. Affiche l'en-tête (titre, modèle, avatar), la liste des messages, les suggestions et le composeur. Implémente `ChatManager.Listener`. Gère l'envoi, l'arrêt, le nouvel essai, l'historique, les paramètres et la rotation. |
| `MessageAdapter` | Liste hétérogène : séparateur de date, message utilisateur, message assistant, bulle d'erreur, indicateur « écrit… ». Découpe le markdown en texte et blocs de code, gère la réflexion pliable et la copie. |
| `ModelPickerDialog` | Feuille du bas listant les modèles installés (`ModelManager.fetchModels`), avec badge « Réflexion », actualisation et accès aux paramètres. |

## `ui.history`

| Classe | Rôle |
|---|---|
| `HistoryActivity` | Liste des conversations du compte, recherche temporisée (250 ms), renommage, suppression, retour de l'id au chat. |
| `ConversationAdapter` | Ligne de l'historique : titre, aperçu normalisé du dernier message, date relative et bouton ⋮. |

## `ui.settings`

| Classe | Rôle |
|---|---|
| `SettingsActivity` | Compte, serveur, modèle, température, prompt système, réflexion, thème, suppression des données. Enregistre les textes à la perte de focus et dans `onPause`. |

## `data.auth`

| Classe | Rôle | Test |
|---|---|---|
| `AuthManager` | Singleton : inscription, connexion, session et déconnexion. Exécute le hachage et SQLite hors du fil principal, puis revient sur le fil principal. | — |
| `PasswordHasher` | PBKDF2-HMAC-SHA256 : sel 16 octets, 120 000 itérations, 256 bits, Base64 ; vérification en temps constant. | `PasswordHasherTest` |
| `Validators` | Règles pures des formulaires : nom 2–40, e-mail, mot de passe (8+, lettre + chiffre), normalisation de l'e-mail. | `ValidatorsTest` |

## `data.local`

| Classe | Rôle |
|---|---|
| `AppDatabase` | Singleton `SQLiteOpenHelper`. Crée le schéma, active les clés étrangères, expose les opérations utilisateurs, conversations et messages. |

## `data.model`

| Classe | Rôle | Test |
|---|---|---|
| `User` | Compte local : nom, e-mail, empreinte, sel, date de création. | — |
| `Conversation` | Conversation : propriétaire, titre, modèle, dates, aperçu optionnel. | — |
| `ChatMessage` | Message : rôle, texte, réflexion, statut, date ; fabriques `create` et constructeur léger. | — |
| `ModelInfo` | Modèle Ollama : nom, taille, paramètres, quantification, capacités ; `fromJson`, `supportsThinking`. | `ModelInfoTest` |

## `data.prefs`

| Classe | Rôle |
|---|---|
| `Settings` | Singleton de réglages : adresse, clé, modèle, température bornée, prompt, réflexion, thème, indicateur de configuration. |

## `data.remote`

| Classe | Rôle | Test |
|---|---|---|
| `OllamaApi` | Appels HTTP bloquants : `probe` (version + modèles), `openChat` (POST stream), `readerOf`, `buildChatBody`. Timeouts dédiés, en-tête Bearer optionnel. | `OllamaApiTest` |
| `StreamAccumulator` | Assemble le NDJSON : `content`, `thinking`, `done`, `error` ; tolère lignes vides ou mal formées. | `StreamAccumulatorTest` |
| `ApiException` | Erreur HTTP avec code et message serveur ; `parseErrorBody` extrait `error` du JSON. | `ApiExceptionTest` |
| `InvalidUrlException` | Adresse impossible à transformer en `URL`. | — |

## `data.manager`

| Classe | Rôle | Test |
|---|---|---|
| `ChatContextBuilder` | Construit la liste envoyée à Ollama : prompt système, filtrage, 20 derniers messages, sans réflexion. | `ChatContextBuilderTest` |
| `ModelManager` | Teste le serveur et liste les modèles hors du fil principal ; conserve un cache pour `supportsThinking`. | — |
| `ChatManager` | Singleton de génération : une seule à la fois, insertion en base, streaming, arrêt, nouvel essai, callbacks sur le fil principal. | — |

## `util`

| Classe | Rôle | Test |
|---|---|---|
| `Threads` | `io(Runnable)` sur un nouveau thread, `postMain(Runnable)` sur le fil principal. | — |
| `Callback<T>` | Interface fonctionnelle `onResult(T data, ErrorMapper.Kind error)`. | — |
| `ErrorMapper` | Exception → `Kind` → texte français ; variante pour l'écran serveur. | `ErrorMapperTest` |
| `Formats` | URL, ligne de modèle, initiale/prénom, titre automatique, dates. | `FormatsTest` |
| `MarkdownSplitter` | Découpe un texte en segments texte/code (```langage). | `MarkdownSplitterTest` |
| `UiKit` | Vues (`text`, `isAlive`, `dp`), animations, marges système, navigation, thème, presse-papiers et `SimpleTextWatcher`. | — |

## Dépendances entre classes clés

```
ChatActivity
 ├── ChatManager ──► AppDatabase
 │                ├── OllamaApi ──► ApiException / InvalidUrlException
 │                ├── StreamAccumulator
 │                ├── ChatContextBuilder
 │                ├── Settings
 │                └── ModelManager (supportsThinking)
 ├── MessageAdapter ──► MarkdownSplitter / Formats / UiKit
 ├── ModelPickerDialog ──► ModelManager / Formats / ErrorMapper
 └── AuthManager / AppDatabase / Settings

SignInActivity / SignUpActivity
 └── AuthManager ──► AppDatabase / PasswordHasher / Validators

SettingsActivity
 ├── AuthManager, ModelManager, AppDatabase
 └── Settings, UiKit, ErrorMapper
```
