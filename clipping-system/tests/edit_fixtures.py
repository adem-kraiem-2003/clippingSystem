import copy
from typing import Any


def w(index: int, text: str, start: float, end: float) -> dict:
    return {"id": f"w_{index:06d}", "word": text, "start": start, "end": end, "probability": 0.9}


WORDS = [
    w(1, "So", 0.30, 0.50), w(2, "the", 0.55, 0.70), w(3, "plan", 0.75, 1.10), w(4, "is", 1.15, 1.30),
    w(5, "simple.", 1.35, 1.90),
    w(6, "Um,", 2.90, 3.20),
    w(7, "we", 4.40, 4.55), w(8, "go", 4.60, 4.80), w(9, "up", 4.85, 5.10), w(10, "there", 5.15, 5.50),
    w(11, "and", 5.55, 5.70), w(12, "we", 5.75, 5.90), w(13, "fly.", 5.95, 6.60),
    w(14, "Nobody", 8.00, 8.40), w(15, "believed", 8.45, 8.90), w(16, "me.", 8.95, 9.40),
]
GAPS = [(0.0, 0.28), (1.95, 2.85), (3.25, 4.35), (6.70, 7.95), (9.50, 12.0)]
CLIP_DURATION = 12.0


def base_plan(**changes: Any) -> dict:
    plan = {
        "schema_version": 1,
        "clip_id": "clip_001",
        "analysis": {
            "types": ["story", "funny"],
            "emotion": "excited",
            "pace": "medium",
            "summary": "Il annonce son plan, hésite, puis personne ne l'a cru.",
            "moments": [{"at": "w_000003", "kind": "hook", "note": "le plan"},
                        {"at": "w_000014", "kind": "payoff", "note": "personne ne l'a cru"}],
        },
        "style": {"strategy": "FAST_PACED", "profile": "DEFAULT", "reason": "réaction drôle et rapide"},
        "structure": {
            "start": "w_000001",
            "end": "w_000016:end",
            "teaser": None,
            "payoff": {"start": "w_000014", "end": "w_000016:end"},
            "ending": {"type": "cut", "duration_s": 0},
        },
        "cuts": [{"type": "words", "start": "w_000006", "end": "w_000006", "reason": "hésitation",
                  "transition": "cut"}],
        "pauses": None,
        "reframe": {"layout": "track_face", "no_face": "hold", "shots": []},
        "zooms": [{"at": "w_000014", "until": "w_000016:end", "strength": "medium", "ease": "smooth",
                   "reason": "la chute"}],
        "captions": {"enabled": True, "preset": "bold_highlight", "position": "lower_middle",
                     "emphasis": ["w_000013"], "hide": [], "corrections": {}},
        "text_overlays": [{"text": "THE PLAN", "at": "@start", "until": "w_000005:end", "style": "headline",
                           "position": "top", "animation": "pop", "purpose": "hook"}],
        "broll": [],
        "sfx": [{"at": "w_000014", "sound": "whoosh", "variant": None, "level": "subtle",
                 "reason": "entrée de la chute"}],
        "music": {"enabled": False, "reason": "la voix suffit"},
        "audio": {"noise_reduction": "none", "normalize": True},
        "graphics": {"progress_bar": False},
        "transformation": {"original": "extrait brut d'un live",
                           "added_value": "accroche écrite et rythme resserré"},
    }
    merged = copy.deepcopy(plan)
    merged.update(copy.deepcopy(changes))
    return merged
