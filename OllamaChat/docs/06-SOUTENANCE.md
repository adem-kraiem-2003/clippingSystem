# 06 — Soutenance technique

## 1. Pitch en 30 secondes

« OllamaChat est un client Android qui permet de discuter avec un modèle de langage exécuté
localement par Ollama, sans envoyer les données à un service cloud. L'application gère des comptes
locaux, configure l'adresse du serveur, affiche la réponse du modèle **token par token** en streaming,
et conserve tout l'historique en SQLite sur le téléphone. Le code est découpé en trois couches :
interface, métier/données, outils. »

## 2. Choix techniques et justifications

| Choix | Pourquoi | Alternative |
|---|---|---|
| Java 11 | imposé par le module / simplicité pour un PFA | Kotlin |
| `minSdk 26` | `PBKDF2WithHmacSHA256` et `java.util.Base64` demandent Android 8 | descendre avec une bibliothèque de hachage |
| `targetSdk 36` | Android 17 (API 37) restreint le réseau local sans permission dédiée | `ACCESS_LOCAL_NETWORK` + API 37 |
| Aucun backend | confidentialité, coût nul, adaptation au PFA | API REST + base distante |
| SQLite (`SQLiteOpenHelper`) | schéma simple et visible, aucune génération de code | Room |
| `SharedPreferences` | quelques réglages seulement, accès synchrone | DataStore |
| `HttpURLConnection` | zéro dépendance, contrôle total des timeouts et du streaming | OkHttp / Retrofit |
| Lecture NDJSON manuelle | le format est simple : une ligne = un objet JSON | bibliothèque de streaming |
| `Threads` | règle Android : pas de réseau sur le fil principal | `ExecutorService`, coroutines |
| Callbacks | peu d'états, pas de cycle de vie complexe | `LiveData`, `Flow` |
| Singletons ciblés | une base, une session, une génération | injection de dépendances |
| `RecyclerView` | listes longues de messages/conversations | `ListView` |
| `findViewById` | code explicite, sans génération | ViewBinding |

## 3. Architecture en une phrase

`ui` affiche et délègue ; `data` décide et persiste ; `util` outille. Aucune flèche ne remonte de
`data` vers `ui`, ce qui rend les classes de `util` et une partie de `data` testables sans Android.

## 4. Points forts à montrer

1. **Streaming réel** : la réponse s'écrit au fur et à mesure, pas d'attente du texte complet.
2. **Annulation propre** : le bouton Arrêter conserve le texte déjà reçu (`STOPPED`).
3. **Reprise après rotation** : `ChatManager` survit, l'écran se réabonne.
4. **Séparation des comptes** : chaque requête SQL filtre par `userId`.
5. **Sécurité du mot de passe** : PBKDF2 + sel, comparaison en temps constant.
6. **Gestion d'erreurs centralisée** : une exception → une catégorie → un message français.
7. **Tests unitaires** : 63 méthodes sur les classes pures.
8. **Aucun secret dans le code** : la clé API est saisie par l'utilisateur.

## 5. Limites connues (à assumer)

| Limite | Explication | Amélioration |
|---|---|---|
| HTTP en clair | `usesCleartextTraffic="true"` pour Ollama sur le LAN | HTTPS + configuration réseau stricte |
| Clé API en clair | `SharedPreferences` non chiffrées | `EncryptedSharedPreferences` |
| Base non chiffrée | SQLite local | SQLCipher |
| Un thread par tâche | `new Thread` à chaque appel | pool `ExecutorService` |
| Lectures SQLite sur le fil principal | listes et messages relus dans les Activities | déplacer dans `Threads.io` |
| `onUpgrade` destructif | version 1, supprime et recrée | migrations `ALTER TABLE` / Room |
| Pas de pagination | l'historique charge tout | `LIMIT/OFFSET` + `Paging` |
| Pas de tests UI | Activities non couvertes | Espresso / Robolectric |
| Pas de mode hors ligne | Ollama doit être joignable | cache local des réponses |

## 6. Questions probables et réponses courtes

**Pourquoi ne pas utiliser un backend ?**
Le sujet est un client Ollama. Les comptes et l'historique restent privés, et le PFA ne dépend d'aucun
serveur à déployer. Un backend aurait ajouté authentification distante, synchronisation et coût.

**Où est stocké le mot de passe ?**
Nulle part en clair. On stocke un sel aléatoire de 16 octets et le résultat de PBKDF2-HMAC-SHA256
(120 000 itérations, 256 bits), en Base64. La vérification utilise `MessageDigest.isEqual`.

**Pourquoi PBKDF2 et pas SHA-256 ?**
SHA-256 seul est trop rapide : un attaquant peut tester des milliards de mots de passe. PBKDF2 ajoute
un sel (contre les tables précalculées) et des itérations (contre la force brute).

**Pourquoi SQLite et pas Room ?**
Le schéma tient en trois tables. `SQLiteOpenHelper` reste lisible et ne demande ni annotation
processor ni génération de code. Room serait la première amélioration pour les migrations.

**Pourquoi `SharedPreferences` et pas DataStore ?**
Les réglages sont peu nombreux et lus de façon synchrone au démarrage. DataStore apporte l'asynchrone
et la sûreté de type, mais ajoute de la complexité ici.

**Comment fonctionne le streaming ?**
Ollama répond en NDJSON : chaque ligne est un objet JSON. `BufferedReader.readLine()` lit une ligne,
`StreamAccumulator.feed()` ajoute `message.content`, et tous les 120 ms le texte est écrit en base et
l'écran est notifié.

**Pourquoi `HttpURLConnection` et pas Retrofit/OkHttp ?**
Le besoin est un `POST` avec lecture ligne par ligne. `HttpURLConnection` évite une dépendance et
permet de régler finement les timeouts. OkHttp serait plus confortable pour TLS et les intercepteurs.

