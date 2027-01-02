# ─────────────────────────────────────────────────────────────
# generator.py  —  Moteur de génération RALI-DEM
# Distinction réelle entre mode Compréhension et mode Analyse
# ─────────────────────────────────────────────────────────────

import random
from calculator import (
    calculer_complexite, estimer_parametres
)

# ═════════════════════════════════════════════════════════════
# LISTES BLANCHES DE MOTS COURANTS
# ═════════════════════════════════════════════════════════════

SUJETS = [
    {"mot": "étudiant",   "genre": "M"},
    {"mot": "élève",      "genre": "M"},
    {"mot": "professeur", "genre": "M"},
    {"mot": "médecin",    "genre": "M"},
    {"mot": "avocat",     "genre": "M"},
    {"mot": "directeur",  "genre": "M"},
    {"mot": "candidat",   "genre": "M"},
    {"mot": "patient",    "genre": "M"},
    {"mot": "auteur",     "genre": "M"},
    {"mot": "chercheur",  "genre": "M"},
    {"mot": "lecteur",    "genre": "M"},
    {"mot": "joueur",     "genre": "M"},
    {"mot": "enfant",     "genre": "M"},
    {"mot": "adulte",     "genre": "M"},
    {"mot": "citoyen",    "genre": "M"},
    {"mot": "habitant",   "genre": "M"},
    {"mot": "touriste",   "genre": "M"},
    {"mot": "voisin",     "genre": "M"},
    {"mot": "ami",        "genre": "M"},
    {"mot": "parent",     "genre": "M"},
    {"mot": "femme",      "genre": "F"},
    {"mot": "fille",      "genre": "F"},
]

VERBE_COMPLEMENT = [
    ("comprend",   "ce cours",           "comprendre"),
    ("comprend",   "cette leçon",        "comprendre"),
    ("comprend",   "ce principe",        "comprendre"),
    ("connaît",    "cette règle",        "connaître"),
    ("connaît",    "cette méthode",      "connaître"),
    ("connaît",    "la réponse",         "connaître"),
    ("trouve",     "la réponse",         "trouver"),
    ("apprend",    "ce cours",           "apprendre"),
    ("apprend",    "cette méthode",      "apprendre"),
    ("étudie",     "ce cours",           "étudier"),
    ("étudie",     "ce problème",        "étudier"),
    ("lit",        "ce texte",           "lire"),
    ("lit",        "ce livre",           "lire"),
    ("démontre",   "ce résultat",        "démontrer"),
    ("démontre",   "ce principe",        "démontrer"),
    ("prouve",     "cet argument",       "prouver"),
    ("prouve",     "cette thèse",        "prouver"),
    ("explique",   "ce résultat",        "expliquer"),
    ("explique",   "cette méthode",      "expliquer"),
    ("montre",     "ce résultat",        "montrer"),
    ("montre",     "cet exemple",        "montrer"),
    ("analyse",    "ce problème",        "analyser"),
    ("résout",     "ce problème",        "résoudre"),
    ("résout",     "cet exercice",       "résoudre"),
    ("définit",    "ce concept",         "définir"),
    ("définit",    "cette règle",        "définir"),
    ("applique",   "cette règle",        "appliquer"),
    ("applique",   "cette méthode",      "appliquer"),
    ("vérifie",    "ce résultat",        "vérifier"),
    ("affirme",    "ce résultat",        "affirmer"),
    ("affirme",    "cette conclusion",   "affirmer"),
    ("formule",    "cette hypothèse",    "formuler"),
    ("accepte",    "cet argument",       "accepter"),
    ("croit",      "cette théorie",      "croire"),
    ("remarque",   "cette erreur",       "remarquer"),
    ("constate",   "ce résultat",        "constater"),
    ("réussit",    "cet examen",         "réussir"),
    ("réussit",    "ce devoir",          "réussir"),
    ("prépare",    "cet examen",         "préparer"),
    ("prépare",    "ce projet",          "préparer"),
    ("présente",   "ce rapport",         "présenter"),
    ("utilise",    "cette méthode",      "utiliser"),
    ("suit",       "ce cours",           "suivre"),
    ("enseigne",   "ce cours",           "enseigner"),
    ("donne",      "cet exemple",        "donner"),
    ("trouve",     "la solution",        "trouver"),
    ("écrit",      "ce rapport",         "écrire"),

]

VERBE_PLURIEL = {
    "comprend":"comprennent", "connaît":"connaissent",
    "sait":"savent", "apprend":"apprennent",
    "étudie":"étudient", "lit":"lisent",
    "démontre":"démontrent", "prouve":"prouvent",
    "explique":"expliquent", "montre":"montrent",
    "analyse":"analysent", "résout":"résolvent",
    "définit":"définissent", "applique":"appliquent",
    "vérifie":"vérifient", "affirme":"affirment",
    "suppose":"supposent", "croit":"croient",
    "formule":"formulent", "accepte":"acceptent",
    "remarque":"remarquent", "constate":"constatent",
    "réussit":"réussissent", "prépare":"préparent",
    "présente":"présentent", "utilise":"utilisent",
    "suit":"suivent", "enseigne":"enseignent",
    "donne":"donnent", "trouve":"trouvent",
    "écrit":"écrivent", "travaill":"travaillent",
    "fait":"font", "dit":"disent", "a":"ont",
    "est":"sont", "va":"vont", "veut":"veulent",
    "peut":"peuvent", "pense":"pensent",
    "prend":"prennent", "voit":"voient",
}


# ─────────────────────────────────────────────────────────────
# FONCTIONS LINGUISTIQUES
# ─────────────────────────────────────────────────────────────

def _verbe_pluriel(v):
    if v in VERBE_PLURIEL:
        return VERBE_PLURIEL[v]
    if v.endswith("e"):
        return v + "nt"
    if v.endswith("t"):
        return v[:-1] + "ent"
    return v + "ent"


# ═════════════════════════════════════════════════════════════
# LISTES PAR STRUCTURE SYNTAXIQUE (thèse §3.5.3)
# ═════════════════════════════════════════════════════════════

# SVP — verbes pronominaux avec compléments naturels associés
# Format : (verbe_sg, verbe_pl, [compléments])
VERBES_SVP_COMPLETS = [
    ("se souvient",    "se souviennent",    [
        "de ce cours", "de cette règle", "de ce principe",
        "de cet exercice", "de cette leçon", "de cette méthode"]),
    ("se demande",     "se demandent",      [
        "si ce résultat est correct", "comment résoudre ce problème",
        "pourquoi cette règle s'applique", "si cet argument est valide"]),
    ("s'interroge",    "s'interrogent",     [
        "sur ce principe", "sur cette règle", "sur ce résultat",
        "sur cette méthode", "sur cet argument"]),
    ("se rappelle",    "se rappellent",     [
        "ce cours", "cette règle", "ce principe",
        "cette leçon", "cet exercice"]),
    ("se rend compte", "se rendent compte", [
        "de son erreur", "de l'importance de ce principe",
        "de la difficulté de ce problème"]),
    ("se trompe",      "se trompent",       [
        "dans ce raisonnement", "dans cette démonstration",
        "sur ce résultat", "sur cette règle"]),
    ("s'améliore",     "s'améliorent",      [
        "en logique", "dans cet exercice",
        "grâce à ce cours", "après cet entraînement"]),
    ("se prépare",     "se préparent",      [
        "pour cet examen", "pour ce devoir",
        "pour cette épreuve", "sérieusement"]),
    ("se concentre",   "se concentrent",    [
        "sur ce problème", "sur cet exercice",
        "sur cette démonstration", "pendant le cours"]),
    ("s'organise",     "s'organisent",      [
        "pour ce projet", "avant l'examen",
        "pour ce travail", "efficacement"]),
]
# Compatibilité
VERBES_SVP    = [(v[0], v[1]) for v in VERBES_SVP_COMPLETS]
COMPLEMENTS_SVP = [c for v in VERBES_SVP_COMPLETS for c in v[2]]

# SVCCL — verbes de localisation et lieux
VERBES_SVCCL = [
    "se déroule", "a lieu", "se tient",
    "se trouve", "se situe", "se passe",
]
SUJETS_SVCCL = [
    {"mot": "cours",             "genre": "M"},
    {"mot": "examen",            "genre": "M"},
    {"mot": "conférence",        "genre": "F"},
    {"mot": "réunion",           "genre": "F"},
    {"mot": "séminaire",         "genre": "M"},
    {"mot": "débat",             "genre": "M"},
    {"mot": "exposé",            "genre": "M"},
]
LIEUX = [
    "dans la salle principale", "dans l'amphithéâtre",
    "dans la grande salle",     "au laboratoire",
    "en salle de cours",        "dans le bâtiment principal",
]

# SVI — verbes de communication et destinataires
VERBES_SVI = [
    "explique", "annonce", "présente", "enseigne",
    "expose", "communique",
]
DESTINATAIRES_SVI = [
    "aux étudiants", "aux élèves", "au groupe",
    "à l'auditoire", "aux apprenants", "à la classe",
]
SUJETS_COMMUNICATION = [
    "ce principe",        "cette règle",    "ce résultat",
    "cette méthode",      "ce théorème",    "cette démonstration",
    "ce concept",         "cet argument",
]

# EVENT — sujets événementiels et verbes de réalisation
SUJETS_EVENT = [
    {"mot": "l'examen final",       "genre": "M"},
    {"mot": "la conférence",         "genre": "F"},
    {"mot": "le cours de logique",   "genre": "M"},
    {"mot": "la séance de travaux",  "genre": "F"},
    {"mot": "le débat",              "genre": "M"},
    {"mot": "la réunion",            "genre": "F"},
    {"mot": "l'exposé",              "genre": "M"},
    {"mot": "le séminaire",          "genre": "M"},
]
VERBES_EVENT = [
    "a lieu", "se déroule", "se produit",
    "survient", "se tient", "commence",
]
CIRCONSTANCES_EVENT = [
    "lundi prochain",          "demain matin",
    "en fin de semaine",       "avant la fin du semestre",
    "selon le calendrier",     "dans les conditions prévues",
]


def _article(nom):
    mot, genre = nom["mot"], nom["genre"]
    voyelles = "aeéèêëiîïoôuùûüh"
    if mot[0].lower() in voyelles:
        return f"l'{mot}"
    return f"la {mot}" if genre == "F" else f"le {mot}"

def _svc():
    """Retourne (sujet, verbe_conjugué, complément)."""
    nom = random.choice(SUJETS)
    v, c, _ = random.choice(VERBE_COMPLEMENT)
    return _article(nom), v, c

def _svc2(sujet_a_eviter: str = ""):
    """
    Retourne (sujet, verbe, complément) avec sujet DIFFÉRENT
    de sujet_a_eviter — garantit que P et Q ont des sujets distincts.
    Critère D3 : éviter les énoncés avec sujet répété dans P et Q.
    """
    candidats = [n for n in SUJETS if _article(n) != sujet_a_eviter]
    if not candidats:
        candidats = SUJETS
    nom = random.choice(candidats)
    v, c, _ = random.choice(VERBE_COMPLEMENT)
    return _article(nom), v, c

