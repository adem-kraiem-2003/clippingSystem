from pathlib import Path

D = Path("D:/clippingsystem/docs/campaign_4/final_verification")

def patch(name, pairs):
    p = D / name
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        n = t.count(old)
        if n != 1:
            print("PROBLEME", name, n, old[:70])
            continue
        t = t.replace(old, new)
    p.write_text(t, encoding="utf-8")

patch("PUBLICATION_MASTER_REPORT.md", [
    ("- **10 vidéos publiables** (APPROVED) : a14m, f01, f03, f04, f09, f10, f11, f13, f15, f16.\n- **4 MINOR FIX** :\n  - f06, f07, f12 : images parasites de 2 à 4 images, corrigées par la clé `coupes` puis un rendu complet ;\n  - f02 : question de l'hôte à vérifier à l'oreille.\n",
     "- **13 vidéos publiables** (APPROVED) : a14m, f01, f03, f04, f06, f07, f09, f10, f11, f12, f13, f15, f16. f06, f07 et f12 ont été corrigés le 8 nov. (images parasites supprimées, son strictement identique ; voir `FINAL_QC_REPORT.md`, « Corrections appliquées »).\n- **1 MINOR FIX** : f02, question de l'hôte à vérifier à l'oreille (extrait envoyé).\n"),
    ("- **1 BLOCKED** : f08, à cause du montant « $100 » à confirmer à l'oreille. Si l'écoute le confirme, f08 passe APPROVED sans retouche.",
     "- **1 BLOCKED** : f08, à cause du montant « $100 » à confirmer à l'oreille (extrait envoyé). Si l'écoute le confirme, f08 passe APPROVED sans retouche."),
    ("### 6. f06 · Grant Hill · MINOR FIX", "### 6. f06 · Grant Hill · APPROVED (corrigé le 8 nov.)"),
    ("### 7. f07 · les critiques · MINOR FIX", "### 7. f07 · les critiques · APPROVED (corrigé le 8 nov.)"),
    ("### 12. f12 · assez malin · MINOR FIX", "### 12. f12 · assez malin · APPROVED (corrigé le 8 nov.)"),
    ("- **Avant de publier :** retirer les 4 images d'insert (33,08 à 33,25 s) ; trancher les noms dans les bulles ; attribution Noto.",
     "- **Avant de publier :** trancher les noms dans les bulles ; attribution Noto. (Images parasites déjà retirées.)"),
    ("- **Avant de publier :** retirer les 2 images d'insert (19,75 à 19,83 s).",
     "- **Avant de publier :** rien (images parasites déjà retirées)."),
    ("- **Avant de publier :** retirer les 2 images d'insert (7,79 à 7,87 s) ; option, supprimer l'écran partagé de 0,29 s à 12,71 s ; trancher les gros mots.",
     "- **Avant de publier :** trancher les gros mots (images parasites déjà retirées ; l'écran partagé de 0,29 s à 12,71 s est une vraie coupe de la source, laissé tel quel)."),
    ("| Corriger f06, f07, f12 (images parasites) | 3 rendus complets puis contrôles | environ 20 min de calcul |",
     "| Corriger f06, f07, f12 (images parasites) | **fait le 8 nov.**, sauvegardes `_v4_avant_correction` | — |"),
])
patch("YOUTUBE_TITLES.md", [
    ("Les clips en **MINOR FIX** ou **BLOCKED** (f02, f06, f07, f08, f12) ont leur titre prêt, mais ne se publient qu'après correction (voir `FINAL_QC_REPORT.md`).",
     "Les clips f02 (MINOR FIX) et f08 (BLOCKED) ont leur titre prêt, mais ne se publient qu'après ton écoute (voir `FINAL_QC_REPORT.md`)."),
    ("## 6. f06 · La passe de Grant Hill, la chance entraînée · MINOR FIX", "## 6. f06 · La passe de Grant Hill, la chance entraînée · APPROVED"),
    ("## 7. f07 · Gérer la critique et la comparaison · MINOR FIX", "## 7. f07 · Gérer la critique et la comparaison · APPROVED"),
    ("## 12. f12 · Assez malin pour s'entourer de plus malins · MINOR FIX", "## 12. f12 · Assez malin pour s'entourer de plus malins · APPROVED"),
])
patch("YOUTUBE_DESCRIPTIONS.md", [
    ("Les clips en MINOR FIX ou BLOCKED (f02, f06, f07, f08, f12) ne se publient qu'après correction.",
     "Les clips f02 (MINOR FIX) et f08 (BLOCKED) ne se publient qu'après ton écoute."),
    ("## 3. f02 · MINOR FIX (publier après correction)", "## 3. f02 · MINOR FIX (publier après ton écoute)"),
    ("## 6. f06 · MINOR FIX (publier après correction)", "## 6. f06 · APPROVED (corrigé)"),
    ("## 7. f07 · MINOR FIX (publier après correction)", "## 7. f07 · APPROVED (corrigé)"),
    ("## 12. f12 · MINOR FIX (publier après correction)", "## 12. f12 · APPROVED (corrigé)"),
])
patch("THUMBNAIL_CONCEPTS.md", [
    ("## 3. f02 · « opposite of a mill » (après correction)", "## 3. f02 · « opposite of a mill » (après ton écoute)"),
    ("## 6. f06 · la passe de Grant Hill (après correction)", "## 6. f06 · la passe de Grant Hill"),
    ("## 7. f07 · critiques (après correction)", "## 7. f07 · critiques"),
    ("## 12. f12 · assez malin (après correction)", "## 12. f12 · assez malin"),
])
patch("THUMBNAIL_GENERATION_PROMPTS.md", [
    ("## 3. f02 · « NOT A MILL » (après correction du clip)", "## 3. f02 · « NOT A MILL » (après ton écoute)"),
    ("## 6. f06 · « NOT LUCK » (après correction du clip)", "## 6. f06 · « NOT LUCK »"),
    ("## 7. f07 · « DON'T HATE THE PLAYER » (après correction du clip)", "## 7. f07 · « DON'T HATE THE PLAYER »"),
    ("## 12. f12 · « NOT SMART? » (après correction du clip)", "## 12. f12 · « NOT SMART? »"),
])
print("fait")
