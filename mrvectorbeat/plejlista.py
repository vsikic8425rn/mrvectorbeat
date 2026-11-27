from collections import Counter
from math import log10, sqrt

from .rang_lista import (
    izdvoji_najbolje_verzije,
    kljuc_porodice,
)


def _prosek_vektora(pesme, tokeni, norme):
    prosek = {}

    for track_id in pesme:
        norma = norme.get(track_id, 0.0)
        if norma <= 0:
            continue

        for termin, broj in Counter(tokeni[track_id]).items():
            tezina = (1 + log10(broj)) / norma
            prosek[termin] = prosek.get(termin, 0.0) + tezina

    if pesme:
        prosek = {
            termin: zbir / len(pesme)
            for termin, zbir in prosek.items()
        }

    return prosek


def napravi_plejlistu(
    indeks,
    model,
    tokeni,
    porodice,
    pozitivne,
    negativne,
    prikazane,
    limit=10,
    limit_termina=30,
):
    """
    Vraca:
    - pesme: listu (track_id, slicnost);
    - termini: reci profila i njihove tezine;
    - pretpostavljene: automatski izabrane pozitivne pesme.
    """
    pozitivne = set(pozitivne)
    negativne = set(negativne)
    prikazane = list(dict.fromkeys(prikazane))

    if pozitivne & negativne:
        raise ValueError("Pesma ne moze imati obe oznake.")

    norme = model["norme_pesama"]

    pozitivne = {
        track_id for track_id in pozitivne
        if norme.get(track_id, 0.0) > 0
    }
    negativne = {
        track_id for track_id in negativne
        if norme.get(track_id, 0.0) > 0
    }

    pretpostavljene = []

    # Ako nema pozitivnih oznaka, koristimo prve tri prikazane
    # pesme koje nisu iz porodica negativno oznacenih pesama.
    if not pozitivne:
        iskljucene = {
            kljuc_porodice(track_id, porodice)
            for track_id in negativne
        }
        vidjene = set()

        for track_id in prikazane:
            porodica = kljuc_porodice(track_id, porodice)

            if (
                porodica in iskljucene
                or porodica in vidjene
                or norme.get(track_id, 0.0) <= 0
            ):
                continue

            pretpostavljene.append(track_id)
            vidjene.add(porodica)

            if len(pretpostavljene) == 3:
                break

        pozitivne = set(pretpostavljene)

    prazan = {
        "pesme": [],
        "termini": [],
        "pretpostavljene": pretpostavljene,
    }

    if not pozitivne:
        return prazan

    pozitivan_profil = _prosek_vektora(
        sorted(pozitivne), tokeni, norme
    )
    negativan_profil = _prosek_vektora(
        sorted(negativne), tokeni, norme
    )

    profil = {}

    for termin, pozitivna_tezina in pozitivan_profil.items():
        tezina = (
            pozitivna_tezina
            - 0.5 * negativan_profil.get(termin, 0.0)
        )

        # Retke reci vise govore o ukusu od veoma cestih.
        tezina *= model["idf"].get(termin, 0.0)

        if tezina > 0:
            profil[termin] = tezina

    termini = sorted(
        profil.items(), key=lambda par: (-par[1], par[0])
    )[:limit_termina]

    if not termini:
        return prazan

    norma_profila = sqrt(sum(tezina ** 2 for _, tezina in termini))

    # Izbacujemo prikazane i oznacene pesme, zajedno sa verzijama.
    iskljucene_porodice = {
        kljuc_porodice(track_id, porodice)
        for track_id in set(prikazane) | pozitivne | negativne
    }

    proizvodi = {}

    for termin, tezina in termini:
        for track_id, pozicije in indeks.postings_za(termin):
            if kljuc_porodice(track_id, porodice) in iskljucene_porodice:
                continue

            doprinos = tezina * (1 + log10(len(pozicije)))
            proizvodi[track_id] = proizvodi.get(track_id, 0.0) + doprinos

    rezultati = [
        (
            track_id,
            proizvod / (norma_profila * norme[track_id]),
        )
        for track_id, proizvod in proizvodi.items()
        if norme.get(track_id, 0.0) > 0
    ]
    rezultati.sort(key=lambda par: (-par[1], par[0]))
    rezultati = izdvoji_najbolje_verzije(rezultati, porodice)

    return {
        "pesme": rezultati[:limit],
        "termini": termini,
        "pretpostavljene": pretpostavljene,
    }