# Scripts de vérification (propres à la machine de développement du 21/11/2026)

Android Studio / le SDK Android n'étaient pas installés : ces scripts servent à vérifier le plus possible sans eux. Ils contiennent des **chemins absolus** (JRE Java 25 de l'extension VS Code `redhat.java`, cache `~/.gradle`, dossier temporaire de session) : à adapter avant de les rejouer. La version 1 de ces scripts (pile Room/Retrofit) est dans `archive_v1_room_retrofit/outils_verif/`.

| Script | Rôle |
|---|---|
| `check_res.py` | Contrôle statique des ressources XML : bien formé, références `@color`/`@style`/`@string`/`@id`… résolues, clair/sombre cohérents. |
| `check_views.py` | Chaque `findViewById(R.id.x)` du Java : l'identifiant existe dans un layout et le type Java est compatible avec la balise XML (sinon `ClassCastException` au lancement). |
| `check_sql.py` | Lit le SQL de `DatabaseHelper.java` et l'exécute dans le vrai moteur SQLite : schéma, compilation des requêtes, e-mail unique, cascade, aperçu / recherche de l'historique. |
| `run_jvm_tests.sh` | Compile les classes pures + les tests, lance JUnit (JUnit et `org.json` du cache Gradle). |
| `gen_stubs.py` + `prep_libs.py` + `run_android_check.sh` | Compilation de **substitution** de tout le code : doublures `android.*` / Material / `org.json`, `R.java` généré depuis les vrais XML, vrais JAR AndroidX. Vérifie la cohérence interne, pas la conformité aux vraies API. |

Dès qu'Android Studio est installé, `gradlew testDebugUnitTest` et `gradlew assembleDebug` remplacent la plupart de ces scripts.
