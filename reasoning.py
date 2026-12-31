"""Bridge between the interface and your group's reasoning modules.

Each function receives the student as a dict (CSV column names, None = missing)
and returns a dict using any of these keys (only return what you really compute):
  eligible (bool), recommended (str), accessible (list), explanation (str),
  rules (list), scores ({specialty: degree from 0 to 1})
Replace each `raise` with a call to the real function. Example:
  from classique import your_function
  result = your_function(student)
  return {"accessible": result[...], "rules": result[...]}
"""

NAMES = {"IA": "Artificial Intelligence", "GL": "Software Engineering", "CYBER": "Cybersecurity"}
SKILLS = {"prog": "programming", "data": "data analysis", "domaine": "domain knowledge", "pb": "problem solving"}

class NotConnected(Exception):
    pass

def run_classical(student):
    """classique.py gives the conclusions, predicats.py explains what blocks each specialty."""
    from classique import raisonner
    import predicats

    result = raisonner(student)
    x = student["profile_id"]
    facts, _ = predicats.faits_etudiant(student, x)
    facts, _ = predicats.chainage_avant(facts | predicats.CONNAISSANCES)

    accessible = [NAMES[s] for s in result["accessibles"]]
    recommended = [NAMES[s] for s in result["recommandees"]]
    rules = [f"{rule}: {' AND '.join(conditions)} => {conclusion}"
             for conclusion, (rule, conditions) in result["justifications"].items()]

    notes = []
    if result["eligible"]:
        notes.append("Eligible: CGPA and backlog conditions are both satisfied.")
        for code, name in NAMES.items():
            if code in result["accessibles"]:
                continue
            required = sorted(f[2] for f in predicats.CONNAISSANCES if f[1] == code)
            missing = [SKILLS[c] for c in required if ("Manque", x, c) in facts]
            unknown = [SKILLS[c] for c in required
                       if ("Manque", x, c) not in facts and ("Maitrise", x, c) not in facts]
            reasons = []
            if missing:
                reasons.append("insufficient " + " and ".join(missing))
            if unknown:
                reasons.append("unknown " + " and ".join(unknown))
            notes.append(f"{name} not accessible: {'; '.join(reasons)}.")
        if not recommended:
            notes.append("No recommendation: no accessible specialty matches a declared interest.")
    elif result["eligibilite_determinable"]:
        notes.append("Not eligible: the CGPA or backlog condition is not satisfied.")
    else:
        notes.append("Eligibility cannot be determined: CGPA or backlog count is missing.")

    output = {"accessible": accessible or ["None"], "explanation": " ".join(notes),
              "rules": rules or ["No rule fired"]}
    if result["eligibilite_determinable"]:
        output["eligible"] = result["eligible"]
    if recommended:
        output["recommended"] = ", ".join(recommended)
    return output

def _english(text):
    """The engine writes its conditions with French operators."""
    for french, english in ((" ET ", " AND "), (" OU ", " OR "), ("NON", "NOT "), ("inconnu", "unknown")):
        text = text.replace(french, english)
    return text

def run_default(student):
    """moteur_defaut applies the default rules; this only reads its conclusions."""
    from moteur_defaut.base import Cause, Statut, Tri
    from moteur_defaut.compat import moteur_par_defaut

    dossier = moteur_par_defaut().ouvrir(student)

    specialties = {  # code: (recommendation, declared interest, default it relies on, its meaning)
        "IA": ("recommande_IA", "interest_AI", "motive_data", "motivation for data"),
        "GL": ("recommande_GL", "interest_software", "bon_programmeur", "good programmer"),
        "CYBER": ("recommande_Cyber", "interest_cybersecurity", "apte_cyber", "aptitude for cybersecurity")}

    access = dossier.conclusion("accessible").tri
    notes, recommended = [], []
    if access is Tri.TRUE:
        notes.append("Eligible: CGPA and backlog conditions are both satisfied.")
        for code, (conclusion, interest, support, meaning) in specialties.items():
            name = NAMES[code]
            result = dossier.conclusion(conclusion)
            if result.est_derivee:
                recommended.append(name)
                if result.statut is Statut.PROVISIONAL:
                    assumed = "; ".join(_english(h) for h in result.hypotheses)
                    notes.append(f"{name} is recommended provisionally, assuming {assumed}.")
                else:
                    notes.append(f"{name} is recommended.")
                continue
            declared = dossier.base.resolution(interest).valeur
            if declared is None:
                reason = "the interest is unknown"
            elif declared != 1:
                reason = "no declared interest"
            else:
                cause = dossier.conclusion(support).cause
                if cause == Cause.EXCEPTION_VRAIE:
                    reason = f"an exception blocks the default '{meaning}'"
                elif cause == Cause.PREREQUIS_INCONNU:
                    reason = f"missing information to conclude '{meaning}'"
                else:
                    reason = f"the condition for '{meaning}' is not met"
            notes.append(f"{name} not recommended: {reason}.")
    elif access is Tri.FALSE:
        notes.append("Not eligible: the CGPA or backlog condition is not satisfied.")
    else:
        notes.append("Eligibility cannot be determined: CGPA or backlog count is missing.")

    if any(alert.id == "D10" for alert in dossier.resultat.alertes):
        notes.append("Check this file: the CGPA is high but the backlog count is unknown.")

    labels = {Statut.CONFIRMED: "confirmed", Statut.PROVISIONAL: "provisional", Statut.BLOCKED: "blocked by an exception"}
    rules = []
    for rule in dossier.moteur.regles:
        status = dossier.conclusion(rule.conclusion).statut
        if status in labels:
            rules.append(f"{rule.id} [{labels[status]}]: {_english(rule.description)}")

    output = {"explanation": " ".join(notes), "rules": rules or ["No rule fired"]}
    if access in (Tri.TRUE, Tri.FALSE):
        output["eligible"] = access is Tri.TRUE
    if recommended:
        output["recommended"] = ", ".join(recommended)
    return output

def run_fuzzy(student):
    """flou.py computes the scores, consulter.decider takes the final decision (as in main.py)."""
    import pandas as pd
    import flou
    import consulter

    names = {"IA": NAMES["IA"], "Software": NAMES["GL"], "Cybersecurity": NAMES["CYBER"]}
    row = pd.Series({k: float("nan") if v is None else v for k, v in student.items()})

    missing = flou.valeurs_manquantes(row)  # incomplete profile: no score
    if missing:
        scores = {sp: float("nan") for sp in flou.SPECIALTIES}
    else:
        scores = {sp: flou.calculate_compatibility(row, sp) for sp in flou.SPECIALTIES}
    recommendation, reason = consulter.decider(row, scores)

    output = {"explanation": str(reason)}
    access = consulter.eligibilite(row)
    if access is not None:
        output["eligible"] = access
    if not missing:
        # flou.py scores are on 0-100, the interface expects 0-1
        output["scores"] = {names[sp]: score / 100 for sp, score in scores.items() if not pd.isna(score)}
    if recommendation in names:
        output["recommended"] = names[recommendation]
    elif not pd.isna(recommendation):
        output["explanation"] = f"{recommendation}: {output['explanation']}"
    if not missing:
        output["details"] = []
        for sp, info in flou.SPECIALTIES.items():
            inputs = [(v, float(row[v]), flou.fuzzify_score(row[v]))
                      for v in ("academic_score_100", "programming_level", info["skill"])]
            output["details"].append({
                "name": names[sp], "inputs": inputs, "interest": int(row[info["interest"]]),
                "rules": consulter.regles_activees(row, sp), "score": scores[sp]})
        output["threshold"] = consulter.SEUIL
    return output
