from mrvectorbeat.trie import Trie
from mrvectorbeat.imena import normalizuj_ime

stablo = Trie()

primeri = {
    "car": 3,
    "cat": 5,
    "cart": 10
}

for ime, ucestalost in primeri.items():
    stablo.dodaj(
        ime,
        {
            "ime": ime,
            "ucestalost": ucestalost,
            "tipovi": ["Pesma"]
        }
    )

for prefiks in ["ca", "car", "cap", ""]:
    cvor = stablo.pronadji_cvor(prefiks)

    print(f"\nPrefiks: {prefiks!r}")

    if cvor is None:
        print("Prefiks ne postoji.")
    else:
        print("Podaci:", cvor.podaci)
        print("Sledeci znakovi:", list(cvor.deca.keys()))
        print("Najveca ucestalost", cvor.max_ucestalost)

    print("\nNajbolja dva predloga za 'ca':")

    for podatak in stablo.dopuni("ca", k=2):
        print(podatak["ime"], podatak["ucestalost"])

obrnuto_stablo = Trie()

primeri_obrnuto = {
    "Sing": 3,
    "Spring": 8,
    "Song": 10,
    "Sting": 5
}

for ime, ucestalost in primeri_obrnuto.items():
    kljuc = normalizuj_ime(ime)
    obrnuti_kljuc = kljuc[::-1]

    obrnuto_stablo.dodaj(
        obrnuti_kljuc,
        {
            "ime": ime,
            "ucestalost": ucestalost,
            "tipovi": ["Pesma"]
        }
    )

zavrsetak = normalizuj_ime("ing")

print("\nImena koja se zavrsavaju sa 'ing':")

for podatak in obrnuto_stablo.dopuni(zavrsetak[::-1], k=5):
    print(podatak["ime"], podatak["ucestalost"])

