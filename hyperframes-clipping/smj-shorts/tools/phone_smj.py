"""Langage visuel de Social Media Justice : l'interface d'un téléphone, dessinée en code et sans aucune marque.

Chaque élément se déclare dans une ligne de la carte, sous `ui`, et se cale sur un mot dit :

    ui:
    - {type: notif, mot: drug, app: users, texte: drug dealers, rang: 0}
    - {type: prix, mot: free, avant: free, apres: pay, bascule: pay}
    - {type: jauge, mot: dopamine, label: dopamine, niveaux: [[dopamine, 55], [pay, 80]]}
    - {type: tuiles, items: [{mot: algorithmic, label: algorithmic feeds, icone: flux}, ...]}
    - {type: pieces, mot: gold}

`etendre: n` laisse l'élément vivre jusqu'à la fin de la n-ième ligne suivante ; `fin: mot` le fait partir sur un mot.
Tout texte affiché est un mot dit dans ces lignes : `check_text` le vérifie.
"""
import html

import carte_rl as C
import fx_rl as X

Z_UI = 34                    # au-dessus de l'image et de la personne, sous les sous-titres
LEAD_S = .03
TAIL_S = .35
OUT_S = .22
TOP = 190                    # sous la barre du haut des plateformes
BANNER_H, BANNER_GAP = 134, 14
TILE_W, TILE_H, TILE_GAP, TILE_LEFT = 304, 262, 24, 60
COIN_COUNT, COIN_SIZE, COIN_STEP_S = 5, 118, .07
RED = "#FF3B30"
SOUND_OF = {"notif": "noeud", "tuiles": "noeud", "prix": "detail", "jauge": "detail", "pieces": "couronne"}

