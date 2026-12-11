"""Miniatures (couvertures 9:16) des clips OPB : personne réelle détourée + fond en couleurs complémentaires + 3 mots.

    python tools/thumbs_opb.py            # toutes
    python tools/thumbs_opb.py 08 03bv2   # certaines

Recette (skills yt-package et image, recherche du 31 oct. 2026) :
- texte de 3 mots au plus, aucun mot du titre YouTube (title.py), un chiffre ou une phrase dite plutôt qu'un adjectif ;
- paire de couleurs complémentaires : le fond prend l'une, le mot clé l'autre ; fond saturé opposé à la peau ;
- personne réelle détourée (tools/matte.py, modèle u2net local), visage jamais modifié, contour blanc d'autocollant ;
- titre dans le haut-milieu (~285-1250 px), visible dans la grille 3:4 d'Instagram et la recherche TikTok.
Sorties : clips/opb_<id>/thumbnail/ (miniature, image source, détourage, PROMPT.md) et publier_opb/miniatures/."""
import subprocess
import shutil
import sys
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_opb as B  # noqa: E402
import publish_opb as P  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FONTS = ROOT / "assets" / "fonts"
CLIPPER_PY = Path(r"D:\clipping-system\.venv\Scripts\python.exe")
W, H = 1080, 1920
TEXT_TOP, TEXT_MAX_W, TEXT_MAX_FS, STROKE = 290, 980, 210, 14
HEAD_TOP = 760                     # haut de la tête de la personne détourée
OUTLINE = 12
HEAD_W = 600                    # largeur visée de la tête (casquette comprise) : même taille de visage d'un clip à l'autre
EDGE_FADE = 140                 # fondu là où l'image source coupait la personne (bords et bas), au lieu d'un trait net

# Paires de couleurs complémentaires (référence de l'utilisateur) : nom → (fond, mot clé).
PAIRS = {
    "green-orange": ((22, 150, 68), (255, 138, 30)),
    "orange-green": ((246, 122, 24), (40, 215, 90)),
    "blue-yellow": ((28, 78, 216), (255, 225, 53)),
    "yellow-blue": ((255, 218, 40), (30, 80, 220)),
    "purple-green": ((104, 30, 196), (43, 222, 92)),
    "green-yellow": ((22, 150, 68), (255, 225, 53)),
    "blue-red": ((24, 60, 190), (255, 64, 72)),
    "red-yellow": ((214, 30, 40), (255, 225, 53)),
    "yellow-red": ((255, 218, 40), (225, 28, 40)),
    "orange-blue": ((246, 122, 24), (24, 60, 190)),
}

# id : (instant dans la source, lignes de texte, mots clés, paire, motif de fond)
THUMBS = {
    "08": (28.1, ["ONLY $2?"], {"$2?"}, "green-orange", "dollar"),
    "03b": (54.5, ["SPEND", "$1M"], {"$1M"}, "blue-yellow", "play"),
    "10a": (21.4, ["$250K", "A SONG"], {"$250K"}, "purple-green", "dollar"),
    "05b": (51.7, ["SCOT-FREE"], {"SCOT-FREE"}, "blue-red", "siren"),
    "07": (9.1, ["YOU'RE", "COOKED"], {"COOKED"}, "yellow-red", "rays"),
    "06": (8.2, ["THE GOAT", "TAPE?"], {"GOAT"}, "yellow-blue", "rays"),
    "05a": (13.7, ["M16s &", "CHOPPERS"], {"M16s"}, "red-yellow", "siren"),
    "01": (44.1, ["DO FEUDS", "PAY?"], {"PAY?"}, "purple-green", "rays"),
    "10b": (52.1, ["LIMITLESS", "PRICE"], {"LIMITLESS"}, "orange-blue", "dollar"),
    "09": (43.9, ["BUSINESS", "OR FUN?"], {"FUN?"}, "blue-yellow", "rays"),
    "04": (28.4, ["STREETS", "FIRST"], {"STREETS"}, "yellow-red", "rays"),
    "03a": (15.7, ["NUMBERS", "LIE"], {"LIE"}, "purple-green", "play"),
    "02": (107.6, ["HE CALLED IT"], {"CALLED"}, "orange-blue", "rays"),
    "08v2": (8.9, ["WHO GETS", "PAID?"], {"PAID?"}, "orange-blue", "dollar"),
    "03bv2": (45.6, ["COSTS", "MILLIONS"], {"MILLIONS"}, "yellow-blue", "play"),
    "10av2": (7.8, ["$250K.", "WHY?"], {"$250K."}, "green-yellow", "dollar"),
    "05bv2": (69.0, ["ZERO", "GUNS"], {"ZERO"}, "red-yellow", "siren"),
}
CARD = {"02"}                   # plans trop serrés : image en carte plutôt que détourée
MOTIF_TEXT = {"dollar": "dollar signs", "play": "play-button triangles", "siren": "red and blue police-light glows",
              "rays": "radial light rays"}


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


