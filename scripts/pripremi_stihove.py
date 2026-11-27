from mrvectorbeat import pipeline

indeks = pipeline.napravi_indeks()

print("Indeks sacuvan.")
print("Broj razlicitih termina:", len(indeks.postings))

ucitani_indeks = pipeline.ucitaj_indeks()
zapisi = ucitani_indeks.postings_za("love")

print("\nBroj pesama sa terminom 'love':", len(zapisi))

print("\nPrva tri zapisa:")

for track_id, pozicije in zapisi[:3]:
    print(track_id, "->", pozicije[:10])
    