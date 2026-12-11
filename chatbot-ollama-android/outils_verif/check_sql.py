"""Verifie le SQL de DatabaseHelper.java avec le vrai moteur SQLite (celui d'Android) via le module sqlite3 de Python :
  1. le schema (onCreate) s'execute ;
  2. chaque requete SELECT / UPDATE ecrite dans le Java se compile contre ce schema (colonnes, syntaxe) ;
  3. scenarios : e-mail unique, suppression en cascade (compte -> conversations -> messages), liste avec apercu et recherche.
Les requetes sont LUES dans le fichier Java : aucune copie a maintenir."""
import re
import sqlite3
import sys
from pathlib import Path

SRC = Path(r"D:\clippingsystem\chatbot-ollama-android\app\src\main\java\com\example\ollamachat\data\local\DatabaseHelper.java").read_text(encoding="utf-8")
LIT = re.compile(r'"((?:[^"\\]|\\.)*)"')


def expression_at(text, start):
    """Lit une expression Java faite de litteraux et d'identifiants reliés par + ; s'arrete a , ) ou ; hors litteral."""
    i, parts = start, []
    while i < len(text):
        c = text[i]
        if c == '"':
            m = LIT.match(text, i)
            parts.append(("lit", m.group(1)))
            i = m.end()
        elif c in ",);":
            break
        elif c == "+" or c.isspace():
            i += 1
        else:
            m = re.match(r"\w+", text[i:])
            if not m:
                break
            parts.append(("id", m.group(0)))
            i += m.end()
    return parts


def render(parts, subst):
    return "".join(p if k == "lit" else subst.get(p, "") for k, p in parts)


errors = []
creates = []
on_create = SRC[SRC.index("public void onCreate"):SRC.index("public void onUpgrade")]
for m in re.finditer(r"db\.execSQL\(", on_create):
    creates.append(render(expression_at(on_create, m.end()), {}))
if not creates:
    errors.append("aucune instruction CREATE trouvee dans onCreate")

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")  # equivalent de setForeignKeyConstraintsEnabled(true)
for sql in creates:
    try:
        db.execute(sql)
    except sqlite3.Error as e:
        errors.append(f"schema : {e} -> {sql[:80]}")
print(f"schema : {len(creates)} instructions executees")

# ---- toutes les requetes de lecture / ecriture du Java
queries = []
for m in re.finditer(r'(rawQuery|execSQL)\(', SRC):
    if m.start() > SRC.index("public void onCreate") and m.start() < SRC.index("public void onUpgrade"):
        continue
    if m.start() > SRC.index("public void onUpgrade") and m.start() < SRC.index("// ====") :
        continue  # DROP TABLE de onUpgrade
    queries.append(render(expression_at(SRC, m.end()), {"where": "id = ?", "sql": "@SQL@"}))
# requete de liste : String sql = ... ; sql += ... ; sql += ...
m0 = re.search(r"String sql = ", SRC)
base = render(expression_at(SRC, m0.end()), {})
adds = [render(expression_at(SRC, m.end()), {}) for m in re.finditer(r"sql \+= ", SRC)]
queries = [q for q in queries if q != "@SQL@"]
queries.append(base + adds[1])                         # sans recherche
queries.append(base + adds[0] + adds[1])               # avec recherche

checked = 0
for sql in queries:
    s = sql.strip()
    if not s.upper().startswith(("SELECT", "UPDATE", "DELETE")):
        continue
    n = s.count("?")
    try:
        db.execute("EXPLAIN " + s, [1] * n)
        checked += 1
    except sqlite3.Error as e:
        errors.append(f"requete invalide : {e}\n      {s[:140]}")
print(f"requetes compilees contre le schema : {checked}")

# ---- scenarios
def scenario(label, fn):
    try:
        fn()
        print(f"  OK  {label}")
    except AssertionError as e:
        errors.append(f"scenario « {label} » : {e}")
        print(f"  X   {label} : {e}")


