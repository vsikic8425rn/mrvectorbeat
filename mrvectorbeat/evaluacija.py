import json
from pathlib import Path
from statistics import mean

from .metrike import (
    ndcg_at_5,
    preciznost_at_5,
    prosecna_preciznost,
    reciprocni_rang,
)
from .qrels import ocene_po_porodici
from .rang_lista import kljuc_porodice, rangiraj_za_prikaz
from .tekst import preprocesiraj


K1_VREDNOSTI = (0.4, 0.8, 1.2, 1.6, 2.0)
B_VREDNOSTI = (0.0, 0.25, 0.5, 0.75, 1.0)


def _kljuc_evi_rang_liste(rang_lista, porodice):
    return [
        kljuc_porodice(track_id, porodice)
        for track_id, _ in rang_lista
    ]


def mere_za_upit(rang_lista, ocene, porodice, skup):
    kljucevi = _kljuc_evi_rang_liste(rang_lista, porodice)
    prag = 2 if skup == "poznata_stavka" else 1

    return {
        "P@5": preciznost_at_5(kljucevi, ocene, prag),
        "RR": reciprocni_rang(kljucevi, ocene, prag),
        "AP": prosecna_preciznost(kljucevi, ocene, prag),
        "nDCG@5": ndcg_at_5(kljucevi, ocene, prag),
    }


def _izmeri_parametre(indeks, bm25, porodice, upiti):
    if not upiti:
        raise ValueError("Nema upita za poznatu pesmu bez greske.")

    grafik = []

    for b in B_VREDNOSTI:
        for k1 in K1_VREDNOSTI:
            recipročni_rangovi = []

            for termini, ocene in upiti:
                lista = rangiraj_za_prikaz(
                    indeks, bm25, termini, porodice, "bm25", k1=k1, b=b
                )
                kljucevi = _kljuc_evi_rang_liste(lista, porodice)
                recipročni_rangovi.append(reciprocni_rang(kljucevi, ocene, prag=2))

            grafik.append({"k1": k1, "b": b, "mrr": mean(recipročni_rangovi)})
            print(f"BM25: završeno {len(grafik)} od 25 kombinacija", flush=True)

    # Kod istog MRR-a biramo manje k1, pa manje b.
    najbolji = max(grafik, key=lambda red: (red["mrr"], -red["k1"], -red["b"]))
    return {"k1": najbolji["k1"], "b": najbolji["b"]}, grafik


def pripremi_evaluaciju(indeks, tfidf, bm25, porodice, qrels):
    spremljeni_upiti = []

    for (skup, upit, tipfeler), ocene in qrels.items():
        termini = preprocesiraj(upit)
        ocene_porodica = ocene_po_porodici(ocene, porodice)
        spremljeni_upiti.append((skup, upit, tipfeler, termini, ocene_porodica))

    upiti_za_bm25 = [
        (termini, ocene)
        for skup, _, tipfeler, termini, ocene in spremljeni_upiti
        if skup == "poznata_stavka" and tipfeler == 0
    ]

    parametri, grafik = _izmeri_parametre(
        indeks, bm25, porodice, upiti_za_bm25
    )

    rezultati = []

    for skup, upit, tipfeler, termini, ocene in spremljeni_upiti:
        rang_liste = {
            "tfidf": rangiraj_za_prikaz(
                indeks, tfidf, termini, porodice, "tfidf"
            ),
            "kosinus": rangiraj_za_prikaz(
                indeks, tfidf, termini, porodice, "kosinus"
            ),
            "bm25": rangiraj_za_prikaz(
                indeks, bm25, termini, porodice, "bm25", **parametri
            ),
        }

        rezultati.append({
            "skup": skup,
            "upit": upit,
            "tipfeler": tipfeler,
            "ocene": [
                [vrsta, kljuc, ocena]
                for (vrsta, kljuc), ocena in ocene.items()
            ],
            "rang_liste": rang_liste,
        })

    return {
        "upiti": rezultati,
        "bm25_parametri": parametri,
        "bm25_grafik": grafik,
    }


def sacuvaj_evaluaciju(rezultat, putanja="artifacts/evaluacija.json"):
    putanja = Path(putanja)
    putanja.parent.mkdir(parents=True, exist_ok=True)

    with putanja.open("w", encoding="utf-8") as fajl:
        json.dump(rezultat, fajl, ensure_ascii=False)


def ucitaj_evaluaciju(putanja="artifacts/evaluacija.json"):
    with Path(putanja).open("r", encoding="utf-8") as fajl:
        return json.load(fajl)