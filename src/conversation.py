
MAX_MESSAGES = 20


def creer_conversation() -> list[dict[str, str]]:
    """Crée une nouvelle conversation vide."""
    return []


def ajouter_message(
    historique: list[dict[str, str]],
    role: str,
    contenu: str,
) -> list[dict[str, str]]:
    """Ajoute un message et conserve les 20 derniers messages."""

    if not isinstance(historique, list):
        raise ValueError("L'historique doit être une liste.")

    if role not in {"user", "assistant"}:
        raise ValueError("Le rôle doit être user ou assistant.")

    if not isinstance(contenu, str) or not contenu.strip():
        raise ValueError("Le contenu du message ne peut pas être vide.")

    historique.append({
        "role": role,
        "content": contenu.strip(),
    })

    # Corrige le problème : modifie la liste originale.
    historique[:] = historique[-MAX_MESSAGES:]

    return historique


def reinitialiser_conversation() -> list[dict[str, str]]:
    """Réinitialise la conversation."""
    return []
