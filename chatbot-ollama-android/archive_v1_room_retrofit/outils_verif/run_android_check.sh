#!/bin/bash
# Verification de substitution du code Android : javac contre des doublures + vrais JAR AndroidX (voir gen_stubs.py).
set -u
SP="/c/Users/Gigabyte/AppData/Local/Temp/claude/f08f6f8c6c6d3b5a/87e703f0-6096-4eee-bd7d-e305ee829e91/scratchpad"
JAVA="/c/Users/Gigabyte/.vscode/extensions/redhat.java-1.58.0-win32-x64/jre/25.0.4.1-win32-x86_64/bin/java.exe"
MAIN="/d/clippingsystem/chatbot-ollama-android/app/src/main/java"
w() { cygpath -w "$1"; }

python -I "$SP/gen_stubs.py" || exit 1
python -I "$SP/prep_libs.py" | head -30 || exit 1

CP=$(cat "$SP/android_check/libs/classpath.txt")
FILES="$SP/android_check/sources.txt"
{ find "$MAIN" -name "*.java"; find "$SP/android_check/stubs" "$SP/android_check/gen" -name "*.java"; } | while read -r f; do echo "\"$(w "$f" | sed 's#\\#/#g')\""; done > "$FILES"
echo "fichiers a compiler : $(wc -l < "$FILES")"

rm -rf "$SP/android_check/out"; mkdir -p "$SP/android_check/out"
"$JAVA" -m jdk.compiler/com.sun.tools.javac.Main -proc:none -encoding UTF-8 -Xmaxerrs 3000 -Xmaxwarns 3000 \
  -Xlint:-classfile,-processing,-serial,-deprecation -implicit:none \
  -d "$(w "$SP/android_check/out")" -cp "$CP" @"$(w "$FILES")" > "$SP/android_check/javac.log" 2>&1
echo "javac exit=$?"
echo "--- resume ---"
grep -cE "error:" "$SP/android_check/javac.log" | sed 's/^/erreurs : /'
echo "erreurs dans le code de l'application :"
grep -E "app\\\\src\\\\main\\\\java.*error:" "$SP/android_check/javac.log" | wc -l
echo "erreurs dans les doublures/liaisons generees (a corriger dans gen_stubs.py) :"
grep -E "android_check.*error:" "$SP/android_check/javac.log" | wc -l
