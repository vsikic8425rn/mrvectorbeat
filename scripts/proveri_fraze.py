from mrvectorbeat.operacije import presek_pozicija, bliski_parovi

love = [0, 3, 7]
night = [1, 5, 8]
rain = [2, 4, 6]

pocetci = presek_pozicija(love, night, pomeraj=1)

print("Pocetci fraze love night:")
print(pocetci)

pocetci = presek_pozicija(pocetci, rain, pomeraj=2)

print("Pocetci fraze love night rain:")
print(pocetci)

from mrvectorbeat.indeks import PozicioniIndeks
from mrvectorbeat.pretraga_stihova import pretrazi_frazno

tokeni = {
    "pesma_1": ["love", "night", "rain", "love", "night"],
    "pesma_2": ["night", "love"],
    "pesma_3": ["love", "rain", "night"]
}

indeks = PozicioniIndeks(tokeni)

for upit in [
    "love night",
    "love night rain",
    "night love",
    "the and"
]:
    print(upit, "->", pretrazi_frazno(indeks, upit))

print(bliski_parovi([2], [0], prag=2))  # []
print(bliski_parovi([2], [0], prag=3))  # [(2, 0)]

print(bliski_parovi([2, 6], [0, 3, 5, 8], prag=3)) # [(2, 0), (2, 3), (6, 5), (6, 8)]

from mrvectorbeat.pretraga_stihova import napravi_isecak

print(napravi_isecak("I love the night.", 0, 1, kontekst=0))
# … love the night.