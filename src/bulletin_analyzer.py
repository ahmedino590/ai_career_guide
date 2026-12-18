
import re
from pathlib import Path

import pymupdf


def extraire_texte_pdf(chemin_pdf: str) -> str:
    fichier = Path(chemin_pdf)

    if not fichier.is_file():
        raise FileNotFoundError(
            f"Fichier introuvable : {chemin_pdf}"
        )

    if fichier.suffix.lower() != ".pdf":
        raise ValueError(
            "Le fichier doit être au format PDF."
        )

    with pymupdf.open(fichier) as document:
        return "\n".join(
            page.get_text("text")
            for page in document
        ).strip()


def convertir_nombre(valeur: str):
    try:
        return float(
            str(valeur).replace(",", ".").strip()
        )
    except (ValueError, AttributeError):
        return None


def extraire_donnees_bulletin(texte: str) -> dict:

    lignes = [
        ligne.strip()
        for ligne in texte.splitlines()
        if ligne.strip()
    ]

    matieres = {}

    debut = next(
        (
            i for i, ligne in enumerate(lignes)
            if "résultats par matière" in ligne.lower()
        ),
        None
    )

    # Extraction des matières du tableau
    if debut is not None:

        i = debut + 1

        while i < len(lignes):

            matiere = lignes[i]

            if matiere.lower() == "total des coefficients":
                break

            if i + 3 >= len(lignes):
                break

            note = convertir_nombre(lignes[i + 1])
            coefficient = convertir_nombre(lignes[i + 2])
            moyenne_ponderee = convertir_nombre(lignes[i + 3])

            valide = (
                note is not None
                and 0 <= note <= 20
                and coefficient is not None
                and coefficient > 0
                and moyenne_ponderee is not None
                and moyenne_ponderee >= 0
            )

            if valide:
                matieres[matiere] = {
                    "note": note,
                    "coefficient": coefficient,
                    "moyenne_ponderee": moyenne_ponderee
                }

                i += 4

            else:
                i += 1

    # Repli pour les formats simples : Matière : note
    if not matieres:

        for ligne in lignes:

            resultat = re.match(
                r"^(.+?)\s*:\s*(\d{1,2}(?:[.,]\d+)?)\s*(?:/20)?$",
                ligne
            )

            if resultat:

                matiere = resultat.group(1).strip()
                note = convertir_nombre(resultat.group(2))

                if (
                    note is not None
                    and 0 <= note <= 20
                ):
                    matieres[matiere] = {
                        "note": note,
                        "coefficient": None,
                        "moyenne_ponderee": None
                    }

    # Extraction du total des coefficients
    total_coefficients = None

    for i, ligne in enumerate(lignes):

        if (
            ligne.lower() == "total des coefficients"
            and i + 1 < len(lignes)
        ):
            total_coefficients = convertir_nombre(
                lignes[i + 1]
            )
            break

    # Extraction de la moyenne générale
    moyenne_generale = None

    for i, ligne in enumerate(lignes):

        if ligne.lower() == "moyenne générale":

            if i + 1 < len(lignes):

                resultat = re.search(
                    r"\d{1,2}(?:[.,]\d+)?",
                    lignes[i + 1]
                )

                if resultat:
                    moyenne_generale = convertir_nombre(
                        resultat.group()
                    )

            break

    # Calcul de la moyenne pondérée
    coefficients_disponibles = (
        bool(matieres)
        and all(
            details["coefficient"] is not None
            and details["moyenne_ponderee"] is not None
            for details in matieres.values()
        )
    )

    somme_coefficients = sum(
        details["coefficient"]
        for details in matieres.values()
        if details["coefficient"] is not None
    )

    somme_ponderee = sum(
        details["moyenne_ponderee"]
        for details in matieres.values()
        if details["moyenne_ponderee"] is not None
    )

    moyenne_calculee = None

    if coefficients_disponibles and somme_coefficients > 0:
        moyenne_calculee = round(
            somme_ponderee / somme_coefficients,
            2
        )

    # Matières fortes et matières à améliorer
    matieres_fortes = [
        nom
        for nom, details in matieres.items()
        if details["note"] >= 15
    ]

    matieres_a_ameliorer = [
        nom
        for nom, details in matieres.items()
        if details["note"] < 12
    ]

    return {
        "matieres": matieres,
        "nombre_matieres": len(matieres),
        "total_coefficients": total_coefficients,
        "moyenne_generale": moyenne_generale,
        "moyenne_calculee": moyenne_calculee,
        "matieres_fortes": matieres_fortes,
        "matieres_a_ameliorer": matieres_a_ameliorer
    }


def analyser_bulletin_pdf(chemin_pdf: str) -> dict:

    texte = extraire_texte_pdf(chemin_pdf)

    donnees = extraire_donnees_bulletin(texte)

    notes = {
        nom: details["note"]
        for nom, details in donnees["matieres"].items()
    }

    return {
        "texte_extrait": texte,
        "notes": notes,
        **donnees,
        "nombre_notes": len(notes),
        "analyse_possible": len(notes) > 0,
        "message": (
            "Données extraites. Vérification humaine nécessaire."
            if notes
            else "Aucune note reconnue. Le bulletin doit être vérifié."
        )
    }
