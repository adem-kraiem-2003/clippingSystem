from pathlib import Path
p = Path("tools/build_lhm.py")
s = open("tools/build_lhm.py", encoding="utf-8").read()
start = s.index('# Version 3 (3 nov.)')
end = s.index('# ------', start)
new = '''# Version 3 (3 nov.) : mêmes fiches que la version 2, mais instants de l'alignement forcé (tools/align_lhm.py) pour les sous-titres,
# les hésitations et les coupes. Les retouches de mots (skip_words, fix) et les bornes exactes de la version 2 ne servent plus ;
# V3_OVERRIDES garde ce que le mot aligné ne peut pas décider seul.
V3_OVERRIDES = {
    "01i": dict(keep=[(419.96, 439.19), (493.25, 500.98), (508.86, 525.50, "s"), (533.28, 542.10, "s")]),
}


def plain_ranges(ranges):
    """Plages sans drapeau : une seule (début, fin) ou une liste de plages."""
    if ranges and not isinstance(ranges[0], (tuple, list)):
        return tuple(ranges[:2])
    return [tuple(r[:2]) for r in ranges] if ranges else ranges


for _key in [k for k, v in CLIPS.items() if v.get("v2")]:
    _spec = {k: v for k, v in CLIPS[_key].items() if k not in ("skip_words", "fix")}
    CLIPS[_key[:-1] + "3"] = {**_spec, "aligned": True, "snap": "word", "silence_db": V2_SILENCE_DB,
                              "keep": plain_ranges(_spec["keep"]), "cold": plain_ranges(_spec.get("cold")),
                              **V3_OVERRIDES.get(_key[:-1], {})}


'''
open("tools/build_lhm.py","w",encoding="utf-8",newline=chr(13)+chr(10)).write(s[:start] + new + s[end:])
