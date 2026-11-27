import json
from pathlib import Path

from mrvectorbeat import pipeline
from mrvectorbeat.rangiranje import (
    pripremi_model,
    rangiraj_kosinus,
    rangiraj_tfidf,
)


def main():
    indeks = pipeline.ucitaj_indeks()
    broj_pesama = len(pipeline.ucitaj_tokene())

    model = pripremi_model(indeks, broj_pesama)

    putanja = Path("artifacts/tfidf.json")
    putanja.parent.mkdir(exist_ok=True)

    with putanja.open("w", encoding="utf-8") as fajl:
        json.dump(model, fajl, ensure_ascii=False)

    # Proveravamo rangiranje modelom koji smo stvarno sacuvali.
    with putanja.open("r", encoding="utf-8") as fajl:
        ucitani_model = json.load(fajl)

    termini = ["love", "night"]
    tfidf = rangiraj_tfidf(indeks, ucitani_model, termini)
    kosinus = rangiraj_kosinus(indeks, ucitani_model, termini)

    if not tfidf or not kosinus:
        raise RuntimeError("Probni upit 'love night' nema rezultate.")

    print(f"Model sacuvan: {putanja}")
    print(f"Broj pesama u katalogu: {broj_pesama}")
    print(f"Broj termina u modelu: {len(ucitani_model['idf'])}")
    print("Prva tri TF-IDF rezultata:", tfidf[:3])
    print("Prva tri kosinusna rezultata:", kosinus[:3])
    print("Provera sacuvanog modela je prosla.")


if __name__ == "__main__":
    main()