def _neg(s, v, c):
    """
    Forme négative correcte avec élision.
    Gère les verbes composés : 'a lieu' → 'n\'a pas lieu'
    """
    voyelles = "aeéèêëiîïoôuùûüh"
    # Verbes composés : le 'pas' s'insère entre l'auxiliaire et le reste
    VERBES_COMPOSES = {
        "a lieu":      "n\'a pas lieu",
        "se déroule":  "ne se déroule pas",
        "se tient":    "ne se tient pas",
        "se trouve":   "ne se trouve pas",
        "se situe":    "ne se situe pas",
        "se passe":    "ne se passe pas",
        "se produit":  "ne se produit pas",
        "survient":    "ne survient pas",
        "commence":    "ne commence pas",
        "se souvient":    "ne se souvient pas",
        "se demande":     "ne se demande pas",
        "s\'interroge":   "ne s\'interroge pas",
        "se rappelle":    "ne se rappelle pas",
        "se rend compte": "ne se rend pas compte",
        "se trompe":      "ne se trompe pas",
        "s\'améliore":   "ne s\'améliore pas",
        "se prépare":     "ne se prépare pas",
        "se concentre":   "ne se concentre pas",
        "s\'organise":   "ne s\'organise pas",
    }
    if v in VERBES_COMPOSES:
        return f"{s} {VERBES_COMPOSES[v]} {c}"
    ne = "n'" if v[0].lower() in voyelles else "ne "
    return f"{s} {ne}{v} pas {c}"

def _min(s):
    """Force la minuscule initiale."""
    return s[0].lower() + s[1:] if s else s

# ─────────────────────────────────────────────────────────────
# FORMES CORRECTES AVEC JAMAIS / PLUS
# Gère les verbes composés et pronominaux
# ─────────────────────────────────────────────────────────────

# Verbes dont la négation avec jamais/plus est irrégulière
_VERBES_NEG_SPECIAUX = {
    "se rend compte":  ("ne se rend jamais compte",  "ne se rend plus compte"),
    "a lieu":          ("n'a jamais lieu",            "n'a plus lieu"),
    "a lieu":          ("n'a jamais lieu",            "n'a plus lieu"),
}

# Table de négation avec "que" pour les verbes composés
_VERBES_NEG_QUE = {
    "a lieu":          "n'a lieu que",
    "se rend compte":  "ne se rend compte que",
}

def _neg_jamais(s: str, v: str, c: str) -> str:
    """Négation avec 'jamais' correctement placé et élision."""
    voyelles = "aeéèêëiîïoôuùûüh"
    if v in _VERBES_NEG_SPECIAUX:
        return f"{s} {_VERBES_NEG_SPECIAUX[v][0]} {c}"
    if v.startswith("se ") or v.startswith("s'") or v.startswith("s’"):
        ne = "ne "
    else:
        ne = "n'" if v[0].lower() in voyelles else "ne "
    return f"{s} {ne}{v} jamais {c}"

def _neg_plus(s: str, v: str, c: str) -> str:
    """Négation avec 'plus' correctement placé et élision."""
    voyelles = "aeéèêëiîïoôuùûüh"
    if v in _VERBES_NEG_SPECIAUX:
        return f"{s} {_VERBES_NEG_SPECIAUX[v][1]} {c}"
    if v.startswith("se ") or v.startswith("s'") or v.startswith("s’"):
        ne = "ne "
    else:
        ne = "n'" if v[0].lower() in voyelles else "ne "
    return f"{s} {ne}{v} plus {c}"

def _neg_que(s: str, v: str, c: str) -> str:
    """Forme restrictive ne...que (confusion restriction/négation)."""
    voyelles = "aeéèêëiîïoôuùûüh"
    que = "qu'" if c and c[0].lower() in voyelles else "que "
    if v in _VERBES_NEG_QUE:
        forme = _VERBES_NEG_QUE[v]
        if forme.endswith(" que"):
            forme = forme[:-4]
        return f"{s} {forme} {que}{c}"
    if v.startswith("se ") or v.startswith("s'") or v.startswith("s’"):
        ne = "ne "
    else:
        ne = "n'" if v[0].lower() in voyelles else "ne "
    return f"{s} {ne}{v} {que}{c}"


def _quant(quant, nom, v, c):
    """Proposition quantifiée accordée."""
    mot = nom["mot"]
    pluriel = mot if mot.endswith(("s","x","z")) else (
        mot[:-2]+"aux" if mot.endswith("al") else mot+"s"
    )
    vpl = _verbe_pluriel(v)
    tous = "Toutes les" if nom.get("genre") == "F" else "Tous les"
    voyelles = "aeéèêëiîïoôuùûüh"
    if quant == "UNIVERSEL":
        return f"{tous} {pluriel} {vpl} {c}"
    else:
        art = "une" if nom.get("genre") == "F" else "un"
        return f"Il existe au moins {art} {mot} qui {v} {c}"

def _neg_quant(quant, nom, v, c):
    """Négation d'une proposition quantifiée."""
    mot = nom["mot"]
    pluriel = mot if mot.endswith(("s","x","z")) else (
        mot[:-2]+"aux" if mot.endswith("al") else mot+"s"
    )
    vpl = _verbe_pluriel(v)
    ne  = "n'" if v[0].lower() in "aeéèêëiîïoôuùûüh" else "ne "
    nepl = "n'" if vpl[0].lower() in "aeéèêëiîïoôuùûüh" else "ne "
    tous = "Toutes les" if nom.get("genre") == "F" else "Tous les"
    art  = "une" if nom.get("genre") == "F" else "un"
    if quant == "UNIVERSEL":
        return f"Il existe au moins {art} {mot} qui {ne}{v} pas {c}"
    else:
        # ¬∃x P(x) ≡ ∀x ¬P(x) : « Aucun X ne … » (la tournure
        # « Tous les X ne … pas » est ambiguë en français)
        aucun = "Aucune" if nom.get("genre") == "F" else "Aucun"
        return f"{aucun} {mot} {ne}{v} {c}"


def _quant_prop_niee(quant, nom, v, c):
    """Erreur type : nier la propriété sans changer le quantificateur.
    ∀x ¬P(x) → « Aucun X ne … » ; ∃x ¬P(x) → « Il existe … qui ne … pas »."""
    mot = nom["mot"]
    ne  = "n'" if v[0].lower() in "aeéèêëiîïoôuùûüh" else "ne "
    art = "une" if nom.get("genre") == "F" else "un"
    if quant == "UNIVERSEL":
        aucun = "Aucune" if nom.get("genre") == "F" else "Aucun"
        return f"{aucun} {mot} {ne}{v} {c}"
    return f"Il existe au moins {art} {mot} qui {ne}{v} pas {c}"


# ─────────────────────────────────────────────────────────────
# DONNÉES LOGIQUES
# ─────────────────────────────────────────────────────────────

CONNECTEURS = {
    "ET":    {"ln": "et",                 "formel": "∧"},
    "OU":    {"ln": "ou",                 "formel": "∨"},
    "IMP":   {"ln": "implique",           "formel": "⇒"},
    "EQUIV": {"ln": "si et seulement si", "formel": "⇔"},
}
TABLES = {
    "∧": {("V","V"):"V",("V","F"):"F",("F","V"):"F",("F","F"):"F"},
    "∨": {("V","V"):"V",("V","F"):"V",("F","V"):"V",("F","F"):"F"},
    "⇒": {("V","V"):"V",("V","F"):"F",("F","V"):"V",("F","F"):"V"},
    "⇔": {("V","V"):"V",("V","F"):"F",("F","V"):"F",("F","F"):"V"},
}




# ─────────────────────────────────────────────────────────────
# FONCTIONS DE GÉNÉRATION PAR STRUCTURE SYNTAXIQUE
# ─────────────────────────────────────────────────────────────

def _svc_svp():
    """SVP : Sujet humain + Verbe pronominal + Complément naturel associé."""
    nom     = random.choice(SUJETS)
    entree  = random.choice(VERBES_SVP_COMPLETS)
    v_sg    = entree[0]
    compls  = entree[2]
    compl   = random.choice(compls)
    sujet   = _article(nom)
    return sujet, v_sg, compl, "SVP"

def _svc_svccl():
    """SVCCL : Sujet événementiel + Verbe de localisation + Lieu."""
    nom   = random.choice(SUJETS_SVCCL)
    verbe = random.choice(VERBES_SVCCL)
    lieu  = random.choice(LIEUX)
    mot   = nom["mot"]
    genre = nom.get("genre", "M")
    voyelles = "aeéèêëiîïoôuùûüh"
    if mot[0].lower() in voyelles:
        sujet = f"l'{mot}"
    elif genre == "F":
        sujet = f"la {mot}"
    else:
        sujet = f"le {mot}"
    return sujet, verbe, lieu, "SVCCL"

def _svc_svi():
    """SVI : Sujet humain + Verbe de communication + Destinataire."""
    nom    = random.choice(SUJETS)
    verbe  = random.choice(VERBES_SVI)
    dest   = random.choice(DESTINATAIRES_SVI)
    sujet  = compl = random.choice(SUJETS_COMMUNICATION)
    sujet_h = _article(nom)
    # Construction : "le professeur explique ce concept aux étudiants"
    compl_complet = f"{sujet} {dest}"
    return sujet_h, verbe, compl_complet, "SVI"

def _svc_event():
    """EVENT : Sujet événementiel + Verbe de réalisation + Circonstance."""
    nom    = random.choice(SUJETS_EVENT)
    verbe  = random.choice(VERBES_EVENT)
    circst = random.choice(CIRCONSTANCES_EVENT)
    sujet  = nom["mot"]  # déjà avec article
    return sujet, verbe, circst, "EVENT"

def _svc_choisir():
    """
    Choisit aléatoirement une structure syntaxique parmi les 5
    selon la distribution de la thèse :
    SVO 32%, SVP 24%, EVENT 18%, SVI 15%, SVCCL 11%
    """
    r = random.random()
    if r < 0.32:
        s, v, c = _svc()
        return s, v, c, "SVO"
    elif r < 0.56:   # 0.32 + 0.24
        return _svc_svp()
    elif r < 0.74:   # + 0.18
        return _svc_event()
    elif r < 0.89:   # + 0.15
        return _svc_svi()
    else:            # 0.11
        return _svc_svccl()


# ─────────────────────────────────────────────────────────────
# GARANTIE D'UNICITÉ PAR HASH (thèse §3.5.7) ET ÉTAT DE SESSION
#
# L'historique des hachages, la mémoire des distracteurs et les
# réserves VVER/TVER appartiennent à un objet EtatGeneration.
# Chaque session (expérimentation, examen, mode adaptatif) peut
# fournir le sien : les questions d'un étudiant ne dépendent plus
# de ce que les autres utilisateurs du serveur ont généré.
# ─────────────────────────────────────────────────────────────

import hashlib
import re
import threading

from calculator import calculer_ert_a, calculer_ert_a_version_publiee, PARAMS_VERSION