def s_unique():
    db.execute("INSERT INTO users(displayName,email,passwordHash,salt,createdAt) VALUES('A','a@x.fr','h','s',1)")
    try:
        db.execute("INSERT INTO users(displayName,email,passwordHash,salt,createdAt) VALUES('B','a@x.fr','h','s',2)")
        raise AssertionError("un e-mail en double a ete accepte")
    except sqlite3.IntegrityError:
        pass


def s_list():
    db.execute("INSERT INTO users(displayName,email,passwordHash,salt,createdAt) VALUES('B','b@x.fr','h','s',3)")
    db.execute("INSERT INTO conversations(userId,title,modelName,createdAt,updatedAt) VALUES(1,'Java et Android','qwen',10,20)")
    db.execute("INSERT INTO conversations(userId,title,modelName,createdAt,updatedAt) VALUES(1,'Recette','qwen',11,30)")
    db.execute("INSERT INTO conversations(userId,title,modelName,createdAt,updatedAt) VALUES(2,'Autre compte','qwen',12,40)")
    rows = [(1, 'user', 'Bonjour Fragment', None, 'COMPLETE', 100), (1, 'assistant', 'Un Fragment est...', None, 'COMPLETE', 101),
            (1, 'assistant', 'erreur reseau', None, 'ERROR', 102), (1, 'assistant', 'en cours', None, 'STREAMING', 103),
            (2, 'user', 'crepes', None, 'COMPLETE', 104)]
    db.executemany("INSERT INTO messages(conversationId,role,content,thinking,status,createdAt) VALUES(?,?,?,?,?,?)", rows)
    sql_all, sql_search = queries[-2], queries[-1]
    res = db.execute(sql_all, [1]).fetchall()
    assert [r[2] for r in res] == ["Recette", "Java et Android"], f"ordre/isolation inattendus : {[r[2] for r in res]}"
    preview = {r[2]: r[6] for r in res}
    assert preview["Java et Android"] == "Un Fragment est...", f"apercu inattendu : {preview}"
    assert preview["Recette"] == "crepes", f"apercu inattendu : {preview}"
    found = db.execute(sql_search, [1, "%Fragment%", "%Fragment%"]).fetchall()
    assert [r[2] for r in found] == ["Java et Android"], f"recherche dans les messages : {[r[2] for r in found]}"
    found = db.execute(sql_search, [1, "%recet%", "%recet%"]).fetchall()
    assert [r[2] for r in found] == ["Recette"], "recherche dans le titre"
    assert db.execute(sql_all, [3]).fetchall() == [], "un compte sans conversation doit avoir une liste vide"


def s_cascade():
    db.execute("DELETE FROM conversations WHERE id = 1 AND userId = 2")
    assert db.execute("SELECT COUNT(*) FROM conversations WHERE id = 1").fetchone()[0] == 1, "suppression par un autre compte"
    db.execute("DELETE FROM conversations WHERE id = 1 AND userId = 1")
    assert db.execute("SELECT COUNT(*) FROM messages WHERE conversationId = 1").fetchone()[0] == 0, "messages non supprimes avec la conversation"
    db.execute("DELETE FROM users WHERE id = 1")
    assert db.execute("SELECT COUNT(*) FROM conversations WHERE userId = 1").fetchone()[0] == 0, "conversations non supprimees avec le compte"
    assert db.execute("SELECT COUNT(*) FROM conversations WHERE userId = 2").fetchone()[0] == 1, "la conversation de l'autre compte a disparu"


def s_streaming():
    db.execute("INSERT INTO messages(conversationId,role,content,status,createdAt) VALUES(3,'assistant','x','STREAMING',1)")
    stmt = next(q for q in queries if "SET status = 'STOPPED'" in q)
    db.execute(stmt)
    assert db.execute("SELECT COUNT(*) FROM messages WHERE status = 'STREAMING'").fetchone()[0] == 0, "STREAMING non converti"


print("scenarios :")
scenario("e-mail unique", s_unique)
scenario("liste : tri, isolation par compte, apercu, recherche titre + messages", s_list)
scenario("suppression en cascade et isolation", s_cascade)
scenario("reponses « en cours » converties en « interrompues »", s_streaming)

print(f"\nERREURS : {len(errors)}")
for e in errors:
    print("  X", e)
sys.exit(1 if errors else 0)