def source_of(cid: str) -> Path:
    return ROOT / "assets" / "source" / f"opb_{B.source_no(B.key_of(cid)):02d}.mp4"


def grab(cid: str, t: float) -> Image.Image:
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(source_of(cid)), "-frames:v", "1",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return Image.open(BytesIO(png)).convert("RGB")


def cutout(cid: str, t: float, dst: Path) -> Image.Image:
    """Détourage par tools/matte.py (environnement de clipper : onnxruntime + modèle u2net local)."""
    subprocess.run([str(CLIPPER_PY), str(ROOT / "tools" / "matte.py"), str(source_of(cid)), f"{t:.2f}", f"{t + .05:.2f}", str(dst)],
                   check=True, capture_output=True)
    return Image.open(dst).convert("RGBA")


def background(pair: str, motif: str) -> Image.Image:
    base, accent = PAIRS[pair]
    img = Image.new("RGB", (W, H), base)
    light = Image.new("L", (W, H), 0)
    ImageDraw.Draw(light).ellipse([-200, 300, W + 200, 1500], fill=255)
    light = light.filter(ImageFilter.GaussianBlur(220))
    img = Image.composite(Image.new("RGB", (W, H), tuple(min(255, c + 55) for c in base)), img, light)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if motif == "dollar":
        f = font("ariblk.ttf", 330)
        for x, y, a in [(-60, 120, 40), (760, 40, 34), (820, 760, 40), (-90, 980, 30)]:
            d.text((x, y), "$", font=f, fill=accent + (a,))
    elif motif == "play":
        for x, y, s, a in [(-40, 160, 260, 46), (800, 90, 200, 40), (850, 820, 280, 46), (-80, 1000, 220, 36)]:
            d.polygon([(x, y), (x, y + s), (x + s * .87, y + s / 2)], fill=accent + (a,))
    elif motif == "siren":
        for cx, cy, color in [(120, 820, (255, 40, 50)), (960, 820, (40, 90, 255))]:
            glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse([cx - 330, cy - 330, cx + 330, cy + 330], fill=color + (190,))
            layer = Image.alpha_composite(layer, glow.filter(ImageFilter.GaussianBlur(120)))
    elif motif == "rays":
        for k in range(18):
            if k % 2:
                continue
            import math
            a0, a1 = math.radians(k * 20), math.radians(k * 20 + 20)
            cx, cy, r = W / 2, 1000, 1800
            d.polygon([(cx, cy), (cx + r * math.cos(a0), cy + r * math.sin(a0)), (cx + r * math.cos(a1), cy + r * math.sin(a1))],
                      fill=(255, 255, 255, 26))
    return Image.alpha_composite(img.convert("RGBA"), layer)


def head_box(person: Image.Image) -> tuple:
    """Boîte de la tête : le haut du détourage, sur 22 % de sa hauteur."""
    alpha = person.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    box = alpha.getbbox()
    return alpha.crop((0, box[1], person.width, box[1] + max(1, int((box[3] - box[1]) * .22)))).getbbox() or box


