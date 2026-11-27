import re
from collections import Counter
from functools import lru_cache

from nltk.corpus import wordnet

from .tekst import preprocesiraj


@lru_cache(maxsize=4096)
def _sinonimi(rec):
    kandidati = []
    vidjeni = set()

    # Ogranicavamo broj znacenja da upit ne ode predaleko od teme.
    for znacenje in wordnet.synsets(rec)[:3]:
        leme = sorted(
            znacenje.lemmas(),
            key=lambda lema: (-lema.count(), lema.name()),
        )

        for lema in leme:
            naziv = lema.name().lower()

            # Za sada koristimo samo sinonime koji su jedna rec.
            if "_" in naziv or not naziv.isalpha():
                continue

            if naziv != rec and naziv not in vidjeni:
                kandidati.append(naziv)
                vidjeni.add(naziv)

    return tuple(kandidati)


def prosiri_upit(
    upit,
    vokabular,
    tezina=0.3,
    limit_po_reci=2,
    limit_ukupno=8,
):
    """
    Vraca:
    - recnik obradjeni_termin -> tezina;
    - listu dodatih reci u citljivom obliku.
    """
    if not 0 < tezina < 1:
        raise ValueError("Tezina sinonima mora biti izmedju 0 i 1.")

    tezine = dict(Counter(preprocesiraj(upit)))
    dodate_reci = []

    originalne_reci = dict.fromkeys(
        re.findall(r"[a-z]+(?:'[a-z]+)?", upit.lower())
    )

    for rec in originalne_reci:
        if len(dodate_reci) >= limit_ukupno:
            break

        # Stop reci ne prosirujemo sinonimima.
        if not preprocesiraj(rec):
            continue

        broj_dodatih = 0

        for sinonim in _sinonimi(rec):
            if (
                broj_dodatih >= limit_po_reci
                or len(dodate_reci) >= limit_ukupno
            ):
                break

            tokeni = preprocesiraj(sinonim)
            if len(tokeni) != 1:
                continue

            termin = tokeni[0]

            # Dodajemo samo termine koji postoje u katalogu.
            # Ne povecavamo tezinu ako je termin vec dodat.
            if termin not in vokabular or termin in tezine:
                continue

            tezine[termin] = tezina
            dodate_reci.append(sinonim)
            broj_dodatih += 1

    return tezine, dodate_reci