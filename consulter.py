"""Consultation d'un etudiant dans le terminal (utilise flou.py sans le modifier).
Usage : python consulter.py        -> saisir un profile_id
        python consulter.py test   -> couverture des regles sur tout le dataset
"""
import sys
from pathlib import Path
import pandas as pd
import flou
from config import BACKLOG_MAX, CGPA_ACCES
 
from classique import CHEMIN_CSV as DATA
 
 
def regles_activees(etudiant, specialite):
    """Liste (numero, force, conditions, conclusion) des regles de force > 0."""
    actives = []
    for num, (conditions, conclusion) in enumerate(flou.RULES[specialite], 1):
        force = min(flou.condition_degree(etudiant, v, label)
                    for v, label in conditions.items())
        if force > 0:
            actives.append((num, force, conditions, conclusion))
    return actives
 
 
SEUIL = 40  # score minimal pour suivre l'interet
 
 
def eligibilite(etudiant):
    """True / False, ou None si les donnees ne permettent pas de conclure."""
    cgpa, dettes = etudiant["cgpa"], etudiant["backlog_count"]
    if cgpa < CGPA_ACCES or dettes > BACKLOG_MAX:
        return False
    if pd.isna(cgpa) or pd.isna(dettes):
        return None
    return True


def decider(etudiant, scores):
    """Retourne (specialite, motif). Seuls les etudiants eligibles sont orientes."""
    acces = eligibilite(etudiant)
    if acces is False:
        return "Non eligible", "condition CGPA ou backlog non satisfaite"
    if acces is None:
        return "Sans decision", "valeur manquante : cgpa ou backlog_count"
    manquantes = flou.valeurs_manquantes(etudiant)
    if manquantes:
        return "Sans decision", "valeur manquante : " + ", ".join(manquantes)

    def moyenne(sp):  # departage deux scores flous egaux
        info = flou.SPECIALTIES[sp]
        return (etudiant["academic_score_100"] + etudiant["programming_level"]
                + etudiant[info["skill"]]) / 3
 
    def meilleure(liste):
        return max(liste, key=lambda sp: (scores[sp], moyenne(sp)))
 
    choisies = [sp for sp, info in flou.SPECIALTIES.items()
                if etudiant[info["interest"]] == 1]
    acceptees = [sp for sp in choisies if scores[sp] >= SEUIL]
    if acceptees:
        return meilleure(acceptees), "interet + notes suffisantes"
    refus = f"score faible en {', '.join(choisies)}" if choisies else "aucun interet"
    return meilleure(flou.SPECIALTIES), f"{refus} : orientation selon les notes"
 
 
def afficher(etudiant):
    print(f"\n===== ETUDIANT {int(etudiant['profile_id'])} =====")
    print(f"CGPA={etudiant['cgpa']}/10  dettes={etudiant['backlog_count']}")
    if flou.valeurs_manquantes(etudiant):
        for v in flou.valeurs_manquantes(etudiant):
            print(f"  {v} : VALEUR MANQUANTE")
        resultat, motif = decider(etudiant, {})
        print(f"Resultat : {resultat} ({motif})\n")
        return
    scores = {}
    for sp, info in flou.SPECIALTIES.items():
        print(f"\n--- {sp} ---")
        for v in ("academic_score_100", "programming_level", info["skill"]):
            degres = flou.fuzzify_score(etudiant[v])
            texte = ", ".join(f"{k}={d:.2f}" for k, d in degres.items() if d > 0)
            print(f"  {v} = {etudiant[v]} -> {texte}")
        print(f"  {info['interest']} = {etudiant[info['interest']]}")
        actives = regles_activees(etudiant, sp)
        for num, force, conditions, conclusion in actives:
            si = " ET ".join(
                f"{v} est {' ou '.join(l) if isinstance(l, tuple) else l}"
                for v, l in conditions.items())
            print(f"  R{num} (force {force:.2f}) : SI {si} ALORS {conclusion}")
        if not actives:
            print("  ATTENTION : aucune regle pour ce cas.")
        score = flou.calculate_compatibility(etudiant, sp)
        print(f"  Score = {score}")
        scores[sp] = score
 
    print("\n===== DECISION FINALE =====")
    for sp, score in scores.items():
        print(f"  {sp:<14}: {score}")
    resultat, motif = decider(etudiant, scores)
    print(f"Resultat : {resultat} ({motif})\n")
 
 
def tester(df):
    for sp in flou.SPECIALTIES:
        manquants = [int(e["profile_id"]) for _, e in df.iterrows()
                     if not flou.valeurs_manquantes(e) and not regles_activees(e, sp)]
        print(f"{sp} : {len(manquants)} etudiants sans regle. {manquants[:5]}")
 
 
if __name__ == "__main__":
    df = flou.lire_dataset(DATA)
    if sys.argv[1:] == ["test"]:
        tester(df)
    else:
        while True:
            saisie = input("\nprofile_id (q pour quitter) : ").strip()
            if saisie.lower() == "q":
                break
            ligne = df[df["profile_id"].astype(str) == saisie]
            if ligne.empty:
                print("Etudiant introuvable.")
            else:
                afficher(ligne.iloc[0])