from mrvectorbeat import pipeline
from mrvectorbeat.imena import pripremi_imena

katalog = pipeline.ucitaj_katalog()
imena = pripremi_imena(katalog)

print("Broj razlicitih imena:", len(imena))

najcesca = sorted(
    imena.values(),
    key=lambda podatak: podatak["ucestalost"],
    reverse=True
)

for podatak in najcesca[:10]:
    print(podatak)