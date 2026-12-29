"""
Vérification automatique de la validité des questions générées (RALI-DEM).

Pour chaque objectif et chaque mode de Bloom, génère N questions et vérifie :
  1. structure : 4 options non vides, toutes distinctes, la bonne réponse
     ne figure pas parmi les distracteurs ;
  2. exactitude (oracle indépendant du générateur) pour les objectifs dont
     la réponse se calcule à partir de l'énoncé :
       - VVER et TVER (Compréhension et Analyse) : table de vérité recalculée ;
  3. échecs : questions non produites (None) après les 15 tentatives,
     sur des sessions simulées conformes au plan de session (30 couples).

Usage : python tests/verifier_validite_generateur.py [N]
"""
import os, re, sys, random, json
from collections import Counter, defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import generator as G

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
random.seed(2026)

# Oracle indépendant : tables de vérité écrites ici, pas importées
OP = {
    "∧": lambda p, q: p and q,
    "∨": lambda p, q: p or q,
    "⇒": lambda p, q: (not p) or q,
    "⇔": lambda p, q: p == q,
}
FORMULES = {
    "P ∧ Q": lambda p, q: p and q,
    "P ∨ Q": lambda p, q: p or q,
    "P ⇒ Q": lambda p, q: (not p) or q,
    "Q ⇒ P": lambda p, q: (not q) or p,
    "P ⇔ Q": lambda p, q: p == q,
}
LIGNES = [(True, True), (True, False), (False, True), (False, False)]
VAL = {"vraie": True, "fausse": False, "v": True, "f": False}


def norm(s):
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def oracle(code, bloom, q):
    """Renvoie (attendu, obtenu) ou None si l'objectif n'a pas d'oracle."""
    e, r = q["enonce"], q["reponse_correcte"]
    m = re.search(r"P\s*(?:=|est)\s*(vraie|fausse)", e, re.I)
    n = re.search(r"Q\s*(?:=|est)\s*(vraie|fausse)", e, re.I)
    s = re.search(r"P ([∧∨⇒⇔]) Q", e) if code in ("VVER", "TVER") else re.search(r" ([∧∨⇒⇔]) ", e)
    if m and n and s and not (code == "TVER" and bloom == "analyse"):
        p, qv, op = VAL[m.group(1).lower()], VAL[n.group(1).lower()], s.group(1)
        attendu = "vraie" if OP[op](p, qv) else "fausse"
        obtenu = norm(r).split(" ")[0]
        return attendu, obtenu
    if code == "TVER" and bloom == "analyse":
        table = re.findall(r"P=([VF]), Q=([VF]) → ([VF])", e)
        t = {(VAL[a.lower()], VAL[b.lower()]): VAL[c.lower()] for a, b, c in table}
        candidates = [f for f, fn in FORMULES.items()
                      if all(fn(p, qq) == t[(p, qq)] for p, qq in LIGNES)]
        attendu = candidates[0] if len(candidates) == 1 else "ambigu"
        obtenu = r.split(" — ")[0].strip()
        # chaque distracteur doit désigner une formule de table différente
        for d in q["distracteurs"]:
            f = d.split(" — ")[0].strip()
            if f in FORMULES and all(FORMULES[f](p, qq) == t[(p, qq)] for p, qq in LIGNES):
                return attendu, "distracteur équivalent : " + f
        return attendu, obtenu
    return None


res = defaultdict(Counter)
exemples = defaultdict(list)
for code in G.GABARITS:
    for bloom in ("comprehension", "analyse"):
        etat = G.EtatGeneration()
        for _ in range(N):
            k = (code, bloom)
            q = G.generer_question(code, bloom, etat=etat)
            res[k]["generees"] += 1
            if q is None:
                res[k]["echec"] += 1
                continue
            opts = [q["reponse_correcte"]] + list(q["distracteurs"])
            pb = []
            binaire = norm(q["reponse_correcte"]) in ("vraie", "fausse") and len(opts) == 2
            if len(opts) != 4 and not binaire:
                pb.append(f"{len(opts)} options")
            if any(not norm(o) for o in opts):
                pb.append("option vide")
            if len({norm(o) for o in opts}) != len(opts):
                pb.append("options en double")
            if norm(q["reponse_correcte"]) in {norm(d) for d in q["distracteurs"]}:
                pb.append("bonne réponse parmi les distracteurs")
            o = oracle(code, bloom, q)
            if o is not None:
                res[k]["oracle"] += 1
                if o[0] != o[1]:
                    pb.append(f"réponse fausse (attendu {o[0]}, obtenu {o[1]})")
            if pb:
                res[k]["probleme"] += 1
                for p in pb:
                    res[k][p.split(" (")[0]] += 1
                if len(exemples[k]) < 3:
                    exemples[k].append({"pb": pb, "enonce": q["enonce"], "options": opts})
            etat = G.EtatGeneration()   # validité mesurée sans épuisement de l'espace

# Échecs en conditions réelles : sessions simulées (chaque couple objectif-mode une fois)
echecs_session, n_sessions = 0, 2000
for _ in range(n_sessions):
    etat = G.EtatGeneration()
    for code in G.GABARITS:
        for bloom in ("comprehension", "analyse"):
            if G.generer_question(code, bloom, etat=etat) is None:
                echecs_session += 1

tot = Counter()
print(f"{'objectif':12s} {'mode':14s} {'générées':>8s} {'échecs':>7s} {'oracle':>7s} {'problèmes':>9s}")
for (code, bloom), c in res.items():
    tot.update(c)
    print(f"{code:12s} {bloom:14s} {c['generees']:8d} {c['echec']:7d} {c['oracle']:7d} {c['probleme']:9d}")
print(f"{'TOTAL':27s} {tot['generees']:8d} {tot['echec']:7d} {tot['oracle']:7d} {tot['probleme']:9d}")
print(f"Sessions simulées : {n_sessions} × 30 questions ; questions non produites : {echecs_session}")
print("Détail des problèmes :", {k: v for k, v in tot.items() if k not in ("generees", "echec", "oracle", "probleme")})
with open(os.path.join(os.path.dirname(__file__), "resultats_validite.json"), "w", encoding="utf-8") as f:
    json.dump({"N": N, "sessions_simulees": n_sessions, "echecs_sessions": echecs_session, "par_objectif": {f"{a}|{b}": dict(c) for (a, b), c in res.items()},
               "exemples": {f"{a}|{b}": v for (a, b), v in exemples.items()}}, f, ensure_ascii=False, indent=1)