class EtatGeneration:
    """Mémoire de génération propre à une session."""
    def __init__(self):
        self.historique_hash = set()
        self.distracteurs_utilises = []
        self.pool_vver = []

    def reset(self):
        self.__init__()


_ETAT_GLOBAL = EtatGeneration()        # utilisé quand aucun état n'est fourni
_local = threading.local()


def _etat() -> EtatGeneration:
    return getattr(_local, "etat", None) or _ETAT_GLOBAL


def _calculer_hash(enonce: str, reponse: str, objectif: str) -> str:
    """Calcule le hash composite d'une question (thèse §3.5.7)."""
    contenu = f"{objectif}|{enonce.lower().strip()}|{reponse.lower().strip()}"
    return hashlib.sha256(contenu.encode("utf-8")).hexdigest()[:16]


def filtrer_distracteurs(candidats: list, n: int = 3) -> list:
    """
    Sélectionne n distracteurs, en privilégiant ceux que la session
    n'a pas encore vus. Les candidats vides sont écartés.
    """
    etat = _etat()
    pool = [d for d in candidats if str(d).strip()]
    random.shuffle(pool)
    nouveaux = [d for d in pool if d not in etat.distracteurs_utilises]
    deja_vus = [d for d in etat.distracteurs_utilises if d in pool]
    selection = nouveaux[:n]
    if len(selection) < n:
        for d in deja_vus:
            if d not in selection:
                selection.append(d)
            if len(selection) >= n:
                break
    for d in selection:
        if d in etat.distracteurs_utilises:
            etat.distracteurs_utilises.remove(d)
        etat.distracteurs_utilises.append(d)
    random.shuffle(selection)
    return selection[:n]


def reset_session():
    """Réinitialise l'état global (modules examen et adaptatif)."""
    _ETAT_GLOBAL.reset()


def get_taux_unicite() -> dict:
    etat = _etat()
    return {"nb_questions_uniques": len(etat.historique_hash),
            "hashes": list(etat.historique_hash)[:10]}


# ─────────────────────────────────────────────────────────────
# STRUCTURE LOGIQUE DE L'ÉNONCÉ (pour ERT-A)
# ─────────────────────────────────────────────────────────────

def _p_simple(article: str = "DEFINI", negative: bool = False) -> dict:
    return {"type": "simple", "articles": [article], "negative": negative}

def _p_symbole() -> dict:
    """Proposition notée P ou Q, sans sujet : difficulté nulle."""
    return {"type": "simple", "articles": [], "negative": False}

def _p_compose(connecteur: str, p1: dict = None, p2: dict = None) -> dict:
    return {"type": "compose", "connecteur": connecteur,
            "p1": p1 or _p_simple(), "p2": p2 or _p_simple()}


# ─────────────────────────────────────────────────────────────
# NOMBRE DE NÉGATIONS PAR OBJECTIF (ERT-B, terme 15·Neg)
# Règle : 0 = aucune négation, 1 = une négation, 2 = double
# négation ou négation d'un quantificateur. Les générateurs
# fixaient 0 partout : la valeur vient désormais de cette table.
# ─────────────────────────────────────────────────────────────

NEGATIONS_PAR_OBJECTIF = {
    "NEG_SIMPLE": 1,
    "NEG_COMP":   1,
    "NEG_IMP":    1,
    "MORGAN":     1,
    "NEG_QUANT":  2,
    "CONTRAP":    1,   # une seule negation au sens du protocole (pas de double negation)
}


# ─────────────────────────────────────────────────────────────
# NETTOYAGE DES OPTIONS
# Les explications du type « — erreur : … » signalaient la bonne
# réponse. Le commentaire après « — » est retiré de TOUTES les
# options d'un item, sauf lorsqu'il fait partie de la réponse sous
# une forme commune à toutes les options : « — résultat : … » ou
# « — car <règle> » (mode Analyse : chaque option, juste ou fausse,
# porte la règle qui la justifierait).
# ─────────────────────────────────────────────────────────────

_SEP_COMMENTAIRE = re.compile(r"\s+—\s+(?!résultat\s*:|car\s)")

def _nettoyer_option(opt: str) -> str:
    opt = str(opt)
    parties = _SEP_COMMENTAIRE.split(opt, maxsplit=1)
    return parties[0].strip()

def _nettoyer_options(reponse: str, dist: list):
    tous = [reponse] + list(dist)
    if any(_SEP_COMMENTAIRE.search(str(o)) for o in tous):
        reponse = _nettoyer_option(reponse)
        dist = [_nettoyer_option(d) for d in dist]
    # Pas de doublon avec la bonne réponse, pas d'option vide
    vus, propres = {reponse}, []
    for d in dist:
        if d and d not in vus:
            vus.add(d)
            propres.append(d)
    return reponse, propres


# ═════════════════════════════════════════════════════════════
# GÉNÉRATEUR PRINCIPAL
# ═════════════════════════════════════════════════════════════

# Structure syntaxique des propositions réellement produites par chaque
# gabarit. NEG_SIMPLE et MORGAN tirent leur structure parmi les cinq
# (_svc_choisir) : le gabarit renvoie alors la structure tirée dans
# meta["structure"], qui remplace l'étiquette ci-dessous. VVER et TVER
# portent sur des variables P et Q sans phrase : SYMBOLIQUE.
GABARITS = {
    "PROP":       [{"type":"prop",        "structure":"SVO"}],
    "VVER":       [{"type":"vver",        "structure":"SYMBOLIQUE"}],
    "TVER":       [{"type":"tver",        "structure":"SYMBOLIQUE"}],
    "NEG_SIMPLE": [{"type":"neg_simple",  "structure":"VARIABLE"}],
    "CONN_ID":    [{"type":"conn_id",     "structure":"SVO"}],
    "CONN_TRAD":  [{"type":"conn_trad",   "structure":"SVO"}],
    "CONN_INV":   [{"type":"conn_inv",    "structure":"SVO"}],
    "IMP":        [{"type":"imp",         "structure":"SVO"}],
    "EQUIV":      [{"type":"equiv",       "structure":"SVO"}],
    "MORGAN":     [{"type":"morgan",      "structure":"VARIABLE"}],
    "NEG_COMP":   [{"type":"neg_comp",    "structure":"SVO"}],
    "NEG_IMP":    [{"type":"neg_imp",     "structure":"SVO"}],
    "QUANT_TRAD": [{"type":"quant_trad",  "structure":"SVO"}],
    "NEG_QUANT":  [{"type":"neg_quant",   "structure":"SVO"}],
    "CONTRAP":    [{"type":"contrap",     "structure":"SVO"}],
}


def generer_question(objectif_code, mode_bloom="comprehension",
                     niveau_complexite=None, max_tentatives=15,
                     etat: EtatGeneration = None):
    """
    Génère une question QCM unique pour la session (état fourni ou
    état global). Si niveau_complexite est donné, le générateur
    essaie de l'atteindre ; le niveau RÉEL est toujours renvoyé
    (champ niveau_complexite), avec niveau_demande et niveau_atteint.
    """
    if objectif_code not in GABARITS:
        raise ValueError(f"Objectif inconnu : {objectif_code}")
    params = estimer_parametres(niveau_complexite or "moyen", mode_bloom)

    precedent = getattr(_local, "etat", None)
    _local.etat = etat
    try:
        e = _etat()
        # Réserve VVER/TVER : chaque tentative retire un cas ; seule la
        # question acceptée doit le consommer. On garde donc l'état de la
        # réserve avant les tentatives et on ne retire, à la fin, que le
        # cas de la question retenue (tirage réellement sans remise).
        reserve_avant = list(e.pool_vver)
        dernier = None
        for _ in range(max_tentatives):
            try:
                g = random.choice(GABARITS[objectif_code])
                q = _construire(g, objectif_code, mode_bloom, params)
            except Exception:
                continue
            if q is None:
                continue
            h = _calculer_hash(q["enonce"], q["reponse_correcte"], objectif_code)
            if h in e.historique_hash:
                continue
            atteint = (not niveau_complexite or
                       q["niveau_complexite"] == niveau_complexite)
            # On garde le premier candidat valide comme repli (et non le
            # dernier) : si le niveau demandé n'est jamais atteint, la
            # question retenue est la première tentative non répétée.
            if dernier is None or atteint:
                dernier = (q, h)
            if atteint:
                break
        if dernier is None:
            return None
        q, h = dernier
        cas = q.pop("_cas_vver", None)
        if cas is not None:
            if cas in reserve_avant:
                reserve_avant.remove(cas)
                e.pool_vver[:] = reserve_avant
            else:   # la réserve était vide : elle a été reconstituée
                reste = [c for c in e.pool_vver if c != cas]
                if len(reste) < 15:
                    reste = [(ck, vp, vq) for ck in ["ET", "OU", "IMP", "EQUIV"]
                             for vp, vq in [("V","V"),("V","F"),("F","V"),("F","F")]
                             if (ck, vp, vq) != cas]
                    random.shuffle(reste)
                e.pool_vver[:] = reste
        e.historique_hash.add(h)
        q["hash"] = h
        q["niveau_demande"] = niveau_complexite
        q["niveau_atteint"] = (niveau_complexite is None or
                               q["niveau_complexite"] == niveau_complexite)
        return q
    finally:
        _local.etat = precedent


def _construire(g, code, bloom, params):
    BUILDERS = {
        "prop":       _prop,
        "vver":       _vver,
        "tver":       _tver,
        "neg_simple": _neg_simple,
        "conn_id":    _conn_id,
        "conn_trad":  _conn_trad,
        "conn_inv":   _conn_inv,
        "imp":        _imp,
        "equiv":      _equiv,
        "morgan":     _morgan,
        "neg_comp":   _neg_comp,
        "neg_imp":    _neg_imp,
        "quant_trad": _quant_trad,
        "neg_quant":  _neg_quant_q,
        "contrap":    _contrap,
    }
    enonce, rep, dist, meta = BUILDERS[g["type"]](params, bloom)
    rep, dist = _nettoyer_options(rep, dist)
    dist = filtrer_distracteurs(dist, 3)
    choix = [rep] + dist                      # options réellement affichées

    nb_neg = NEGATIONS_PAR_OBJECTIF.get(code, meta.get("nb_negations", 0))
    variables = {
        "nb_propositions":    meta.get("nb_propositions", 2),
        "nb_connecteurs":     meta.get("nb_connecteurs", 1),
        "nb_quantificateurs": meta.get("nb_quantificateurs", 0),
        "nb_negations":       nb_neg,
        "profondeur_logique": meta.get("profondeur_logique", 1),
    }
    cx = calculer_complexite(mode_bloom=bloom, **variables)
    prop_a = meta.get("prop_a")
    ea = calculer_ert_a(prop_a, enonce, choix)

    return {
        "objectif_code":       code,
        "mode_bloom":          bloom,
        "niveau_complexite":   cx["niveau_complexite"],
        "enonce":              enonce,
        "reponse_correcte":    rep,
        "distracteurs":        dist,
        "nb_choix":            len(choix),
        # ERT-B (formule actuelle) — clé historique conservée
        "ert_secondes":        cx["ert_secondes"],
        "ert_b_s":             cx["ert_b_s"],
        "ert_b_structurel_s":  cx["ert_b_structurel_s"],
        "ert_b_detail":        cx["detail_calcul"],
        "score_pedagogique":   cx["score_pedagogique"],
        # ERT-A (Ms Generator V2)
        "ert_a_s":             ea["ert_a_s"],
        "ert_a_detail":        ea,
        "ert_a_publie_s":      calculer_ert_a_version_publiee(prop_a, enonce, choix),
        "prop_a":              prop_a,
        "params_version":      PARAMS_VERSION,
        # Variables structurelles (vraies valeurs, jamais réécrites)
        "structure_syntaxique":meta.get("structure", g.get("structure", "SVO")),
        "nb_propositions":     variables["nb_propositions"],
        "nb_connecteurs":      variables["nb_connecteurs"],
        "nb_quantificateurs":  variables["nb_quantificateurs"],
        "nb_negations":        variables["nb_negations"],
        "profondeur_logique":  variables["profondeur_logique"],
        "_cas_vver":           meta.get("cas_vver"),
    }

