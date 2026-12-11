# 03 — Données et réseau

## 1. Base SQLite

Fichier : `ollamachat.db`, version 1, ouvert par `data/local/AppDatabase`.

### 1.1 Schéma

```sql
CREATE TABLE users (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    displayName  TEXT    NOT NULL,
    email        TEXT    NOT NULL UNIQUE,
    passwordHash TEXT    NOT NULL,
    salt         TEXT    NOT NULL,
    createdAt    INTEGER NOT NULL
);

CREATE TABLE conversations (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    userId    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title     TEXT    NOT NULL,
    modelName TEXT    NOT NULL,
    createdAt INTEGER NOT NULL,
    updatedAt INTEGER NOT NULL
);
CREATE INDEX idx_conversations_user ON conversations(userId);

CREATE TABLE messages (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    conversationId INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role           TEXT    NOT NULL,
    content        TEXT    NOT NULL,
    thinking       TEXT,
    status         TEXT    NOT NULL,
    createdAt      INTEGER NOT NULL
);
CREATE INDEX idx_messages_conversation ON messages(conversationId);
```

### 1.2 Relations

```
users 1 ──── n conversations 1 ──── n messages
        (userId)                (conversationId)
```

Les clés étrangères sont activées dans `onConfigure`
(`db.setForeignKeyConstraintsEnabled(true)`). Supprimer un compte ou une conversation supprime donc
automatiquement ses enfants.

### 1.3 Valeurs des colonnes

| Colonne | Valeurs |
|---|---|
| `users.email` | toujours en minuscules (`Validators.normalizeEmail`) |
| `users.passwordHash` / `salt` | Base64 (jamais le mot de passe) |
| `conversations.title` | 40 premiers caractères du premier message (`Formats.titleFrom`) |
| `messages.role` | `user`, `assistant`, `system` |
| `messages.status` | `COMPLETE`, `STREAMING`, `STOPPED`, `ERROR` |

### 1.4 Requêtes importantes

**Liste de l'historique** (aperçu du dernier message utile) :

```sql
SELECT c.id, c.userId, c.title, c.modelName, c.createdAt, c.updatedAt,
       (SELECT m.content FROM messages m
        WHERE m.conversationId = c.id
          AND m.status NOT IN ('ERROR', 'STREAMING')
        ORDER BY m.createdAt DESC, m.id DESC LIMIT 1)
FROM conversations c
WHERE c.userId = ?
ORDER BY c.updatedAt DESC;
```

Avec recherche, on ajoute :

```sql
AND (c.title LIKE ? OR EXISTS (
    SELECT 1 FROM messages x
    WHERE x.conversationId = c.id AND x.content LIKE ?
))
```

**Messages d'une conversation** : tri stable par date puis par id.

```sql
SELECT id, conversationId, role, content, thinking, status, createdAt
FROM messages
WHERE conversationId = ?
ORDER BY createdAt ASC, id ASC;
```

**Réparation au démarrage** :

```sql
UPDATE messages SET status = 'STOPPED' WHERE status = 'STREAMING';
```

### 1.5 Migration

`onUpgrade` supprime les trois tables et les recrée. C'est acceptable en développement (version 1),
mais destructif : une vraie application devrait utiliser `ALTER TABLE` ou Room.

## 2. Préférences (`SharedPreferences`)

### 2.1 Réglages — fichier `settings`

| Clé | Type | Défaut |
|---|---|---|
| `server_url` | String | `http://10.0.2.2:11434/` |
| `api_key` | String | `""` |
| `default_model` | String | `""` |
| `temperature` | float | `0.7` (borné 0–2) |
| `system_prompt` | String | `""` |
| `think_enabled` | boolean | `false` |
| `theme_mode` | String | `system` |
| `server_configured` | boolean | `false` |

`10.0.2.2` est l'alias de l'ordinateur hôte vu depuis l'émulateur Android.

### 2.2 Session — fichier `session`

| Clé | Type | Défaut |
|---|---|---|
| `current_user_id` | long | `-1` |

La session ne contient qu'un identifiant : ce n'est **pas** un jeton de sécurité. Si l'utilisateur
efface les données de l'application, la session disparaît aussi.

## 3. API Ollama

### 3.1 Adresse

`Formats.normalizeUrl` garantit une adresse terminée par `/` :

| Saisie | Résultat |
|---|---|
| `localhost:11434` | `http://localhost:11434/` |
| `192.168.1.20:11434/` | `http://192.168.1.20:11434/` |
| `https://ollama.exemple.com` | `https://ollama.exemple.com/` |
| `ftp://…`, `pas une url` | `null` |

