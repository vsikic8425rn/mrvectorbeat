from mrvectorbeat import pipeline
from mrvectorbeat.pretraga_imena import (
    pretrazi_pocetak,
    pretrazi_zavrsetak
)

stablo = pipeline.ucitaj_trie()
obrnuto_stablo = pipeline.ucitaj_obrnuti_trie()

print("Rezultati za lov*:")

for podatak in pretrazi_pocetak(stablo, "lov*"):
    print(podatak["ime"], podatak["ucestalost"])

print("\nRezultati za *ing:")

for podatak in pretrazi_zavrsetak(obrnuto_stablo, "*ing"):
    print(podatak["ime"], podatak["ucestalost"])

print("\nProvera nepodrzanog obrasca:")

try:
    pretrazi_pocetak(stablo, "*ove*")
except ValueError as greska:
    print(greska)