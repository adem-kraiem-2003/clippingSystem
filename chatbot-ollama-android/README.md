# OllamaChat — projet Développement Android (Java + XML + API Ollama)

Application Android de chatbot avec comptes utilisateurs (bienvenue, inscription, connexion) qui discute avec un modèle Ollama (réponse en streaming), avec historique local (SQLite) séparé par compte. **Outils de base d'Android uniquement** : pas de Room, Retrofit, ViewModel ni ViewBinding.

## Avancement

| Étape | Statut | Fichier / dossier |
|---|---|---|
| J0 Cahier des charges (v1.1, avec authentification) | ✅ rédigé — à valider | `docs/01_cahier_des_charges.md` |
| J1 Conception technique | ✅ rédigée (pile initiale, voir note en tête du fichier) | `docs/02_conception.md` |
| J1 Prompts Stitch | ✅ utilisés — gardés pour régénérer | `docs/03_prompts_stitch.md` |
| J2 Maquettes Stitch | 🟡 12 reçues, clair uniquement ; manquent : modes sombres, S8b, S2d | `maquettes/` |
| J3 Conversion maquettes → XML | 🟡 faite, vérifiée statiquement, jamais rendue | `app/src/main/res/` · `docs/04_ecarts_maquettes.md` |
| J4–J5 Code Java **version 2 (basique)** | 🟡 **écrit** (45 fichiers) — 60 tests JVM OK, SQL validé par SQLite, 106 `findViewById` vérifiés, compilation de substitution OK ; **jamais compilé par Gradle ni lancé** | `app/src/main/java/` · `docs/06_code_java.md` |
| J5b Finitions : en-tête du chat réorganisé, accueil animé, bord à bord, transitions | ✅ compilé, 63 tests OK, vérifié sur l'émulateur (chat, historique, paramètres) | `docs/07_comprendre_le_code.md` §6 bis |
| J6 Premier build et recette sur émulateur | 🟡 build OK, connexion Ollama OK, envoi et réponse OK ; recette T-01 à T-22 à dérouler | `docs/05_integration_android_studio.md` · recette : `01_cahier_des_charges.md` §11 |
| J7 APK + rapport | ⏳ | — |

Version 1 du code (Room, Retrofit, ViewModel, Markwon) conservée dans `archive_v1_room_retrofit/` : ne pas modifier.

**Pour comprendre le code** : `docs/07_comprendre_le_code.md` (notions Android, parcours d'un message, ordre de lecture, exercices).

## Écrans

| # | Écran | Activité | | # | Écran | Activité |
|---|---|---|---|---|---|---|
| S6 | Bienvenue | `WelcomeActivity` | | S3 | Historique | `HistoryActivity` |
| S7 | Connexion | `SignInActivity` | | S4 | Paramètres | `SettingsActivity` |
| S8 | Inscription | `SignUpActivity` | | S5 | Sélecteur de modèle | `ModelPickerDialog` |
| S1 | Configuration du serveur | `ServerSetupActivity` | | S2 | Chat | `ChatActivity` |

Parcours : **S6 → S8 ou S7 → S1 (si serveur non configuré) → S2**.

## Décisions prises par défaut (à confirmer ou corriger)

1. Nom provisoire **OllamaChat**, package `com.example.ollamachat`, `minSdk 26`.
2. **Pile de base** : `HttpURLConnection` + `org.json`, `SQLiteOpenHelper`, Activities avec `Thread` + `Handler`, `findViewById`, texte brut (blocs de code mis en forme). Dépendances Gradle : appcompat, material, constraintlayout, recyclerview.
3. **Authentification locale** (SQLite + PBKDF2 + sel) derrière `AuthRepository` : bascule possible vers Firebase Auth. Pas de « mot de passe oublié » en local.
4. Réglages (serveur, modèle, thème) communs à l'appareil ; seules les conversations sont séparées par compte.
5. Interface en français (`strings.xml`), prête pour l'anglais.
6. Réflexion des modèles (`thinking`) désactivée par défaut (`think:false`).
7. HTTP en clair autorisé (développement sur réseau local).
8. Éléments des maquettes Stitch retirés (barre de navigation du bas, « Chiffrement de bout en bout » — faux —, « Mot de passe oublié »…) : `docs/04_ecarts_maquettes.md`.
9. Pas d'envoi d'images, pas de voix, pas de compte en ligne (hors périmètre v1.0).

## État de la machine (21/11/2026)

- Ollama 0.40.16 actif sur `localhost:11434` ; modèles `qwen3.5:4b` (réflexif) et `qwen2.5-coder:7b`.
- **Android Studio installé** (build 262, SDK Android 37, émulateur `Medium_Phone_API_37.0`). Un projet vide généré par le wizard a déjà été compilé et lancé sur l'émulateur : la chaîne Gradle/SDK fonctionne.
- **Projet Android Studio : `D:\clippingsystem\OllamaChat\`** (Kotlin DSL, AGP 9.5.2, Gradle 9.6.0, `minSdk 26`). Il contient le squelette généré par Studio + nos fichiers copiés (45 classes Java, 96 fichiers `res/`, 12 tests). Ce dossier-ci (`chatbot-ollama-android/`) reste la source documentée.
- Les vérifications faites avant Android Studio sont dans `outils_verif/`.

## Prochaine action

1. Dans Android Studio : ouvrir `D:\clippingsystem\OllamaChat` (File › Open), laisser la synchronisation Gradle télécharger `recyclerview:1.3.2` et `org.json:20240303`.
2. *Build › Make Project*. Me transmettre telle quelle toute erreur (ou me dire de lancer `gradlew assembleDebug` ici, après ton accord pour le téléchargement des 2 dépendances).
3. Lancer sur l'émulateur, puis dérouler la recette (T-01 à T-22) avec Ollama allumé (adresse du serveur : `http://10.0.2.2:11434`).