**Comment l'interface ne se fige-t-elle pas ?**
Tout appel réseau ou hachage part dans `Threads.io(...)` (nouveau thread). Les résultats
reviennent par `Threads.postMain(...)`, donc les vues ne sont touchées que sur le fil principal.

**Comment fonctionne le bouton Arrêter ?**
`cancelRequested` passe à vrai (volatile) et la connexion est déconnectée. La boucle de lecture
s'arrête ; si du texte a été reçu, il est conservé avec le statut `STOPPED`, sinon le message
placeholder est supprimé.

**Comment sait-on qu'un modèle « réfléchit » ?**
`GET /api/tags` renvoie `capabilities`. `ModelInfo.supportsThinking()` teste la présence de
`thinking`. On n'envoie `think: true` que si le réglage est actif et le modèle compatible.

**Comment les conversations sont-elles isolées par compte ?**
Chaque conversation porte un `userId`, chaque requête filtre `WHERE userId = ?`, et les clés
étrangères sont en cascade. La session ne contient que l'identifiant du compte courant.

**Que se passe-t-il pendant une rotation d'écran ?**
`ChatManager` est un singleton : la génération continue. `ChatActivity` sauvegarde `conversationId` et
`model`, puis se réabonne dans `onStart`. Aucun message n'est perdu.

**Pourquoi une seule génération à la fois ?**
`ChatManager.begin()` refuse un second envoi tant que `generating` est vrai. Cela évite deux écritures
concurrentes sur la même conversation et simplifie l'interface (un bouton Envoyer/Arrêter).

**Pourquoi `targetSdk 36` alors que `compileSdk` est 37 ?**
Android 17 (API 37) restreint l'accès au réseau local sans permission dédiée. Rester en 36 évite de
casser l'accès à `10.0.2.2` / à l'IP du PC pendant la démonstration.

**Que se passe-t-il si l'application est tuée pendant une réponse ?**
Au démarrage, `OllamaChatApp` exécute `UPDATE messages SET status = 'STOPPED' WHERE status =
'STREAMING'`. La réponse partielle n'est pas perdue et l'interface ne reste pas bloquée sur « écrit… ».

**Le prompt système est-il renvoyé à chaque requête ?**
Oui. L'API Ollama est sans état : `ChatContextBuilder` reconstruit le contexte à chaque appel, avec le
prompt système en premier et au plus 20 messages utiles.

**Pourquoi ne pas renvoyer la réflexion du modèle ?**
Elle sert à l'affichage, pas au contexte. La renvoyer gaspillerait des tokens et pourrait perturber le
modèle. `ChatContextBuilder` construit des copies `role + content` uniquement.

## 7. Plan de démonstration (6 à 8 minutes)

1. **Lancement** : `WelcomeActivity`, création d'un compte.
2. **Serveur** : saisir `10.0.2.2:11434`, tester, montrer la version et la liste des modèles.
3. **Chat** : envoyer une question, montrer le streaming, la réflexion, un bloc de code, la copie.
4. **Arrêt** : relancer une réponse longue, appuyer sur Arrêter, montrer le statut `STOPPED`.
5. **Modèle** : ouvrir le sélecteur, changer de modèle, montrer le badge « Réflexion ».
6. **Historique** : nouvelle conversation, recherche, renommage, suppression.
7. **Réglages** : température, prompt système, thème clair/sombre.
8. **Comptes** : déconnexion, reconnexion, vérifier que l'historique est propre à chaque compte.
9. **Tests** : lancer `.\gradlew.bat :app:testDebugUnitTest` et montrer le rapport.

## 8. Où regarder dans le code

| Sujet | Fichier | Méthode |
|---|---|---|
| Cœur du streaming | `data/manager/ChatManager.java` | `generate(...)` |
| Parsing NDJSON | `data/remote/StreamAccumulator.java` | `feed(String)` |
| Requête HTTP | `data/remote/OllamaApi.java` | `openChat`, `buildChatBody` |
| Contexte envoyé | `data/manager/ChatContextBuilder.java` | `build(...)` |
| Schéma SQL | `data/local/AppDatabase.java` | `onCreate` |
| Authentification | `data/auth/AuthManager.java` | `signIn`, `signUp` |
| Hachage | `data/auth/PasswordHasher.java` | `hash`, `verify` |
| Rendu des messages | `ui/chat/MessageAdapter.java` | `renderContent`, `bindThinking` |
| Threads | `util/Threads.java` | `io`, `postMain` |
| Erreurs | `util/ErrorMapper.java` | `classify` |

## 9. Vocabulaire à maîtriser

- **NDJSON** : « Newline Delimited JSON », un objet JSON par ligne.
- **Streaming** : recevoir et afficher la réponse pendant sa génération.
- **Token** : fragment de texte produit par le modèle.
- **PBKDF2** : fonction de dérivation de clé lente, avec sel et itérations.
- **Sel** : valeur aléatoire ajoutée au mot de passe avant hachage.
- **Clé étrangère en cascade** : supprimer le parent supprime les enfants.
- **Edge-to-edge** : dessiner sous les barres système, compensées par des marges.
- **Singleton** : une seule instance pour toute l'application.
- **Callback** : fonction appelée quand le travail est terminé.
- **Fil principal** : thread qui dessine l'interface ; jamais de réseau dessus.

## 10. Commandes utiles le jour J

```powershell
# Vérifier que le serveur Ollama répond
curl http://localhost:11434/api/version
curl http://localhost:11434/api/tags

# Compiler et tester
.\gradlew.bat :app:assembleDebug
.\gradlew.bat :app:testDebugUnitTest

# Installer
.\gradlew.bat :app:installDebug
```
