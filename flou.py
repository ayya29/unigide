# ============================================================
# PROJET FINAL RCR 2026/2027
# SYSTEME D'ORIENTATION UNIVERSITAIRE
# LOGIQUE FLOUE - METHODE DE MAMDANI
#
# Fichier : flou.py
# Role : fonctions d'appartenance, fuzzification, regles,
#        inference Mamdani, aggregation et defuzzification.
# ============================================================

import numpy as np
import pandas as pd


# ------------------------------------------------------------
# 1. UNIVERS DE DISCOURS
# ------------------------------------------------------------

# Les variables numeriques sont exprimees sur [0, 100].
UNIVERSE = np.arange(0, 101, 1)


# ------------------------------------------------------------
# 2. LES TROIS ENSEMBLES FLOUS
# ------------------------------------------------------------

# Chaque ensemble est represente par quatre points (a, b, c, d)
# d'une fonction d'appartenance trapezoidale.
#
# Ces bornes sont un choix de modelisation initial.
# Elles pourront etre ajustees apres l'analyse des donnees
# et les tests du systeme.

FUZZY_SETS = {
    "Faible": (0, 0, 25, 50),
    "Moyen":  (25, 50, 50, 75),   # triangle (b = c)
    "Eleve":  (50, 75, 100, 100)
}

LEVELS = list(FUZZY_SETS.keys())


# ------------------------------------------------------------
# 3. FONCTION D'APPARTENANCE TRAPEZOIDALE
# ------------------------------------------------------------

def trapezoidal_mf(x, a, b, c, d):
    """
    Calcule le degre d'appartenance d'une valeur x
    a un ensemble flou trapezoidal.

    Parametres :
        x : valeur ou tableau de valeurs
        a, b, c, d : points qui definissent le trapeze

    Retour :
        Degre(s) d'appartenance entre 0 et 1.
    """

    x = np.asarray(x, dtype=float)

    # Partie gauche du trapeze
    if a == b:
        left = np.ones_like(x, dtype=float)
    else:
        left = np.clip((x - a) / (b - a), 0, 1)

    # Partie droite du trapeze
    if c == d:
        right = np.ones_like(x, dtype=float)
    else:
        right = np.clip((d - x) / (d - c), 0, 1)

    # La fonction est le minimum des deux parties
    return np.minimum(left, right)


# ------------------------------------------------------------
# 4. FONCTION D'APPARTENANCE TRIANGULAIRE
# ------------------------------------------------------------

def triangular_mf(x, a, b, c):
    """
    Calcule une fonction d'appartenance triangulaire.
    Le sommet du triangle est situe au point b.
    """

    return trapezoidal_mf(x, a, b, b, c)


# ------------------------------------------------------------
# 5. FUZZIFICATION DES VARIABLES NUMERIQUES
# ------------------------------------------------------------

def fuzzify_score(value):
    """
    Transforme une valeur numerique en degres d'appartenance
    aux trois ensembles : Faible, Moyen et Eleve.
    """

    value = float(value)

    if not 0 <= value <= 100:
        raise ValueError(
            f"La valeur numerique doit etre entre 0 et 100 : {value}"
        )

    result = {}

    for label, parameters in FUZZY_SETS.items():
        degree = trapezoidal_mf(
            np.array([value]),
            *parameters
        )[0]

        result[label] = float(degree)

    return result


# ------------------------------------------------------------
# 6. FUZZIFICATION DES VARIABLES D'INTERET
# ------------------------------------------------------------

def fuzzify_interest(value):
    """
    Les variables interest_* sont binaires dans le CSV :
        0 = Non
        1 = Oui

    Elles ne necessitent donc pas les trois niveaux flous.
    """

    value = int(value)

    if value == 0:
        return {"Non": 1.0, "Oui": 0.0}

    if value == 1:
        return {"Non": 0.0, "Oui": 1.0}

    raise ValueError(
        f"La variable d'interet doit valoir 0 ou 1 : {value}"
    )


# ------------------------------------------------------------
# 7. FUZZIFICATION GENERALE
# ------------------------------------------------------------

# Variables necessaires pour prendre une decision
VARIABLES_REQUISES = [
    "academic_score_100", "programming_level", "data_analysis_level",
    "problem_solving_level", "domain_knowledge_level",
    "interest_AI", "interest_software", "interest_cybersecurity"
]


