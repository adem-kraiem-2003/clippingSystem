import sys
from pathlib import Path

S = Path(sys.argv[1])
p = Path("D:/clippingsystem/docs/campaign_4/final_verification/FINAL_QC_REPORT.md")
t = p.read_text(encoding="utf-8")
pairs = [
    ("**MINOR FIX** | 4 images parasites d'un plan de la pièce vide, 33,08 à 33,25 s |",
     "**APPROVED** (corrigé le 8 nov.) | 6 images de pièce vide à 33,04-33,21 s : supprimées |"),
    ("**MINOR FIX** | 2 images parasites (plan d'insert « LIFE IS »), 19,75 à 19,83 s |",
     "**APPROVED** (corrigé le 8 nov.) | 2 images du meuble « LIFE IS » à 19,75-19,83 s : supprimées |"),
    ("**MINOR FIX** | 2 images parasites (insert du livre « LIFE IS LUCK »), 7,79 à 7,87 s |",
     "**APPROVED** (corrigé le 8 nov.) | 2 images du livre « LIFE IS LUCK » à 7,79-7,87 s : supprimées |"),
    ("Bilan :\n- **10 APPROVED** ;\n- **4 MINOR FIX** (f02, f06, f07, f12) ;\n- **1 BLOCKED** (f08), qui peut passer APPROVED sans aucune retouche si l'écoute confirme « $100 ».",
     "Bilan après les corrections du 8 nov. :\n- **13 APPROVED** (les 10 de départ, plus f06, f07 et f12 corrigés) ;\n- **1 MINOR FIX** (f02), qui attend ton écoute ;\n- **1 BLOCKED** (f08), qui peut passer APPROVED sans aucune retouche si l'écoute confirme « $100 »."),
    ("| f06 | 8 nov. 04:15, `cf9190e22a78`, 52,2 Mo | `f06_v2_avant_rapport`, `f06_v3_avant_variete` |",
     "| f06 | 8 nov., corrigé, `b5fe02a9fded`, 52,3 Mo | `f06_v2_avant_rapport`, `f06_v3_avant_variete`, `f06_v4_avant_correction` |"),
    ("| f07 | 8 nov. 04:27, `25cb402fb16e`, 32,5 Mo | `f07_v2_avant_rapport`, `f07_v3_avant_variete` |",
     "| f07 | 8 nov., corrigé, `248d887ca728`, 32,4 Mo | `f07_v2_avant_rapport`, `f07_v3_avant_variete`, `f07_v4_avant_correction` |"),
    ("| f12 | 8 nov. 04:19, `2a6dacc85364`, 50,4 Mo | `f12_v3_avant_variete` |",
     "| f12 | 8 nov., corrigé, `09569e313a70`, 50,7 Mo | `f12_v3_avant_variete`, `f12_v4_avant_correction` |"),
    ("### 6. f06 : la passe de Grant Hill, la chance entraînée. **MINOR FIX**", "### 6. f06 : la passe de Grant Hill, la chance entraînée. **APPROVED** (corrigé le 8 nov.)"),
    ("### 7. f07 : gérer la critique et la comparaison. **MINOR FIX**", "### 7. f07 : gérer la critique et la comparaison. **APPROVED** (corrigé le 8 nov.)"),
    ("### 12. f12 : assez malin pour s'entourer de plus malins. **MINOR FIX**", "### 12. f12 : assez malin pour s'entourer de plus malins. **APPROVED** (corrigé le 8 nov.)"),
]
for old, new in pairs:
    if t.count(old) != 1:
        print("INTROUVABLE ou multiple:", t.count(old), old[:80])
        continue
    t = t.replace(old, new)
t = t.rstrip() + (S / "addendum_qc.md").read_text(encoding="utf-8")
p.write_text(t, encoding="utf-8")
print("FINAL_QC_REPORT mis à jour")
