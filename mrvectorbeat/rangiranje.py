from collections import Counter
from math import log10, sqrt


def izracunaj_idf(indeks, broj_pesama):
    return {
        termin: log10(broj_pesama / len(zapisi))
        for termin, zapisi in indeks.postings.items()
        if zapisi
    }


def pripremi_model(indeks, broj_pesama):
    idf = izracunaj_idf(indeks, broj_pesama)
    kvadrati_normi = {}

    for zapisi in indeks.postings.values():
        for track_id, pozicije in zapisi:
            tezina = 1 + log10(len(pozicije))
            kvadrati_normi[track_id] = (
                kvadrati_normi.get(track_id, 0.0) + tezina ** 2
            )

    norme_pesama = {
        track_id: sqrt(zbir)
        for track_id, zbir in kvadrati_normi.items()
    }

    return {"idf": idf, "norme_pesama": norme_pesama}


def rangiraj_tfidf(indeks, model, termini):
    ocene = {}
    idf = model["idf"]

    for termin in dict.fromkeys(termini):
        if termin not in idf:
            continue

        for track_id, pozicije in indeks.postings_za(termin):
            doprinos = len(pozicije) * idf[termin]
            ocene[track_id] = ocene.get(track_id, 0.0) + doprinos

    return sorted(ocene.items(), key=lambda par: (-par[1], par[0]))


def rangiraj_kosinus(indeks, model, termini):
    idf = model["idf"]
    norme_pesama = model["norme_pesama"]

    tezine_upita = {
        termin: (1 + log10(tf)) * idf[termin]
        for termin, tf in Counter(termini).items()
        if termin in idf
    }

    norma_upita = sqrt(sum(tezina ** 2 for tezina in tezine_upita.values()))
    ocene = {}

    for termin, tezina_upita in tezine_upita.items():
        for track_id, pozicije in indeks.postings_za(termin):
            tezina_pesme = 1 + log10(len(pozicije))
            doprinos = tezina_pesme * tezina_upita
            ocene[track_id] = ocene.get(track_id, 0.0) + doprinos

    if norma_upita > 0:
        for track_id in ocene:
            ocene[track_id] /= norme_pesama[track_id] * norma_upita

    return sorted(ocene.items(), key=lambda par: (-par[1], par[0]))