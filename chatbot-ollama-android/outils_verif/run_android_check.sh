#!/bin/bash
# Verification de substitution du code Android : javac contre des doublures + vrais JAR AndroidX (voir gen_stubs.py).
set -u
SP="/c/Users/Gigabyte/AppData/Local/Temp/claude/f08f6f8c6c6d3b5a/87e703f0-6096-4eee-bd7d-e305ee829e91/scratchpad"
V2="$SP/v2"; WORK="$SP/android_check_v2"
JAVA="/c/Users/Gigabyte/.vscode/extensions/redhat.java-1.58.0-win32-x64/jre/25.0.4.1-win32-x86_64/bin/java.exe"
MAIN="/d/clippingsystem/chatbot-ollama-android/app/src/main/java"
w() { cygpath -w "$1"; }

python -I "$V2/gen_stubs.py" || exit 1
# Vrais JAR AndroidX : on reutilise prep_libs.py de la v1 (ecrit dans android_check/libs)
[ -f "$SP/android_check/libs/classpath.txt" ] || python -I "$SP/prep_libs.py" > /dev/null
CP=$(cat "$SP/android_check/libs/classpath.txt")
FILES="$WORK/sources.txt"
{ find "$MAIN" -name "*.java"; find "$WORK/stubs" "$WORK/gen" -name "*.java"; } | while read -r f; do echo "\"$(w "$f" | sed 's#\\#/#g')\""; done > "$FILES"
echo "fichiers a compiler : $(wc -l < "$FILES")"

mkdir -p "$WORK/out"
"$JAVA" -m jdk.compiler/com.sun.tools.javac.Main -proc:none -encoding UTF-8 -Xmaxerrs 3000 -Xmaxwarns 3000 \
  -Xlint:-classfile,-processing,-serial,-deprecation -implicit:none \
  -d "$(w "$WORK/out")" -cp "$CP" @"$(w "$FILES")" > "$WORK/javac.log" 2>&1
echo "javac exit=$?"
echo "erreurs (total)                         : $(grep -c 'error:' "$WORK/javac.log")"
echo "erreurs dans le code de l'application   : $(grep -E 'app\\src\\main\\java.*error:' "$WORK/javac.log" | wc -l)"
echo "erreurs dans les doublures (mon harnais): $(grep -E 'android_check_v2.*error:' "$WORK/javac.log" | wc -l)"
