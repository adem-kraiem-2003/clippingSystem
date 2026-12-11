"""Verifie les findViewById(R.id.x) du code Java contre les vrais layouts XML :
  1. l'identifiant existe dans au moins un layout ;
  2. le type Java declare est compatible avec la balise XML (sinon ClassCastException au lancement).
Sans ViewBinding, c'est la seule protection contre ces erreurs avant d'avoir lance l'application."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

APP = Path(r"D:\clippingsystem\chatbot-ollama-android\app\src\main")
A = "{http://schemas.android.com/apk/res/android}"

# classe -> superclasse (vues Android / Material utilisees)
PARENT = {
    "ViewGroup": "View", "TextView": "View", "ImageView": "View", "ImageButton": "ImageView",
    "LinearLayout": "ViewGroup", "FrameLayout": "ViewGroup", "ScrollView": "FrameLayout", "HorizontalScrollView": "FrameLayout",
    "ConstraintLayout": "ViewGroup", "RecyclerView": "ViewGroup", "ChipGroup": "ViewGroup", "Guideline": "View",
    "EditText": "TextView", "Button": "TextView", "AutoCompleteTextView": "EditText",
    "TextInputEditText": "EditText", "MaterialAutoCompleteTextView": "AutoCompleteTextView",
    "CompoundButton": "Button", "MaterialSwitch": "CompoundButton", "Chip": "CompoundButton",
    "MaterialRadioButton": "CompoundButton", "MaterialButton": "Button", "ExtendedFloatingActionButton": "MaterialButton",
    "MaterialCardView": "FrameLayout", "TextInputLayout": "LinearLayout", "MaterialButtonToggleGroup": "LinearLayout",
    "Slider": "View", "CircularProgressIndicator": "View",
}


def ancestors(cls):
    out = [cls]
    while cls in PARENT:
        cls = PARENT[cls]
        out.append(cls)
    return out


def short(tag):
    return tag.rsplit(".", 1)[-1]


# ---- layouts : id -> ensemble des balises
layout_ids = {}      # nom de layout -> {id: balise}
all_tags = {}        # id -> {balise}
for f in sorted((APP / "res/layout").glob("*.xml")):
    root = ET.parse(f).getroot()
    ids = {}
    for el in root.iter():
        raw = el.get(A + "id")
        if raw and raw.startswith("@+id/"):
            tag = short(el.tag)
            if el.tag == "include":  # l'identifiant de l'include devient celui de la racine du layout inclus
                inc = el.get("layout", "").split("/")[-1]
                incroot = ET.parse(APP / "res/layout" / f"{inc}.xml").getroot()
                tag = short(incroot.tag)
            ids[raw[5:]] = tag
            all_tags.setdefault(raw[5:], set()).add(tag)
    layout_ids[f.stem] = ids

errors, warnings, checked = [], [], 0
decl = re.compile(r"\b([A-Z]\w*)(?:<[^>]*>)?\s+(\w+)\s*=\s*(?:\w+\.)?findViewById\(R\.id\.(\w+)\)")
assign = re.compile(r"(?<![\w.])(\w+)\s*=\s*(?:\w+\.)?findViewById\(R\.id\.(\w+)\)")
for f in sorted((APP / "java").rglob("*.java")):
    src = f.read_text(encoding="utf-8")
    pairs = [(m.group(1), m.group(3), m.start()) for m in decl.finditer(src)]
    declared_spans = {p[2] for p in pairs}
    for m in assign.finditer(src):
        # affectation d'un champ : le type vient de « private [final] Type nom; »
        if any(abs(m.start() - s) < 40 for s in declared_spans):
            continue
        name = re.escape(m.group(1))
        # d'abord une vraie declaration de champ (private/final/...), sinon n'importe quelle declaration du nom
        # (la declaration la plus proche AVANT l'affectation : un meme nom peut servir de champ dans plusieurs classes)
        def nearest(pattern):
            found = [x for x in re.finditer(pattern, src) if x.start() < m.start()]
            return found[-1] if found else None
        fm = (nearest(r"(?:private|protected|public|final)\s+(?:(?:final|static)\s+)*([A-Z]\w*)(?:<[^>]*>)?\s+" + name + r"\s*[;=]")
              or nearest(r"\b([A-Z]\w*)(?:<[^>]*>)?\s+" + name + r"\s*[;=]"))
        if fm:
            pairs.append((fm.group(1), m.group(2), m.start()))
    for typ, vid, _ in pairs:
        checked += 1
        tags = all_tags.get(vid)
        if not tags:
            errors.append(f"{f.name}: R.id.{vid} n'existe dans aucun layout")
            continue
        if typ not in PARENT and typ != "View":
            warnings.append(f"{f.name}: type Java inconnu du verificateur : {typ} (id {vid})")
            continue
        for tag in tags:
            if tag not in PARENT and tag != "View":
                warnings.append(f"{f.name}: balise XML inconnue du verificateur : {tag} (id {vid})")
            elif typ not in ancestors(tag):
                errors.append(f"{f.name}: R.id.{vid} est un <{tag}> dans le XML mais le code le lit comme {typ} -> ClassCastException")

print(f"{checked} findViewById verifies, {len(all_tags)} identifiants distincts dans {len(layout_ids)} layouts")
print(f"ERREURS : {len(errors)}")
for e in errors:
    print("  X", e)
print(f"AVERTISSEMENTS : {len(warnings)}")
for w in warnings:
    print("  !", w)
sys.exit(1 if errors else 0)
