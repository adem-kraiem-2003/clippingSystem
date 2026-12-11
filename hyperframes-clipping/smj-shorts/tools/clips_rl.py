"""Fiches des clips Raw Law. Temps en secondes dans le master. `tags` : (texte, y, début, durée)."""

HOST_TAG = "Raw Law Media podcast host"

CLIPS = {
    "a14": dict(
        start=3117.40, end=3154.75,
        hook="“I'll tell you what makes the skin thicker.”",
        topic="JOHN MORGAN ON ONLINE HATE",
        hook_s=3.6,
        keywords=["hate", "anonymous", "mean", "thick", "thicker", "money", "green", "alligator"],
        tags=[(HOST_TAG, 840, 0.3, 3.0), ("John Morgan", 1420, 6.4, 3.2)],
    ),
    "a14z": dict(
        start=3117.40, end=3154.75,
        hook="“I'll tell you what makes the skin thicker.”",
        topic="JOHN MORGAN ON ONLINE HATE",
        hook_s=3.6,
        keywords=["hate", "anonymous", "mean", "thick", "thicker", "money", "green", "alligator"],
        tags=[(HOST_TAG, 850, 0.3, 3.0), ("John Morgan", 1420, 6.4, 2.8)],
        credit_top=860,
        framing=dict(solo=["solo_cu", "solo_ms"], inserts=[(3123.69, 3126.64, "split_john"), (3142.76, 3144.90, "split_john"),
                                                           (3144.90, 3148.05, "host")]),
    ),
}
