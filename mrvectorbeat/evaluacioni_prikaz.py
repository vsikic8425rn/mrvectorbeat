from html import escape
from statistics import mean

import pandas as pd
import streamlit as st

from .evaluacija import mere_za_upit
from .rang_lista import kljuc_porodice


MODELI = {
    "tfidf": "TF-IDF",
    "kosinus": "Kosinus (lnc.ltc)",
    "bm25": "BM25",
}

GRUPE = (
    ("poznata_stavka", 0, "Poznata pesma bez tipfelera", "MRR"),
    ("poznata_stavka", 1, "Poznata pesma sa tipfelerom", "MRR"),
    ("tema", None, "Tematski upiti", "nDCG@5"),
)


def _ocene_upita(upit):
    return {
        (vrsta, kljuc): ocena
        for vrsta, kljuc, ocena in upit["ocene"]
    }


def _tabela_za_grupu(upiti, porodice):
    redovi = []

    for kljuc_modela, naziv_modela in MODELI.items():
        mere = [
            mere_za_upit(
                upit["rang_liste"][kljuc_modela],
                _ocene_upita(upit),
                porodice,
                upit["skup"],
            )
            for upit in upiti
        ]

        redovi.append({
            "Model": naziv_modela,
            "P@5": mean(red["P@5"] for red in mere),
            "MRR": mean(red["RR"] for red in mere),
            "MAP": mean(red["AP"] for red in mere),
            "nDCG@5": mean(red["nDCG@5"] for red in mere),
        })

    return pd.DataFrame(redovi).set_index("Model")


def _oznaka_upita(upit):
    if upit["skup"] == "tema":
        grupa = "Tematski"
    elif upit["tipfeler"]:
        grupa = "Poznata pesma, sa tipfelerom"
    else:
        grupa = "Poznata pesma, bez tipfelera"

    return f"{upit['upit']} — {grupa}"


def _prikazi_pregled_upita(upiti, katalog_po_id, porodice):
    st.subheader("Pregled upita")

    if not upiti:
        st.info("Nema upita za prikaz.")
        return

    indeks_upita = st.selectbox(
        "Izaberi upit:",
        list(range(len(upiti))),
        format_func=lambda i: _oznaka_upita(upiti[i]),
        key="evaluacija_upit",
    )
    upit = upiti[indeks_upita]
    ocene = _ocene_upita(upit)
    boje = {2: "#29a35a", 1: "#4085e0", 0: "#888888"}

    st.caption("Zeleno = ocena 2 · Plavo = ocena 1 · Sivo = ocena 0")
    kolone = st.columns(len(MODELI))

    for kolona, (kljuc_modela, naziv_modela) in zip(kolone, MODELI.items()):
        rang_lista = upit["rang_liste"][kljuc_modela]
        mere = mere_za_upit(rang_lista, ocene, porodice, upit["skup"])

        with kolona:
            st.markdown(f"**{naziv_modela}**")

            if not rang_lista:
                st.write("Nema rezultata.")

            for mesto, (track_id, _) in enumerate(rang_lista[:5], start=1):
                pesma = katalog_po_id.loc[track_id]
                porodica = kljuc_porodice(track_id, porodice)
                ocena = ocene.get(porodica, 0)
                naslov = escape(str(pesma["track_name"]))
                boja = boje[ocena]

                st.markdown(
                    f'<span style="color: {boja}">{mesto}. {naslov}</span>',
                    unsafe_allow_html=True,
                )

            st.caption(
                f"P@5: {mere['P@5']:.4f} · RR: {mere['RR']:.4f} · "
                f"AP: {mere['AP']:.4f} · nDCG@5: {mere['nDCG@5']:.4f}"
            )


def _prikazi_bm25_grafik(artefakt):
    st.subheader("Parametri BM25")
    st.caption("MRR na upitima za poznatu pesmu bez tipfelera.")

    podaci = pd.DataFrame(artefakt["bm25_grafik"])

    if podaci.empty:
        st.info("Nema rezultata za grafik.")
        return

    tabela = podaci.pivot(
        index="k1",
        columns="b",
        values="mrr",
    ).sort_index().sort_index(axis=1)

    tabela.columns = [f"b = {b:g}" for b in tabela.columns]
    st.line_chart(tabela)

    parametri = artefakt["bm25_parametri"]
    k1 = parametri["k1"]
    b = parametri["b"]

    st.write(
        f"**Parametri koje koristi pretraga:** "
        f"`k1 = {k1}`, `b = {b}`"
    )

    izbor = podaci[
        (podaci["k1"] == k1) & (podaci["b"] == b)
    ]

    if not izbor.empty:
        st.caption(
            f"MRR za izabrani par: {izbor['mrr'].iloc[0]:.4f}"
        )


def prikazi_evaluaciju(artefakt, katalog):
    st.title("Evaluacija")
    katalog_po_id = katalog.set_index("track_id")
    porodice = katalog_po_id["porodica"].to_dict()

    for skup, tipfeler, naslov, glavna_mera in GRUPE:
        upiti = [
            upit for upit in artefakt["upiti"]
            if upit["skup"] == skup
            and (tipfeler is None or upit["tipfeler"] == tipfeler)
        ]

        st.subheader(naslov)
        st.caption(f"Broj upita: {len(upiti)} · Glavna mera: {glavna_mera}")

        if not upiti:
            st.info("Nema upita u ovoj grupi.")
            continue

        st.table(_tabela_za_grupu(upiti, porodice).round(4))

    _prikazi_pregled_upita(artefakt["upiti"], katalog_po_id, porodice)
    _prikazi_bm25_grafik(artefakt)