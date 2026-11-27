from math import isfinite


def izracunaj_pagerank(
    graf,
    faktor=0.85,
    tolerancija=1e-10,
    max_iteracija=1000,
):
    if not isfinite(faktor) or not 0 <= faktor < 1:
        raise ValueError("Faktor mora biti izmedju 0 i 1, bez 1.")

    if not isfinite(tolerancija) or tolerancija <= 0:
        raise ValueError("Tolerancija mora biti pozitivna i konacna.")

    if not isinstance(max_iteracija, int) or max_iteracija < 1:
        raise ValueError("Broj iteracija mora biti pozitivan ceo broj.")

    stranice = sorted(graf["stranice"])
    skup_stranica = set(stranice)
    broj = len(stranice)

    if broj == 0:
        return {
            "rangovi": {},
            "ulazni": {},
            "faktor": faktor,
            "iteracije": 0,
            "greska": 0.0,
        }

    veze = {}
    ulazni = dict.fromkeys(stranice, 0)

    for izvor in stranice:
        ciljevi = sorted(set(graf["veze"].get(izvor, [])))

        if not set(ciljevi) <= skup_stranica:
            raise ValueError("Graf sadrzi vezu ka nepoznatoj stranici.")

        veze[izvor] = ciljevi

        for cilj in ciljevi:
            ulazni[cilj] += 1

    rangovi = dict.fromkeys(stranice, 1 / broj)

    for iteracija in range(1, max_iteracija + 1):
        # Stranice bez izlaznih veza svoj rang dele svim stranicama.
        masa_bez_izlaza = sum(
            rangovi[url]
            for url in stranice
            if not veze[url]
        )

        osnovni = (
            (1 - faktor) / broj
            + faktor * masa_bez_izlaza / broj
        )

        novi = dict.fromkeys(stranice, osnovni)

        for izvor, ciljevi in veze.items():
            if not ciljevi:
                continue

            doprinos = faktor * rangovi[izvor] / len(ciljevi)

            for cilj in ciljevi:
                novi[cilj] += doprinos

        greska = sum(
            abs(novi[url] - rangovi[url])
            for url in stranice
        )
        rangovi = novi

        if greska < tolerancija:
            return {
                "rangovi": rangovi,
                "ulazni": ulazni,
                "faktor": faktor,
                "iteracije": iteracija,
                "greska": greska,
            }

    raise RuntimeError(
        "PageRank nije dostigao trazenu toleranciju. "
        "Povecaj max_iteracija."
    )


def rangiraj_izvodjace(graf, model):
    rezultati = []

    for ime, url in graf["izvodjaci"].items():
        rezultati.append({
            "izvodjac": ime,
            "url": url,
            "pagerank": model["rangovi"][url],
            "broj_ulaznih": model["ulazni"][url],
        })

    return sorted(
        rezultati,
        key=lambda red: (-red["pagerank"], red["izvodjac"]),
    )