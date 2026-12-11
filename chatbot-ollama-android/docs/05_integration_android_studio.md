# Faire fonctionner OllamaChat dans Android Studio

Android Studio n'est pas installé sur la machine de développement (21/11/2026) : c'est à vous de l'ouvrir. Le projet n'utilise que des **outils de base d'Android** (voir `06_code_java.md` §1). Ce dossier contient tout ce qui est propre à l'application ; le squelette Gradle (wrapper, `settings.gradle`, `build.gradle` racine) est généré par Android Studio.

## 1. Créer le projet
*File › New › New Project › **Empty Views Activity***
- Name : `OllamaChat` · Package name : `com.example.ollamachat` · Language : **Java** · Minimum SDK : **API 26** · Build configuration language : Groovy (ou Kotlin DSL, voir §3).

## 2. Copier les fichiers
Depuis `chatbot-ollama-android/` vers le projet créé :

| Source (ce dossier) | Destination | Remarque |
|---|---|---|
| `app/src/main/AndroidManifest.xml` | `app/src/main/AndroidManifest.xml` | Remplace le fichier généré. |
| `app/src/main/java/com/example/ollamachat/**` | `app/src/main/java/com/example/ollamachat/` | **Supprimer d'abord** `MainActivity.java`. |
| `app/src/main/res/**` | `app/src/main/res/` | Accepter de remplacer `values/colors.xml`, `themes.xml`, `strings.xml`. Garder les `mipmap-*` générés. |
| `app/src/test/java/**` | `app/src/test/java/` | 12 classes de test. |

**À supprimer dans le projet généré** :
- `res/values-night/themes.xml` (le clair/sombre vient de `values/themes.xml` + `values-night/colors.xml`) ;
- `res/layout/activity_main.xml` et `MainActivity.java` ;
- `app/src/test/.../ExampleUnitTest.java` (facultatif).

**Ne copiez pas `app/build.gradle`** : c'est un exemple. Son bloc `android { }` et ses numéros de version dépendent de *votre* Android Studio.

## 3. Dépendances (seule modification de `app/build.gradle`)
Dans le `app/build.gradle` **généré**, vérifier `minSdk 26` dans `defaultConfig`, et ajouter dans `dependencies` :

```groovy
implementation 'androidx.recyclerview:recyclerview:1.3.2'
testImplementation 'org.json:json:20240303'
```
Kotlin DSL (`build.gradle.kts`) :
```kotlin
implementation("androidx.recyclerview:recyclerview:1.3.2")
testImplementation("org.json:json:20240303")
```
`appcompat`, `material`, `constraintlayout` et `junit` sont déjà là. Aucune autre bibliothèque n'est nécessaire.

Puis *File › Sync Project with Gradle Files*, puis *Build › Make Project*.

> **Si la compilation échoue** : copier le message d'erreur de la fenêtre *Build* tel quel. Le code n'a jamais été compilé par Android Studio (voir `06_code_java.md` §5).

## 4. Prérequis côté Ollama
```powershell
ollama list            # qwen3.5:4b et qwen2.5-coder:7b doivent apparaître
```
- **Émulateur** : adresse `http://10.0.2.2:11434` (déjà préremplie).
- **Téléphone USB** : `adb reverse tcp:11434 tcp:11434`, puis adresse `http://localhost:11434`.
- **Téléphone en Wi-Fi** : voir `02_conception.md` §9 (`OLLAMA_HOST=0.0.0.0:11434` + pare-feu).

## 5. Police Plus Jakarta Sans (optionnel, 1 minute)
*Resource Manager › + › Font…* (ou le champ `fontFamily` de l'éditeur Design › *More Fonts…*) › **Plus Jakarta Sans** › *Add font to project*. Puis remplacer `sans-serif` et `sans-serif-medium` par `@font/plus_jakarta_sans` dans `values/themes.xml` et `values/styles.xml`. Tant que ce n'est pas fait, la police système est utilisée.

## 6. Premier essai
1. Lancer sur l'émulateur → page de bienvenue → **Créer un compte** (mot de passe : 8 caractères, une lettre, un chiffre).
2. Écran S1 : **Tester le serveur** doit afficher « Serveur joignable · Ollama 0.40.16 · 2 modèles trouvés » → **Commencer**.
3. Écrire un message : la réponse doit apparaître **petit à petit** ; essayer **Arrêter**, changer de modèle (puce en haut), ouvrir l'historique, passer en mode sombre dans les paramètres, fermer puis rouvrir l'application.
4. Scénarios de recette complets : `01_cahier_des_charges.md` §11 (T-01 à T-22).

## 7. Si quelque chose ne marche pas
| Symptôme | Cause probable |
|---|---|
| « Serveur injoignable » depuis l'émulateur | Ollama éteint, ou adresse autre que `http://10.0.2.2:11434`. |
| « Le serveur met trop de temps à répondre » alors qu'Ollama répond sur le PC | `targetSdk = 37` : Android 17 bloque le réseau local (`10.0.2.2`, `192.168.x.x`) sans la permission `ACCESS_LOCAL_NETWORK`. Mettre `targetSdk = 36` dans `app/build.gradle.kts` (corrigé et vérifié le 21/11/2026 sur l'émulateur API 37). |
| « Connexion HTTP bloquée par la configuration de l'application » | `android:usesCleartextTraffic="true"` absent du manifeste copié. |
| Plantage au lancement avec `Resources$NotFoundException` / `InflateException` | Fichier `res/` mal copié, ou `values-night/themes.xml` généré non supprimé. |
| Écran blanc après l'inscription | `minSdk` inférieur à 26 (hachage de mot de passe indisponible). |
| La réponse arrive d'un seul coup, à la fin | Le streaming n'est pas lisible ligne par ligne sur cet appareil : me le dire. |