def fade_cut_edges(person: Image.Image) -> Image.Image:
    """Le détourage est recadré à 24 px de la personne : un côté qui touche ce cadre est un bord coupé de l'image source."""
    alpha = person.getchannel("A")
    w, h = person.size
    ramp = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(ramp)
    cols = alpha.crop((0, 0, 30, h)).getbbox(), alpha.crop((w - 30, 0, w, h)).getbbox()
    for i in range(EDGE_FADE):
        v = int(255 * i / EDGE_FADE)
        if cols[0]:
            d.line([(i, 0), (i, h)], fill=v)
        if cols[1]:
            d.line([(w - 1 - i, 0), (w - 1 - i, h)], fill=v)
    bottom = Image.new("L", (w, h), 255)
    db = ImageDraw.Draw(bottom)
    for i in range(EDGE_FADE):
        db.line([(0, h - 1 - i), (w, h - 1 - i)], fill=int(255 * i / EDGE_FADE))
    person.putalpha(ImageChops.multiply(alpha, ImageChops.multiply(ramp, bottom)))
    return person


def place_card(canvas: Image.Image, frame: Image.Image) -> None:
    """Plan trop serré pour un détourage propre (tête coupée par le cadre) : l'image entière en carte inclinée, bord blanc."""
    card_w, card_h, top = 900, 1060, 700
    scale = card_w / frame.width
    photo = frame.resize((card_w, round(frame.height * scale)), Image.LANCZOS).crop((0, 0, card_w, card_h)).convert("RGBA")
    mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, card_w - 1, card_h - 1], radius=44, fill=255)
    border = 16
    card = Image.new("RGBA", (card_w + 2 * border, card_h + 2 * border), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle([0, 0, card.width - 1, card.height - 1], radius=56, fill=(255, 255, 255, 255))
    card.paste(photo, (border, border), mask)
    card = card.rotate(-3, resample=Image.BICUBIC, expand=True)
    x = (W - card.width) // 2
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", card.size, (0, 0, 0, 150))
    sh.putalpha(card.getchannel("A").point(lambda v: int(v * .6)))
    shadow.paste(sh, (x + 10, top + 24), sh)
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(24)))
    canvas.alpha_composite(card, (x, top))


def place_person(canvas: Image.Image, person: Image.Image) -> None:
    """Tête en haut à HEAD_TOP, visage centré ; contour blanc et ombre portée façon autocollant."""
    person = ImageEnhance.Contrast(person).enhance(1.08)
    person = fade_cut_edges(person)
    head = head_box(person)
    scale = min(1.5, max(.55, HEAD_W / max(1, head[2] - head[0])))
    person = person.resize((round(person.width * scale), round(person.height * scale)), Image.LANCZOS)
    alpha = person.getchannel("A")
    box = alpha.point(lambda v: 255 if v > 128 else 0).getbbox()
    hb = head_box(person)
    face_x = (hb[0] + hb[2]) / 2
    x, y = int(W / 2 - face_x), HEAD_TOP - box[1]
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    full.paste(person, (x, y), person)
    a = full.getchannel("A")
    ring = a.point(lambda v: 255 if v > 200 else 0).filter(ImageFilter.MaxFilter(OUTLINE * 2 + 1)).filter(ImageFilter.GaussianBlur(1.2))
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    shadow.putalpha(ImageChops.offset(ring, 0, 18).filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .55)))
    white = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    white.putalpha(ring)
    for part in (shadow, white, full):
        canvas.alpha_composite(part)


def fit_size(lines: list) -> int:
    size = TEXT_MAX_FS
    while size > 60 and not all(font("ariblk.ttf", size).getlength(line) + 2 * STROKE <= TEXT_MAX_W for line in lines):
        size -= 4
    return size


def headline(canvas: Image.Image, lines: list, accents: set, accent: tuple) -> None:
    d = ImageDraw.Draw(canvas)
    size = fit_size(lines)
    f = font("ariblk.ttf", size)
    y = TEXT_TOP
    for line in lines:
        x = (W - f.getlength(line)) / 2
        for word in line.split(" "):
            for dx, dy in ((10, 12),):
                d.text((x + dx, y + dy), word, font=f, fill=(0, 0, 0, 150), stroke_width=STROKE, stroke_fill=(0, 0, 0, 150))
            d.text((x, y), word, font=f, fill=accent if word in accents else (255, 255, 255),
                   stroke_width=STROKE, stroke_fill=(0, 0, 0))
            x += f.getlength(word + " ")
        y += int(size * 1.0)


