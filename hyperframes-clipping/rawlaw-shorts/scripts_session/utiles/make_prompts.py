"""Écrit un fichier de prompts complets par clip, et un fichier qui les réunit tous."""
from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/cartes")
STYLE = ("Editorial paper cut illustration on a plain warm cream background color #EFE8DA, clean flat shapes, subtle paper grain, soft shadow between "
         "layers, restrained palette of cream, black, deep navy and one touch of gold.")
FRAME = ("The whole subject stays in the upper two thirds of the image, the bottom third stays plain empty cream, the upper left corner stays simple. "
         "No real person, no recognizable face, no brand, no logo, no letters, no numbers, no text, no watermark, vertical 9:16 composition.")

IMAGES = {
    "f01": [("parking_plein", "« the parking lot's full »", "A small friendly roadside restaurant seen from a high three quarter angle, warm glowing windows, and a parking lot in front of it packed with simple toy like cars in every single space, a short line of tiny faceless paper figures waiting at the door. The scene feels busy and alive."),
            ("parking_vide", "« the parking lot's empty »", "The same small roadside restaurant seen from the same high three quarter angle, with dark windows, and a completely empty parking lot in front of it, clean white parking lines with no car at all, one single dry leaf on the ground. The scene feels quiet and abandoned.")],
    "f02": [("dossiers", "« by hundreds and hundreds and hundreds of cases »", "Towering stacks of manila case folders rising from the bottom of the subject area almost to the top, dozens of stacks of different heights, seen slightly from below so they feel enormous, a small wooden gavel resting at the foot of the tallest stack.")],
    "f03": [("eglise", "« on a Wednesday »", "A small quiet stone church at the end of a street at dusk, warm light in its stained glass windows, simple cross on the roof, an empty sidewalk in front and a large calendar page shape floating behind the church like a moon, blank with no numbers. The mood is calm and ordinary."),
            ("chemins", "« 1,000 left turns, 1,000 right turns, 1,000 U-turns »", "A winding road seen from above that splits again and again into dozens of branching paths spreading across the image like a tree, all paths in dark navy, and one single path traced in gold from the bottom to the top. No vehicle and no figure."),
            ("famille", "« I don't have my kids, I don't have my grandkids »", "A family tree made of completely faceless solid black paper silhouettes: a couple at the top, three adult children below them, then a row of small grandchildren, each one linked to the others by thin gold lines. The silhouettes have no facial features and no identifiable details.")],
    "f04": [("paresseux", "« a sloth will be born »", "A tiny exhausted baby sloth clinging to a single thin jungle branch, drooping arms, sleepy closed eyes, a few large dark green leaves around it. The mood is gently funny and fragile. Add a restrained touch of jungle green to the palette."),
            ("lion", "« a lion is born, and he's the king »", "A tiny lion cub sitting proudly on a rock, chest out, wearing a small gold crown, with warm golden fur shapes and a large soft sun disc behind it. The mood is proud and funny.")],
    "f06": [("terrain", "« threw the ball the length of the floor »", "A generic basketball court seen from directly above, drawn with clean dark lines, with a dashed gold arc that travels the full length of the floor from one baseline to the far basket, and a small orange ball in the air on that arc. No players, no team colors, no team marks, no scoreboard."),
            ("eclair", "« getting hit by lightning »", "One huge jagged gold lightning bolt falling from a single dark navy storm cloud at the top of the image down to a tiny faceless black paper figure standing alone on a flat field, seen from far away. No injury, no fire, the mood is ironic and graphic.")],
    "f07": [("voleur", "« comparison is the thief of joy »", "A faceless black paper silhouette of a thief in a mask shape and flat cap, tiptoeing away from right to left, carrying a large glowing gold heart in a sack over the shoulder. The mood is playful and graphic.")],
    "f08": [("guichet", "« the drive-thru teller »", "A generic bank drive through lane seen from a high three quarter angle: a plain bank building with columns and no sign, a teller window with a pneumatic tube, one simple car stopped at the window, and a dashed gold line that loops around the building to show the car circling again and again.")],
    "f09": [("bocal_plein", "« that jar of M&Ms »", "A clear glass jar with a metal lid, filled to the top with small round colorful candies in plain red, yellow, blue, green and orange, with nothing printed on the candies, a single gold coin lying next to the jar. The candies are generic and carry no marks at all."),
            ("bocal_opaque", "« empty or blocked, you can't see what's in them »", "The same glass jar with the same metal lid and the same size and position, but now completely wrapped in matte black paper so nothing inside can be seen, a single gold coin lying next to the jar. The mood is suspicious and mysterious.")],
    "f10": [("sucres", "« think about two sugar cubes »", "Two large white sugar cubes side by side on a flat surface. The left cube is completely covered by a dense swarm of hundreds of tiny black ants crawling over each other. The right cube is clean and bright, with only two tiny black ants on top of it. Strong contrast between the crowded cube and the quiet cube."),
            ("repas", "« it's like a meal »", "A balanced meal seen from directly above on a round white plate: a thick steak, a portion of potatoes, green vegetables and a small salad, with a small dessert in a side bowl, fork and knife on each side. Simple appetizing shapes with a restrained touch of green and warm brown.")],
    "f11": [("liste", "« make a list of every employee »", "A large clipboard seen from the front with a long list of blank grey lines where names would go, nothing legible on them. To the right of each line, a small round marker: most are gold check marks and several are dark red crosses. A black pen rests on the clipboard.")],
    "f12": [("livre", "« in my book, one of the most important things I write »", "A large open hardcover book seen from slightly above, both pages filled with abstract thin grey lines that suggest text but contain no letters, and one single line highlighted with a wide gold marker stroke in the middle of the right page. Blank cover, no title.")],
    "f13": [("cabinet", "« what would Google do if it was a law firm? »", "A simplified paper cut map of the United States in deep navy, covered with small glowing gold dots connected by thin gold lines like a network, with a small pair of balanced scales of justice standing at the center of the map. Nothing else on the map, no state names, no search bar, no company colors.")],
    "f15": [("poisson", "« fun to me is not ripping a fish's eye out »", "A surprised cartoon fish in deep blue paper shapes hanging from a fishing line, the hook caught in the corner of its mouth, wide open eye, looking straight at the viewer with an offended expression. No blood, no injury shown, the mood is absurd and funny.")],
    "f16": [("ruee_or", "« this gold rush for AI »", "A crowd of tiny faceless black paper figures with pickaxes running up a tall mountain made of gold circuit board traces, the peak glowing softly. A sense of frenzy and speed, all figures heading to the same point. No robot, no company mark."),
            ("bois_peint", "« wood painted yellow »", "A large bar shaped like a gold ingot, made of raw wood and roughly painted bright yellow, the paint chipped along the edges so the wood grain is clearly visible underneath, a used paint brush with yellow paint lying next to it. The mood is ironic: it looks like gold from far away and is clearly fake up close.")],
}

