from html import escape

import pandas as pd
import streamlit as st

from . import pipeline
from .slicni_izvodjaci import slicni_izvodjaci


@st.cache_data
def _ucitaj_podatke():
    return pipeline.ucitaj_graf(), pipeline.ucitaj_rangove()


def _link(naslov, url):
    return (
        f'<a href="{escape(url, quote=True)}" '
        f'target="_blank" rel="noopener noreferrer">'
        f'{escape(naslov)}</a>'
    )


def _prikazi_uticaj(model):
    st.subheader("Najuticajniji izvođači")

    st.caption(
        f"PageRank faktor prigušenja: {model['pagerank']['faktor']}. "
        "Uticaj je izračunat nad svim člancima u prikupljenom grafu."
    )

    redovi = [
        {
            "Mesto": mesto,
            "Izvođač": red["izvodjac"],
            "PageRank": red["pagerank"],
            "Ulazne veze": red["broj_ulaznih"],
        }
        for mesto, red in enumerate(
            model["poredak_izvodjaca"], start=1
        )
    ]

    if not redovi:
        st.info("U grafu nema prepoznatih izvođača iz kataloga.")
        return

    tabela = pd.DataFrame(redovi).set_index("Mesto")
    st.table(tabela.round({"PageRank": 6}))


def _prikazi_slicne(graf, model):
    st.subheader("Slični izvođači")

    imena = sorted(model["slicnost"]["izvodjaci"], key=str.casefold)

    if not imena:
        st.info("Nema izvođača za izbor.")
        return

    ime = st.selectbox(
        "Izaberi izvođača:",
        imena,
        key="veb_izvodjac",
    )

    url = model["slicnost"]["izvodjaci"][ime]
    st.markdown(
        _link("Otvori članak o izabranom izvođaču", url),
        unsafe_allow_html=True,
    )

    rezultati = slicni_izvodjaci(model["slicnost"], ime)

    if not rezultati:
        st.info(
            "U prikupljenom grafu nema stranica koje povezuju "
            "ovog izvođača sa drugim izvođačima iz kataloga."
        )
        return

    st.caption(
        "Sličnost je zbir težina zajedničkih izvora. "
        "Stranice koje upućuju na manje izvođača imaju veću težinu."
    )

    for mesto, red in enumerate(rezultati, start=1):
        st.markdown(
            f"**{mesto}.** " + _link(red["izvodjac"], red["url"]),
            unsafe_allow_html=True,
        )

        st.caption(
            f"Sličnost: {red['slicnost']:.4f} · "
            f"Zajedničkih izvora: {red['broj_zajednickih']}"
        )

        naslovi = [
            graf["stranice"][url]["naslov"]
            for url in red["zajednicke_stranice"]
        ]
        st.write("Oboje se pominju u: " + ", ".join(naslovi))

        with st.expander("Otvori zajedničke izvore"):
            for url in red["zajednicke_stranice"]:
                naslov = graf["stranice"][url]["naslov"]
                st.markdown(
                    _link(naslov, url),
                    unsafe_allow_html=True,
                )


def prikazi_izvodjace():
    st.title("Izvođači")

    try:
        graf, model = _ucitaj_podatke()
    except FileNotFoundError:
        st.info("Prvo pripremi graf i modele:")
        st.code("python -m scripts.pripremi", language="bash")
        return

    statistika = graf["statistika"]

    prva, druga, treca = st.columns(3)
    prva.metric("Članci u grafu", statistika["broj_stranica"])
    druga.metric("Veze u grafu", statistika["broj_veza"])
    treca.metric("Izvođači iz kataloga", statistika["broj_izvodjaca"])

    st.caption(
        f"Procenjeni udeo muzičkih članaka: "
        f"{statistika['udeo_muzickih']:.1%}. "
        "Rezultati opisuju prikupljeni deo Wikipedije."
    )

    _prikazi_uticaj(model)
    _prikazi_slicne(graf, model)