from src.scoring import recommander

profils = [
    ["programmation", "cybersecurite", "sciences"],
    ["langues", "societe", "creativite"],
    ["electronique", "sciences", "programmation"]
]

for priorites in profils:
    print("\nPriorités :", priorites)

    resultats = recommander(
        {},
        {},
        niveau="college",
        priorites=priorites
    )

    for resultat in resultats:
        print(f"{resultat['nom']} : {resultat['score']}")