SUBJECTS = {"f01": "le temps en affaires", "f02": "l'opposé d'une usine", "f03": "le mercredi qui change tout", "f04": "le paresseux et le lion", "f06": "la passe répétée",
            "f07": "ne déteste pas le joueur", "f08": "le guichet drive-thru", "f09": "le bocal de bonbons", "f10": "les cubes de sucre", "f11": "le réembaucherais-tu ?",
            "f12": "assez malin pour trouver mieux", "f13": "le cabinet Google", "f15": "chasser l'argent", "f16": "l'or des fous"}


def block(clip: str, name: str, moment: str, scene: str) -> str:
    return f"## {name}.png\nPour {moment}. À déposer pour `{clip}`.\n\n```\n{STYLE} {scene} {FRAME}\n```\n"


HEADER = ("Génère chaque image avec ton outil, garde le nom indiqué et dépose-la dans Téléchargements : je les range dans `rawlaw-shorts/assets/ia/<clip>/`. "
          "Vérifie que ton outil autorise un usage commercial, la campagne est payante. Aucune image ne montre John, l'hôte ou une personne réelle.\n")

everything = ["# Images IA du lot Raw Law", "", HEADER]
for clip, images in IMAGES.items():
    body = "\n".join(block(clip, *image) for image in images)
    (ROOT / f"{clip}_prompts_images.md").write_text(f"# Images IA du clip {clip}\n\n{HEADER}\n{body}", encoding="utf-8")
    everything += [f"# {clip} : {SUBJECTS[clip]}", "", body]
(ROOT / "PROMPTS_IMAGES_LOT.md").write_text("\n".join(everything), encoding="utf-8")
print(sum(len(v) for v in IMAGES.values()), "prompts")
