"""Contrôle anti-ennui : applique la règle « jamais ennuyeux » et liste les moments qui décrochent.

    python -X utf8 tools/check_pacing_rl.py a14r

Sortie 1 si un seuil est dépassé. Réussir ce contrôle ne prouve pas qu'un clip est bon : il prouve seulement qu'aucun trou évident ne reste.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIRST_EVENT_S = 1.0
MAX_EVENT_GAP_S = 2.0
MAX_BIG_GAP_S = 4.0
MAX_PAUSE_S = 0.2
MAX_FRAME_S = 3.0
FLASH_S = 0.35
TARGET_S = (25, 45)
PANEL_GROUPS = {"solo_cu": "solo", "solo_ms": "solo"}


def holes(times: list, limit: float, duration: float) -> list:
    """Intervalles de plus de `limit` secondes sans événement, fin du clip comprise."""
    points = [0.0, *sorted(times), duration]
    return [[round(a, 2), round(b, 2)] for a, b in zip(points, points[1:]) if b - a > limit]


def main(clip: str) -> int:
    data = json.loads((ROOT / "clips" / clip / "events.json").read_text(encoding="utf-8"))
    duration, frames = data["duration"], data["frames"]
    cuts = [f["t"] for a, f in zip(frames, frames[1:]) if a["layout"] != f["layout"]] + data.get("scenes", [])
    events = [*[f["t"] for f in frames[1:]], *[a["t"] for a in data["accents"]]]
    pauses = sorted(p for p in data["pauses"] if p > MAX_PAUSE_S)
    allowed = pauses[len(pauses) - data["holds"]:] if data["holds"] else []
    same = [f["t"] for a, f in zip(frames, frames[1:])
            if (a["layout"], a["step"]) == (f["layout"], f["step"]) and f["end"] - f["t"] >= FLASH_S]
    problems = {
        "premier événement": [] if any(t <= FIRST_EVENT_S for t in events) else ["rien avant 1 s"],
        "trous d'événement": holes(events, MAX_EVENT_GAP_S, duration),
        "grands changements": holes(cuts, MAX_BIG_GAP_S, duration),
        "pauses": [p for p in pauses if p not in allowed],
        "cadres trop longs": [[f["t"], f["end"]] for f in frames if f["end"] - f["t"] > MAX_FRAME_S],
        "même cadre de suite": same,
    }
    failed = {k: v for k, v in problems.items() if v}
    rate = len(events) / duration * 60
    print(json.dumps({"clip": clip, "durée_s": duration, "dans_la_cible": TARGET_S[0] <= duration <= TARGET_S[1],
                      "blocs": len(frames), "grands_changements": len(cuts), "événements_par_minute": round(rate, 1), "échecs": failed}, ensure_ascii=False))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