PHONE_CSS = f"""
.pn {{ position: absolute; left: 80px; width: 920px; height: {BANNER_H}px; border-radius: 36px; background: rgba(20,22,26,.88);
  border: 2px solid rgba(255,255,255,.11); box-shadow: 0 18px 50px rgba(0,0,0,.55); display: flex; align-items: center; gap: 26px; padding: 0 30px;
  animation: pn-in .42s cubic-bezier(.2,1.25,.3,1) both, pn-out {OUT_S}s ease-in var(--out) forwards; }}
.pn .ic {{ flex: none; position: relative; width: 78px; height: 78px; border-radius: 20px; background: var(--accent); }}
.pn .ic::before {{ content: ""; position: absolute; left: 22px; top: 22px; width: 34px; height: 34px; border-radius: 50%; background: rgba(6,32,30,.85); }}
.pn .ic::after {{ content: ""; position: absolute; right: -10px; top: -10px; width: 30px; height: 30px; border-radius: 50%; background: {RED}; border: 4px solid #14161A; }}
.pn small {{ display: block; font: 700 31px/1 "UI"; letter-spacing: .14em; text-transform: uppercase; color: {RED}; }}
.pn b {{ display: block; margin-top: 8px; font: 900 62px/1 "Black"; color: #fff; }}
@keyframes pn-in {{ from {{ opacity: 0; transform: translateY(-190px) scale(.94); }} to {{ opacity: 1; transform: none; }} }}
@keyframes pn-out {{ to {{ opacity: 0; transform: translateY(-60px); }} }}
.pp {{ position: absolute; left: 340px; width: 400px; height: 132px; perspective: 900px;
  animation: pn-in .36s cubic-bezier(.2,1.25,.3,1) both, pn-out {OUT_S}s ease-in var(--out) forwards; }}
.pp i {{ position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; border-radius: 66px; font: 900 78px/1 "Black";
  font-style: normal; letter-spacing: .05em; text-transform: uppercase; backface-visibility: hidden; box-shadow: 0 16px 40px rgba(0,0,0,.5); }}
.pp .a {{ background: var(--accent); color: #06201E; animation: pp-a .34s cubic-bezier(.5,0,.2,1) var(--flip) forwards; }}
.pp .b {{ background: {RED}; color: #fff; transform: rotateX(-180deg); animation: pp-b .34s cubic-bezier(.5,0,.2,1) var(--flip) forwards; }}
@keyframes pp-a {{ to {{ transform: rotateX(180deg); }} }}
@keyframes pp-b {{ to {{ transform: rotateX(0deg); }} }}
.pj {{ position: absolute; left: 56px; width: 300px; animation: pj-in .36s cubic-bezier(.2,1.25,.3,1) both, pn-out {OUT_S}s ease-in var(--out) forwards; }}
@keyframes pj-in {{ from {{ opacity: 0; transform: translateX(-120px); }} to {{ opacity: 1; transform: none; }} }}
.pj b {{ display: block; margin-bottom: 14px; font: 700 52px/1 "UI"; color: #fff; text-shadow: 0 2px 10px rgba(0,0,0,.85); }}
.pj .tr {{ width: 64px; height: 560px; border-radius: 32px; background: rgba(20,22,26,.8); border: 2px solid rgba(255,255,255,.2); overflow: hidden; }}
.pj .fl {{ width: 100%; height: 100%; border-radius: 32px; background: linear-gradient(0deg, var(--accent), #FFD23F 62%, {RED});
  transform-origin: 50% 100%; transform: scaleY(0); }}
.pt {{ position: absolute; width: {TILE_W}px; height: {TILE_H}px; border-radius: 34px; background: rgba(20,22,26,.88); border: 2px solid rgba(255,255,255,.11);
  box-shadow: 0 18px 44px rgba(0,0,0,.5); opacity: 0; animation: pt-in .34s cubic-bezier(.2,1.3,.3,1) var(--a) forwards; }}
.pt svg {{ position: absolute; left: 86px; top: 24px; width: 132px; height: 132px; overflow: visible; }}
.pt b {{ position: absolute; left: 8px; right: 8px; bottom: 18px; text-align: center; font: 700 38px/1.05 "UI"; color: #fff; }}
.pt .st {{ fill: none; stroke: var(--accent); stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; }}
.pt .fi {{ fill: var(--accent); }}
.pt .card {{ animation: pt-scroll .9s cubic-bezier(.4,0,.2,1) var(--a) 4 both; }}
.pt .ring {{ stroke-dasharray: 251; stroke-dashoffset: 251; animation: pt-ring 1.6s linear var(--a) 2 both; }}
.pt .spin {{ transform-origin: 52px 52px; animation: pt-pull .5s ease-out var(--a) both, pt-spin .8s linear calc(var(--a) + .5s) 3; }}
@keyframes pt-in {{ from {{ opacity: 0; transform: translateY(40px) scale(.8); }} to {{ opacity: 1; transform: none; }} }}
@keyframes pt-scroll {{ from {{ transform: translateY(34px); }} to {{ transform: translateY(0); }} }}
@keyframes pt-ring {{ to {{ stroke-dashoffset: 0; }} }}
@keyframes pt-pull {{ from {{ transform: translateY(-30px) scale(.6); }} to {{ transform: none; }} }}
@keyframes pt-spin {{ to {{ transform: rotate(360deg); }} }}
.pc {{ position: absolute; width: {COIN_SIZE}px; height: {COIN_SIZE}px; border-radius: 50%; border: 6px solid #8A5A00; opacity: 0;
  background: radial-gradient(circle at 35% 30%, #FFF3B0, #FFCB2E 46%, #C98A00);
  box-shadow: inset 0 0 0 9px rgba(255,255,255,.22), 0 10px 24px rgba(0,0,0,.5);
  animation: pc-pop 1s cubic-bezier(.2,.9,.3,1) var(--a) forwards, pn-out {OUT_S}s ease-in var(--out) forwards; }}
@keyframes pc-pop {{ 0% {{ opacity: 0; transform: translateY(150px) scale(.3) rotateY(0deg); }} 30% {{ opacity: 1; transform: translateY(-46px) scale(1.12) rotateY(360deg); }}
  55% {{ transform: translateY(8px) scale(1) rotateY(700deg); }} 100% {{ opacity: 1; transform: translateY(0) rotateY(720deg); }} }}
.ntag {{ position: absolute; left: 70px; top: 200px; padding: 10px 24px 13px; background: rgba(10,12,14,.8); border-left: 8px solid var(--accent);
  border-radius: 6px; animation: tag-in .25s ease-out both; }}
.ntag b {{ display: block; font: 700 50px/1.15 "UI"; color: #fff; }}
.ntag span {{ display: block; font: 700 32px/1.2 "UI"; letter-spacing: .08em; text-transform: uppercase; color: rgba(255,255,255,.72); }}
"""

