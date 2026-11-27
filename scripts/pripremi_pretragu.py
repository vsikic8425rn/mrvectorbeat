from mrvectorbeat import pipeline

pipeline.napravi_trie()
print("Trie sacuvan.")
pipeline.napravi_obrnuti_trie()
print("Obrnuti trie sacuvan.")

stablo = pipeline.ucitaj_trie()

print("\nPredlozi za 'co':")

for podatak in stablo.dopuni("co", k=5):
    print(podatak["ime"], podatak["ucestalost"])

obrnuto_stablo = pipeline.ucitaj_obrnuti_trie()

print("\nPredlozi za zavrsetak 'ing':")

for podatak in obrnuto_stablo.dopuni("ing"[::-1], k=5):
    print(podatak["ime"], podatak["ucestalost"])

pipeline.napravi_kgram()
print("K-gramski indeks sacuvan.")