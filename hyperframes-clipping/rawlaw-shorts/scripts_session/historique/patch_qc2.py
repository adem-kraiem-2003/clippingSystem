from pathlib import Path

p = Path("D:/clippingsystem/docs/campaign_4/final_verification/FINAL_QC_REPORT.md")
lines = p.read_text(encoding="utf-8").splitlines()
out = []
for line in lines:
    if line.startswith("- **Problème, image** (`finals/f06_master.mp4`"):
        line = ("- **Problème, image (corrigé le 8 nov.)** (`finals/f06_master.mp4`, 33,04 à 33,21 s) : un plan de la pièce vide (fenêtre et écran) passait avant l'écran partagé. "
                "Cause : un bloc court était cadré d'après une image prise après la coupe de caméra. Corrigé dans `tools/framing_rl.py`, voir « Corrections appliquées ».")
    elif line.startswith("- **Problème, image** (`finals/f07_master.mp4`"):
        line = ("- **Problème, image (corrigé le 8 nov.)** (`finals/f07_master.mp4`, 19,75 à 19,83 s) : le meuble « LIFE IS » passait juste avant la scène du voleur. "
                "Cause : coupe de caméra placée une image trop tard. Corrigé par `coupes` dans la carte et par `tools/montage_rl.py`.")
    elif line.startswith("- **Problème, image** (`finals/f12_master.mp4`"):
        line = ("- **Problème, image (corrigé le 8 nov.)** (`finals/f12_master.mp4`, 7,79 à 7,87 s) : le livre « LIFE IS LUCK » passait juste avant « well listen ». "
                "Même cause et même correction que f07.")
    elif line.startswith("- **Observation** (12,71 à 13,00 s)"):
        line = ("- **Observation** (12,71 à 13,00 s) : un écran partagé de 0,29 s s'intercale entre le plan seul de John et le plan de l'hôte sur « Bullshit ». "
                "C'est une vraie coupe de la source, juste avant la réaction : laissé tel quel.")
    elif line in ("- **F.** Conforme hormis les 4 images.", "- **F.** Conforme hormis les 2 images."):
        line = "- **F.** Conforme (images parasites retirées le 8 nov.)."
    out.append(line)
p.write_text("\n".join(out) + "\n", encoding="utf-8")
print("ok")