def sign(canvas: Image.Image) -> None:
    """Signe de la page (dessin de graphics.sign) en haut à gauche."""
    k, x0, y0 = 1.25, 48, 110
    b, em, small = font("ariblk.ttf", int(25 * k)), font("georgiaz.ttf", int(33 * k)), font("segoeuib.ttf", int(12 * k))
    rows = [("OTHER", b, 0), ("PEOPLE'S", em, int(12 * k)), ("BUSINESS", b, 0)]
    pad_l, pad_t = int(15 * k), int(11 * k)
    width = max(f.getlength(t) + dx for t, f, dx in rows) + pad_l * 2 + int(4 * k)
    height = int(25 * k * .98) * 2 + int(33 * k * .95) + int(32 * k) + pad_t * 2 + int(4 * k)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([x0, y0, x0 + width, y0 + height], radius=int(14 * k), fill=(12, 12, 14, 225))
    y = y0 + pad_t
    for text, f, dx in rows:
        d.text((x0 + pad_l + dx, y), text, font=f, fill=(255, 255, 255))
        y += int((33 * .95 if f is em else 25 * .98) * k) + int(k)
    y += int(3 * k)
    d.line([(x0 + pad_l + int(px * k), y + int(py * k)) for px, py in [(3, 8), (30, 3), (60, 9), (92, 6), (122, 3), (151, 7)]],
           fill=(255, 70, 85), width=int(5 * k), joint="curve")
    d.text((x0 + pad_l, y + int(17 * k)), "  ".join("CLIPS"), font=small, fill=(255, 70, 85))


def hexa(c: tuple) -> str:
    return "#%02X%02X%02X" % c


def prompt_md(cid: str, t: float, lines: list, accents: set, pair: str, motif: str, title: str) -> str:
    base, accent = (hexa(c) for c in PAIRS[pair])
    text, red = " / ".join(lines), ", ".join(sorted(accents))
    one_line = " ".join(lines)
    return f"""# Miniature opb_{cid}

## La séance (concept)
- **Titre YouTube** : {title}
- **Scène** : image réelle du fichier officiel opb_{B.source_no(B.key_of(cid)):02d} à {t:.1f} s (`frame_source.png`), personne détourée
  (`person_cutout.png`), visage intact, contour blanc façon autocollant, ombre portée.
- **Texte** : « {text} » ; mot clé « {red} » en {accent}, le reste en blanc, contour noir épais. 3 mots au plus, aucun mot du titre
  (vérifié avec `title.py`, skill yt-package).
- **Couleurs** (paire complémentaire) : fond {base}, mot clé {accent} ; motif de fond : {MOTIF_TEXT[motif]}.
- **Mise en page 1080×1920** : signe de la page en haut à gauche ; titre dans le haut-milieu (290-700 px) ; tête à 760 px, buste
  jusqu'en bas. Tout l'essentiel entre 285 et 1250 px (grille 3:4 d'Instagram, recherche TikTok).
- **Fichier prêt** : `opb_{cid}.png`.

## Modifier avec moi (le plus sûr)
Exemple : « miniature {cid} : texte "XXX YYY", YYY en jaune, fond bleu, image à 12,5 s ». Je change la ligne `{cid!r}` de `THUMBS`
dans `tools/thumbs_opb.py` et je relance `python tools/thumbs_opb.py {cid}` (15 s).

## Modifier avec un générateur d'images, en deux étapes
Générer « une miniature avec son visage » invente un visage qui lui ressemble : on fait d'abord le fond et le texte sans personne,
puis on pose le vrai détourage. Recommandés : Ideogram 3 (texte le plus fiable) pour l'étape 1, Gemini « Nano Banana » ou
ChatGPT Images pour l'étape 2.

**Étape 1 : fond et titre, sans personne** (aucune image jointe)
```
Vertical 9:16 social video cover, 1080x1920 pixels, no people, no faces.
Background: bold saturated solid color {base} with a soft lighter radial glow in the middle, and a few large, semi-transparent
{MOTIF_TEXT[motif]} in {accent} near the edges, flat graphic style, clean and high contrast.
Headline text, centered horizontally, placed between 15% and 37% of the image height, exactly: "{one_line}"
written on {len(lines)} line(s) as: {" | ".join(lines)}.
Font: extra-heavy sans-serif capitals like Arial Black, white letters with a thick black outline and a soft drop shadow;
the word(s) "{red}" in {accent} instead of white.
Leave the lower 60% of the image empty except for the background color (a person will be added later).
No other text, no logos, no watermark, no brand names.
```

**Étape 2 : poser la vraie personne** (joindre l'image de l'étape 1 et `person_cutout.png`)
```
Composite the person from the second image onto the first image.
Use the second image as a photographic cutout only: keep the face, expression, beard, cap, clothes and skin tone exactly
identical, pixel for pixel. Do not redraw, retouch, beautify, age, slim or replace the person; this is a real podcast guest.
Place the person centered, top of the head at about 40% of the image height, shoulders and chest going off the bottom edge,
same size as in the original photo. Add a thick clean white sticker outline around the person and a soft dark drop shadow.
Keep the first image exactly as it is: same background, same headline, same colors, nothing moved or rewritten.
Do not add any text, logo, watermark, or extra people. Output 1080x1920.
```

Après génération : vérifier le visage contre `frame_source.png` (les générateurs dérivent parfois), puis remettre le signe de la page
(ou me demander de l'ajouter). Jamais le logo MasterClass, jamais de visage modifié (règles de la campagne).
"""


