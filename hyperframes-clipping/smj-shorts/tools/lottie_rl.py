"""Animations Lottie open source jouées telles quelles : émojis animés Noto (Google, CC BY 4.0), lecteur lottie-web (MIT).

Le fichier JSON n'est jamais modifié. HyperFrames cale un lecteur Lottie sur le temps de la composition, sans décalage de début : un lecteur
intermédiaire par animation ajoute ce décalage (début de scène) et la boucle. `window.lottie` est retiré après le chargement, sinon le
moteur découvrirait les vraies animations tout seul et les caler une seconde fois, sans décalage, par-dessus les miennes."""
import json
import shutil
from pathlib import Path

from hybrid_rl import Z_DRAWING, layer

ROOT = Path(__file__).resolve().parent.parent
OPEN = ROOT / "assets" / "ouvert"
NOTO = OPEN / "noto"
PLAYER = OPEN / "lottie" / "lottie_svg.min.js"
ATTRIBUTION = "Animated emoji: Noto Emoji Animation by Google, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)"

_items: list = []


def reset() -> None:
    """À appeler au début de chaque page : le registre ne garde que les animations de la page en cours."""
    _items.clear()


def used() -> list:
    return sorted({item["name"] for item in _items})


def noto_file(name: str) -> Path:
    found = sorted(NOTO.glob(f"{name}__*.json"))
    if not found:
        raise FileNotFoundError(f"animation Noto introuvable : {name}")
    return found[0]


def box(name: str, begin: float, x: float, y: float, size: float, loop: bool = True, speed: float = 1.0,
        flip: bool = False, tilt: float = 0.0, opacity: float = 1.0) -> str:
    """Conteneur carré de `size` px centré en (x, y), et son inscription au registre. L'animation est à zéro à `begin`, en secondes de la page."""
    ident = f"lt{len(_items)}"
    _items.append({"id": ident, "name": name, "begin": round(begin, 3), "loop": loop, "speed": speed})
    noto_file(name)
    turn = f"rotate({tilt}deg) " if tilt else ""
    mirror = "scaleX(-1)" if flip else ""
    transform = f"transform:{turn}{mirror};" if (turn or mirror) else ""
    shade = f"opacity:{opacity};" if opacity != 1.0 else ""
    return (f'<div id="{ident}" style="position:absolute;left:{x - size / 2:.0f}px;top:{y - size / 2:.0f}px;width:{size:.0f}px;height:{size:.0f}px;{transform}{shade}"></div>')


def scene_layer(cid: str, start: float, end: float, track: int, body: str, z: int = Z_DRAWING) -> str:
    return layer(cid, start, end, track, z, body)


def install(clip_dir: Path) -> None:
    """Copie le lecteur dans le clip, à l'endroit où la page le charge."""
    target = clip_dir / "assets" / "js"
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy(PLAYER, target / PLAYER.name)


def script(total_s: float) -> str:
    """Les deux balises <script> de la page, ou rien si aucune animation n'est utilisée."""
    if not _items:
        return ""
    data = {name: json.loads(noto_file(name).read_text(encoding="utf-8")) for name in used()}
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    items = json.dumps(_items, separators=(",", ":"))
    return (f'<script src="assets/js/{PLAYER.name}"></script>\n<script>\n(function () {{\n'
            f'  var player = window.lottie;\n  try {{ delete window.lottie; delete window.bodymovin; }} catch (e) {{ window.lottie = undefined; window.bodymovin = undefined; }}\n'
            f'  var TOTAL = {total_s:.3f};\n  var DATA = {payload};\n  var ITEMS = {items};\n  window.__hfLottie = window.__hfLottie || [];\n'
            '  ITEMS.forEach(function (item) {\n'
            '    var container = document.getElementById(item.id);\n    if (!container) { return; }\n'
            '    var anim = player.loadAnimation({container: container, renderer: "svg", loop: false, autoplay: false,\n'
            '      animationData: JSON.parse(JSON.stringify(DATA[item.name]))});\n'
            '    var seconds = anim.totalFrames / anim.frameRate, last = (anim.totalFrames - 1) / anim.frameRate;\n'
            '    window.__hfLottie.push({duration: TOTAL, loop: false, pause: function () {}, seek: function (percent) {\n'
            '      var t = Math.max(0, (percent / 100 * TOTAL - item.begin) * item.speed);\n'
            '      anim.goToAndStop((item.loop ? t % seconds : Math.min(t, last)) * 1000, false);\n'
            '    }});\n  });\n})();\n</script>')
