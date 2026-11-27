import csv

from .rang_lista import kljuc_porodice


def ucitaj_qrels(putanja="data/qrels.csv"):
    upiti = {}
    trazene_kolone = {"skup", "upit", "track_id", "ocena", "tipfeler"}

    with open(putanja, encoding="utf-8-sig", newline="") as fajl:
        citac = csv.DictReader(fajl)

        nedostaju = trazene_kolone - set(citac.fieldnames or [])
        if nedostaju:
            raise ValueError(f"U qrels fajlu nedostaju kolone: {sorted(nedostaju)}")

        for red in citac:
            skup = red["skup"].strip()
            upit = red["upit"].strip()
            tipfeler = int(red["tipfeler"])
            track_id = red["track_id"].strip()
            ocena = int(red["ocena"])

            kljuc_upita = (skup, upit, tipfeler)
            ocene = upiti.setdefault(kljuc_upita, {})
            ocene[track_id] = max(ocene.get(track_id, 0), ocena)

    return upiti


def ocene_po_porodici(ocene_po_pesmi, porodice):
    ocene = {}

    for track_id, ocena in ocene_po_pesmi.items():
        kljuc = kljuc_porodice(track_id, porodice)
        ocene[kljuc] = max(ocene.get(kljuc, 0), ocena)

    return ocene