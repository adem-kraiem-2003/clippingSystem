f = "PLAYBOOK_LHM.md"
s = open(f, encoding="utf-8").read()
old = "Écrit le 4 nov. 2026. Les 19 clips faits sur `lhm_01` viennent du **mauvais épisode** (dit par l'utilisateur le 4 nov.) : ils ne sont pas à publier.\n"
new = "Écrit le 4 nov. 2026. L'utilisateur a d'abord dit que `lhm_01` était le mauvais épisode, puis a demandé son dossier de publication : `D:/clippingsystem/hyperframes-clipping/LHM_PUBLICATION_episode_01/`. **Brief complet et 3 guides : `BRIEF_LHM.md`.**\n"
s = s.replace(old, new)
old = "- Page dédiée conseillée, chauffe du compte obligatoire. Les 3 guides Notion ne sont pas lisibles par Claude : l'utilisateur doit les coller.\n"
new = "- Compte dédié encouragé (`@lethimmansplainclips`, `@lhmclips`), chauffe de 3 jours obligatoire, soumission dans les 30 minutes : voir `BRIEF_LHM.md`. Les pages Notion se lisent dans le navigateur intégré (faire une capture pour réveiller la page).\n"
s = s.replace(old, new)
old = "## 9. Pistes vers 9,5/10 encore ouvertes"
new = """## 9. Publication : titres, descriptions, tags

Générateur : `tools/publish_lhm_pro.py` (`--check` pour contrôler seulement). Pour un nouvel épisode, ajouter ses clips dans `CLIPS` et changer `OUT`.

- **Tags YouTube** : uniquement des mots-clés mesurés par vidIQ (`vidiq_keyword_research`, pays US), rangés dans `KEYWORDS` avec leur score. Jamais des phrases inventées : c'est ce qui faisait des scores bas sur Juvon.
- **Meilleurs mots-clés mesurés** : `let him mansplain` 68 (+1 004 %, concurrence 37), `relationship advice` 67, `relationships` 64, `what men want` 62 (+170 %), `christian shorts` 62 (+63 %).
- **Exclus** : mots très cherchés mais hors sujet (`mgtow`, `blackpill`, `sigma`). `charlie kirk` n'est pas utilisé : le nom de famille n'est jamais dit dans l'épisode.
- **TikTok et Instagram** : un seul champ de texte, le « titre » est la première ligne. Tag du brief dedans, 125 caractères au plus.
- **Instagram** : 5 hashtags au plus depuis déc. 2025. Mots cherchés écrits dans le texte, une seule demande, pas de lien.
- **Attribution** : vérifier qui parle avec `screen_shots`. La première version attribuait 01j à James alors que c'est surtout Lily Kate.
- **Skills** : `ig-caption` (son `caption.py` sert de contrôle), `ig-human`, `ig-reel`, `ig-repurpose`, `ig-viral`, installées dans `~/.claude/skills` depuis `Jakeschincariol/instagram-agent-skill` (MIT).
- **Crédits vidIQ** : 5 par appel. Compter 6 recherches de mots-clés, puis tester seulement quelques titres. Il restait 73 crédits le 4 nov. (recharge le 1er déc.).

## 10. Pistes vers 9,5/10 encore ouvertes"""
if "## 9. Publication" not in s:
    assert old in s
    s = s.replace(old, new)
    s = s.replace("## 10. Ce qui reste à obtenir de l'utilisateur", "## 11. Ce qui reste à obtenir de l'utilisateur")
s = s.replace("Le bon épisode, les 3 guides Notion, le nom de la page, la décision sur les miniatures et le planning.",
              "La deuxième vidéo, le minimum de vues de la campagne et la décision sur les miniatures.")
s = s.replace("La deuxième vidéo, les 3 guides Notion, le nom de la page, la décision sur les miniatures et le planning.",
              "La deuxième vidéo, le minimum de vues de la campagne et la décision sur les miniatures.")
open(f, "w", encoding="utf-8").write(s)

M = "C:/Users/Gigabyte/.claude/projects/C--Users-Gigabyte-Desktop-amezwear/memory/"
f = M + "lhm_recipe_archive.md"
s = open(f, encoding="utf-8").read()
s = s.replace("(videos = exact master copies, PUBLICATION.md, PUBLICATION.csv)",
              "(`pret/` = exact master copies in posting order, PUBLICATION.md, PUBLICATION.csv, PAGE_TIKTOK_INSTAGRAM.md, BRIEF_LHM.md)")
s = s.rstrip() + ("\n\nFull brief and the 3 guides were read on 4 Nov from the Notion link the user gave: `lhm-shorts/BRIEF_LHM.md`. Read it before any page or "
                  "publication work. Page proposed: @lethimmansplainclips, no bio link at start, real photo. Notion pages render in the built-in browser only after a screenshot.\n")
open(f, "w", encoding="utf-8").write(s)
f = M + "clipping_campaign_lhm.md"
s = open(f, encoding="utf-8", newline="").read()
s = s.replace("Notion guides not readable — user must paste them", "Notion guides read 4 Nov, see lhm-shorts/BRIEF_LHM.md")
open(f, "w", encoding="utf-8", newline="").write(s)