def lire_dataset(chemin):
    """Le texte 'valeur manquante' devient une case vide (NaN), jamais remplacee."""
    return pd.read_csv(chemin, na_values=["valeur manquante"])


def valeurs_manquantes(row):
    return [v for v in VARIABLES_REQUISES if pd.isna(row[v])]


def fuzzify_variable(variable, value):
    """
    Choisit la methode de fuzzification selon le type
    de variable : numerique ou variable d'interet.
    """

    if variable.startswith("interest_"):
        return fuzzify_interest(value)

    return fuzzify_score(value)


# ------------------------------------------------------------
# 8. DEFINITION DES TROIS SYSTEMES D'ORIENTATION
# ------------------------------------------------------------

# Chaque systeme utilise :
# - academic_score_100
# - programming_level
# - une competence specifique
# - une variable d'interet binaire

SPECIALTIES = {
    "IA": {
        "skill": "data_analysis_level",
        "interest": "interest_AI",
        "output": "compatibility_AI"
    },

    "Software": {
        "skill": "problem_solving_level",
        "interest": "interest_software",
        "output": "compatibility_software"
    },

    "Cybersecurity": {
        "skill": "domain_knowledge_level",
        "interest": "interest_cybersecurity",
        "output": "compatibility_cybersecurity"
    }
}


# ------------------------------------------------------------
# 9. CONSTRUCTION DE LA BASE DE REGLES
# ------------------------------------------------------------

A = "academic_score_100"
P = "programming_level"
D = "data_analysis_level"
S = "problem_solving_level"
K = "domain_knowledge_level"

F, M, E = "Faible", "Moyen", "Eleve"

# (F, M) signifie "Faible OU Moyen". Une variable absente n'influence pas la regle.
BASE = {
    "IA": [
        ({D: F, A: F, P: F}, F),  # R1
        ({D: F, A: F, P: M}, F),  # R2
        ({D: F, A: F, P: E}, F),  # R3
        ({D: F, A: M, P: F}, F),  # R4
        ({D: F, A: M, P: M}, F),  # R5
        ({D: F, A: M, P: E}, F),  # R6
        ({D: F, A: E, P: F}, M),  # R7
        ({D: F, A: E, P: M}, M),  # R8
        ({D: F, A: E, P: E}, M),  # R9
        ({D: M, A: F, P: F}, F),  # R10
        ({D: M, A: F, P: M}, F),  # R11
        ({D: M, A: F, P: E}, F),  # R12
        ({D: M, A: M, P: F}, M),  # R13
        ({D: M, A: M, P: M}, M),  # R14
        ({D: M, A: M, P: E}, E),  # R15
        ({D: M, A: E, P: F}, M),  # R16
        ({D: M, A: E, P: M}, M),  # R17
        ({D: M, A: E, P: E}, E),  # R18
        ({D: E, A: F, P: F}, M),  # R19
        ({D: E, A: F, P: M}, M),  # R20
        ({D: E, A: F, P: E}, M),  # R21
        ({D: E, A: M, P: F}, M),  # R22
        ({D: E, A: M, P: M}, E),  # R23
        ({D: E, A: M, P: E}, E),  # R24
        ({D: E, A: E, P: F}, M),  # R25
        ({D: E, A: E, P: M}, E),  # R26
        ({D: E, A: E, P: E}, E),  # R27
    ],
    "Software": [
        ({P: F, S: F, A: F}, F),  # R1
        ({P: F, S: F, A: M}, F),  # R2
        ({P: F, S: F, A: E}, F),  # R3
        ({P: F, S: M, A: F}, F),  # R4
        ({P: F, S: M, A: M}, F),  # R5
        ({P: F, S: M, A: E}, F),  # R6
        ({P: F, S: E, A: F}, M),  # R7
        ({P: F, S: E, A: M}, M),  # R8
        ({P: F, S: E, A: E}, M),  # R9
        ({P: M, S: F, A: F}, F),  # R10
        ({P: M, S: F, A: M}, F),  # R11
        ({P: M, S: F, A: E}, F),  # R12
        ({P: M, S: M, A: F}, M),  # R13
        ({P: M, S: M, A: M}, M),  # R14
        ({P: M, S: M, A: E}, M),  # R15
        ({P: M, S: E, A: F}, M),  # R16
        ({P: M, S: E, A: M}, M),  # R17
        ({P: M, S: E, A: E}, E),  # R18
        ({P: E, S: F, A: F}, M),  # R19
        ({P: E, S: F, A: M}, M),  # R20
        ({P: E, S: F, A: E}, M),  # R21
        ({P: E, S: M, A: F}, E),  # R22
        ({P: E, S: M, A: M}, E),  # R23
        ({P: E, S: M, A: E}, E),  # R24
        ({P: E, S: E, A: F}, E),  # R25
        ({P: E, S: E, A: M}, E),  # R26
        ({P: E, S: E, A: E}, E),  # R27
    ],
    "Cybersecurity": [
        ({K: F, P: F, A: F}, F),  # R1
        ({K: F, P: F, A: M}, F),  # R2
        ({K: F, P: F, A: E}, F),  # R3
        ({K: F, P: M, A: F}, F),  # R4
        ({K: F, P: M, A: M}, F),  # R5
        ({K: F, P: M, A: E}, F),  # R6
        ({K: F, P: E, A: F}, M),  # R7
        ({K: F, P: E, A: M}, M),  # R8
        ({K: F, P: E, A: E}, M),  # R9
        ({K: M, P: F, A: F}, F),  # R10
        ({K: M, P: F, A: M}, F),  # R11
        ({K: M, P: F, A: E}, F),  # R12
        ({K: M, P: M, A: F}, M),  # R13
        ({K: M, P: M, A: M}, M),  # R14
        ({K: M, P: M, A: E}, M),  # R15
        ({K: M, P: E, A: F}, M),  # R16
        ({K: M, P: E, A: M}, M),  # R17
        ({K: M, P: E, A: E}, M),  # R18
        ({K: E, P: F, A: F}, M),  # R19
        ({K: E, P: F, A: M}, M),  # R20
        ({K: E, P: F, A: E}, M),  # R21
        ({K: E, P: M, A: F}, M),  # R22
        ({K: E, P: M, A: M}, E),  # R23
        ({K: E, P: M, A: E}, E),  # R24
        ({K: E, P: E, A: F}, E),  # R25
        ({K: E, P: E, A: M}, E),  # R26
        ({K: E, P: E, A: E}, E),  # R27
    ],
}

