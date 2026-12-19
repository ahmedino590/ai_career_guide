from pathlib import Path
import unicodedata

from src.scoring import (
    recommander,
    detecter_profils_a_explorer
)

from src.ai_explainer import expliquer_recommandations
from src.data_loader import charger_metiers_par_filiere

from src.interest_questions import (
    saisir_interets_details,
    saisir_priorites_interets
)

from src.bulletin_analyzer import analyser_bulletin_pdf


# =========================================================
# 1. NORMALISATION DES TEXTES
# =========================================================

def normaliser_texte(texte):
    """Supprime les accents et uniformise le texte."""
    texte = str(texte).strip().lower()
    texte = unicodedata.normalize("NFD", texte)
    texte = "".join(
        caractere
        for caractere in texte
        if unicodedata.category(caractere) != "Mn"
    )
    return texte


# =========================================================
# 2. NORMALISATION DES NOTES
# =========================================================

CORRESPONDANCES_MATIERES = {
    "math": "mathematiques",
    "mathematique": "mathematiques",
    "mathematiques": "mathematiques",
    "francais": "francais",
    "arabe": "arabe",
    "anglais": "anglais",
    "physique": "physique",
    "physique chimie": "physique",
    "physique-chimie": "physique",
    "svt": "svt",
    "sciences de la vie et de la terre": "svt",
    "histoire": "histoire_geo",
    "geographie": "histoire_geo",
    "histoire geographie": "histoire_geo",
    "histoire-geographie": "histoire_geo",
    "histoire-geo": "histoire_geo",
    "histoire_geo": "histoire_geo",
    "informatique": "informatique",
    "technologie": "technologie",
    "education islamique": "education_islamique",
    "education physique": "education_physique",
    "sport": "education_physique",
}

NOMS_AFFICHAGE = {
    "mathematiques": "Mathématiques",
    "physique": "Physique-chimie",
    "svt": "SVT",
    "francais": "Français",
    "arabe": "Arabe",
    "anglais": "Anglais",
    "histoire_geo": "Histoire-Géographie",
    "informatique": "Informatique",
    "technologie": "Technologie",
    "education_islamique": "Éducation islamique",
    "education_physique": "Éducation physique",
}


def normaliser_notes(notes):
    """Convertit les noms de matières vers les clés de filieres.json."""
    notes_normalisees = {}

    for matiere, note in notes.items():
        matiere_normalisee = normaliser_texte(matiere)
        cle = CORRESPONDANCES_MATIERES.get(matiere_normalisee, matiere_normalisee)

        try:
            valeur = float(note)
            if 0 <= valeur <= 20:
                notes_normalisees[cle] = valeur
        except (TypeError, ValueError):
            continue

    return notes_normalisees


def afficher_nom_matiere(cle):
    """Retourne un nom lisible pour une matière."""
    return NOMS_AFFICHAGE.get(cle, cle.replace("_", " ").capitalize())


# =========================================================
# 3. DEMANDER UN CHOIX
# =========================================================

def demander_choix(message, choix_valides):
    while True:
        choix = input(message).strip()
        if choix in choix_valides:
            return choix
        print("Choix invalide. Réessayez.")


# =========================================================
# 4. SAISIE MANUELLE DES NOTES
# =========================================================

def saisir_notes():
    notes = {}
    print("\n" + "=" * 50)
    print("SAISIE DES NOTES")
    print("=" * 50)
    print("Saisissez vos notes sur 20.")
    print("Tapez 'fin' lorsque vous avez terminé.\n")

    while True:
        matiere = input("Nom de la matière : ").strip()
        if normaliser_texte(matiere) == "fin":
            break
        if not matiere:
            print("Le nom de la matière ne peut pas être vide.")
            continue

        while True:
            valeur = input(f"Note en {matiere} (sur 20) : ").strip().replace(",", ".")
            try:
                note = float(valeur)
                if not 0 <= note <= 20:
                    print("La note doit être comprise entre 0 et 20.")
                    continue
                notes[matiere] = note
                break
            except ValueError:
                print("Veuillez saisir une note numérique.")

    if not notes:
        print("Aucune note saisie.")
        return {}

    return normaliser_notes(notes)


# =========================================================
# 5. IMPORTATION DU BULLETIN PDF
# =========================================================