# ═════════════════════════════════════════════════════════════
# BUILDERS — UN PAR OBJECTIF, AVEC DISTINCTION BLOOM
#
# Mode COMPRÉHENSION : l'apprenant reconnaît et applique
#   directement une règle sur une forme donnée.
#
# Mode ANALYSE : l'apprenant doit décomposer la structure
#   logique, raisonner sur les valeurs ou identifier
#   pourquoi une règle s'applique.
# ═════════════════════════════════════════════════════════════

# ─────────────────────────────────────────────────────────────
# MODE ANALYSE : chaque option associe une réponse à la règle qui
# la justifierait (« … — car <règle> »). Les distracteurs portent
# une règle fausse, ou la bonne règle mal appliquée. Modèle validé
# par les enseignants (relecture de la banque, 27/11/2026).
# ─────────────────────────────────────────────────────────────

def _svc_complet():
    """(sujet, verbe conjugué, complément, infinitif, genre)."""
    nom = random.choice(SUJETS)
    v, c, inf = random.choice(VERBE_COMPLEMENT)
    return _article(nom), v, c, inf, nom.get("genre", "M")


def _interrogative(S, v, c, genre):
    """« Le médecin explique-t-il cette méthode ? »"""
    pron = "elle" if genre == "F" else "il"
    lien = "-t-" if v[-1] in "ea" else "-"
    return f"{S} {v}{lien}{pron} {c} ?"


_V = {"V": "Vraie", "F": "Fausse"}
_ET    = lambda p, q: "V" if (p, q) == ("V", "V") else "F"
_OU    = lambda p, q: "F" if (p, q) == ("F", "F") else "V"
_IMPL  = lambda p, q: "F" if (p, q) == ("V", "F") else "V"
_EQV   = lambda p, q: "V" if p == q else "F"
_XOR   = lambda p, q: "V" if p != q else "F"

REGLES_VERITE = {
    "ET": ("une conjonction n'est vraie que si P et Q sont toutes les deux vraies", _ET, [
        ("une conjonction est vraie dès que l'une des deux propositions est vraie", _OU),
        ("une conjonction est vraie quand P et Q ont la même valeur", _EQV),
        ("une conjonction a toujours la valeur de P", lambda p, q: p),
    ]),
    "OU": ("une disjonction n'est fausse que si P et Q sont toutes les deux fausses", _OU, [
        ("une disjonction n'est vraie que si P et Q sont toutes les deux vraies", _ET),
        ("le « ou » est exclusif : une disjonction est fausse quand P et Q sont toutes les deux vraies", _XOR),
        ("une disjonction a toujours la valeur de Q", lambda p, q: q),
    ]),
    "IMP": ("une implication n'est fausse que si P est vraie et Q est fausse", _IMPL, [
        ("une implication est fausse dès que P est fausse", _ET),
        ("une implication n'est vraie que si P et Q ont la même valeur", _EQV),
        ("une implication a toujours la valeur de Q", lambda p, q: q),
    ]),
    "EQUIV": ("une équivalence n'est vraie que si P et Q ont la même valeur", _EQV, [
        ("une équivalence n'est vraie que si P et Q sont toutes les deux vraies", _ET),
        ("une équivalence n'est fausse que si P est vraie et Q est fausse", _IMPL),
        ("une équivalence est vraie dès que l'une des deux propositions est vraie", _OU),
    ]),
}


def _options_valeur_justifiee(conn_key, vp, vq):
    """Bonne réponse + 3 distracteurs « Valeur — car règle ».
    Les valeurs Vraie/Fausse sont équilibrées (2/2) autant que
    possible, pour que la valeur seule ne trahisse pas la réponse."""
    import itertools
    juste, f, fausses = REGLES_VERITE[conn_key]
    val = f(vp, vq)
    autre = "F" if val == "V" else "V"
    reponse = f"{_V[val]} — car {juste}"
    cands = [(autre, juste)] + [(g(vp, vq), t) for t, g in fausses]
    meilleurs, ecart_min = [], 9
    for combo in itertools.combinations(cands, 3):
        n_val = 1 + sum(1 for x, _ in combo if x == val)
        ecart = abs(n_val - 2)
        if ecart < ecart_min:
            meilleurs, ecart_min = [combo], ecart
        elif ecart == ecart_min:
            meilleurs.append(combo)
    combo = random.choice(meilleurs)
    return reponse, [f"{_V[x]} — car {t}" for x, t in combo]


TABLES_FORMULES = {
    "P ∧ Q": (_ET,   "elle n'est vraie que sur la ligne où P et Q sont vraies"),
    "P ∨ Q": (_OU,   "elle n'est fausse que sur la ligne où P et Q sont fausses"),
    "P ⇒ Q": (_IMPL, "elle n'est fausse que sur la ligne où P est vraie et Q est fausse"),
    "Q ⇒ P": (lambda p, q: _IMPL(q, p),
              "elle n'est fausse que sur la ligne où P est fausse et Q est vraie"),
    "P ⇔ Q": (_EQV,  "elle est vraie sur les lignes où P et Q ont la même valeur"),
}
_FORMULE_DE = {"ET": "P ∧ Q", "OU": "P ∨ Q", "IMP": "P ⇒ Q", "EQUIV": "P ⇔ Q"}


def _prop(params, bloom):
    """PROP — Identifier une proposition logique.
    Toutes les options portent sur le même sujet et le même verbe :
    seule la forme (déclarative, interrogative, souhait, regret)
    distingue la proposition, sans indice lexical."""
    s, v, c, inf, genre = _svc_complet()
    S = s.capitalize()
    declarative = f"{S} {v} {c}."
    non_prop = [
        _interrogative(S, v, c, genre),
        f"Puisse {s} {inf} {c} !",
        f"Si seulement {s} pouvait {inf} {c} !",
    ]

    if bloom == "comprehension":
        enonce = random.choice([
            "Parmi les phrases suivantes, laquelle est une proposition logique ?",
            "Laquelle de ces phrases peut être déclarée vraie ou fausse ?",
            "Quelle phrase possède une valeur de vérité (vraie ou fausse) ?",
            "Identifiez la proposition logique parmi les phrases suivantes.",
        ])
        reponse = declarative
        dist = non_prop
    else:
        if random.random() < 0.5:
            enonce = f"Pourquoi « {S} {v} {c} » est-elle une proposition logique ?"
            reponse = "Parce qu'on peut déterminer si elle est Vraie ou Fausse."
            dist = [
                "Parce qu'elle contient un sujet, un verbe et un complément.",
                "Parce qu'elle parle d'une personne qui existe réellement.",
                "Parce qu'elle est écrite dans un français correct.",
            ]
        else:
            np_ = random.choice(non_prop)
            enonce = (f"On compare « {declarative} » et « {np_} ».\n"
                      f"Laquelle est une proposition logique, et pourquoi ?")
            reponse = f"« {declarative} » — car on peut dire si elle est vraie ou fausse"
            dist = [
                f"« {np_} » — car elle exprime une idée complète",
                "Les deux — car toute phrase correcte en français est une proposition",
                "Aucune — car on ne sait pas si la première est vraie ou fausse",
            ]

    random.shuffle(dist)
    meta = {"nb_propositions":1,"nb_connecteurs":0,"nb_negations":0,"profondeur_logique":0}
    meta["prop_a"] = _p_simple()
    return enonce, reponse, dist[:3], meta


def _vver(params, bloom):
    """VVER — Valeur de vérité. Réponse binaire : Vraie/Fausse.
    Varie le connecteur ET le cas pour éviter les répétitions.
    """
    # Varier les connecteurs pour plus de diversité
    pool = _etat().pool_vver
    if not pool:
        pool.extend(
            (ck, vp, vq)
            for ck in ["ET","OU","IMP","EQUIV"]
            for vp,vq in [("V","V"),("V","F"),("F","V"),("F","F")]
        )
        random.shuffle(pool)
    conn_key, vp, vq = pool.pop()
    conn = CONNECTEURS[conn_key]
    res      = TABLES[conn["formel"]][(vp,vq)]
    rep_txt  = "Vraie" if res=="V" else "Fausse"
    vp_txt   = "Vraie" if vp=="V" else "Fausse"
    vq_txt   = "Vraie" if vq=="V" else "Fausse"
    autre    = "Fausse" if rep_txt=="Vraie" else "Vraie"

    # 6 formulations en phrases complètes (P et Q : deux propositions)
    f_, a_, b_ = conn['formel'], vp_txt.lower(), vq_txt.lower()
    _vver_t = [
        f"On sait que P est {a_} et que Q est {b_}. Quelle est la valeur de P {f_} Q ?",
        f"Si P est {a_} et Q est {b_}, la proposition P {f_} Q est-elle vraie ou fausse ?",
        f"Quelle est la valeur de vérité de P {f_} Q lorsque P est {a_} et Q est {b_} ?",
        f"P est {a_} et Q est {b_}. La proposition P {f_} Q est-elle vraie ou fausse ?",
        f"Lorsque P est {a_} et Q est {b_}, que vaut la proposition P {f_} Q ?",
        f"Déterminez la valeur de P {f_} Q, sachant que P est {a_} et que Q est {b_}.",
    ]
    enonce = random.choice(_vver_t)
    dist = [autre]

    if bloom == "analyse":
        enonce = (f"On sait que P est {vp_txt.lower()} et que Q est {vq_txt.lower()}.\n"
                  f"Quelle est la valeur de « P {conn['formel']} Q », "
                  f"et quelle règle la justifie ?")
        rep_txt, dist = _options_valeur_justifiee(conn_key, vp, vq)

    meta = {"nb_propositions":2,"nb_connecteurs":1,"nb_negations":0,"profondeur_logique":1}
    meta["cas_vver"] = (conn_key, vp, vq)
    meta["prop_a"] = _p_compose(conn_key, _p_symbole(), _p_symbole())
    return enonce, rep_txt, dist, meta