### 3.2 Endpoints utilisés

| Méthode | Chemin | Rôle |
|---|---|---|
| `GET` | `api/version` | version d'Ollama |
| `GET` | `api/tags` | modèles installés |
| `POST` | `api/chat` | conversation en streaming |

Toutes les requêtes acceptent un en-tête `Authorization: Bearer <clé>` si une clé est saisie.

### 3.3 Réponse de `GET /api/tags`

```json
{
  "models": [
    {
      "name": "qwen3.5:4b",
      "size": 2700000000,
      "details": { "parameter_size": "4.2B", "quantization_level": "Q4_K_M" },
      "capabilities": ["completion", "thinking"]
    }
  ]
}
```

`ModelInfo.fromJson` tolère les champs absents. `supportsThinking()` teste la présence de `thinking`
dans `capabilities`.

### 3.4 Requête `POST /api/chat`

```json
{
  "model": "qwen3.5:4b",
  "messages": [
    { "role": "system",  "content": "Tu es un assistant utile et concis." },
    { "role": "user",    "content": "Explique les threads en Java." }
  ],
  "stream": true,
  "think": true,
  "options": { "temperature": 0.7 }
}
```

- `think` vaut `false` si le réglage est désactivé ; il est absent si le réglage est actif mais que le
  modèle ne gère pas la réflexion.
- `messages` contient au plus 20 messages utiles (`ChatContextBuilder`).

### 3.5 Réponse en streaming (NDJSON)

Chaque ligne est un objet JSON indépendant :

```json
{"message":{"role":"assistant","content":"Un thread est "},"done":false}
{"message":{"role":"assistant","content":"une unité "},"done":false}
{"message":{"role":"assistant","thinking":"Je dois expliquer simplement."},"done":false}
{"message":{"role":"assistant","content":"d'exécution."},"done":true,"done_reason":"stop"}
```

En cas d'erreur, Ollama peut envoyer :

```json
{"error":"model 'inconnu' not found"}
```

`StreamAccumulator` assemble `content` et `thinking`, ignore les lignes vides ou mal formées, et
signale l'erreur.

### 3.6 Délais

| Appel | Connexion | Lecture |
|---|---|---|
| `probe` (`/api/version`, `/api/tags`) | 5 s | 10 s |
| `openChat` (`/api/chat`) | 10 s | 120 s |

Le délai de lecture du chat est long car un modèle local peut mettre plusieurs secondes à produire le
premier token.

## 4. Erreurs

`ErrorMapper.classify` transforme une exception en catégorie stable, puis `ErrorMapper.of` donne le
texte français.

| Catégorie | Cause typique | Message |
|---|---|---|
| `UNREACHABLE` | `UnknownHostException`, `SocketException` | serveur injoignable |
| `TIMEOUT` | `SocketTimeoutException` | délai dépassé |
| `MODEL_NOT_FOUND` | HTTP 404 ou `"not found"` | modèle introuvable |
| `UNAUTHORIZED` | HTTP 401/403 | clé API refusée |
| `INVALID_URL` | `Formats.normalizeUrl` / `MalformedURLException` | adresse invalide |
| `CLEARTEXT_BLOCKED` | `UnknownServiceException` contenant `CLEARTEXT` | HTTP bloqué |
| `SERVER` | autre code HTTP ≥ 400 | erreur du serveur |
| `EMPTY_RESPONSE` | flux terminé sans texte | réponse vide |
| `NO_MODELS` | `probe` réussi mais liste vide | aucun modèle installé |
| `UNKNOWN` | tout le reste | erreur inconnue |

`ErrorMapper` suit aussi la chaîne de causes (`getCause`) sur quelques niveaux, car les exceptions
réseau sont souvent enveloppées.

## 5. Sécurité

| Point | État actuel | Remarque |
|---|---|---|
| Mot de passe | PBKDF2-HMAC-SHA256, 120 000 itérations, sel aléatoire, comparaison en temps constant | jamais stocké en clair |
| E-mail | unique, normalisé | contrainte SQLite |
| Clé API Ollama | `SharedPreferences` en clair | acceptable en local, à chiffrer en production |
| Transport | `usesCleartextTraffic="true"` | HTTP local pour le développement ; HTTPS recommandé hors LAN |
| Base SQLite | non chiffrée | données locales, pas de secret fort |
| Session | simple `userId` | pas un jeton d'authentification |

`minSdk 26` est nécessaire pour `PBKDF2WithHmacSHA256` et `java.util.Base64`.
