from typing import Any


class StudentProfile:
    """Représente le profil d'un élève utilisant AI Career Guide."""

    def __init__(
        self,
        nom: str = "",
        niveau: str = "",
        notes: dict[str, float] | None = None,
        interets: dict[str, int] | None = None,
        objectifs: list[str] | None = None,
    ):
        self.nom = nom.strip()
        self.niveau = niveau.strip().lower()
        self.notes = notes or {}
        self.interets = interets or {}
        self.objectifs = objectifs or []

        self.verifier_profil()

    def verifier_profil(self) -> None:
        """Vérifie les informations du profil."""

        niveaux_valides = {
            "college",
            "lycee",
            "tronc_commun",
            "1bac",
            "2bac",
            "superieur",
        }

        if self.niveau and self.niveau not in niveaux_valides:
            raise ValueError("Niveau scolaire non reconnu.")

        for matiere, note in self.notes.items():
            if not isinstance(note, (int, float)) or isinstance(note, bool):
                raise ValueError(f"La note de {matiere} doit être numérique.")

            if not 0 <= note <= 20:
                raise ValueError(f"La note de {matiere} doit être entre 0 et 20.")

        for interet, valeur in self.interets.items():
            if not isinstance(valeur, int) or isinstance(valeur, bool):
                raise ValueError(f"L'intérêt {interet} doit être un entier.")

            if not 1 <= valeur <= 5:
                raise ValueError(f"L'intérêt {interet} doit être entre 1 et 5.")

    def ajouter_note(self, matiere: str, note: float) -> None:
        """Ajoute ou modifie une note."""

        if not matiere.strip():
            raise ValueError("Le nom de la matière est obligatoire.")

        if isinstance(note, bool) or not isinstance(note, (int, float)):
            raise ValueError("La note doit être numérique.")

        if not 0 <= note <= 20:
            raise ValueError("La note doit être entre 0 et 20.")

        self.notes[matiere.strip()] = float(note)

    def ajouter_interet(self, categorie: str, valeur: int) -> None:
        """Ajoute ou modifie un intérêt."""

        if not categorie.strip():
            raise ValueError("La catégorie est obligatoire.")

        if isinstance(valeur, bool) or not isinstance(valeur, int):
            raise ValueError("L'intérêt doit être un entier.")

        if not 1 <= valeur <= 5:
            raise ValueError("L'intérêt doit être entre 1 et 5.")

        self.interets[categorie.strip()] = valeur

    def ajouter_objectif(self, objectif: str) -> None:
        """Ajoute un objectif personnel."""

        if not objectif.strip():
            raise ValueError("L'objectif ne peut pas être vide.")

        self.objectifs.append(objectif.strip())

    def vers_dict(self) -> dict[str, Any]:
        """Transforme le profil en dictionnaire."""

        return {
            "nom": self.nom,
            "niveau": self.niveau,
            "notes": self.notes.copy(),
            "interets": self.interets.copy(),
            "objectifs": self.objectifs.copy(),
        }