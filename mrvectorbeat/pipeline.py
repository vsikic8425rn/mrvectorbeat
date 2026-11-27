from pathlib import Path
import pandas as pd
import json
import pickle

from .katalog import pripremi_katalog
from .tekst import preprocesiraj
from .imena import pripremi_imena
from .trie import Trie
from .kgram import KGramIndeks
from .indeks import PozicioniIndeks

# mrvectorbeat/pipeline.py
#
# SABLON. Ovde su samo IMENA funkcija i opis sta svaka treba da radi -
# tela su prazna (pass), pa se svaka funkcija moze pozvati bez greske,
# ali jos nista ne radi.
#
# VAZNO: ovo NISU fiksne funkcije. Imena, parametri i ono sto funkcija
# vraca su samo PREDLOG - slobodno ih menjajte, dodajte nove ili
# izbacite one koje vam ne trebaju, kako vam odgovara.
#
# Ideja ovog fajla: za svaki model postoji par funkcija
#   napravi_X() - gradi model JEDNOM i cuva ga u artifacts/
#                 (poziva je scripts/pripremi.py)
#   ucitaj_X()  - cita vec sacuvan model iz artifacts/
#                 (poziva je app.py)
# Tako aplikacija nikad ne gradi nista iznova pri svakom kliku.

# OVDE IDU importi vasih modula, npr.:
#   from mrvectorbeat import tekst, trie, indeks, ...


# Kolone koje zadrzavamo u katalogu. Sve ostalo iz CSV-a nam ne treba.
# Kartice u prikaz.py ocekuju bar: track_name, track_artist, godina,
# playlist_genre, tempo.
KOLONE = [
    "track_id",           # jedinstveni ID pesme, kljuc za sve kasnije
    "track_name",
    "track_artist",
    "lyrics",
    "track_album_name",
    "godina",             # ovu kolonu pravimo mi
    "playlist_genre",
    "playlist_subgenre",
    "track_popularity",
    "duration_ms",
    "danceability",
    "energy",
    "loudness",
    "speechiness",
    "acousticness",
    "instrumentalness",
    "liveness",
    "valence",
    "tempo",
    "porodica",           # ovu kolonu pravimo mi - isti kljuc za razlicite
                          # verzije iste pesme
]


def napravi_katalog():
    katalog = pripremi_katalog("data/spotify_songs.csv")

    Path("artifacts").mkdir(exist_ok=True)

    katalog.to_parquet("artifacts/katalog.parquet", index=False)

    return katalog


def ucitaj_katalog():
    return pd.read_parquet("artifacts/katalog.parquet")


def napravi_tokene():
    katalog = ucitaj_katalog()
    tokeni_po_pesmi = {}

    for track_id, stihovi in zip(katalog["track_id"], katalog["lyrics"]):
        tokeni_po_pesmi[track_id] = preprocesiraj(stihovi)

    Path("artifacts").mkdir(exist_ok=True)

    with open("artifacts/tokeni.json", "w", encoding="utf-8") as fajl:
        json.dump(tokeni_po_pesmi, fajl, ensure_ascii=False)

    return tokeni_po_pesmi


def ucitaj_tokene():
    with open("artifacts/tokeni.json", "r", encoding="utf-8") as fajl:
        return json.load(fajl)


def napravi_trie():
    katalog = ucitaj_katalog()
    imena = pripremi_imena(katalog)

    stablo = Trie()

    for ime, podaci in imena.items():
        stablo.dodaj(ime, podaci)

    Path("artifacts").mkdir(exist_ok=True)

    with open("artifacts/trie.pkl", "wb") as fajl:
        pickle.dump(stablo, fajl)

    return stablo


def ucitaj_trie():
    with open("artifacts/trie.pkl", "rb") as fajl:
        return pickle.load(fajl)

def napravi_obrnuti_trie():
    katalog = ucitaj_katalog()
    imena = pripremi_imena(katalog)

    stablo = Trie()

    for ime, podaci in imena.items():
        stablo.dodaj(ime[::-1], podaci)

    Path("artifacts").mkdir(exist_ok=True)

    with open("artifacts/obrnuti_trie.pkl", "wb") as fajl:
        pickle.dump(stablo, fajl)

    return stablo


def ucitaj_obrnuti_trie():
    with open("artifacts/obrnuti_trie.pkl", "rb") as fajl:
        return pickle.load(fajl)

def ucitaj_porodice():
    """Vraca recnik track_id -> porodica."""
    pass


def ucitaj_popularnost():
    """Vraca recnik ime (pesma ili izvodjac) -> popularnost."""
    pass

def napravi_kgram():
    katalog = ucitaj_katalog()
    imena = pripremi_imena(katalog)

    indeks = KGramIndeks(imena)

    Path("artifacts").mkdir(exist_ok=True)

    with open("artifacts/kgram.pkl", "wb") as fajl:
        pickle.dump(indeks, fajl)

    return indeks


def ucitaj_kgram():
    with open("artifacts/kgram.pkl", "rb") as fajl:
        return pickle.load(fajl)


def napravi_indeks():
    tokeni_po_pesmi = ucitaj_tokene()

    indeks = PozicioniIndeks(tokeni_po_pesmi)

    Path("artifacts").mkdir(exist_ok=True)

    with open("artifacts/indeks.pkl", "wb") as fajl:
        pickle.dump(indeks, fajl)

    return indeks


def ucitaj_indeks():
   with open("artifacts/indeks.pkl", "rb") as fajl:
       return pickle.load(fajl)


