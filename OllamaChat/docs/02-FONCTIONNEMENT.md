# 02 — Fonctionnement

Ce fichier décrit ce qui se passe, écran par écran, et les flux internes importants.

## 1. Démarrage

1. Android lance `OllamaChatApp.onCreate` :
   - applique le thème enregistré (`UiKit.applyTheme(Settings.getThemeMode())`) ;
   - lance en arrière-plan `AppDatabase.markStreamingAsStopped()` : une réponse laissée en
     `STREAMING` par une fermeture brutale devient `STOPPED`.
2. `WelcomeActivity` vérifie `AuthManager.isLoggedIn()` :
   - session ouverte → `UiKit.openMain()` ;
   - sinon → affiche les boutons « Créer un compte » et « Se connecter ».

## 2. Inscription (`SignUpActivity`)

1. L'utilisateur saisit nom, e-mail, mot de passe et confirmation.
2. `Validators` vérifie : nom entre 2 et 40 caractères, e-mail valide, mot de passe de 8 caractères
   minimum avec au moins une lettre et un chiffre, confirmation identique.
3. `AuthManager.signUp` (fil d'arrière-plan) :
   - normalise l'e-mail (`trim` + minuscules) ;
   - refuse si l'e-mail existe déjà (`EMAIL_TAKEN`) ;
   - calcule `PasswordHasher.hash(password)` : sel aléatoire de 16 octets + PBKDF2-HMAC-SHA256,
     120 000 itérations, 256 bits ;
   - insère le `User`, puis enregistre son `id` dans la session.
4. Retour sur le fil principal : `UiKit.openMain(this)`.

L'e-mail est aussi protégé par la contrainte `UNIQUE` de SQLite : si deux inscriptions arrivent en
même temps, la seconde reçoit `SQLiteConstraintException` et le même code `EMAIL_TAKEN`.

## 3. Connexion (`SignInActivity`)

1. Validation légère des champs (e-mail valide, mot de passe non vide).
2. `AuthManager.signIn` :
   - cherche l'utilisateur par e-mail normalisé ;
   - si l'utilisateur n'existe pas, calcule quand même un hash factice : le temps de réponse reste
     proche de celui d'un vrai mot de passe, ce qui limite l'énumération des comptes ;
   - sinon `PasswordHasher.verify` compare en temps constant (`MessageDigest.isEqual`) ;
   - en cas de succès, enregistre l'`id` dans la session.
3. `UiKit.openMain(this)`.

## 4. Configuration du serveur (`ServerSetupActivity`)

Affiché une seule fois, après la première connexion, tant que `server_configured` est faux.

1. L'adresse est normalisée par `Formats.normalizeUrl` : ajout de `http://` si absent, suppression
   des `/` finaux, validation du schéma et de l'hôte.
2. `ModelManager.probe(url, clé)` appelle en arrière-plan :
   - `GET /api/version` ;
   - `GET /api/tags` (liste des modèles).
3. Si le test réussit :
   - l'adresse normalisée et la clé API sont enregistrées ;
   - le modèle par défaut est conservé s'il est encore installé, sinon le premier modèle est choisi ;
   - `server_configured` passe à vrai ;
   - `UiKit.openMain(this)` ouvre le chat.
4. En cas d'échec, `ErrorMapper.forServerTest` traduit l'exception et affiche un message français
   dans l'encart de statut.

Le bouton « Tester » et le bouton « Commencer » partagent le même code (`test(boolean thenStart)`).
Un test réussi est mémorisé (`lastOk` + clé) pour éviter un second appel réseau inutile.

## 5. Chat (`ChatActivity` + `ChatManager`)

### 5.1 Envoi d'un message

```
ChatActivity.send()
  └─ ChatManager.sendMessage(userId, conversationId, texte, modèle)
       ├─ begin() : refuse si une génération est déjà en cours
       ├─ [fil IO] si conversationId <= 0 :
       │      Conversation(title = Formats.titleFrom(texte))
       │      → insertion + onConversationCreated()
       ├─ [fil IO] insertion du message utilisateur (status COMPLETE)
       ├─ [fil IO] touchConversation() puis onMessagesChanged()
       └─ [fil IO] generate(conversationId, modèle)
```

### 5.2 Génération en streaming

1. Un message assistant `STREAMING` vide est inséré : c'est la bulle « écrit… ».
2. `ChatContextBuilder.build(...)` prépare l'historique :
   - prompt système en premier (s'il est non vide) ;
   - ignore les messages système, en erreur, en streaming et vides ;
   - garde les **20 derniers** messages utiles (`MAX_CONTEXT_MESSAGES`) ;
   - ne renvoie jamais la « réflexion » du modèle.
3. `OllamaApi.buildChatBody(...)` construit le JSON, puis `openChat(...)` envoie
   `POST /api/chat` avec `stream: true`.
4. La réponse est lue **ligne par ligne** (`BufferedReader.readLine`) et passée à
   `StreamAccumulator.feed` :
   - `message.content` s'ajoute à la réponse ;
   - `message.thinking` s'ajoute à la réflexion ;
   - une ligne `{"error": ...}` arrête le flux ;
   - `done: true` termine proprement.
5. Toutes les **120 ms** (`FLUSH_INTERVAL_MS`), le texte accumulé est écrit dans SQLite et
   `onMessagesChanged` est envoyé à l'écran. On évite ainsi une écriture par token.
6. À la fin, le statut est choisi :

| Situation | Statut du message | `Outcome` |
|---|---|---|
| réponse complète | `COMPLETE` | `error = null` |
| bouton Arrêter avec du texte | `STOPPED` (texte partiel conservé) | `error = null` |
| bouton Arrêter sans texte | message supprimé | `error = null` |
| erreur réseau/serveur avec texte | `STOPPED` | `error = Kind`, `partialKept = true` |
| erreur réseau/serveur sans texte | `ERROR` (message d'erreur dans `content`) | `error = Kind` |
| réponse vide | `ERROR` (`EMPTY_RESPONSE`) | `error = EMPTY_RESPONSE` |

### 5.3 Arrêt

`ChatManager.cancel()` positionne `cancelRequested = true` puis déconnecte la connexion courante
(`HttpURLConnection.disconnect`) sur un fil d'arrière-plan. La boucle de lecture s'arrête et le texte
déjà reçu est conservé en `STOPPED`.

### 5.4 Rotation et navigation

- `ChatActivity.onSaveInstanceState` sauvegarde `conversationId` et `model`.
- `ChatManager` étant un singleton, la génération continue quand l'écran est recréé.
- Au `onStart`, l'écran se réabonne (`setListener(this)`) et récupère la conversation en cours via
  `getGeneratingConversationId()`.

### 5.5 Nouvel essai

`retry` supprime le message d'erreur, puis relance `generate` sur la même conversation. Le bouton
« Réessayer » n'est affiché que sur le dernier message (`item.last` dans `MessageAdapter`).

## 6. Historique (`HistoryActivity`)

- `db.listConversations(userId, query)` renvoie les conversations du compte, la plus récente d'abord,
  avec un aperçu du dernier message terminé ou interrompu.
- La recherche est temporisée de **250 ms** (`Handler.postDelayed`) pour ne pas interroger SQLite à
  chaque frappe.
- Un clic renvoie l'`id` au chat via `setResult(RESULT_OK)`.
- Le menu ⋮ permet de renommer (dialogue avec `EditText`) ou de supprimer (confirmation
  `AlertDialog`).
- L'écran vide change de texte selon qu'une recherche est active ou non.

## 7. Paramètres (`SettingsActivity`)

- **Compte** : nom, e-mail, initiale de l'avatar ; bouton de déconnexion.
- **Serveur** : adresse, clé API, bouton de test avec encart de statut, liste des modèles.
- **Modèle** : `AutoCompleteTextView` alimenté par `fetchModels`.
- **Température** : `Slider` de 0 à 2, arrondi à une décimale.
- **Prompt système** : champ multiligne.
- **Réflexion** : interrupteur « afficher la réflexion ».
- **Thème** : Système / Clair / Sombre, appliqué immédiatement.
- **Données** : suppression de toutes les conversations du compte.

Les textes (adresse, clé, prompt) sont enregistrés à la perte de focus et dans `onPause`.

## 8. Sélecteur de modèle (`ModelPickerDialog`)

Feuille du bas (`BottomSheetDialog`) qui :

1. charge les modèles installés (`ModelManager.fetchModels`) ;
2. affiche pour chacun le nom, la taille, la quantification et un badge « Réflexion » si
   `capabilities` contient `thinking` ;
3. renvoie le nom choisi à `ChatActivity`, qui met à jour l'en-tête et, si la conversation existe
   déjà, son `modelName` en base ;
4. propose « Gérer dans les paramètres » et un bouton d'actualisation.

## 9. Thème

`Settings` garde `system`, `light` ou `dark`. `UiKit` traduit ce choix en
`AppCompatDelegate.MODE_NIGHT_*`. Le thème est appliqué au démarrage (`OllamaChatApp`) et
immédiatement au changement dans les paramètres.

## 10. Suppression des données

- Supprimer une conversation : `DELETE FROM conversations WHERE id = ? AND userId = ?` ; les messages
  partent en cascade (`ON DELETE CASCADE`).
- Supprimer toutes les conversations : `DELETE FROM conversations WHERE userId = ?`.
- Se déconnecter ne supprime rien : seule la session est effacée.
