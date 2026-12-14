
from src.scoring import recommander
from src.ai_explainer import expliquer_recommandations
from src.data_loader import charger_metiers_par_filiere
from src.interest_questions import saisir_interets_details


MATIERES_PAR_NIVEAU = {
    "college": [
        "mathematiques",
        "physique",
        "svt",
        "francais",
        "arabe",
        "histoire_geo",
        "anglais",
        "technologie",
        "informatique"
    ],
    "lycee": [
        "mathematiques",
        "physique",
        "svt",
        "informatique",
        "economie",
        "francais",
        "arabe",
        "histoire_geo",
        "anglais",
        "technologie"
    ]
}


def demander_choix():
    """Demande le niveau d'orientation."""

    print("\n===== NIVEAU D'ORIENTATION =====")
    print("1. Après le collège")
    print("2. Après le tronc commun")
    print("3. Options de 2ème Bac (non disponibles)")

    while True:
        choix = input("\nVotre choix : ").strip()

        if choix == "1":
            return "college"

        elif choix == "2":
            return "lycee"

        elif choix == "3":
            print(
                "\nLe calcul des options de 2ème Bac "
                "n'est pas encore disponible."
            )

        else:
            print("Choix invalide. Entrez 1 ou 2.")


def saisir_notes(niveau):
    """Saisit les notes nécessaires au niveau choisi."""

    notes = {}

    print("\n===== SAISIE DES NOTES =====")
    print(
        "Vous pouvez laisser une matière vide "
        "si vous ne connaissez pas sa note."
    )

    for matiere in MATIERES_PAR_NIVEAU[niveau]:
        saisie = input(
            f"{matiere} /20 (Entrée pour ignorer) : "
        ).strip()

        if saisie == "":
            continue

        try:
            note = float(saisie)

            if 0 <= note <= 20:
                notes[matiere] = note
            else:
                print(
                    "Note ignorée : elle doit être entre 0 et 20."
                )

        except ValueError:
            print("Note ignorée : valeur invalide.")

    return notes


def afficher_recommandations(resultats):
    """Affiche le classement calculé par Python."""

    print("\n===== FILIERES RECOMMANDEES =====")

    for numero, resultat in enumerate(resultats, start=1):
        score = resultat["score"]

        if score is None:
            print(
                f"{numero}. {resultat['nom']} : "
                "données insuffisantes"
            )
        else:
            print(
                f"{numero}. {resultat['nom']} : "
                f"{score}/100"
            )

        if resultat["points_attention"]:
            print(
                "   Points d'attention : "
                + ", ".join(resultat["points_attention"])
            )


def afficher_metiers(resultats):
    """Affiche les métiers associés aux filières recommandées."""

    print("\n===== MÉTIERS À EXPLORER =====")

    for resultat in resultats:
        id_filiere = resultat["id"]
        nom_filiere = resultat["nom"]

        metiers = charger_metiers_par_filiere(id_filiere)

        print(f"\n{nom_filiere} :")

        if not metiers:
            print(
                "  Aucun métier associé dans notre base de données."
            )
            continue

        for metier in metiers:
            print(f"  - {metier['nom']}")


def main():
    print("=" * 45)
    print("             AI CAREER GUIDE")
    print("       Assistant d'orientation scolaire")
    print("=" * 45)

    niveau = demander_choix()

    notes = saisir_notes(niveau)

    # Nouvelle saisie des intérêts détaillés
    interets = saisir_interets_details()

    print("\n===== ANALYSE DU PROFIL =====")
    print(
        "Python calcule les recommandations. "
        "Veuillez patienter..."
    )

    try:
        resultats = recommander(
            notes=notes,
            interets=interets,
            niveau=niveau,
            nombre=3
        )

        afficher_recommandations(resultats)

        afficher_metiers(resultats)

        print("\n===== ANALYSE DETAILLEE ET CONSEILS =====")
        print("Qwen prépare les conseils. Veuillez patienter...")

        explication = expliquer_recommandations(
            notes,
            interets,
            resultats
        )

        print("\n" + explication)

    except (ValueError, RuntimeError, NotImplementedError) as erreur:
        print("\nUne erreur est survenue :")
        print(erreur)

    print("\nMerci d'avoir utilisé AI CAREER GUIDE !")


if __name__ == "__main__":
    main()