def napravi_tfidf():
    import json
    from pathlib import Path

    from .rangiranje import pripremi_model

    indeks = ucitaj_indeks()
    broj_pesama = len(ucitaj_tokene())
    model = pripremi_model(indeks, broj_pesama)

    putanja = Path("artifacts/tfidf.json")
    putanja.parent.mkdir(parents=True, exist_ok=True)

    with putanja.open("w", encoding="utf-8") as fajl:
        json.dump(model, fajl, ensure_ascii=False)

    return model


def ucitaj_tfidf():
    import json
    from pathlib import Path

    with Path("artifacts/tfidf.json").open("r", encoding="utf-8") as fajl:
        return json.load(fajl)


def napravi_bm25():
    from .bm25 import pripremi_bm25

    indeks = ucitaj_indeks()
    tokeni = ucitaj_tokene()
    model = pripremi_bm25(indeks, tokeni)

    Path("artifacts").mkdir(exist_ok=True)
    with open("artifacts/bm25.json", "w", encoding="utf-8") as fajl:
        json.dump(model, fajl, ensure_ascii=False)

    return model


def ucitaj_bm25():
    with open("artifacts/bm25.json", "r", encoding="utf-8") as fajl:
        return json.load(fajl)


def ucitaj_qrels(skup=None):
    """Cita test upite iz data/qrels.csv.

    skup - "poznata_stavka", "tema", ili None za oba.
    Vraca: tabelu (skup, upit, track_id, ocena, tipfeler)."""
    pass


def napravi_evaluaciju():
    from .evaluacija import pripremi_evaluaciju, sacuvaj_evaluaciju
    from .qrels import ucitaj_qrels as ucitaj_qrels_csv

    indeks = ucitaj_indeks()
    tfidf = ucitaj_tfidf()
    bm25 = ucitaj_bm25()
    katalog = ucitaj_katalog()
    porodice = katalog.set_index("track_id")["porodica"].to_dict()

    rezultat = pripremi_evaluaciju(
        indeks, tfidf, bm25, porodice, ucitaj_qrels_csv()
    )
    sacuvaj_evaluaciju(rezultat)
    return rezultat


def ucitaj_evaluaciju():
    from .evaluacija import ucitaj_evaluaciju as procitaj_artefakt

    return procitaj_artefakt()


def napravi_jezicki(mu=1000.0):
    from math import isfinite

    from .jezicki import pripremi_jezicki

    if not isfinite(mu) or mu <= 0:
        raise ValueError("Parametar mu mora biti pozitivan i konacan.")

    model = pripremi_jezicki(ucitaj_tokene())
    model["mu"] = float(mu)

    Path("artifacts").mkdir(exist_ok=True)

    with open("artifacts/jezicki.json", "w", encoding="utf-8") as fajl:
        json.dump(model, fajl, ensure_ascii=False)

    return model


def ucitaj_jezicki():
    with open("artifacts/jezicki.json", "r", encoding="utf-8") as fajl:
        return json.load(fajl)


def napravi_graf(limit=150):
    from .wiki_crawler import napravi_graf as obidji_stranice
    from .wiki_crawler import sacuvaj_graf
    from .wiki_pocetne import izaberi_pocetne

    katalog = ucitaj_katalog()
    pocetne, imena = izaberi_pocetne(katalog)

    print("Pocetni izvodjaci:", ", ".join(pocetne), flush=True)

    graf = obidji_stranice(
        pocetne,
        imena,
        limit=limit,
    )

    if not graf["stranice"]:
        raise RuntimeError("Nijedan clanak nije uspesno obidjen.")

    sacuvaj_graf(graf)
    print("Graf sacuvan: artifacts/graf.json", flush=True)
    return graf


def ucitaj_graf():
    from .wiki_crawler import ucitaj_graf as procitaj_graf

    return procitaj_graf()


def napravi_rangove(faktor=0.85):
    from .pagerank import izracunaj_pagerank, rangiraj_izvodjace
    from .slicni_izvodjaci import pripremi_slicnost

    graf = ucitaj_graf()
    pagerank = izracunaj_pagerank(graf, faktor=faktor)

    model = {
        "pagerank": pagerank,
        "slicnost": pripremi_slicnost(graf),
        "poredak_izvodjaca": rangiraj_izvodjace(graf, pagerank),
    }

    Path("artifacts").mkdir(exist_ok=True)

    with open("artifacts/rangovi.json", "w", encoding="utf-8") as fajl:
        json.dump(model, fajl, ensure_ascii=False)

    print("Rangovi i slicnost sacuvani: artifacts/rangovi.json", flush=True)
    return model


def ucitaj_rangove():
    with open("artifacts/rangovi.json", "r", encoding="utf-8") as fajl:
        return json.load(fajl)


def napravi_kdrvo():
    """Gradi k-d stablo nad audio-osobinama kataloga i snima ga u
    artifacts/."""
    pass


def ucitaj_kdrvo():
    """Cita gotovo k-d stablo iz artifacts/."""
    pass


def napravi_semantiku():
    """Gradi semanticki model nad katalogom i snima ga u artifacts/."""
    pass


def ucitaj_semantiku():
    """Cita gotov semanticki model iz artifacts/."""
    pass


def napravi_rag_korpus():
    """Gradi korpus za AI DJ Bot-a i snima ga u artifacts/."""
    pass


def ucitaj_rag_korpus():
    """Cita gotov RAG korpus iz artifacts/."""
    pass


def napravi_hibrid_evaluaciju():
    """Racuna metrike hibridne pretrage nad qrels i snima tabelu u
    artifacts/."""
    pass


def ucitaj_hibrid_evaluaciju():
    """Cita gotovu tabelu metrika hibridne pretrage iz artifacts/."""
    pass


def napravi_autoplay():
    """Gradi Autoplay nad data/music4all_istorija.csv i snima ga u
    artifacts/."""
    pass


def ucitaj_autoplay():
    """Cita gotov Autoplay iz artifacts/."""
    pass