def publish_stem(cid: str):
    found = list((ROOT / "publier_opb").rglob(f"*opb_{cid}_*.mp4"))
    return found[0].stem if found else None


def build(cid: str) -> Path:
    t, lines, accents, pair, motif = THUMBS[cid]
    out = ROOT / "clips" / f"opb_{cid}" / "thumbnail"
    out.mkdir(parents=True, exist_ok=True)
    frame = grab(cid, t)
    frame.save(out / "frame_source.png")
    person = cutout(cid, t, out / "person_cutout.png")
    canvas = background(pair, motif)
    if cid in CARD:
        place_card(canvas, ImageEnhance.Contrast(frame).enhance(1.08))
    else:
        place_person(canvas, person)
    headline(canvas, lines, accents, PAIRS[pair][1])
    sign(canvas)
    img = canvas.convert("RGB")
    img.save(out / f"opb_{cid}.png", optimize=True)
    title = P.title(next(c for c in P.CLIP_DATA + P.VARIANTS if c["id"] == cid))
    md = prompt_md(cid, t, lines, accents, pair, motif, title)
    if cid in CARD:
        md = md.replace("joindre l'image de l'étape 1 et `person_cutout.png`", "joindre l'image de l'étape 1 et `frame_source.png`").replace(
            "Composite the person from the second image onto the first image.",
            "Place the second image onto the first one as a rounded photo card (white border, slight -3 degree tilt), "
            "in the lower 60% of the image; do not cut the person out.")
    (out / "PROMPT.md").write_text(md, encoding="utf-8")
    stem = publish_stem(cid)
    if stem:
        (ROOT / "publier_opb" / "miniatures").mkdir(exist_ok=True)
        img.save(ROOT / "publier_opb" / "miniatures" / f"opb_{cid}.png", optimize=True)
    return out / f"opb_{cid}.png"


LONG = {"03": "03b", "05": "05b", "10": "10a"}


def build_long(cid: str) -> Path:
    """Version longue : même miniature que la courte la plus forte (elle remplace deux courtes)."""
    base = LONG[cid]
    src = ROOT / "clips" / f"opb_{base}" / "thumbnail"
    out = ROOT / "clips" / f"opb_{cid}" / "thumbnail"
    out.mkdir(parents=True, exist_ok=True)
    for name in ("frame_source.png", "person_cutout.png"):
        shutil.copy2(src / name, out / name)
    shutil.copy2(src / f"opb_{base}.png", out / f"opb_{cid}.png")
    md = (src / "PROMPT.md").read_text(encoding="utf-8").replace(f"opb_{base}.png", f"opb_{cid}.png")
    (out / "PROMPT.md").write_text(md, encoding="utf-8")
    stem = publish_stem(cid)
    if stem:
        shutil.copy2(out / f"opb_{cid}.png", ROOT / "publier_opb" / "miniatures" / f"opb_{cid}.png")
    return out / f"opb_{cid}.png"


if __name__ == "__main__":
    for cid in (sys.argv[1:] or list(THUMBS) + list(LONG)):
        cid = cid.removeprefix("opb_")
        print(build_long(cid) if cid in LONG else build(cid))
