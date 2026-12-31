# PROJET RCR - PROGRAMME PRINCIPAL
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

import flou
import consulter

DOSSIER = Path(__file__).parent
df = flou.lire_dataset(consulter.DATA)

# 1. Scores et decision pour chaque etudiant
resultats = []
for _, etudiant in df.iterrows():
    if flou.valeurs_manquantes(etudiant):  # profil incomplet : pas de score
        scores = {sp: float("nan") for sp in flou.SPECIALTIES}
    else:
        scores = {sp: flou.calculate_compatibility(etudiant, sp) for sp in flou.SPECIALTIES}
    ligne = {info["output"]: scores[sp] for sp, info in flou.SPECIALTIES.items()}
    ligne["recommendation"], ligne["motif"] = consulter.decider(etudiant, scores)
    resultats.append(ligne)
df = df.join(pd.DataFrame(resultats))
df.to_csv(DOSSIER / "resultats_orientation_floue.csv", index=False, encoding="utf-8-sig")

# 2. Totaux sur tout le dataset
categories = list(flou.SPECIALTIES) + ["Non eligible", "Sans decision"]
totaux = df["recommendation"].value_counts().reindex(categories, fill_value=0)

print("===== RESULTAT FINAL =====")
for nom, n in totaux.items():
    print(f"  {nom:<18}: {n:>3} etudiants ({100 * n / len(df):.1f} %)")
print(f"  {'TOTAL':<18}: {totaux.sum():>3} etudiants")


par_notes = df["motif"].str.contains("selon les notes").sum()
print(f"  (dont {par_notes} orientes selon les notes)")


# 3. Graphiques : fonctions d'appartenance et repartition
def graphiques():
    fig, (g1, g2) = plt.subplots(2, 1, figsize=(10, 8))
    for (nom, points), couleur in zip(flou.FUZZY_SETS.items(), ["red", "orange", "green"]):
        g1.plot(flou.UNIVERSE, flou.trapezoidal_mf(flou.UNIVERSE, *points),
                label=nom, color=couleur, linewidth=2)
    g1.set_title("Fonctions d'appartenance (3 niveaux)")
    g1.set_xlabel("Valeur (0 a 100)")
    g1.set_ylabel("Degre d'appartenance")
    g1.set_xticks([0, 35, 50, 65, 80, 100])
    g1.set_ylim(0, 1.15)
    g1.grid(alpha=0.3)
    g1.legend(loc="upper center", ncol=3)

    barres = g2.bar(totaux.index, totaux.values)
    g2.bar_label(barres)
    g2.set_title(f"Resultat final sur {len(df)} etudiants")
    g2.set_ylabel("Nombre d'etudiants")
    g2.margins(y=0.15)

    fig.tight_layout()
    fig.savefig(DOSSIER / "graphiques.png", dpi=150)
    plt.show()


graphiques()

# 4. Consultation d'un etudiant
while True:
    saisie = input("\nprofile_id (q pour quitter) : ").strip()
    if saisie.lower() == "q":
        break
    ligne = df[df["profile_id"].astype(str) == saisie]
    if ligne.empty:
        print("Etudiant introuvable.")
    else:
        consulter.afficher(ligne.iloc[0])