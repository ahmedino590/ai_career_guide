
from src.ai_explainer import expliquer_recommandations

notes = {
    "mathematiques": 15,
    "informatique": 17,
    "physique": 14
}

interets = ["programmation", "reseaux", "linux"]

resultats = [
    {"filiere": "Cybersécurité", "score": 15.5},
    {"filiere": "Informatique", "score": 14.5}
]

try:
    explication = expliquer_recommandations(
        notes,
        interets,
        resultats
    )

    print("\n===== EXPLICATION DE L'IA =====")
    print(explication)

except Exception as erreur:
    print("Une erreur est survenue :")
    print(erreur)