ICONS = {
    "flux": ('<rect class="st" x="14" y="6" width="76" height="92" rx="14"/><g class="card"><rect class="fi" x="26" y="20" width="52" height="16" rx="6"/>'
             '<rect class="fi" x="26" y="44" width="52" height="16" rx="6" opacity=".7"/><rect class="fi" x="26" y="68" width="52" height="16" rx="6" opacity=".4"/></g>'),
    "lecture": ('<circle class="st" cx="52" cy="52" r="40" opacity=".28"/><circle class="st ring" cx="52" cy="52" r="40" transform="rotate(-90 52 52)"/>'
                '<path class="fi" d="M43 34 L74 52 L43 70 Z"/>'),
    "tirer": '<g class="spin"><path class="st" d="M84 52 A32 32 0 1 1 70 26"/><path class="fi" d="M62 8 L88 22 L62 40 Z"/></g>',
}


def name_tag(spec: dict) -> str:
    under = f'<span>{html.escape(spec["sous"])}</span>' if spec.get("sous") else ""
    return f'<div class="ntag"><b>{html.escape(spec["texte"])}</b>{under}</div>'


def span_of(item: dict, rows: list, index: int, word_time) -> tuple:
    reach = item.get("etendre", 0)
    first = item["mot"] if "mot" in item else item["items"][0]["mot"]
    start = word_time(rows, index, C.token(first), reach) - LEAD_S
    if item.get("fin"):
        end = word_time(rows, index, C.token(item["fin"]), reach)
    else:
        end = rows[min(index + reach, len(rows) - 1)]["t1"] + item.get("tenir", TAIL_S)
    return max(start, 0), end


def out_delay(start: float, end: float) -> str:
    return f"--out:{max(end - start - OUT_S, 0):.3f}s"


def notif(item: dict, start: float, end: float, at) -> str:
    top = TOP + item.get("rang", 0) * (BANNER_H + BANNER_GAP)
    return (f'<div class="pn" style="top:{top}px;{out_delay(start, end)}"><span class="ic"></span><div><small>{html.escape(item["app"])}</small>'
            f'<b>{html.escape(item["texte"])}</b></div></div>')


def price(item: dict, start: float, end: float, at) -> str:
    flip = at(item["bascule"]) - start
    return (f'<div class="pp" style="top:{item.get("y", TOP)}px;--flip:{flip:.3f}s;{out_delay(start, end)}"><i class="a">{html.escape(item["avant"])}</i>'
            f'<i class="b">{html.escape(item["apres"])}</i></div>')


def gauge(item: dict, start: float, end: float, at, cid: str) -> str:
    """La barre monte par paliers, chacun sur son mot. Les images clés tiennent dans une balise de style propre au calque."""
    span = max(end - start, .01)
    steps, level = ["0% { transform: scaleY(0); }"], 0.0
    for word, percent in item["niveaux"]:
        moment = (at(word) - start) / span * 100
        steps.append(f"{max(moment, 0):.2f}% {{ transform: scaleY({level:.3f}); }}")
        level = percent / 100
        steps.append(f"{min(moment + .35 / span * 100, 100):.2f}% {{ transform: scaleY({level:.3f}); }}")
    steps.append(f"100% {{ transform: scaleY({level:.3f}); }}")
    style = f"<style>@keyframes {cid}-fill {{ {' '.join(steps)} }}</style>"
    return (f'{style}<div class="pj" style="top:{item.get("y", TOP)}px;{out_delay(start, end)}"><b>{html.escape(item["label"])}</b>'
            f'<div class="tr"><div class="fl" style="animation:{cid}-fill {span:.3f}s linear both"></div></div></div>')