def _tver(params, bloom):
    """TVER — Table de vérité. Réponse binaire : Vraie/Fausse.
    Varie le connecteur ET le template.
    """
    pool = _etat().pool_vver
    if not pool:
        pool.extend(
            (ck, vp, vq)
            for ck in ["ET","OU","IMP","EQUIV"]
            for vp,vq in [("V","V"),("V","F"),("F","V"),("F","F")]
        )
        random.shuffle(pool)
    conn_key, vp, vq = pool.pop()
    conn = CONNECTEURS[conn_key]
    res      = TABLES[conn["formel"]][(vp,vq)]
    rep_txt  = "Vraie" if res=="V" else "Fausse"
    vp_txt   = "Vraie" if vp=="V" else "Fausse"
    vq_txt   = "Vraie" if vq=="V" else "Fausse"
    autre    = "Fausse" if rep_txt=="Vraie" else "Vraie"

    f_, a_, b_ = conn['formel'], vp_txt.lower(), vq_txt.lower()
    _tver_t = [
        f"Dans la table de vérité de P {f_} Q, quelle valeur figure sur la ligne où P est {a_} et Q est {b_} ?",
        f"D'après la table de vérité de P {f_} Q, que vaut cette formule quand P est {a_} et Q est {b_} ?",
        f"Complétez la table de vérité de P {f_} Q : quelle valeur sur la ligne où P est {a_} et Q est {b_} ?",
        f"On lit la table de vérité de P {f_} Q à la ligne où P est {a_} et Q est {b_}. Quelle valeur y trouve-t-on ?",
        f"Quand P est {a_} et Q est {b_}, la table de vérité de P {f_} Q indique-t-elle vraie ou fausse ?",
        f"Quelle valeur la table de vérité de P {f_} Q donne-t-elle lorsque P est {a_} et Q est {b_} ?",
    ]
    enonce = random.choice(_tver_t)
    dist = [autre]

    if bloom == "analyse":
        cible = _FORMULE_DE[conn_key]
        f_cible, regle = TABLES_FORMULES[cible]
        lignes = "\n".join(
            f"  P={a}, Q={b} → {f_cible(a, b)}"
            for a, b in [("V","V"),("V","F"),("F","V"),("F","F")])
        enonce = (f"Une formule de P et Q a la table de vérité suivante :\n{lignes}\n"
                  f"De quelle formule s'agit-il, et qu'est-ce qui le montre ?")
        rep_txt = f"{cible} — car {regle}"
        autres = [k for k in TABLES_FORMULES if k != cible]
        random.shuffle(autres)
        if cible == "P ⇒ Q":            # la réciproque est le piège attendu
            autres.remove("Q ⇒ P"); autres.insert(0, "Q ⇒ P")
        dist = [f"{k} — car {TABLES_FORMULES[k][1]}" for k in autres[:3]]
    meta = {"nb_propositions":2,"nb_connecteurs":1,"nb_negations":0,"profondeur_logique":1}
    meta["cas_vver"] = (conn_key, vp, vq)
    meta["prop_a"] = _p_compose(conn_key, _p_symbole(), _p_symbole())
    return enonce, rep_txt, dist, meta


def _neg_simple(params, bloom):
    """NEG_SIMPLE — Négation d'une proposition élémentaire."""
    s, v, c, struct = _svc_choisir()
    S = s.capitalize()

    if bloom == "comprehension":
        enonce  = f"Quelle est la négation de : « {S} {v} {c} » ?"
        reponse = _neg(S, v, c)
        # Critères Haladyna 2002 & Gierl 2017 :
        # ❌ jamais reproduire la proposition originale
        # ✅ ancrer dans les erreurs documentées sur la négation
        dist = [
            # Erreur 1 : "ne...jamais" au lieu de "ne...pas"
            # Confusion modalité temporelle / négation logique (Gierl 2017)
            _neg_jamais(S, v, c),
            # Erreur 2 : "ne...plus" au lieu de "ne...pas"
            # Confusion cessation d'état / négation logique (Gierl 2017)
            _neg_plus(S, v, c),
            # Erreur 3 : confusion négation / restriction (ne...que)
            # Erreur documentée (Gierl 2017) : l'apprenant utilise une restriction
            # au lieu d'une négation — mêmes mots, sens différent
            # "ne...que" = seulement ≠ négation logique
            _neg_que(S, v, c),
        ]

    else:
        enonce = (
            f"On veut nier : « {S} {v} {c} ».\n"
            f"Quelle est sa négation exacte, et quelle règle la justifie ?"
        )
        reponse = (f"« {_neg(S, v, c)} » — car elle est vraie exactement "
                   f"quand la proposition de départ est fausse")
        # Mêmes erreurs documentées, chacune avec la justification
        # qu'un apprenant pourrait en donner
        dist = [
            f"« {_neg_jamais(S, v, c)} » — car « jamais » renforce la négation "
            f"sans en changer le sens",
            f"« {_neg_plus(S, v, c)} » — car « ne … plus » est la forme "
            f"courante de la négation",
            f"« {_neg_que(S, v, c)} » — car la particule « ne » suffit "
            f"à nier le verbe",
        ]

    random.shuffle(dist)
    meta = {"nb_propositions":1,"nb_connecteurs":0,
            "nb_negations":0,"profondeur_logique":0}
    meta["prop_a"] = _p_simple()
    meta["structure"] = struct
    return enonce, reponse, dist[:3], meta


def _conn_id(params, bloom):
    """CONN_ID — Identifier les connecteurs logiques.
    Varie le template pour éviter l'énoncé répétitif.
    """
    conn_key = random.choice(["ET","OU","IMP","EQUIV"])
    conn     = CONNECTEURS[conn_key]
    s1,v1,c1 = _svc()
    s2,v2,c2 = _svc2(s1)
    S1 = s1.capitalize()
    p  = f"{S1} {v1} {c1}"
    q  = f"{_min(s2)} {v2} {c2}"

    # Construire la phrase selon le connecteur
    phrases = {
        "ET":    f"{p} et {q}.",
        "OU":    f"{p} ou {q}.",
        "IMP":   f"Si {_min(p)}, alors {q}.",
        "EQUIV": f"{p} si et seulement si {q}.",
    }
    phrase = phrases[conn_key]

    reponse = conn["formel"]

    # Distracteurs : les 3 autres connecteurs
    autres = [c["formel"] for k,c in CONNECTEURS.items() if k != conn_key]
    random.shuffle(autres)
    dist = autres[:3]

    if bloom == "comprehension":
        # Varier le template
        tmpl = random.randint(0, 5)
        if tmpl == 0:
            enonce = f"Quel connecteur logique est utilisé dans : « {phrase} » ?"
        elif tmpl == 2:
            enonce = f"Identifiez le connecteur logique de la proposition : « {phrase} »"
        elif tmpl == 3:
            enonce = f"Quelle est la traduction formelle du lien logique dans : « {phrase} » ?"
        else:
            enonce = f"Quel symbole logique relie les deux propositions de la phrase « {phrase} » ?"
    else:
        # La phrase utilise une tournure moins directe que le connecteur
        # « canonique » : l'apprenant doit justifier sa lecture.
        cas = {
            "ET": (f"{p}, mais {q}.",
                   "P ∧ Q — car « mais » marque une opposition de sens, "
                   "mais affirme les deux propositions",
                   ["P ∧ ¬Q — car « mais » introduit la négation de Q",
                    "P ∨ Q — car « mais » présente une alternative entre P et Q",
                    "P ⇒ Q — car « mais » introduit une conséquence de P"]),
            "OU": (f"{p}, ou {q}, ou les deux.",
                   "P ∨ Q — car le « ou » logique est inclusif : "
                   "P et Q peuvent être vraies ensemble",
                   ["¬(P ⇔ Q) — car « ou » signifie qu'une seule des deux est vraie",
                    "P ∧ Q — car « les deux » indique que P et Q sont vraies",
                    "P ⇒ Q — car Q n'est envisagée qu'après P"]),
            "IMP": (f"{p} seulement si {q}.",
                    "P ⇒ Q — car « seulement si » introduit une condition "
                    "nécessaire de P",
                    ["Q ⇒ P — car « si » introduit toujours l'antécédent",
                     "P ⇔ Q — car « seulement si » équivaut à « si et seulement si »",
                     "P ∧ Q — car les deux propositions sont affirmées"]),
            "EQUIV": (f"{p} si et seulement si {q}.",
                      "P ⇔ Q — car la condition vaut dans les deux sens",
                      ["P ⇒ Q — car « si » introduit une condition suffisante",
                       "Q ⇒ P — car « seulement si » désigne la conséquence",
                       "P ∧ Q — car le mot « et » relie les deux propositions"]),
        }
        phrase, reponse, dist = cas[conn_key]
        enonce = (
            f"Dans la phrase « {phrase} », P désigne la première proposition "
            f"et Q la seconde.\n"
            f"Quel connecteur relie P et Q, et quel indice de la phrase le justifie ?"
        )

    random.shuffle(dist)
    meta = {"nb_propositions":2,"nb_connecteurs":1,"nb_negations":0,"profondeur_logique":0}
    meta["prop_a"] = _p_compose(conn_key)
    return enonce, reponse, dist[:3], meta


