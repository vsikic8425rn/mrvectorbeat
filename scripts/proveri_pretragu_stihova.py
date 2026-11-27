from mrvectorbeat import pipeline
from mrvectorbeat.pretraga_stihova import pretrazi_bulovo

indeks = pipeline.ucitaj_indeks()
katalog = pipeline.ucitaj_katalog()

katalog_po_id = katalog.set_index("track_id")

upit = "love rain"

for operator in ["AND", "OR", "RAZLIKA"]:
    rezultati = pretrazi_bulovo(indeks, upit, operator)

    print(f"\nOperator: {operator}")
    print("Broj rezultata:", len(rezultati))

    for track_id in rezultati[:3]:
        pesma = katalog_po_id.loc[track_id]

        print(
            pesma["track_name"],
            "-",
            pesma["track_artist"]
        )

print("\nUpit sastavljen samo od stop-reci:")
print(pretrazi_bulovo(indeks, "the and of", "AND"))