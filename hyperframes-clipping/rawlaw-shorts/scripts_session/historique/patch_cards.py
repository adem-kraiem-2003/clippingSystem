from pathlib import Path

PATH = Path(__file__).with_name("make_cards.py")
text = PATH.read_text(encoding="utf-8")

PAIRS = [
    # f02 : on saute la description des équipes, la chute arrive plus vite
    ('retirer=[[262.80, 268.70, "adresse d\'un autre site"], [275.20, 276.10, "faux départ"], [284.70, 300.45, "passage long"]]',
     'retirer=[[262.80, 268.70, "adresse d\'un autre site"], [270.90, 300.70, "passage long"]]'),
    ('row("but the numbers don\'t lie", big("NUMBERS"), ["sm:but the", "xl:numbers", "md:don\'t lie"], "poussee", 2, None, "montée finale")',
     'row("but the numbers don\'t lie", None, ["sm:but the", "xl:numbers", "md:don\'t lie"], "poussee", 2, None, "montée finale")'),
    # f03
    ('[424.00, 425.45, "hésitation"]', '[423.90, 425.45, "hésitation"]'),
    # f06
    ('[826.60, 828.00, "« One time on the way home, »"]', '[825.60, 828.00, "« the pass. One time on the way home, »"], [851.10, 851.90, "faux départ"]'),
    ('row("kentucky\'s up by one two seconds left", big("TWO"), ["md:kentucky\'s up by one", "xl:two seconds left"], "poussee", 3, "riser", "la tension monte")',
     'row("kentucky\'s up by one two seconds left", None, ["md:kentucky\'s up by one", "xl:two seconds left"], "poussee", 3, "riser", "la tension monte")'),
    ('row("he says grant can you make the pass", ARC, None, why="le dialogue s\'accélère")',
     'row("can you make the pass", ARC, None, why="le dialogue s\'accélère")'),
    # f07
    ('source=[1110.00, 1164.20]', 'source=[1110.00, 1163.98]'),
    ('[1113.30, 1119.25, "partie de la question"], [1121.20, 1121.50, "« because »"]', '[1113.30, 1121.50, "partie de la question"]'),
    # f08 : le montant reste en sous-titre simple tant qu'il n'est pas confirmé à l'oreille
    ('ouverture=[1329.40, 1332.95]', 'ouverture=[1329.40, 1332.90]'),
    ('hote=[[1303.30, 1305.55], [1315.60, 1316.00], [1332.90, 1333.20]]', 'hote=[[1303.30, 1305.55], [1315.60, 1316.00]]'),
    ('[1324.05, 1325.20, "répétition"]]', '[1324.05, 1325.20, "répétition"], [1332.90, 1334.05, "« Yeah. And so »"]]'),
    ('["sm:if i told you that every time you went", "md:into the drive-thru teller", "md:and put $100 in the bank"], son="transition"',
     'None, son="transition"'),
    ('row("that the bank would take your $100 and give you $100", None, ["md:that the bank would take your $100", "xl:and give you $100"], why="montant à confirmer à l\'écoute", monde="papier", y=LOW)',
     'row("that the bank would take your $100 and give you $100", None, None, why="montant à confirmer à l\'écoute, jamais en grand")'),
    ('row("and until it stops working i\'m going to keep driving through the drive-thru"', 'row("it\'s working and until it stops working i\'m going to keep driving through the drive-thru"'),
    ('["sm:and until it stops working", "md:i\'m going to keep driving", "xl:through the drive-thru"]', '["sm:it\'s working and until it stops working", "md:i\'m going to keep driving", "xl:through the drive-thru"]'),
    # f09
    ('row("there\'s clicks click click click click click", ARC, None, why="il imite les clics")', 'row("click click click click click", ARC, None, why="il imite les clics")'),
    # f10
    ('retirer=[[1734.00, 1738.45, "redondance"], [1744.50, 1751.15, "redondance"]]',
     'retirer=[[1721.70, 1729.80, "redondance"], [1734.00, 1738.45, "redondance"], [1744.50, 1751.15, "redondance"], [1752.05, 1753.25, "répétition"], [1754.45, 1759.10, "liste"]]'),
    ('row("okay there\'s one sugar cube and that\'s where all the ants are", None, ["sm:there\'s one sugar cube and", "md:that\'s where all the ants are"]',
     'row("okay there\'s one sugar cube and that\'s where all the ants are", None, ["sm:okay there\'s one sugar cube and", "md:that\'s where all the ants are"]'),
    ('row("i look at it as a meal meal has to be balanced", None, ["sm:i look at it as a meal", "md:meal has to be balanced"]',
     'row("meal has to be balanced", None, ["sm:meal has to be", "xl:balanced"]'),
    # f11
    ('row("are they an a a b or a c", big("A B C"), ["sm:are they an", "xl:a a b or a c"], "punch", 2, None, "deuxième exercice")',
     'row("are they an a a b or a c", None, ["sm:are they an", "xl:a a b or a c"], "punch", 2, None, "deuxième exercice")'),
    # f12 : l'ouverture commence sans « and »
    ('row("and smart enough to go find people who are", big("SMART"), ["sm:and smart enough to", "xl:go find people", "md:who are"]',
     'row("smart enough to go find people who are", big("SMART"), ["sm:smart enough to", "xl:go find people", "md:who are"]'),
    # f15
    ('retirer=[[3313.85, 3315.70, "« you know, catch and release is like, »"], [3333.20, 3337.95, "répétition"], [3337.96, 3338.65, "« Sure. »"], [3346.45, 3358.45, "projet du jour de l\'interview"]]',
     'retirer=[[3313.85, 3315.70, "« you know, catch and release is like, »"], [3328.40, 3338.65, "noms de projets et répétition"], [3346.45, 3358.45, "projet du jour de l\'interview"]]'),
    ('hote=[[3320.05, 3321.05], [3337.95, 3338.65]]', 'hote=[[3320.05, 3321.05]]'),
    ('row("so i hunt money is my hobby", big("MONEY"), ["sm:so i", "xl:hunt money", "sm:is my hobby"], "punch", 2, "statement", "la phrase qui surprend")',
     'row("i hunt money is my hobby", big("MONEY"), ["xl:i hunt money", "sm:is my hobby"], "punch", 2, "statement", "la phrase qui surprend")'),
    ('row("like why would we eat this shit", ARC, None, "humour", 2, "humor", "le rire")', 'row("why would we eat this shit", ARC, None, "humour", 2, "humor", "le rire")'),
    # f16 : la vraie question de l'hôte, le doute sur « peril » et la fin hésitante partent
    ('source=[3486.65, 3544.35]', 'source=[3466.65, 3544.35]'),
    ('hote=[[3486.65, 3487.85], [3494.25, 3494.80], [3502.00, 3502.60]]', 'hote=[[3466.60, 3471.15], [3494.25, 3494.80], [3502.00, 3502.60]]'),
    ('retirer=[[3488.35, 3492.70, "phrase hésitante"], [3508.90, 3516.50, "plan d\'embauche daté"], [3531.50, 3535.80,',
     'retirer=[[3471.10, 3492.70, "fin de question et phrase hésitante"], [3508.90, 3516.50, "plan d\'embauche daté"], [3519.40, 3523.60, "phrase incertaine à l\'écoute"], [3531.50, 3535.80,'),
    ('row("do you think i\'m wrong about that", None, None, son="transition", why="l\'hôte pose la question")',
     'row("do you think that it\'s going to become a lot more difficult for new businesses", None, None, son="transition", why="l\'hôte pose la question")'),
    ('row("but look ai is here it\'s not going away", ARC, None, "punch", 2, None, "il pose le fait")', 'row("it\'s not going away", ARC, None, "punch", 2, None, "il pose le fait")'),
    ('                    row("and if you don\'t pay attention to it", None, None, why="l\'avertissement monte"),\n', ''),
]

for old, new in PAIRS:
    if old not in text:
        raise SystemExit(f"introuvable : {old[:80]}")
    text = text.replace(old, new)
PATH.write_text(text, encoding="utf-8")
print("cartes corrigées")