def _conn_trad(params, bloom):
    """CONN_TRAD — Traduction LN → formel.
    Varie le connecteur ET le template d'énoncé.
    """
    conn_key = random.choice(["ET","OU","IMP","EQUIV"])
    conn     = CONNECTEURS[conn_key]
    s1,v1,c1 = _svc()
    s2,v2,c2 = _svc2(s1)
    S1 = s1.capitalize()
    p_var = "P"
    q_var = "Q"

    # Phrase en langage naturel selon le connecteur
    phrases_ln = {
        "ET":    f"{S1} {v1} {c1} et {_min(s2)} {v2} {c2}.",
        "OU":    f"{S1} {v1} {c1} ou {_min(s2)} {v2} {c2}.",
        "IMP":   f"Si {_min(s1)} {v1} {c1}, alors {_min(s2)} {v2} {c2}.",
        "EQUIV": f"{S1} {v1} {c1} si et seulement si {_min(s2)} {v2} {c2}.",
    }
    phrase = phrases_ln[conn_key]
    reponse = f"P {conn['formel']} Q"

    autres_conn = [c for k,c in CONNECTEURS.items() if k != conn_key]
    random.shuffle(autres_conn)
    dist = [f"P {c['formel']} Q" for c in autres_conn[:3]]

    if bloom == "comprehension":
        tmpl = random.randint(0, 5)
        _pq = f"Soit P = « {_min(s1)} {v1} {c1} » et Q = « {_min(s2)} {v2} {c2} ». "
        if tmpl == 0:
            enonce = f"Quelle formule logique correspond à : « {phrase} » ?"
        elif tmpl == 2:
            enonce = f"Traduisez en logique formelle : « {phrase} »"
        elif tmpl == 3:
            enonce = f"Quelle est l'écriture formelle de : « {phrase} » ?"
        else:
            enonce = f"Comment écrire « {phrase} » avec les symboles logiques ?"
        enonce = _pq + enonce
    else:
        P_txt = f"{S1} {v1} {c1}"
        Q_txt = f"{_min(s2)} {v2} {c2}"
        nq = _neg(_min(s2), v2, c2)
        modele = random.choice(["si_final", "et_non", "il_est_faux"])
        if modele == "si_final":
            phrase = f"{Q_txt[0].upper() + Q_txt[1:]}, si {_min(P_txt)}."
            reponse = ("P ⇒ Q — car « si » introduit l'antécédent, "
                       "même placé en fin de phrase")
            dist = ["Q ⇒ P — car la proposition énoncée en premier est l'antécédent",
                    "P ⇔ Q — car une condition introduite par « si » vaut dans les deux sens",
                    "P ∧ Q — car la phrase affirme P et Q"]
            conn_key, nb_neg = "IMP", 0
            prop_a = _p_compose("IMP")
        elif modele == "et_non":
            phrase = f"{P_txt} et {nq}."
            reponse = "P ∧ ¬Q — car « ne … pas » ne porte que sur Q"
            dist = ["¬(P ∧ Q) — car la négation porte sur toute la phrase",
                    "¬P ∧ ¬Q — car la négation s'applique aux deux propositions",
                    "P ∨ ¬Q — car « et » suivi d'une négation devient « ou »"]
            conn_key, nb_neg = "ET", 1
            prop_a = _p_compose("ET", _p_simple(), _p_simple(negative=True))
        else:
            phrase = f"Il est faux de dire que {_min(P_txt)} et que {Q_txt}."
            reponse = "¬(P ∧ Q) — car la négation porte sur la conjonction entière"
            dist = ["¬P ∧ ¬Q — car la négation s'applique à chacune des deux propositions",
                    "¬P ∧ Q — car la négation ne porte que sur la première proposition",
                    "¬(P ∨ Q) — car « et » devient « ou » sous la négation"]
            conn_key, nb_neg = "ET", 1
            prop_a = _p_compose("ET", _p_simple(negative=True), _p_simple(negative=True))
        enonce = (
            f"Soit P = « {P_txt} » et Q = « {Q_txt} ».\n"
            f"Quelle formule traduit « {phrase} », et pourquoi ?"
        )
        random.shuffle(dist)
        meta = {"nb_propositions":2,"nb_connecteurs":1,"nb_negations":nb_neg,
                "profondeur_logique":2 if nb_neg else 1, "prop_a": prop_a}
        return enonce, reponse, dist[:3], meta

    random.shuffle(dist)
    meta = {"nb_propositions":2,"nb_connecteurs":1,"nb_negations":0,"profondeur_logique":1}
    meta["prop_a"] = _p_compose(conn_key)
    return enonce, reponse, dist[:3], meta


def _conn_inv(params, bloom):
    """CONN_INV — Traduction formel → LN.
    Varie le connecteur et le template.
    """
    conn_key = random.choice(["ET","OU","IMP","EQUIV"])
    conn     = CONNECTEURS[conn_key]
    s1,v1,c1 = _svc()
    s2,v2,c2 = _svc2(s1)
    S1 = s1.capitalize()
    p  = f"{S1} {v1} {c1}"
    q  = f"{_min(s2)} {v2} {c2}"

    formule = f"P {conn['formel']} Q"

    traductions = {
        "ET":    f"{p} et {q}",
        "OU":    f"{p} ou {q}",
        "IMP":   f"Si {_min(p)}, alors {q}",
        "EQUIV": f"{p} si et seulement si {q}",
    }
    reponse = traductions[conn_key]

    autres = [v for k,v in traductions.items() if k != conn_key]
    random.shuffle(autres)
    dist = autres[:3]

    if bloom == "comprehension":
        enonce = random.choice([
            f"Soit P = « {_min(p)} » et Q = « {q} ». Quelle phrase traduit la formule « {formule} » ?",
            f"Avec P = « {_min(p)} » et Q = « {q} », comment lire « {formule} » en français ?",
            f"Traduisez « {formule} » en français, sachant que P = « {_min(p)} » et Q = « {q} ».",
        ])
    else:
        Pm, Qm = _min(p), q
        Qc = Qm[0].upper() + Qm[1:]
        nq = _neg(_min(s2), v2, c2)
        modele = random.choice(["IMP", "ET_NON", "OU"])
        if modele == "IMP":
            formule = "P ⇒ Q"
            reponse = (f"« {Qc}, si {Pm} » — car « si » introduit l'antécédent P, "
                       f"même en fin de phrase")
            dist = [f"« {p}, si {Qm} » — car la proposition citée en premier est l'antécédent",
                    f"« {p} si et seulement si {Qm} » — car une implication vaut dans les deux sens",
                    f"« {p} et {Qm} » — car P et Q doivent être vraies"]
            conn_key, nb_neg, prop_a = "IMP", 0, _p_compose("IMP")
        elif modele == "ET_NON":
            formule = "P ∧ ¬Q"
            reponse = (f"« {p}, mais {nq} » — car « mais » affirme les deux parties, "
                       f"et seule Q est niée")
            dist = [f"« Il est faux de dire que {Pm} et que {Qm} » — car ¬ porte sur toute la conjonction",
                    f"« {_neg(S1, v1, c1)}, mais {nq} » — car ¬ s'applique aux deux propositions",
                    f"« Si {Pm}, alors {nq} » — car P entraîne la négation de Q"]
            conn_key, nb_neg = "ET", 1
            prop_a = _p_compose("ET", _p_simple(), _p_simple(negative=True))
        else:
            formule = "P ∨ Q"
            reponse = f"« {p}, ou {Qm}, ou les deux » — car le « ou » logique est inclusif"
            dist = [f"« Soit {Pm}, soit {Qm}, mais pas les deux » — car le « ou » logique est exclusif",
                    f"« {p} et {Qm} » — car ∨ exige que les deux soient vraies",
                    f"« Si {Pm}, alors {Qm} » — car ∨ exprime une condition"]
            conn_key, nb_neg, prop_a = "OU", 0, _p_compose("OU")
        enonce = (
            f"Soit P = « {Pm} » et Q = « {Qm} ».\n"
            f"Quelle phrase traduit la formule « {formule} », et pourquoi ?"
        )
        random.shuffle(dist)
        meta = {"nb_propositions":2,"nb_connecteurs":1,"nb_negations":nb_neg,
                "profondeur_logique":2 if nb_neg else 1, "prop_a": prop_a}
        return enonce, reponse, dist[:3], meta

    random.shuffle(dist)
    meta = {"nb_propositions":2,"nb_connecteurs":1,"nb_negations":0,"profondeur_logique":1}
    meta["prop_a"] = _p_compose(conn_key)
    return enonce, reponse, dist[:3], meta


def _imp(params, bloom):
    """IMP — Implication logique. Réponse binaire Vraie/Fausse.
    Varie le template pour éviter la répétition.
    """
    s1,v1,c1 = _svc()
    s2,v2,c2 = _svc2(s1)
    S1 = s1.capitalize()
    p  = f"{S1} {v1} {c1}"
    q  = f"{_min(s2)} {v2} {c2}"
    vp, vq = random.choice([("V","V"),("V","F"),("F","V"),("F","F")])
    res    = TABLES["⇒"][(vp,vq)]
    rep    = "Vraie" if res=="V" else "Fausse"
    vp_txt = "vraie" if vp=="V" else "fausse"
    vq_txt = "vraie" if vq=="V" else "fausse"
    autre  = "Fausse" if rep=="Vraie" else "Vraie"

    _pq = f"Soit P : « {p} » et Q : « {q} »."
    _imp_t = [
        f"{_pq} On sait que P est {vp_txt} et que Q est {vq_txt}. Quelle est la valeur de P ⇒ Q ?",
        f"{_pq} Si P est {vp_txt} et Q est {vq_txt}, l'implication P ⇒ Q est-elle vraie ou fausse ?",
        f"{_pq} Quelle est la valeur de vérité de P ⇒ Q lorsque P est {vp_txt} et Q est {vq_txt} ?",
        f"{_pq} P est {vp_txt} et Q est {vq_txt}. L'implication P ⇒ Q est-elle vraie ou fausse ?",
        f"{_pq} Lorsque P est {vp_txt} et Q est {vq_txt}, que vaut l'implication P ⇒ Q ?",
        f"{_pq} Déterminez la valeur de P ⇒ Q, sachant que P est {vp_txt} et que Q est {vq_txt}.",
    ]
    _imp_idx = hash(s1 + s2 + vp + vq) % len(_imp_t)
    enonce = _imp_t[_imp_idx]
    dist = [autre]

    if bloom == "analyse":
        enonce = (f"On note P = « {_min(p)} » et Q = « {q} ».\n"
                  f"On sait que P est {vp_txt} et que Q est {vq_txt}.\n"
                  f"Quelle est la valeur de « Si {_min(p)}, alors {q} », "
                  f"et quelle règle la justifie ?")
        rep, dist = _options_valeur_justifiee("IMP", vp, vq)
    meta = {"nb_propositions":2,"nb_connecteurs":1,"nb_negations":0,"profondeur_logique":2}
    meta["prop_a"] = _p_compose("IMP")
    return enonce, rep, dist, meta


