import pathlib

root = pathlib.Path(".")
out = []

dossiers_exclus = {"venv", "__pycache__", ".git", ".vscode", ".pytest_cache"}

for p in sorted(root.rglob("*")):
    if not p.is_file():
        continue
    if p.suffix not in {".py", ".json", ".md", ".txt"}:
        continue
    if any(part in p.parts for part in dossiers_exclus):
        continue
    if p.name in {"projet_complet.txt", "export_projet.py"}:
        continue

    out.append(f"\n\n=== FICHIER : {p.as_posix()} ===\n")
    try:
        out.append(p.read_text(encoding="utf-8"))
    except Exception as e:
        out.append(f"[ERREUR LECTURE: {e}]")

chemin = pathlib.Path("projet_complet.txt")
chemin.write_text("".join(out), encoding="utf-8")
print(f"OK - taille : {chemin.stat().st_size} octets")