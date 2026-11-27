from mrvectorbeat.trie import Trie
from mrvectorbeat.kgram import KGramIndeks
from mrvectorbeat.pretraga_imena import (
    pretrazi_pocetak,
    pretrazi_zavrsetak
)

primeri = {
    "car": 3,
    "cat": 5,
    "cart": 10,
    "carcar": 1,
    "spring": 6,
    "sting": 4,
    "singing": 2,
    "coldplay": 9
}

imena = {}

for ime, ucestalost in primeri.items():
    imena[ime] = {
        "ime": "Coldplay" if ime == "coldplay" else ime,
        "ucestalost": ucestalost,
        "tipovi": ["Pesma"]
    }

stablo = Trie()
obrnuto_stablo = Trie()

for ime, podaci in imena.items():
    stablo.dodaj(ime, podaci)
    obrnuto_stablo.dodaj(ime[::-1], podaci)

indeks = KGramIndeks(imena)


def nazivi(predlozi):
    return [podatak["ime"] for podatak in predlozi]


# Dopuna: ucestalost, velika slova i nepostojeci prefiks.
assert nazivi(stablo.dopuni("ca", k=2)) == ["cart", "cat"]
assert nazivi(stablo.dopuni("COLD")) == ["Coldplay"]
assert stablo.dopuni("nepostoji") == []
assert stablo.dopuni("ca", k=0) == []

# Jednostavni obrasci koriste odgovarajuca stabla.
assert nazivi(
    pretrazi_pocetak(stablo, "ca*", k=2)
) == ["cart", "cat"]

assert nazivi(
    pretrazi_zavrsetak(obrnuto_stablo, "*ing")
) == ["spring", "sting", "singing"]

# Slozeniji i kratki obrasci.
assert nazivi(
    indeks.pretrazi("s*ing*")
) == ["spring", "sting", "singing"]

assert nazivi(
    indeks.pretrazi("*ar*")
) == ["cart", "car", "carcar"]

# Fiksni delovi ne smeju da se preklapaju.
assert nazivi(
    indeks.pretrazi("car*ar")
) == ["carcar"]

# Ispravka i granica praga.
predlog = indeks.ispravi("coldply", prag=0.3)
assert predlog is not None
assert predlog["ime"] == "Coldplay"

assert indeks.ispravi("coldply", prag=0.5) is None
assert indeks.ispravi("zzzzzzzz") is None

print("Sve provere druge nedelje su prosle.")