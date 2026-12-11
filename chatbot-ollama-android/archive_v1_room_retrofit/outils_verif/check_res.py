"""Verification statique des ressources Android (sans SDK) : XML bien forme + references resolues."""
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

RES = Path(r"D:\clippingsystem\chatbot-ollama-android\app\src\main\res")
LIB_PREFIXES = ("Widget.Material3.", "Widget.MaterialComponents.", "TextAppearance.Material3.",
                "ThemeOverlay.Material3.", "Theme.Material3.", "ShapeAppearance.Material3.",
                "Widget.AppCompat.", "TextAppearance.AppCompat.")
errors, warnings = [], []
files = sorted(RES.rglob("*.xml"))

# ---------- 1. bien forme
trees = {}
for f in files:
    try:
        trees[f] = ET.parse(f).getroot()
    except ET.ParseError as e:
        errors.append(f"XML mal forme : {f.relative_to(RES)} -> {e}")

# ---------- 2. inventaire des ressources declarees
declared = defaultdict(set)          # type -> noms
file_dirs = {"drawable", "layout", "color", "animator", "menu", "anim", "font", "xml", "mipmap"}
value_tags = {"color": "color", "string": "string", "dimen": "dimen", "bool": "bool", "integer": "integer",
              "style": "style", "plurals": "plurals", "array": "array", "string-array": "array"}
for f in files:
    d = f.parent.name.split("-")[0]
    if d in file_dirs:
        declared[d].add(f.stem)
        if d == "drawable":
            declared["color"].discard(f.stem)  # (un drawable n'est pas une couleur)
    elif d == "values" and f in trees:
        for el in trees[f]:
            t = value_tags.get(el.tag)
            if t and el.get("name"):
                declared[t].add(el.get("name"))
            elif el.tag not in value_tags and el.tag != "item":
                warnings.append(f"balise values inconnue <{el.tag}> dans {f.name}")

ids_declared_global = set()
raw_text = {f: re.sub(r"<!--.*?-->", "", f.read_text(encoding="utf-8"), flags=re.S) for f in files}  # commentaires ignores
for f, txt in raw_text.items():
    ids_declared_global.update(re.findall(r"@\+id/([A-Za-z0-9_]+)", txt))

# ---------- 3. references
ref_re = re.compile(r"@(\+?)([a-z]+)/([A-Za-z0-9_.]+)")
used = defaultdict(set)
for f, txt in raw_text.items():
    rel = f.relative_to(RES)
    ids_here = set(re.findall(r"@\+id/([A-Za-z0-9_]+)", txt))
    for plus, typ, name in ref_re.findall(txt):
        if plus:
            continue
        used[typ].add(name)
        if typ == "id":
            if name not in ids_declared_global:
                errors.append(f"{rel}: @id/{name} jamais declare (@+id)")
            elif f.parent.name.startswith("layout") and name not in ids_here:
                errors.append(f"{rel}: @id/{name} declare dans un AUTRE fichier (contrainte cassee ?)")
            continue
        if typ == "style":
            if name.startswith(LIB_PREFIXES):
                continue
            if name not in declared["style"]:
                errors.append(f"{rel}: @style/{name} introuvable")
            continue
        pool = declared.get(typ, set())
        if typ == "drawable":
            pool = pool | declared["color"]
        if name not in pool:
            errors.append(f"{rel}: @{typ}/{name} introuvable")

# parents de styles
for f, root in trees.items():
    if f.parent.name.split("-")[0] != "values":
        continue
    for st in root.findall("style"):
        n, p = st.get("name"), st.get("parent")
        if p is None:
            if "." in n:
                implicit = n.rsplit(".", 1)[0]
                if implicit not in declared["style"] and not implicit.startswith(LIB_PREFIXES):
                    errors.append(f"{f.name}: style {n} sans parent explicite et parent implicite {implicit} inexistant")
        elif p != "" and not p.startswith(LIB_PREFIXES) and p.replace("@style/", "") not in declared["style"]:
            errors.append(f"{f.name}: parent introuvable pour {n} -> {p}")

# ---------- 4. ids en double dans un layout
for f, txt in raw_text.items():
    if f.parent.name.startswith("layout"):
        ids = re.findall(r'android:id="@\+id/([A-Za-z0-9_]+)"', txt)
        dup = {i for i in ids if ids.count(i) > 1}
        if dup:
            errors.append(f"{f.relative_to(RES)}: ids en double {sorted(dup)}")

# ---------- 5. couleurs clair/sombre identiques
def color_names(p):
    return {e.get("name") for e in ET.parse(p).getroot().findall("color")}
light, night = color_names(RES / "values/colors.xml"), color_names(RES / "values-night/colors.xml")
if light != night:
    errors.append(f"couleurs differentes clair/sombre : seulement clair={sorted(light - night)} seulement sombre={sorted(night - light)}")

# ---------- 6. apostrophes non echappees dans strings.xml
for el in trees[RES / "values/strings.xml"]:
    txts = [el.text or ""] + [(i.text or "") for i in el]
    for t in txts:
        t = t.strip()
        if "'" in t and not (t.startswith('"') and t.endswith('"')) and re.search(r"(?<!\\)'", t):
            errors.append(f"strings.xml: apostrophe non echappee dans {el.get('name')!r}: {t!r}")

# ---------- 7. textes en dur dans les layouts
for f, txt in raw_text.items():
    if f.parent.name.startswith("layout"):
        for m in re.finditer(r'android:(text|hint|contentDescription)="([^"@?][^"]*)"', txt):
            warnings.append(f"{f.relative_to(RES)}: texte en dur android:{m.group(1)}=\"{m.group(2)}\"")

# ---------- 8. ressources non utilisees (info)
unused = {}
for typ in ("string", "dimen", "color", "drawable", "layout", "menu", "animator"):
    u = sorted(declared[typ] - used[typ])
    if u:
        unused[typ] = u

print(f"{len(files)} fichiers XML  |  ressources : " + ", ".join(f"{k}={len(v)}" for k, v in sorted(declared.items())))
print(f"\nERREURS : {len(errors)}")
for e in errors:
    print("  X", e)
print(f"\nAVERTISSEMENTS : {len(warnings)}")
for w in warnings:
    print("  !", w)
print("\nRessources declarees mais pas encore utilisees (normal : le code Java viendra les utiliser) :")
for k, v in unused.items():
    print(f"  {k}: {', '.join(v)}")
sys.exit(1 if errors else 0)