def importer_bulletin():
    print("\n" + "=" * 50)
    print("IMPORTATION DU BULLETIN SCOLAIRE")
    print("=" * 50)

    chemin = input(
        "Entrez le chemin complet de votre bulletin PDF : "
    ).strip().strip('"')

    fichier = Path(chemin)

    if not fichier.is_file():
        print("Erreur : fichier introuvable.")
        return {}

    if fichier.suffix.lower() != ".pdf":
        print("Erreur : le fichier doit être au format PDF.")
        return {}

    try:
        donnees = analyser_bulletin_pdf(str(fichier))

        if not isinstance(donnees, dict):
            print("Format de données du bulletin invalide.")
            return {}

        notes_pdf = donnees.get("notes", {})

        if not notes_pdf:
            print("Aucune note n'a été détectée dans le bulletin.")
            return {}

        notes = normaliser_notes(notes_pdf)

        if not notes:
            print("Aucune note valide n'a été extraite.")
            return {}

        print("\nNotes détectées :")
        for matiere, note in notes.items():
            print(f"- {afficher_nom_matiere(matiere)} : {note}/20")

        moyenne = donnees.get("moyenne_generale")
        if moyenne is not None:
            print(f"\nMoyenne générale : {moyenne}/20")

        print(f"Nombre de matières : {len(notes)}")
        return notes

    except Exception as erreur:
        print(f"Erreur pendant l'analyse du bulletin : {erreur}")
        return {}


# =========================================================
# 6. VÉRIFIER ET CORRIGER LES NOTES
# =========================================================

def verifier_corriger_notes(notes):
    notes = dict(notes)

    while True:
        print("\n" + "=" * 50)
        print("VÉRIFICATION DES NOTES")
        print("=" * 50)

        for i, (matiere, note) in enumerate(notes.items(), start=1):
            print(f"{i}. {afficher_nom_matiere(matiere)} : {note}/20")

        print("\n1. Confirmer les notes")
        print("2. Corriger une note")
        print("3. Ajouter une matière")
        print("4. Supprimer une matière")

        choix = demander_choix("\nVotre choix : ", ["1", "2", "3", "4"])

        if choix == "1":
            return notes

        elif choix == "2":
            matiere = input("Nom exact de la matière à corriger : ").strip()
            cle = CORRESPONDANCES_MATIERES.get(normaliser_texte(matiere), normaliser_texte(matiere))
            if cle not in notes:
                print("Cette matière n'existe pas.")
                continue

            while True:
                valeur = input("Nouvelle note sur 20 : ").strip().replace(",", ".")
                try:
                    note = float(valeur)
                    if 0 <= note <= 20:
                        notes[cle] = note
                        break
                    print("La note doit être entre 0 et 20.")
                except ValueError:
                    print("Veuillez saisir un nombre valide.")

        elif choix == "3":
            matiere = input("Nom de la nouvelle matière : ").strip()
            if not matiere:
                print("Nom invalide.")
                continue

            cle = CORRESPONDANCES_MATIERES.get(normaliser_texte(matiere), normaliser_texte(matiere))

            valeur = input("Note sur 20 : ").strip().replace(",", ".")
            try:
                note = float(valeur)
                if 0 <= note <= 20:
                    notes[cle] = note
                else:
                    print("La note doit être entre 0 et 20.")
            except ValueError:
                print("Veuillez saisir un nombre valide.")

        elif choix == "4":
            matiere = input("Nom exact de la matière à supprimer : ").strip()
            cle = CORRESPONDANCES_MATIERES.get(normaliser_texte(matiere), normaliser_texte(matiere))
            if cle in notes:
                del notes[cle]
                print("Matière supprimée.")
            else:
                print("Cette matière n'existe pas.")


# =========================================================
# 7. CHOISIR LA SOURCE DES NOTES
# =========================================================

def choisir_source_notes():
    print("\nComment souhaitez-vous fournir vos notes ?")
    print("1. Saisie manuelle")
    print("2. Importer un bulletin PDF")

    choix = demander_choix("Votre choix : ", ["1", "2"])

    if choix == "1":
        notes = saisir_notes()
    else:
        notes = importer_bulletin()
        if not notes:
            print("\nL'importation n'a pas abouti.")
            print("Vous pouvez saisir vos notes manuellement.")
            notes = saisir_notes()

    if not notes:
        return {}

    return verifier_corriger_notes(notes)


# =========================================================
# 8. CONVERSION DU SCORE SUR 100
# =========================================================

def score_sur_100(score):
    try:
        score = float(score)
        if 0 <= score <= 1:
            return round(score * 100, 1)
        return round(score, 1)
    except (TypeError, ValueError):
        return 0


# =========================================================
# 9. AFFICHER LES RECOMMANDATIONS
# =========================================================

def afficher_recommandations(resultats):
    print("\n" + "=" * 60)
    print("RECOMMANDATIONS DE WIJHA")
    print("=" * 60)

    if not resultats:
        print("Aucune filière recommandée.")
        return

    for i, resultat in enumerate(resultats, start=1):
        nom = (
            resultat.get("nom")
            or resultat.get("filiere")
            or resultat.get("id")
            or "Filière inconnue"
        )

        score = score_sur_100(resultat.get("score", 0))
        print(f"\n{i}. {nom}")
        print(f"   Score global : {score}/100")

        if "score_notes" in resultat and resultat["score_notes"] is not None:
            print(f"   Score scolaire : {round(resultat['score_notes'] * 100, 1)}/100")
        if "score_interets" in resultat and resultat["score_interets"] is not None:
            print(f"   Score intérêts : {round(resultat['score_interets'] * 100, 1)}/100")
        if "score_priorites" in resultat and resultat["score_priorites"] is not None:
            print(f"   Score priorités : {round(resultat['score_priorites'] * 100, 1)}/100")


