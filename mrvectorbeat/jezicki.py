from collections import Counter
from collections.abc import Mapping
from math import isfinite, log, log1p


def pripremi_jezicki(tokeni_po_pesmi):
    duzine = {}
    frekvencije_kolekcije = Counter()

    for track_id, tokeni in tokeni_po_pesmi.items():
        duzine[track_id] = len(tokeni)
        frekvencije_kolekcije.update(tokeni)

    return {
        "duzine": duzine,
        "frekvencije_kolekcije": dict(frekvencije_kolekcije),
        "ukupno_tokena": sum(duzine.values()),
    }


def rangiraj_jezicki(indeks, model, termini, mu=1000.0):
    """
    Vraca parove (track_id, skor), od najveceg skora.

    termini moze biti:
    - lista tokena;
    - recnik termin -> tezina, za kasnije prosirenje upita.

    Reci kojih nema u celom katalogu preskacu se.
    Ako nijedna rec nije poznata, vraca se prazna lista.
    """
    if not isfinite(mu) or mu <= 0:
        raise ValueError("Parametar mu mora biti pozitivan i konacan.")

    if isinstance(termini, Mapping):
        tezine = dict(termini)
    else:
        tezine = dict(Counter(termini))

    if any(not isfinite(t) or t < 0 for t in tezine.values()):
        raise ValueError("Tezine moraju biti nenegativne i konacne.")

    ukupno = model["ukupno_tokena"]
    if ukupno == 0:
        return []

    frekvencije = model["frekvencije_kolekcije"]

    tezine = {
        termin: tezina
        for termin, tezina in tezine.items()
        if tezina > 0 and frekvencije.get(termin, 0) > 0
    }

    if not tezine:
        return []

    verovatnoce = {
        termin: frekvencije[termin] / ukupno
        for termin in tezine
    }

    zbir_tezina = sum(tezine.values())
    osnovni_skor = sum(
        tezine[termin] * log(verovatnoce[termin])
        for termin in tezine
    )

    # Pocetna ocena pretpostavlja da pesma nema reci upita.
    # Ublazavanje omogucava da i tada dobije konacnu ocenu.
    ocene = {
        track_id: (
            osnovni_skor
            + zbir_tezina * (log(mu) - log(duzina + mu))
        )
        for track_id, duzina in model["duzine"].items()
    }

    # Preko indeksa dodajemo doprinos stvarnih pojavljivanja.
    for termin, tezina in tezine.items():
        pozadinska_frekvencija = mu * verovatnoce[termin]

        for track_id, pozicije in indeks.postings_za(termin):
            ocene[track_id] += tezina * log1p(
                len(pozicije) / pozadinska_frekvencija
            )

    return sorted(ocene.items(), key=lambda par: (-par[1], par[0]))