# L'adequation depend uniquement des notes. L'interet est traite
# dans la decision finale (consulter.py).
RULES = BASE


def condition_degree(row, variable, label):
    """Degre d'une condition ; plusieurs labels = OU (maximum)."""
    membership = fuzzify_variable(variable, row[variable])
    labels = label if isinstance(label, tuple) else (label,)
    return max(membership[l] for l in labels)


# ------------------------------------------------------------
# 10. INFERENCE FLOUE DE MAMDANI ET AGREGATION
# ------------------------------------------------------------

def infer(row, specialty):
    """
    Applique les regles floues d'une specialite.

    Etapes :
        1. Fuzzification des antecedents.
        2. Operateur MIN pour le ET.
        3. Implication Mamdani par MIN.
        4. Aggregation des conclusions par MAX.

    Retour :
        Ensemble flou de sortie agrege sur [0, 100].
    """

    if specialty not in RULES:
        raise ValueError(f"Specialite inconnue : {specialty}")

    aggregated = np.zeros(len(UNIVERSE), dtype=float)

    for antecedents, output_label in RULES[specialty]:

        degrees = [
            condition_degree(row, variable, label)
            for variable, label in antecedents.items()
        ]

        # Operateur ET : minimum des degres
        firing_strength = min(degrees)

        # Fonction d'appartenance de la conclusion
        output_parameters = FUZZY_SETS[output_label]

        output_membership = trapezoidal_mf(
            UNIVERSE,
            *output_parameters
        )

        # Implication Mamdani : MIN
        activated_output = np.minimum(
            firing_strength,
            output_membership
        )

        # Aggregation des regles : MAX
        aggregated = np.maximum(
            aggregated,
            activated_output
        )

    return aggregated


