"""Mali obilazak: python -m scripts.proveri_crawler"""

from mrvectorbeat import pipeline
from mrvectorbeat.wiki_crawler import napravi_graf, sacuvaj_graf, ucitaj_graf


def main():
    katalog = pipeline.ucitaj_katalog()
    imena = sorted(set(katalog["track_artist"].dropna()))
    po_imenu = {ime.casefold(): ime for ime in imena}
    predlozi = {
        "Queen": "https://en.wikipedia.org/wiki/Queen_(band)",
        "Drake": "https://en.wikipedia.org/wiki/Drake_(musician)",
        "Eminem": "https://en.wikipedia.org/wiki/Eminem",
    }
    pocetne = {
        po_imenu[ime.casefold()]: url
        for ime, url in predlozi.items()
        if ime.casefold() in po_imenu
    }
    print("Pocetni izvodjaci:", ", ".join(pocetne), flush=True)
    graf = napravi_graf(pocetne, imena, limit=15)
    assert graf["stranice"], "Nijedan clanak nije obidjen."
    assert graf["statistika"]["broj_veza"] > 0, "Nema veza u grafu."
    assert set(pocetne) <= graf["izvodjaci"].keys()
    assert set(graf["veze"]) == set(graf["stranice"])
    for izvor, ciljevi in graf["veze"].items():
        assert izvor not in ciljevi
        assert set(ciljevi) <= graf["stranice"].keys()

    putanja = "artifacts/graf_provera.json"
    sacuvaj_graf(graf, putanja)
    assert ucitaj_graf(putanja) == graf
    print("\nStatistika:")
    for naziv, vrednost in graf["statistika"].items():
        print(f"{naziv}: {vrednost}")
    print("\nGraf sacuvan i ucitan:", putanja)
    print("Sve provere crawlera su prosle.")


if __name__ == "__main__":
    main()
