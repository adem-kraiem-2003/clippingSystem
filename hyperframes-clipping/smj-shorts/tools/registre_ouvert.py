"""Régénère assets/ouvert/REGISTRE.md : provenance, licence, taille et empreinte de chaque ressource ouverte.

    python -X utf8 tools/registre_ouvert.py
"""
import hashlib
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OPEN = ROOT / "assets" / "ouvert"
ATTRIBUTION = "Animated emoji: Noto Emoji Animation by Google, CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    lines = [
        "# Registre des ressources ouvertes", "",
        f"Mis à jour le {date.today().isoformat()}. Chaque fichier a été téléchargé sur autorisation de l'utilisateur (« si c'est open source sur internet, utilise-le directement »).",
        "Les fichiers JSON sont des données : ils ne sont jamais exécutés. Seul le lecteur `lottie_svg.min.js` l'est, après vérification de sa licence.", "",
        "## Règle", "",
        "Avant de dessiner une animation, chercher une version existante sous licence ouverte et la jouer telle quelle. Ne dessiner soi-même que s'il n'en existe pas.", "",
        "## Émojis animés Noto (Google), licence CC BY 4.0", "",
        "- Source officielle : https://googlefonts.github.io/noto-emoji-animation/ , FAQ : « Animated Noto Emoji is licensed under CC BY 4.0 ».",
        "- Licence : https://creativecommons.org/licenses/by/4.0/ . Usage commercial permis, **attribution obligatoire**, modifications à signaler (ici : taille, vitesse, décalage de début, miroir éventuel).",
        f"- **Attribution à placer dans la description de chaque publication :** `{ATTRIBUTION}`",
        "- Adresse d'un fichier : `https://fonts.gstatic.com/s/e/notoemoji/latest/<codepoint>/lottie.json`.", "",
        "| Fichier | Taille | SHA-256 (10 premiers) |", "|---|---:|---|",
    ]
    for path in sorted((OPEN / "noto").glob("*.json")):
        lines.append(f"| `noto/{path.name}` | {path.stat().st_size // 1024} Ko | {digest(path)[:10]} |")
    player = OPEN / "lottie" / "lottie_svg.min.js"
    lines += ["", "## Lecteur lottie-web 5.12.2 (Airbnb), licence MIT", "",
              "- Source : registre npm, `npm pack lottie-web@5.12.2` (empreinte vérifiée par npm), fichier `build/player/lottie_svg.min.js`.",
              f"- `lottie/lottie_svg.min.js` : {player.stat().st_size // 1024} Ko, SHA-256 {digest(player)}",
              "- Texte de licence : `lottie/LICENSE-lottie-web-MIT.md`.", "",
              "## Recherches sans résultat", "",
              "- Aucun jeu de Lottie en CC0 ou MIT trouvé en dehors des émojis Noto (recherches du 7 nov. 2026).",
              "- LottieFiles : licence « Lottie Simple License », usage commercial sans attribution, conditions propres à chaque animation ; le téléchargement demande un compte, que l'assistant ne crée pas.",
              "- IconScout, Icons8, Flaticon : gratuit avec lien d'attribution visible.",
              "- Emojis Noto sans version animée (donc dessinés sur place) : livre ouvert, banque, bocal, bonbon, ninja, loupe, presse-papiers, église, globe, montagne, bois, famille.",
              "- Emojis Noto sans version animée, testés le 11 nov. 2026 pour Social Media Justice (réponse 404) : pilule, seringue, sac d'argent, billet, carte bancaire, téléphone, lecture, rafraîchir, manette, aimant."]
    (OPEN / "REGISTRE.md").write_text(chr(10).join(lines) + chr(10), encoding="utf-8")
    print("registre écrit :", len(list((OPEN / "noto").glob("*.json"))), "animations")


if __name__ == "__main__":
    main()
