def normalizuj_ime(ime):
    return " ".join(ime.lower().split())

def dodaj_ime(imena, ime, tip):
    kljuc = normalizuj_ime(ime)

    if not kljuc:
        return

    if kljuc not in imena:
        imena[kljuc] = {
            "ime": ime,
            "ucestalost": 0,
            "tipovi": []
        }

    imena[kljuc]["ucestalost"] += 1

    if tip not in imena[kljuc]["tipovi"]:
        imena[kljuc]["tipovi"].append(tip)

def pripremi_imena(katalog):
    imena = {}

    for ime in katalog["track_name"].dropna():
        dodaj_ime(imena, ime, "Pesma")

    for ime in katalog["track_artist"].dropna():
        dodaj_ime(imena, ime, "Izvodjac")

    return imena