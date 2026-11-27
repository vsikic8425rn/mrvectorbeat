from .imena import normalizuj_ime


def pretrazi_pocetak(stablo, obrazac, k=5):
    obrazac = normalizuj_ime(obrazac)

    if obrazac.count("*") != 1 or not obrazac.endswith("*"):
        raise ValueError(
            "Obicno stablo podrzava oblik lov*. "
            "Za *ing koristi obrnuto stablo, "
            "a za slozenije obrasce k-gramski indeks."
        )

    prefiks = obrazac[:-1]

    return stablo.dopuni(prefiks, k=k)


def pretrazi_zavrsetak(obrnuto_stablo, obrazac, k=5):
    obrazac = normalizuj_ime(obrazac)

    if obrazac.count("*") != 1 or not obrazac.startswith("*"):
        raise ValueError(
            "Obrnuto stablo podrzava oblik *ing. "
            "Za lov* koristi obicno stablo, "
            "a za slozenije obrasce k-gramski indeks."
        )

    zavrsetak = obrazac[1:]

    return obrnuto_stablo.dopuni(zavrsetak[::-1], k=k)