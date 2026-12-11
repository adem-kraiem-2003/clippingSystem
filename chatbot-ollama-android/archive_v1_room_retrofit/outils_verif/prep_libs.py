"""Rassemble les vrais JAR AndroidX / Gson / Kotlin du cache Gradle (une seule version par artefact, la plus recente).
Les .aar sont ouverts pour en extraire classes.jar. Ecrit la liste dans libs/classpath.txt (separateur ;)."""
import re
import shutil
import zipfile
from pathlib import Path

CACHE = Path.home() / ".gradle/caches/modules-2/files-2.1"
OUT = Path(r"C:\Users\Gigabyte\AppData\Local\Temp\claude\f08f6f8c6c6d3b5a\87e703f0-6096-4eee-bd7d-e305ee829e91\scratchpad\android_check\libs")
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)

WANT_GROUPS = lambda g: g.startswith("androidx.") or g in ("com.google.code.gson", "org.jetbrains.kotlin", "org.jetbrains", "org.jetbrains.kotlinx")
SKIP_ARTIFACT = re.compile(r"(sources|javadoc|databinding|test|compose|ktx|baseadapters|lint|compiler|processor|gradle|room-ktx|room-paging|room-migration)", re.I)


def vkey(v):
    nums = [int(x) for x in re.findall(r"\d+", v.split("-")[0])]
    return (nums, "-" not in v)  # une version finale passe avant ses alpha/beta


jars = []
for gdir in sorted(CACHE.iterdir()):
    if not WANT_GROUPS(gdir.name):
        continue
    for adir in sorted(gdir.iterdir()):
        if SKIP_ARTIFACT.search(adir.name) and adir.name not in ("kotlin-stdlib",):
            continue
        versions = sorted((v for v in adir.iterdir() if v.is_dir()), key=lambda d: vkey(d.name))
        for vdir in reversed(versions):
            files = [f for f in vdir.rglob("*") if f.suffix in (".aar", ".jar") and "sources" not in f.name and "javadoc" not in f.name]
            if not files:
                continue
            f = files[0]
            if f.suffix == ".aar":
                with zipfile.ZipFile(f) as z:
                    if "classes.jar" not in z.namelist():
                        break
                    target = OUT / f"{gdir.name}__{adir.name}-{vdir.name}.jar"
                    target.write_bytes(z.read("classes.jar"))
                    jars.append(target)
            else:
                jars.append(f)
            break

(OUT / "classpath.txt").write_text(";".join(str(j) for j in jars), encoding="utf-8")
print(f"{len(jars)} JAR retenus")
for j in jars:
    n = j.name
    if any(k in n for k in ("appcompat", "fragment", "activity", "lifecycle-viewmodel", "livedata", "recyclerview", "room-runtime", "room-common", "core-1", "gson", "kotlin-stdlib")):
        print("  ", n)