def _equiv(params, bloom):
    """
    EQUIV — Équivalence logique.

    Varie les règles testées pour éviter la répétition :
      R1 : P⇔Q ≡ (P⇒Q)∧(Q⇒P)      — définition
      R2 : P⇔Q ≡ (¬P∨Q)∧(¬Q∨P)    — forme disjonctive
      R3 : P⇔Q ≡ (P∧Q)∨(¬P∧¬Q)    — mêmes valeurs de vérité
      R4 : ¬(P⇔Q) ≡ P⊕Q             — négation de l'équivalence
      R5 : valeurs de vérité          — quand P⇔Q est vraie/fausse
    """
    s1,v1,c1 = _svc()
    s2,v2,c2 = _svc2(s1)
    S1 = s1.capitalize()
    p  = f"{S1} {v1} {c1}"
    q  = f"{_min(s2)} {v2} {c2}"
    np = _neg(S1,v1,c1)
    nq = _neg(_min(s2),v2,c2)

    # P et Q sont nommés ; les formules sont écrites en symboles pour que
    # la structure logique reste lisible (remarque de relecture).
    pq = f"Soit P : « {p} » et Q : « {q} »."

    if bloom == "comprehension":
        # Tirer UNE règle parmi 4 pour varier les questions
        regle = random.randint(1, 4)

        if regle == 1:
            # R1 : définition par double implication
            enonce  = f"{pq} Quelle formule est équivalente à P ⇔ Q ?"
            reponse = "(P ⇒ Q) ∧ (Q ⇒ P)"
            dist = [
                "(P ⇒ Q) ∨ (Q ⇒ P)",   # OU au lieu de ET
                "P ⇒ Q",               # une seule implication
                "¬P ∨ ¬Q",             # De Morgan mal appliqué
            ]

        elif regle == 2:
            # R2 : forme sans ⇒ ni ⇔
            enonce  = (f"{pq} Quelle formule, écrite avec ¬, ∧ et ∨ seulement, "
                       f"est équivalente à P ⇔ Q ?")
            reponse = "(¬P ∨ Q) ∧ (¬Q ∨ P)"
            dist = [
                "¬P ∨ Q",                 # une seule des deux implications
                "(¬P ∨ Q) ∨ (¬Q ∨ P)",    # OU au lieu de ET
                "¬P ∧ ¬Q",                # confusion avec De Morgan
            ]

        elif regle == 3:
            # R3 : mêmes valeurs de vérité
            enonce  = (f"{pq} P ⇔ Q est vraie lorsque P et Q ont la même valeur "
                       f"de vérité. Quelle formule exprime cette condition ?")
            reponse = "(P ∧ Q) ∨ (¬P ∧ ¬Q)"
            dist = [
                "P ∧ Q",                   # oubli du cas F, F
                "(P ∨ Q) ∧ (¬P ∨ ¬Q)",     # connecteurs intervertis
                "(P ∧ ¬Q) ∨ (¬P ∧ Q)",     # c'est la négation de P ⇔ Q
            ]

        else:
            # R4 : négation de l'équivalence
            enonce  = f"{pq} Quelle formule est la négation de P ⇔ Q ?"
            reponse = "(P ∧ ¬Q) ∨ (¬P ∧ Q)"
            dist = [
                "¬P ⇔ ¬Q",     # nier les deux membres (reste équivalent à P ⇔ Q)
                "P ⇔ Q",       # garder l'équivalence
                "¬P ∧ ¬Q",     # De Morgan mal appliqué
            ]

    else:
        # Analyse : quand l'équivalence est-elle vraie ou fausse, et pourquoi ?
        cas = random.choice(['vraie', 'fausse'])

        if cas == 'vraie':
            enonce  = f"{pq}\nDans quel(s) cas P ⇔ Q est-elle vraie, et pourquoi ?"
            reponse = ("Quand P et Q ont la même valeur, (V, V) ou (F, F) — "
                       "car P ⇔ Q signifie (P ⇒ Q) ∧ (Q ⇒ P)")
            dist = [
                "Uniquement quand P et Q sont vraies — car une équivalence se comporte comme P ∧ Q",
                "Dans tous les cas — car une équivalence est toujours vraie",
                "Quand P est vraie, quelle que soit Q — car P entraîne Q",
            ]
        else:
            enonce  = f"{pq}\nDans quel(s) cas P ⇔ Q est-elle fausse, et pourquoi ?"
            reponse = ("Quand P et Q ont des valeurs différentes, (V, F) ou (F, V) — "
                       "car l'une des deux implications P ⇒ Q ou Q ⇒ P est alors fausse")
            dist = [
                "Uniquement quand P est fausse et Q vraie — car seule Q ⇒ P est alors fausse",
                "Dans tous les cas — car une équivalence est toujours fausse",
                "Quand P est fausse, quelle que soit Q — car P n'entraîne rien",
            ]

    random.shuffle(dist)
    meta = {"nb_propositions":2,"nb_connecteurs":1,
            "nb_negations":0,"profondeur_logique":2}
    meta["prop_a"] = _p_compose("EQUIV")
    return enonce, reponse, dist[:3], meta


def _morgan(params, bloom):
    """MORGAN — Lois de De Morgan."""
    s1,v1,c1,st1 = _svc_choisir()
    s2,v2,c2,st2 = _svc_choisir()
    S1   = s1.capitalize()
    conn = random.choice(["ET","OU"])
    ln   = CONNECTEURS[conn]["ln"]
    p    = f"{S1} {v1} {c1}"
    q    = f"{_min(s2)} {v2} {c2}"
    np   = _neg(S1,v1,c1)
    nq   = _neg(_min(s2),v2,c2)

    if bloom == "comprehension":
        # 6 templates distincts dès le premier caractère
        _morgan_t = [
            f"Quelle est la négation de « {p} {ln} {q} » selon les lois de De Morgan ?",
            f"Niez la proposition « {p} {ln} {q} » en appliquant les lois de De Morgan.",
            f"D'après les lois de De Morgan, quelle proposition est la négation de « {p} {ln} {q} » ?",
            f"On veut nier « {p} {ln} {q} ». Quel résultat donnent les lois de De Morgan ?",
            f"Appliquez les lois de De Morgan pour écrire la négation de « {p} {ln} {q} ».",
            f"Quelle proposition obtient-on en niant « {p} {ln} {q} » selon De Morgan ?",
        ]
        enonce = random.choice(_morgan_t)
        if conn == "ET":
            reponse = f"{np} ou {nq}"
            dist    = [
                f"{np} et {nq}",   # garde ∧ sans l'inverser (erreur la plus fréquente)
                f"{np} ou {q}",    # ne nie que P
                f"{p} ou {nq}",    # ne nie que Q
            ]
        else:
            reponse = f"{np} et {nq}"
            dist    = [
                f"{np} ou {nq}",   # garde ∨ sans l'inverser
                f"{p} et {nq}",    # ne nie que Q
                f"{np} et {q}",    # ne nie que P
            ]
    else:
        # Identifier quelle loi s'applique et pourquoi
        enonce = (
            f"On veut nier : « {p} {ln} {q} ».\n"
            f"Quelle loi de De Morgan s'applique "
            f"et quel est le résultat ?"
        )
        if conn == "ET":
            reponse = f"¬(P ∧ Q) ≡ ¬P ∨ ¬Q — résultat : « {np} ou {nq} »"
            dist    = [
                f"¬(P ∨ Q) ≡ ¬P ∧ ¬Q — résultat : « {np} et {nq} »",
                f"¬(P ∧ Q) ≡ ¬P ∧ ¬Q — résultat : « {np} et {nq} »",
                f"¬(P ∧ Q) ≡ P ∨ ¬Q — résultat : « {p} ou {nq} »",
            ]
        else:
            reponse = f"¬(P ∨ Q) ≡ ¬P ∧ ¬Q — résultat : « {np} et {nq} »"
            dist    = [
                f"¬(P ∧ Q) ≡ ¬P ∨ ¬Q — résultat : « {np} ou {nq} »",
                f"¬(P ∨ Q) ≡ ¬P ∨ ¬Q — résultat : « {np} ou {nq} »",
                f"¬(P ∨ Q) ≡ P ∧ ¬Q — résultat : « {p} et {nq} »",
            ]

    random.shuffle(dist)
    meta = {"nb_propositions":2,"nb_connecteurs":1,
            "nb_negations":0,"profondeur_logique":0}
    meta["prop_a"] = _p_compose(conn)
    meta["structure"] = st1 if st1 == st2 else f"{st1}+{st2}"
    return enonce, reponse, dist[:3], meta


def _neg_comp(params, bloom):
    """NEG_COMP — Négation d'une proposition composée."""
    s1,v1,c1 = _svc()
    s2,v2,c2 = _svc2(s1)
    S1   = s1.capitalize()
    conn = random.choice(["ET","OU"])
    ln   = CONNECTEURS[conn]["ln"]
    p    = f"{S1} {v1} {c1}"
    q    = f"{_min(s2)} {v2} {c2}"
    np   = _neg(S1,v1,c1)
    nq   = _neg(_min(s2),v2,c2)

    if bloom == "comprehension":
        _t = random.randint(1,4)
        if _t==1: enonce = f"Quelle est la négation de : « {p} {ln} {q} » ?"
        elif _t==2: enonce = f"Niez la proposition : « {p} {ln} {q} »."
        elif _t==3: enonce = f"Quelle proposition est la négation exacte de « {p} {ln} {q} » ?"
        else: enonce = f"Appliquez De Morgan pour nier : « {p} {ln} {q} »."
        if conn == "ET":
            reponse = f"{np} ou {nq}"
            dist    = [
                f"{np} et {nq}",   # garde ∧ sans l'inverser (erreur la plus fréquente)
                f"{np} ou {q}",    # ne nie que P
                f"{p} ou {nq}",    # ne nie que Q
            ]
        else:
            reponse = f"{np} et {nq}"
            dist    = [
                f"{np} ou {nq}",   # garde ∨ sans l'inverser
                f"{p} et {nq}",    # ne nie que Q
                f"{np} et {q}",    # ne nie que P
            ]
    else:
        # Justifier le choix du connecteur dans la négation
        enonce = (
            f"On nie : « {p} {ln} {q} ».\n"
            f"Quelle est sa négation, et quelle règle la justifie ?"
        )
        if conn == "ET":
            reponse = f"« {np} ou {nq} » — car ¬(P ∧ Q) ≡ ¬P ∨ ¬Q"
            dist = [
                # Nie les membres mais garde ET
                f"« {np} et {nq} » — car ¬(P ∧ Q) ≡ ¬P ∧ ¬Q",
                # Ne nie qu'un seul membre
                f"« {np} ou {q} » — car ¬(P ∧ Q) ≡ ¬P ∨ Q",
                # Erreur 3 : nie l'ensemble sans toucher aux membres
                # Change le connecteur sans nier les membres
                f"« {p} ou {q} » — car ¬(P ∧ Q) ≡ P ∨ Q",
            ]
        else:
            reponse = f"« {np} et {nq} » — car ¬(P ∨ Q) ≡ ¬P ∧ ¬Q"
            dist = [
                # Nie les membres mais garde OU
                f"« {np} ou {nq} » — car ¬(P ∨ Q) ≡ ¬P ∨ ¬Q",
                # Ne nie qu'un seul membre
                f"« {p} et {nq} » — car ¬(P ∨ Q) ≡ P ∧ ¬Q",
                # Erreur 3 : nie l'ensemble sans développer
                # Change le connecteur sans nier les membres
                f"« {p} et {q} » — car ¬(P ∨ Q) ≡ P ∧ Q",
            ]

    random.shuffle(dist)
    meta = {"nb_propositions":2,"nb_connecteurs":1,
            "nb_negations":0,"profondeur_logique":0}
    meta["prop_a"] = _p_compose(conn)
    return enonce, reponse, dist[:3], meta


