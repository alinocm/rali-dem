"""
Taille de l'espace des questions de chaque couple objectif-mode (RALI-DEM).

Compte les questions distinctes (empreinte) obtenues sur M tirages
indépendants (état neuf à chaque tirage). Un nombre proche de M signale un
espace très grand ; un petit nombre stable signale un espace fini (VVER, TVER).

Usage : python tests/espace_questions.py [M]
"""
import os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import generator as G

M = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
random.seed(2026)
print(f"{'objectif':12s} {'mode':14s} {'distinctes':>10s}  (sur {M} tirages)")
for code in G.GABARITS:
    for bloom in ("comprehension", "analyse"):
        vus = {G.generer_question(code, bloom, etat=G.EtatGeneration())["hash"] for _ in range(M)}
        print(f"{code:12s} {bloom:14s} {len(vus):10d}")