def tiles(item: dict, start: float, end: float, at) -> str:
    out = []
    for k, tile in enumerate(item["items"]):
        left = TILE_LEFT + k * (TILE_W + TILE_GAP)
        delay = max(at(tile["mot"]) - start, 0)
        out.append(f'<div class="pt" style="left:{left}px;top:{item.get("y", TOP)}px;--a:{delay:.3f}s"><svg viewBox="0 0 104 104">{ICONS[tile["icone"]]}</svg>'
                   f'<b>{html.escape(tile["label"])}</b></div>')
    return "".join(out)


def coins(item: dict, start: float, end: float, at) -> str:
    total = COIN_COUNT * COIN_SIZE + (COIN_COUNT - 1) * 30
    left = (X.OUT_W - total) / 2
    return "".join(f'<i class="pc" style="left:{left + k * (COIN_SIZE + 30):.0f}px;top:{item.get("y", TOP + 30) + (k % 2) * 26}px;'
                   f'--a:{.02 + k * COIN_STEP_S:.2f}s;{out_delay(start, end)}"></i>' for k in range(COIN_COUNT))


def ui_layers(prefix: str, rows: list, index: int, track: int, word_time) -> list:
    check_text(rows[index:index + 1 + max(item.get("etendre", 0) for item in rows[index]["ui"])], rows[index]["ui"])
    layers = []
    for k, item in enumerate(rows[index]["ui"]):
        start, end = span_of(item, rows, index, word_time)

        def at(word: str, _item=item) -> float:
            return word_time(rows, index, C.token(word), _item.get("etendre", 0))

        cid = f"{prefix}_{k}"
        kind = item["type"]
        body = (gauge(item, start, end, at, cid) if kind == "jauge" else
                {"notif": notif, "prix": price, "tuiles": tiles, "pieces": coins}[kind](item, start, end, at))
        layers.append(X.layer(cid, start, end, track + k, Z_UI, body))
    return layers


def moments(item: dict, rows: list, index: int, word_time) -> list:
    """Instants où l'élément change à l'écran : son arrivée, puis chaque palier, bascule ou tuile."""
    reach = item.get("etendre", 0)
    words = [item["mot"]] if "mot" in item else []
    words += [tile["mot"] for tile in item.get("items", [])]
    words += [item["bascule"]] if item.get("bascule") else []
    words += [word for word, _percent in item.get("niveaux", [])[1:]]
    return [word_time(rows, index, C.token(word), reach) for word in words]


def ui_events(rows: list, index: int, word_time) -> list:
    """Un son par changement : l'arrivée prend le rôle de l'élément, la bascule du prix prend la caisse."""
    found = []
    for item in rows[index].get("ui", []):
        flip = word_time(rows, index, C.token(item["bascule"]), item.get("etendre", 0)) if item.get("bascule") else None
        for at in moments(item, rows, index, word_time):
            found.append(("caisse" if at == flip else SOUND_OF[item["type"]], at))
    return found


def ui_changes(rows: list, index: int, word_time) -> list:
    return [round(at, 2) for item in rows[index].get("ui", []) for at in moments(item, rows, index, word_time)[:1]]


def check_text(covered: list, items: list) -> None:
    """Chaque texte d'interface doit être fait de mots dits dans la ligne ou dans les lignes qu'elle couvre."""
    spoken = {C.token(w["text"]) for row in covered for w in row["_words"]}
    for item in items:
        shown = [item.get(key, "") for key in ("app", "texte", "avant", "apres", "label")] + [tile["label"] for tile in item.get("items", [])]
        for text in shown:
            missing = [word for word in text.split() if C.token(word) not in spoken]
            if missing:
                raise ValueError(f"interface : « {' '.join(missing)} » n'est pas dit dans « {covered[0]['phrase']} »")
