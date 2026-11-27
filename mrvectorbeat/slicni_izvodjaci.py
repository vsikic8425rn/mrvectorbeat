from collections import defaultdict


def pripremi_slicnost(graf):
    imena_po_url = defaultdict(list)

    for ime, url in graf["izvodjaci"].items():
        if url not in graf["stranice"]:
            raise ValueError("Izvodjac upucuje na nepoznatu stranicu.")

        imena_po_url[url].append(ime)

    stranice_izvodjaca = set(imena_po_url)
    ulazne = {url: [] for url in imena_po_url}
    veze_ka_izvodjacima = {}
    tezine = {}

    for izvor in sorted(graf["stranice"]):
        ciljevi = sorted(
            set(graf["veze"].get(izvor, [])) & stranice_izvodjaca
        )

        # Za povezivanje para potrebna su bar dva izvodjaca.
        if len(ciljevi) < 2:
            continue

        veze_ka_izvodjacima[izvor] = ciljevi
        tezine[izvor] = 1 / len(ciljevi)

        for cilj in ciljevi:
            ulazne[cilj].append(izvor)

    return {
        "izvodjaci": dict(graf["izvodjaci"]),
        "imena_po_url": {
            url: sorted(imena)
            for url, imena in imena_po_url.items()
        },
        "ulazne": ulazne,
        "veze_ka_izvodjacima": veze_ka_izvodjacima,
        "tezine_stranica": tezine,
    }


def slicni_izvodjaci(model, ime, limit=10):
    if not isinstance(limit, int) or limit < 1:
        raise ValueError("Limit mora biti pozitivan ceo broj.")

    if ime not in model["izvodjaci"]:
        raise ValueError("Izvodjac nije u prikupljenom grafu.")

    izabrani_url = model["izvodjaci"][ime]
    ocene = {}
    zajednicke = defaultdict(list)

    for izvor in model["ulazne"][izabrani_url]:
        tezina = model["tezine_stranica"][izvor]

        for drugi_url in model["veze_ka_izvodjacima"][izvor]:
            if drugi_url == izabrani_url:
                continue

            ocene[drugi_url] = ocene.get(drugi_url, 0.0) + tezina
            zajednicke[drugi_url].append(izvor)

    rezultati = []

    for url, ocena in ocene.items():
        stranice = sorted(
            zajednicke[url],
            key=lambda izvor: (-model["tezine_stranica"][izvor], izvor),
        )

        rezultati.append({
            "izvodjac": model["imena_po_url"][url][0],
            "url": url,
            "slicnost": ocena,
            "broj_zajednickih": len(stranice),
            "zajednicke_stranice": stranice,
        })

    rezultati.sort(
        key=lambda red: (-red["slicnost"], red["izvodjac"], red["url"])
    )

    return rezultati[:limit]