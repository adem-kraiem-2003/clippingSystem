# Scripts de vérification (propres à la machine de développement du 21/11/2026)

Android Studio / le SDK Android n'étaient pas installés : ces scripts servent à vérifier le plus possible sans eux. Ils contiennent des **chemins absolus** (JRE Java 25 de l'extension VS Code `redhat.java`, cache `~/.gradle`, dossier temporaire de session) : à adapter avant de les rejouer.

| Script | Rôle |
|---|---|
| `check_res.py` | Contrôle statique des ressources XML : bien formé, références `@color`/`@style`/`@string`/`@id`… résolues, clair/sombre cohérents. |
| `run_jvm_tests.sh` | Compile les classes pures + les tests, lance JUnit (JAR JUnit/Gson/annotations du cache Gradle). |
| `gen_stubs.py` + `prep_libs.py` + `run_android_check.sh` | Compilation de **substitution** de tout le code : doublures `android.*` / Material / Retrofit / OkHttp / Markwon, `R.java` et classes ViewBinding générés depuis les vrais XML, vrais JAR AndroidX. Vérifie la cohérence interne, pas la conformité aux vraies API. |

Dès qu'Android Studio est installé, `gradlew testDebugUnitTest` et `gradlew assembleDebug` remplacent tout cela.