def _neg_imp(params, bloom):
    """NEG_IMP — Négation d'une implication."""
    s1,v1,c1 = _svc()
    s2,v2,c2 = _svc2(s1)
    S1 = s1.capitalize()
    p  = f"{S1} {v1} {c1}"
    q  = f"{_min(s2)} {v2} {c2}"
    np = _neg(S1,v1,c1)
    nq = _neg(_min(s2),v2,c2)

    if bloom == "comprehension":
        _t = random.randint(1,4)
        if _t==1: enonce = f"Quelle est la négation de : « Si {_min(p)}, alors {q} » ?"
        elif _t==2: enonce = f"Niez l'implication : « Si {_min(p)}, alors {q} »."
        elif _t==3: enonce = f"Quelle proposition est la négation de « Si {_min(p)}, alors {q} » ?"
        else: enonce = f"On veut nier « Si {_min(p)}, alors {q} ». Quelle proposition obtient-on ?"
        # _min() force la minuscule après "Si" (critère C1)
        np_min = _min(np); nq_min = _min(nq)
        p_min  = _min(p);  q_min  = _min(q)
        reponse = f"{p} et {nq}"
        # Distracteurs : erreurs les plus documentées sur ¬(P⇒Q)
        # Gierl 2017 : ancrer dans les misconceptions réelles
        dist    = [
            # Erreur 1 (très fréquente) : ne nier que la conclusion
            f"Si {_min(p)}, alors {nq}",
            # Erreur 2 : croire que ¬(P⇒Q) = ¬P⇒¬Q (confondre avec contraposée)
            f"Si {_min(np)}, alors {_min(nq)}",
            # Erreur 3 : appliquer De Morgan comme si c'était P∧Q
            f"{np} ou {nq}",
        ]
    else:
        # Justifier pourquoi ¬(P⇒Q) = P ∧ ¬Q
        enonce = (
            f"On veut nier : « Si {_min(p)}, alors {q} ».\n"
            f"Quelle est sa négation, et quelle règle la justifie ?"
        )
        # Chaque option porte la règle qui la justifierait (même forme)
        reponse = f"« {p} et {nq} » — car ¬(P ⇒ Q) ≡ P ∧ ¬Q"
        dist = [
            # Ne nier que la conclusion (très fréquente)
            f"« Si {_min(p)}, alors {nq} » — car ¬(P ⇒ Q) ≡ P ⇒ ¬Q",
            # Appliquer De Morgan comme pour une conjonction
            f"« {np} ou {nq} » — car ¬(P ⇒ Q) ≡ ¬P ∨ ¬Q",
            # Prendre la contraposée pour la négation
            f"« Si {_min(nq)}, alors {_min(np)} » — car ¬(P ⇒ Q) ≡ ¬Q ⇒ ¬P",
        ]

    random.shuffle(dist)
    meta = {"nb_propositions":1,"nb_connecteurs":1,
            "nb_negations":0,"profondeur_logique":0}
    meta["prop_a"] = _p_compose("IMP")
    return enonce, reponse, dist[:3], meta


def _quant_trad(params, bloom):
    """QUANT_TRAD — Traduction avec quantificateurs."""
    nom   = random.choice(SUJETS)
    v, c, _ = random.choice(VERBE_COMPLEMENT)
    quant = random.choice(["UNIVERSEL","EXISTENTIEL"])
    phrase = _quant(quant, nom, v, c)
    formel = "∀x, P(x)" if quant=="UNIVERSEL" else "∃x, P(x)"
    autre  = "∃x, P(x)" if quant=="UNIVERSEL" else "∀x, P(x)"
    sym    = "∀" if quant=="UNIVERSEL" else "∃"
    autre_sym = "∃" if quant=="UNIVERSEL" else "∀"

    if bloom == "comprehension":
        _px = f"On note P(x) : « x {v} {c} »."
        _qt_templates = [
            f"Quelle formule traduit « {phrase} » ?",
            f"Formalisez : « {phrase} ».",
            f"Traduisez en logique formelle : « {phrase} ».",
            f"Écrivez « {phrase} » à l'aide d'un quantificateur.",
        ]
        _qt_idx = hash(quant + phrase) % len(_qt_templates)
        enonce = _px + " " + _qt_templates[_qt_idx]
        reponse = formel
        # Construire 3 distracteurs sans doublon
        d1 = autre                              # ∀/∃ inversé, propriété inchangée
        d2 = f"{sym}x, ¬P(x)"                  # même quantificateur, propriété niée
        d3 = f"{autre_sym}x, ¬P(x)"            # quantificateur inversé ET propriété niée
        # S'assurer que d3 ≠ reponse
        if d3 == formel:
            d3 = f"¬({formel})"
        dist = list({d1, d2, d3} - {reponse})  # set pour éliminer doublons
        while len(dist) < 3:
            dist.append(f"¬({formel})")
    else:
        # Identifier le quantificateur ET expliquer son sens
        enonce = (
            f"On considère : « {phrase} », et on note P(x) : « x {v} {c} ».\n"
            f"Quelle formule traduit correctement cet énoncé "
            f"et que signifie le quantificateur utilisé ?"
        )
        SENS = {"∀": "la propriété est vraie pour tous les éléments",
                "∃": "la propriété est vraie pour au moins un élément"}
        reponse = f"{formel} — car {SENS[sym]}"
        dist    = [
            f"{autre} — car {SENS[autre_sym]}",
            f"{sym}x, ¬P(x) — car la propriété est fausse pour "
            + ("tous les éléments" if sym == "∀" else "au moins un élément"),
            f"¬({formel}) — car la propriété "
            + ("n'est pas vraie pour tous les éléments" if sym == "∀"
               else "n'est vraie pour aucun élément"),
        ]

    random.shuffle(dist)
    meta = {"nb_propositions":1,"nb_connecteurs":0,
            "nb_quantificateurs":1,"nb_negations":0,"profondeur_logique":0}
    meta["prop_a"] = _p_simple("QU" if quant == "UNIVERSEL" else "QE")
    return enonce, reponse, dist[:3], meta


def _neg_quant_q(params, bloom):
    """NEG_QUANT — Négation des quantificateurs."""
    nom   = random.choice(SUJETS)
    v, c, _ = random.choice(VERBE_COMPLEMENT)
    # Alterner UNIVERSEL et EXISTENTIEL pour couvrir ¬∀ et ¬∃
    # On tire aléatoirement mais avec vérification via pool
    quant = random.choice(["UNIVERSEL","EXISTENTIEL","UNIVERSEL","EXISTENTIEL"])
    prop  = _quant(quant, nom, v, c)
    neg   = _neg_quant(quant, nom, v, c)
    quant_inv = "EXISTENTIEL" if quant=="UNIVERSEL" else "UNIVERSEL"
    prop_inv  = _quant(quant_inv, nom, v, c)

    if bloom == "comprehension":
        _nq_templates = [
            f"Niez : « {prop} ».",
            f"Quelle est la négation de « {prop} » ?",
            f"Écrivez la négation de « {prop} ».",
            f"Niez « {prop} » (le quantificateur change).",
            f"« {prop} » — quelle est sa négation ?",
            f"Quelle proposition nie « {prop} » ?",
        ]
        _nq_idx = hash(prop) % len(_nq_templates)
        enonce = _nq_templates[_nq_idx]
        reponse = neg
        # Distracteurs : erreurs documentées sur la négation des quantificateurs
        dist    = [
            # Erreur 1 (très fréquente) : ne nier que la propriété sans inverser ∀/∃
            _quant_prop_niee(quant, nom, v, c),
            # Erreur 2 : inverser le quantificateur mais sans nier la propriété
            prop_inv,
            # Erreur 3 : nier deux fois (revient à la proposition initiale)
            prop,
        ]
    else:
        # Justifier l'échange de quantificateur
        regle = (
            "¬(∀x, P(x)) ≡ ∃x, ¬P(x)"
            if quant=="UNIVERSEL"
            else "¬(∃x, P(x)) ≡ ∀x, ¬P(x)"
        )
        enonce = (
            f"On veut nier : « {prop} ».\n"
            f"Quelle est sa négation, et quelle règle la justifie ?"
        )
        Qf, Qi = ("∀", "∃") if quant == "UNIVERSEL" else ("∃", "∀")
        reponse = f"« {neg} » — car {regle}"
        dist    = [
            f"« {_quant_prop_niee(quant, nom, v, c)} » — car ¬({Qf}x, P(x)) ≡ {Qf}x, ¬P(x)",
            f"« {prop_inv} » — car ¬({Qf}x, P(x)) ≡ {Qi}x, P(x)",
            f"« {prop} » — car ¬({Qf}x, P(x)) ≡ {Qf}x, P(x)",
        ]

    random.shuffle(dist)
    meta = {"nb_propositions":1,"nb_connecteurs":1,
            "nb_quantificateurs":1,"nb_negations":0,"profondeur_logique":0}
    meta["prop_a"] = _p_simple("QU" if quant == "UNIVERSEL" else "QE")
    return enonce, reponse, dist[:3], meta


def _contrap(params, bloom):
    """CONTRAP — Raisonnement par contraposée."""
    s1,v1,c1 = _svc()
    s2,v2,c2 = _svc2(s1)
    p  = f"{_min(s1)} {v1} {c1}"
    q  = f"{_min(s2)} {v2} {c2}"
    np = _neg(_min(s1),v1,c1)
    nq = _neg(_min(s2),v2,c2)

    if bloom == "comprehension":
        _t = random.randint(1,4)
        if _t==1: enonce = f"Laquelle est la contraposée de : « Si {p}, alors {q} » ?"
        elif _t==2: enonce = f"Quelle implication est équivalente à « Si {p}, alors {q} » par contraposée ?"
        elif _t==3: enonce = f"Écrivez la contraposée de : « Si {p}, alors {q} »."
        else: enonce = f"Quelle proposition est logiquement équivalente à « Si {p}, alors {q} » ?"
        reponse = f"Si {_min(nq)}, alors {_min(np)}"
        dist    = [
            f"Si {_min(nq)}, alors {_min(p)}",
            f"Si {_min(q)}, alors {_min(p)}",
            f"Si {_min(np)}, alors {_min(nq)}",
        ]
    else:
        # Distinguer contraposée, réciproque et inverse
        enonce = (
            f"On considère : « Si {p}, alors {q} ».\n"
            f"Parmi les propositions suivantes, laquelle est "
            f"la contraposée (et non la réciproque ou l'inverse) ?"
        )
        reponse = f"« Si {_min(nq)}, alors {_min(np)} » — car la contraposée de P ⇒ Q est ¬Q ⇒ ¬P"
        dist    = [
            # Réciproque prise pour la contraposée (très fréquente)
            f"« Si {_min(q)}, alors {_min(p)} » — car la contraposée de P ⇒ Q est Q ⇒ P",
            # Inverse prise pour la contraposée
            f"« Si {_min(np)}, alors {_min(nq)} » — car la contraposée de P ⇒ Q est ¬P ⇒ ¬Q",
            # Négation partielle
            f"« Si {_min(q)}, alors {_min(np)} » — car la contraposée de P ⇒ Q est Q ⇒ ¬P",
        ]

    random.shuffle(dist)
    meta = {"nb_propositions":2,"nb_connecteurs":1,
            "nb_negations":0,"profondeur_logique":0}
    meta["prop_a"] = _p_compose("IMP")
    return enonce, reponse, dist[:3], meta


# ─────────────────────────────────────────────────────────────
# TEST
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=== TEST DISTINCTION BLOOM ===\n")
    objectifs = ["NEG_SIMPLE","NEG_IMP","MORGAN","CONTRAP",
                 "IMP","EQUIV","NEG_QUANT","QUANT_TRAD",
                 "CONN_TRAD","CONN_INV","CONN_ID","TVER",
                 "VVER","NEG_COMP","PROP"]
    for code in objectifs:
        print(f"── {code} ──")
        for bloom in ["comprehension","analyse"]:
            q = generer_question(code, bloom, "moyen")
            print(f"  [{bloom[:4].upper()}] {q['enonce']}")
            print(f"         → {q['reponse_correcte'][:80]}")
        print()
