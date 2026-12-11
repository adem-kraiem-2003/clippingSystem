#!/bin/bash
# Compile et execute les tests JVM de la logique pure d'OllamaChat (sans Android).
# Java : JRE Temurin 25 de l'extension VS Code (contient le module jdk.compiler). Bibliotheques : cache Gradle local.
set -u
JAVA="/c/Users/Gigabyte/.vscode/extensions/redhat.java-1.58.0-win32-x64/jre/25.0.4.1-win32-x86_64/bin/java.exe"
M="$HOME/.gradle/caches/modules-2/files-2.1"
APP="/d/clippingsystem/chatbot-ollama-android/app/src"
OUT="/c/Users/Gigabyte/AppData/Local/Temp/claude/f08f6f8c6c6d3b5a/87e703f0-6096-4eee-bd7d-e305ee829e91/scratchpad/jvm_build"

pick() { find "$M/$1" -name "$2" ! -name "*sources*" ! -name "*javadoc*" 2>/dev/null | sort | tail -1; }
GSON=$(pick com.google.code.gson/gson "gson-2.10.1.jar")
JUNIT=$(pick junit/junit "junit-4.13.2.jar")
HAM=$(pick org.hamcrest/hamcrest-core "hamcrest-core-1.3.jar")
ANNO=$(pick androidx.annotation/annotation "annotation-1.3.0.jar")
ROOM=$(pick androidx.room/room-common "room-common-2.6.1.jar")
echo "gson=$GSON"; echo "junit=$JUNIT"; echo "hamcrest=$HAM"; echo "annotation=$ANNO"; echo "room-common=$ROOM"
for j in "$GSON" "$JUNIT" "$HAM" "$ANNO" "$ROOM"; do [ -f "$j" ] || { echo "JAR MANQUANT : $j"; exit 2; }; done

w() { cygpath -w "$1"; }
CP="$(w "$GSON");$(w "$JUNIT");$(w "$HAM");$(w "$ANNO");$(w "$ROOM")"

rm -rf "$OUT"; mkdir -p "$OUT/main" "$OUT/test"
J="com/example/ollamachat"
MAIN_FILES=(
  "$APP/main/java/$J/util/ErrorMapper.java" "$APP/main/java/$J/util/TitleHelper.java"
  "$APP/main/java/$J/util/UrlNormalizer.java" "$APP/main/java/$J/util/MarkdownSplitter.java"
  "$APP/main/java/$J/util/ModelFormat.java"
  "$APP/main/java/$J/data/auth/Validators.java" "$APP/main/java/$J/data/auth/PasswordHasher.java"
  "$APP/main/java/$J/data/remote/ApiException.java" "$APP/main/java/$J/data/remote/InvalidUrlException.java"
  "$APP/main/java/$J/data/remote/StreamAccumulator.java"
  "$APP/main/java/$J/data/repository/ChatContextBuilder.java"
  "$APP/main/java/$J/data/local/entity/MessageEntity.java"
  "$APP/main/java/$J/data/local/entity/ConversationEntity.java"
  "$APP/main/java/$J/data/local/entity/UserEntity.java"
)
for f in "$APP"/main/java/$J/data/remote/dto/*.java; do MAIN_FILES+=("$f"); done
WIN_MAIN=(); for f in "${MAIN_FILES[@]}"; do WIN_MAIN+=("$(w "$f")"); done

echo "--- compilation du code principal (${#MAIN_FILES[@]} fichiers) ---"
"$JAVA" -m jdk.compiler/com.sun.tools.javac.Main -proc:none -Xlint:all,-classfile,-serial -encoding UTF-8 \
  -d "$(w "$OUT/main")" -cp "$CP" "${WIN_MAIN[@]}" || { echo "ECHEC compilation main"; exit 1; }

WIN_TEST=(); TEST_CLASSES=()
while IFS= read -r f; do
  WIN_TEST+=("$(w "$f")")
  cls=${f#"$APP/test/java/"}; cls=${cls%.java}; TEST_CLASSES+=("${cls//\//.}")
done < <(find "$APP/test/java" -name "*Test.java" | sort)
echo "--- compilation des tests (${#WIN_TEST[@]} classes) ---"
"$JAVA" -m jdk.compiler/com.sun.tools.javac.Main -proc:none -Xlint:all,-classfile,-serial -encoding UTF-8 \
  -d "$(w "$OUT/test")" -cp "$(w "$OUT/main");$CP" "${WIN_TEST[@]}" || { echo "ECHEC compilation tests"; exit 1; }

echo "--- execution JUnit ---"
"$JAVA" -Dfile.encoding=UTF-8 -cp "$(w "$OUT/test");$(w "$OUT/main");$CP" org.junit.runner.JUnitCore "${TEST_CLASSES[@]}"
echo "exit=$?"
