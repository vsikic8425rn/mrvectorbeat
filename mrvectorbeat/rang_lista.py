from .bm25 import rangiraj_bm25
from .rangiranje import rangiraj_kosinus, rangiraj_tfidf


LIMIT_STIHOVI = 20


def kljuc_porodice(track_id, porodice):
    porodica = porodice.get(track_id)

    if isinstance(porodica, str) and porodica.strip():
        return ("porodica", porodica)

    return ("pesma", track_id)


def izdvoji_najbolje_verzije(rezultati, porodice):
    vidjene = set()
    izdvojeni = []

    for track_id, skor in rezultati:
        kljuc = kljuc_porodice(track_id, porodice)

        if kljuc not in vidjene:
            vidjene.add(kljuc)
            izdvojeni.append((track_id, skor))

    return izdvojeni


def rangiraj_za_prikaz(indeks, model, termini, porodice, metoda, *, k1=None, b=None):
    if metoda == "tfidf":
        rezultati = rangiraj_tfidf(indeks, model, termini)
    elif metoda == "kosinus":
        rezultati = rangiraj_kosinus(indeks, model, termini)
    elif metoda == "bm25":
        if k1 is None or b is None:
            raise ValueError("Za BM25 moras proslediti k1 i b.")
        rezultati = rangiraj_bm25(indeks, model, termini, k1=k1, b=b)
    else:
        raise ValueError(f"Nepoznata metoda rangiranja: {metoda}")

    return izdvoji_najbolje_verzije(rezultati, porodice)[:LIMIT_STIHOVI]