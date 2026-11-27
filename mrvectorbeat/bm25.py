from math import log1p


def pripremi_bm25(indeks, tokeni_po_pesmi):
    duzine = {
        track_id: len(tokeni)
        for track_id, tokeni in tokeni_po_pesmi.items()
    }

    broj_pesama = len(duzine)
    prosecna_duzina = (
        sum(duzine.values()) / broj_pesama if broj_pesama else 0.0
    )

    idf = {}
    for termin, zapisi in indeks.postings.items():
        df = len(zapisi)
        if df:
            idf[termin] = log1p((broj_pesama - df + 0.5) / (df + 0.5))

    return {
        "duzine": duzine,
        "prosecna_duzina": prosecna_duzina,
        "idf": idf,
    }


def rangiraj_bm25(indeks, model, termini, k1, b):
    if not (k1 > 0 and 0 <= b <= 1):
        raise ValueError("BM25 zahteva k1 > 0 i 0 <= b <= 1.")

    prosecna_duzina = model["prosecna_duzina"]
    if not prosecna_duzina:
        return []

    ocene = {}

    for termin in dict.fromkeys(termini):
        idf = model["idf"].get(termin)
        if idf is None:
            continue

        for track_id, pozicije in indeks.postings_za(termin):
            tf = len(pozicije)
            duzina = model["duzine"][track_id]
            normalizacija = 1 - b + b * duzina / prosecna_duzina
            doprinos = idf * tf * (k1 + 1) / (tf + k1 * normalizacija)
            ocene[track_id] = ocene.get(track_id, 0.0) + doprinos

    return sorted(ocene.items(), key=lambda par: (-par[1], par[0]))