# ------------------------------------------------------------
# 11. DEFUZZIFICATION : METHODE DU CENTROIDE
# ------------------------------------------------------------

def defuzzify(aggregated):
    """
    Transforme l'ensemble flou agrege en une valeur numerique
    par la methode du centroide.

    Resultat attendu : score entre 0 et 100.
    """

    denominator = np.sum(aggregated)

    if denominator == 0:
        return np.nan

    numerator = np.sum(UNIVERSE * aggregated)

    score = numerator / denominator

    return float(score)


# ------------------------------------------------------------
# 12. CALCUL DU SCORE DE COMPATIBILITE
# ------------------------------------------------------------

def calculate_compatibility(row, specialty):
    """
    Calcule le score final de compatibilite d'un etudiant
    avec une specialite.
    """

    aggregated = infer(row, specialty)

    score = defuzzify(aggregated)

    if np.isnan(score):
        return np.nan

    return round(score, 2)


# ------------------------------------------------------------
# 13. CALCUL DES TROIS SCORES
# ------------------------------------------------------------

def calculate_all_compatibilities(row):
    """
    Calcule les scores IA, Software et Cybersecurity
    pour un meme etudiant.

    Retourne un dictionnaire contenant les trois scores.
    """

    results = {}

    for specialty, information in SPECIALTIES.items():

        output_name = information["output"]

        results[output_name] = calculate_compatibility(
            row,
            specialty
        )

    return results


# ------------------------------------------------------------
# 14. RECOMMANDATION DE LA SPECIALITE
# ------------------------------------------------------------

def recommend_specialty(scores):
    """
    Retourne la specialite ayant le score le plus eleve.

    scores : dictionnaire contenant les trois scores.
    """

    valid_scores = {
        name: score
        for name, score in scores.items()
        if score is not None and np.isfinite(score)
    }

    if not valid_scores:
        return "Aucune recommandation"

    return max(valid_scores, key=valid_scores.get)


# ------------------------------------------------------------
# 15. AFFICHAGE DES FONCTIONS D'APPARTENANCE
# ------------------------------------------------------------

def plot_membership_functions():
    """
    Affiche les trois fonctions d'appartenance
    des variables numeriques sur [0, 100].
    """

    import matplotlib.pyplot as plt

    plt.figure(figsize=(10, 6))

    for label, parameters in FUZZY_SETS.items():

        membership = trapezoidal_mf(
            UNIVERSE,
            *parameters
        )

        plt.plot(
            UNIVERSE,
            membership,
            label=label
        )

    plt.title("Fonctions d'appartenance - 3 niveaux")
    plt.xlabel("Valeur de la variable (0 a 100)")
    plt.ylabel("Degre d'appartenance")
    plt.xlim(0, 100)
    plt.ylim(0, 1.05)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()


# ------------------------------------------------------------
# 16. AFFICHAGE DE LA SORTIE FLOUE D'UN ETUDIANT
# ------------------------------------------------------------

def plot_output(aggregated, specialty):
    """
    Affiche l'ensemble flou de sortie agrege
    pour une specialite donnee.
    """

    import matplotlib.pyplot as plt

    plt.figure(figsize=(10, 5))

    plt.plot(
        UNIVERSE,
        aggregated,
        label=f"Sortie agregee - {specialty}"
    )

    plt.title(f"Sortie floue pour {specialty}")
    plt.xlabel("Score de compatibilite")
    plt.ylabel("Degre d'appartenance")
    plt.xlim(0, 100)
    plt.ylim(0, 1.05)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()


# ------------------------------------------------------------
# 17. TEST RAPIDE DU MODULE
# ------------------------------------------------------------

if __name__ == "__main__":

    # Exemple fictif uniquement pour verifier le fonctionnement.
    example_student = {
        "academic_score_100": 80,
        "programming_level": 75,
        "data_analysis_level": 85,
        "problem_solving_level": 70,
        "domain_knowledge_level": 65,
        "interest_AI": 1,
        "interest_software": 1,
        "interest_cybersecurity": 0
    }

    print("===== TEST DU MODULE FLOU =====")

    for specialty in SPECIALTIES:

        score = calculate_compatibility(
            example_student,
            specialty
        )

        print(f"{specialty} : {score}")

    print("\nTest termine.")