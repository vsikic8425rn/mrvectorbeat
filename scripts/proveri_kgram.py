from mrvectorbeat import pipeline
from mrvectorbeat.imena import pripremi_imena
from mrvectorbeat.kgram import (
    KGramIndeks,
    izdvoji_kgrame,
    kgrami_obrasca,
    presek_sortiranih,
    odgovara_obrascu
)

katalog = pipeline.ucitaj_katalog()
imena = pripremi_imena(katalog)

indeks = KGramIndeks(imena)

print("Trigrami za love:")
print(sorted(izdvoji_kgrame("love")))

print("\nBroj razlicitih trigrama:")
print(len(indeks.postings))

print("\nPrvih 10 imena koja sadrze 'lov':")
print(indeks.postings.get("lov", [])[:10])

for obrazac in ["be*t", "*ove*", "s*ing*"]:
    print(obrazac, "->", sorted(kgrami_obrasca(obrazac)))

print(
    presek_sortiranih(
        ["glove", "love", "lover"],
        ["glove", "love", "move"]
    )
)

obrazac = "s*ing*"
kandidati = indeks.kandidati_iz_trigrama(obrazac)

print("\nBroj kandidata:", len(kandidati))
print("Prvih 10 stvarnih pogodaka:")

pogoci = []

for ime in kandidati:
    if odgovara_obrascu(ime, obrazac):
        pogoci.append(ime)

print(pogoci[:10])

for obrazac in ["be*t", "*ove*", "s*ing*", "*ab*", "a*b", "**"]:
    print(f"\nObrazac: {obrazac}")

    for podatak in indeks.pretrazi(obrazac, k=5):
        print(podatak["ime"], podatak["ucestalost"])

for unos in ["coldply", "drak", "eminemm", "zzzzzzzzzzzz"]:
    predlog = indeks.ispravi(unos)

    if predlog is None:
        print(unos, "-> nema dovoljno slicnog imena")
    else:
        print(
            unos,
            "->",
            predlog["ime"],
            round(predlog["slicnost"], 3)
        )