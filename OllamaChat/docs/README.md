# OllamaChat — documentation technique

Application Android (Java) de chat local avec un serveur **Ollama**. Projet de Fin d'Années (PFA).

## Ce dossier

| Fichier | Contenu |
|---|---|
| [00-FICHE-EXPRESS.md](00-FICHE-EXPRESS.md) | explication en 2 minutes + 8 questions/réponses |
| [01-ARCHITECTURE.md](01-ARCHITECTURE.md) | couches, packages, threading, navigation, cycle de vie |
| [02-FONCTIONNEMENT.md](02-FONCTIONNEMENT.md) | parcours utilisateur et flux internes (auth, serveur, chat, historique) |
| [03-DONNEES-ET-RESEAU.md](03-DONNEES-ET-RESEAU.md) | schéma SQLite, préférences, API Ollama, erreurs, sécurité |
| [04-CLASSES.md](04-CLASSES.md) | catalogue des classes, rôle et dépendances |
| [05-TESTS.md](05-TESTS.md) | tests unitaires (63 méthodes) |
| [06-SOUTENANCE.md](06-SOUTENANCE.md) | choix justifiés, limites, questions/réponses, plan de démo |

## En une phrase

L'utilisateur crée un compte local, configure l'adresse de son serveur Ollama, puis discute avec un modèle en streaming ; l'historique est stocké en SQLite sur l'appareil.

## Caractéristiques

- Java 11, `minSdk 26`, `targetSdk 36`, `compileSdk 37`.
- Aucun backend : comptes, conversations et réglages restent sur le téléphone.
- Ollama appelé en HTTP(S) sur le réseau local ; la réponse **NDJSON** est lue ligne par ligne.
- 10 classes de tests unitaires JVM (63 méthodes), exécutables sans émulateur.

## Commandes

```powershell
# Compiler l'APK de debug
.\gradlew.bat :app:assembleDebug

# Lancer les tests unitaires
.\gradlew.bat :app:testDebugUnitTest

# Installer sur un appareil/émulateur connecté
.\gradlew.bat :app:installDebug
```

Si `JAVA_HOME` n'est pas défini, utiliser le JDK d'Android Studio :
`C:\Program Files\Android\Android Studio\jbr`.

## Carte du code

```
app/src/main/java/com/example/ollamachat/
├── OllamaChatApp.java
├── data/
│   ├── auth/        comptes et session
│   ├── local/       SQLite
│   ├── model/       objets métier
│   ├── prefs/       réglages
│   ├── remote/      HTTP + flux Ollama
│   └── manager/     orchestration (chat, modèles)
├── ui/
│   ├── auth/        bienvenue, connexion, inscription
│   ├── chat/        chat, messages, sélecteur de modèle
│   ├── history/     historique
│   ├── server/      configuration serveur
│   └── settings/    paramètres
└── util/            Threads, ErrorMapper, Formats, UiKit, MarkdownSplitter, Callback
```

## Règle de lecture du code

- `ui/` ne contient **aucun** appel HTTP ni SQL direct : elle appelle des managers.
- `data/` ne connaît **aucune** vue Android (sauf `Context` pour ouvrir la base ou les préférences).
- `util/` ne dépend pas de `ui/` ; plusieurs classes y sont **pures** (testables sur la JVM).