# =========================================================
# 10. AFFICHER LES MÉTIERS
# =========================================================

def afficher_metiers(resultats):
    print("\n" + "=" * 60)
    print("MÉTIERS ASSOCIÉS AUX FILIÈRES")
    print("=" * 60)

    for resultat in resultats or []:
        identifiant = resultat.get("id")
        nom_filiere = (
            resultat.get("nom")
            or resultat.get("filiere")
            or identifiant
            or "Filière inconnue"
        )
        print(f"\nFilière : {nom_filiere}")

        if not identifiant:
            print("Identifiant de filière indisponible.")
            continue

        try:
            metiers = charger_metiers_par_filiere(identifiant)
            if not metiers:
                print("Aucun métier associé dans la base de données.")
                continue

            for metier in metiers:
                if isinstance(metier, dict):
                    nom = metier.get("nom") or metier.get("titre") or "Métier"
                    description = metier.get("description", "")
                    print(f"- {nom}")
                    if description:
                        print(f"  {description}")
                else:
                    print(f"- {metier}")

        except Exception as erreur:
            print(f"Impossible de charger les métiers : {erreur}")


# =========================================================
# 11. AFFICHER LES PROFILS À EXPLORER
# =========================================================

def afficher_profils_a_explorer(notes, interets, niveau="lycee", priorites=None):
    """Affiche les filières à explorer : bonnes notes mais intérêts faibles."""
    print("\n" + "=" * 60)
    print("PROFILS À EXPLORER")
    print("=" * 60)

    try:
        profils = detecter_profils_a_explorer(
            notes, interets, niveau, priorites
        )

        if not profils:
            print("Aucun profil supplémentaire détecté.")
            return

        for profil in profils:
            if isinstance(profil, dict):
                nom = (
                    profil.get("nom")
                    or profil.get("domaine")
                    or profil.get("profil")
                    or "Profil"
                )
                print(f"- {nom}")
                description = (
                    profil.get("message_exploration")
                    or profil.get("description")
                )
                if description:
                    print(f"  {description}")
            else:
                print(f"- {profil}")

    except Exception as erreur:
        print(f"Impossible d'afficher les profils : {erreur}")


# =========================================================
# 12. FONCTION PRINCIPALE
# =========================================================

def main():
    print("\n" + "=" * 60)
    print("BIENVENUE DANS WIJHA")
    print("Votre assistant intelligent d'orientation scolaire")
    print("=" * 60)

    print("\nQuel est votre niveau scolaire ?")
    print("1. Collège")
    print("2. Lycée")
    print("3. Supérieur (après le bac)")

    choix_niveau = demander_choix("\nVotre choix : ", ["1", "2", "3"])

    if choix_niveau == "1":
        niveau = "college"
        print("\nNiveau sélectionné : Collège")
    elif choix_niveau == "2":
        niveau = "lycee"
        print("\nNiveau sélectionné : Lycée")
    else:
        niveau = "superieur"
        print("\nNiveau sélectionné : Supérieur (après le bac)")

    notes = choisir_source_notes()
    if not notes:
        print("\nImpossible de continuer sans notes.")
        return

    print("\n" + "=" * 60)
    print("QUESTIONNAIRE DES INTÉRÊTS")
    print("=" * 60)

    interets = saisir_interets_details(niveau=niveau)
    if not interets:
        print("Aucun intérêt renseigné.")
        return

    print("\n" + "=" * 60)
    print("CLASSEMENT DES PRIORITÉS")
    print("=" * 60)

    priorites = saisir_priorites_interets(niveau=niveau, nombre=3)
    if not priorites:
        print("Aucune priorité classée.")

    print("\n" + "=" * 60)
    print("CALCUL DES RECOMMANDATIONS")
    print("=" * 60)

    try:
        resultats = recommander(
            notes=notes,
            interets=interets,
            niveau=niveau,
            nombre=3,
            priorites=priorites
        )
    except Exception as erreur:
        print(f"Erreur pendant le calcul des recommandations : {erreur}")
        return

    if not resultats:
        print("Aucune recommandation n'a été générée.")
        return

    afficher_recommandations(resultats)
    afficher_metiers(resultats)
    afficher_profils_a_explorer(notes, interets, niveau, priorites)

    print("\n" + "=" * 60)
    print("ANALYSE INTELLIGENTE DE VOTRE PROFIL")
    print("=" * 60)

    try:
        explications = expliquer_recommandations(
            notes, interets, resultats, priorites
        )
        if explications:
            print(explications)
    except Exception as erreur:
        print(f"Erreur pendant l'analyse IA : {erreur}")
        explications = None

    print("\nAnalyse terminée.")
    return explications


# =========================================================
# 13. LANCEMENT DU PROGRAMME
# =========================================================

if __name__ == "__main__":
    main()