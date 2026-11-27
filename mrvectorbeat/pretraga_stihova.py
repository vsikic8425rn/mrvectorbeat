import re

from .tekst import preprocesiraj
from bisect import bisect_left

def pretrazi_bulovo(indeks, upit, operator="AND"):
    termini = preprocesiraj(upit)

    return indeks.bulova(termini, operator)

def pretrazi_frazno(indeks, upit):
    termini = preprocesiraj(upit)

    return indeks.frazna(termini)

def pretrazi_po_blizini(indeks, upit, prag):
    termini = preprocesiraj(upit)

    if len(termini) != 2:
        return []

    return indeks.blizina(termini[0], termini[1], prag)

def napravi_isecak(stihovi, pocetak, kraj, kontekst=5):
    opsezi = []

    for poklapanje in re.finditer(r"\S+", stihovi):
        deo = poklapanje.group()
        tokeni = preprocesiraj(deo)

        for _ in tokeni:
            opsezi.append(poklapanje.span())

    if not 0 <= pocetak <= kraj < len(opsezi):
        return ""

    levo = max(0, pocetak - kontekst)
    desno = min(len(opsezi) - 1, kraj + kontekst)

    od_znaka = opsezi[levo][0]
    do_znaka = opsezi[desno][1]

    isecak = stihovi[od_znaka:do_znaka]

    if od_znaka > 0:
        isecak = "… " + isecak

    if do_znaka < len(stihovi):
        isecak += " …"

    return isecak

def prva_pozicija_pogotka(indeks, track_id, termini):
    prva = None

    for termin in termini:
        zapisi = indeks.postings_za(termin)

        i = bisect_left(
            zapisi, track_id, key=lambda zapis: zapis[0]
        )

        if i < len(zapisi) and zapisi[i][0] == track_id:
            pozicija = zapisi[i][1][0]

            if prva is None or pozicija < prva:
                prva = pozicija

    return prva