from collections import Counter
from html import escape
from math import log10
from string import punctuation

import streamlit as st

from . import prikaz, tekst
from .pretraga_stihova import napravi_isecak, prva_pozicija_pogotka
from . import pipeline
from .rang_lista import rangiraj_za_prikaz


_KLJUC_IZBORA = "rangirano_izabrana_pesma"


def _izaberi_pesmu(kljuc_upita, track_id):
    st.session_state[_KLJUC_IZBORA] = (kljuc_upita, track_id)


def _porodica(pesma):
    vrednost = pesma["porodica"]
    if isinstance(vrednost, str) and vrednost.strip():
        return vrednost
    return None


def _frekvencije(pesma):
    return Counter(tekst.preprocesiraj(pesma["lyrics"]))


def _tezina(broj):
    return 1 + log10(broj)


def _slicne_pesme(indeks, model, katalog_po_id, track_id, frekvencije, limit=10):
    porodica = _porodica(katalog_po_id.loc[track_id])
    norme = model["norme_pesama"]
    norma_izabrane = norme.get(track_id, 0.0)

    if not norma_izabrane:
        return []

    proizvodi = {}

    for termin, broj in frekvencije.items():
        prva_tezina = _tezina(broj)

        for drugi_id, pozicije in indeks.postings_za(termin):
            if drugi_id != track_id:
                doprinos = prva_tezina * _tezina(len(pozicije))
                proizvodi[drugi_id] = proizvodi.get(drugi_id, 0.0) + doprinos

    rezultati = []

    for drugi_id, proizvod in proizvodi.items():
        if porodica is not None and _porodica(katalog_po_id.loc[drugi_id]) == porodica:
            continue

        skor = proizvod / (norma_izabrane * norme[drugi_id])
        rezultati.append((drugi_id, min(1.0, skor)))

    rezultati.sort(key=lambda par: (-par[1], par[0]))
    return rezultati[:limit]


def _doprinosi(prve_frekvencije, druge_frekvencije, proizvod_normi):
    redovi = []

    for termin, broj_prve in prve_frekvencije.items():
        broj_druge = druge_frekvencije.get(termin, 0)

        if broj_druge:
            doprinos = _tezina(broj_prve) * _tezina(broj_druge) / proizvod_normi
            redovi.append((termin, broj_prve, broj_druge, doprinos))

    redovi.sort(key=lambda red: (-red[3], red[0]))
    return redovi


def _istakni_stihove(stihovi, termini):
    delovi = []
    pocetak = 0

    def prikazi_rec(rec):
        prikaz_reci = escape(rec)
        if termini.intersection(tekst.preprocesiraj(rec)):
            return f"<mark>{prikaz_reci}</mark>"
        return prikaz_reci

    for i, znak in enumerate(stihovi):
        razdvaja = (
            znak.isspace()
            or znak.isdigit()
            or (znak in punctuation and znak != "'")
        )

        if razdvaja:
            if pocetak < i:
                delovi.append(prikazi_rec(stihovi[pocetak:i]))

            delovi.append(escape(znak))
            pocetak = i + 1

    if pocetak < len(stihovi):
        delovi.append(prikazi_rec(stihovi[pocetak:]))

    return '<div style="white-space: pre-wrap;">' + "".join(delovi) + "</div>"


def _prikazi_poredjenje(prva, druga, prve_frekvencije, proizvod_normi):
    doprinosi = _doprinosi(
        prve_frekvencije,
        _frekvencije(druga),
        proizvod_normi,
    )
    ukupno = sum(red[3] for red in doprinosi)
    najbolji = doprinosi[:10]
    istaknuti = {red[0] for red in najbolji}

    st.markdown("**Poređenje stihova**")
    st.caption(f"Kosinusna sličnost: {min(1.0, ukupno):.3f}")

    leva, desna = st.columns(2)

    for kolona, pesma in [(leva, prva), (desna, druga)]:
        with kolona:
            st.write(pesma["track_name"])
            st.caption(pesma["track_artist"])
            st.markdown(
                _istakni_stihove(pesma["lyrics"], istaknuti),
                unsafe_allow_html=True,
            )

    st.markdown("**Termini koji najviše doprinose sličnosti**")
    st.table([
        {
            "Termin": termin,
            "U prvoj pesmi": broj_prve,
            "U drugoj pesmi": broj_druge,
            "Udeo u sličnosti": f"{doprinos / ukupno:.1%}",
        }
        for termin, broj_prve, broj_druge, doprinos in najbolji
    ])


def _prikazi_slicne(indeks, model, katalog_po_id, track_id, kljuc_upita):
    prva = katalog_po_id.loc[track_id]
    frekvencije = _frekvencije(prva)
    slicne = _slicne_pesme(indeks, model, katalog_po_id, track_id, frekvencije)

    st.markdown("**Slične pesme po stihovima**")

    if not slicne:
        st.info("Nema sličnih pesama.")
        return

    for mesto, (drugi_id, skor) in enumerate(slicne, start=1):
        prikaz.kartica(mesto, katalog_po_id.loc[drugi_id], skor=skor)

    def oznaka(drugi_id):
        if drugi_id is None:
            return "Izaberi pesmu…"

        pesma = katalog_po_id.loc[drugi_id]
        return f"{pesma['track_name']} — {pesma['track_artist']}"

    drugi_id = st.selectbox(
        "Uporedi sa:",
        [None] + [pesma_id for pesma_id, _ in slicne],
        format_func=oznaka,
        key=f"rangirano_poredjenje_{track_id}_{kljuc_upita!r}",
    )

    if drugi_id is not None:
        norme = model["norme_pesama"]
        _prikazi_poredjenje(
            prva,
            katalog_po_id.loc[drugi_id],
            frekvencije,
            norme[track_id] * norme[drugi_id],
        )

@st.cache_resource
def _ucitaj_bm25_za_prikaz():
    model = pipeline.ucitaj_bm25()
    parametri = pipeline.ucitaj_evaluaciju()["bm25_parametri"]
    return model, parametri

def prikazi_rangirano(indeks, model, katalog, termini):
    modeli = {
        "TF-IDF": "tfidf",
        "Kosinus (lnc.ltc)": "kosinus",
        "BM25": "bm25",
    }

    mera = st.selectbox("Mera rangiranja:", list(modeli))
    metoda = modeli[mera]

    katalog_po_id = katalog.set_index("track_id")
    porodice = katalog_po_id["porodica"].to_dict()

    model_za_rangiranje = model
    parametri = {}

    if metoda == "bm25":
        model_za_rangiranje, parametri = _ucitaj_bm25_za_prikaz()
        st.caption(f"k1 = {parametri['k1']}, b = {parametri['b']}")

    za_prikaz = rangiraj_za_prikaz(
        indeks,
        model_za_rangiranje,
        termini,
        porodice,
        metoda,
        **parametri,
    )

    if not za_prikaz:
        st.info("Nema rezultata.")
        return

    st.caption(f"Prikazano: {len(za_prikaz)}.")

    kljuc_upita = tuple(termini)
    izbor = st.session_state.get(_KLJUC_IZBORA)

    for mesto, (track_id, skor) in enumerate(za_prikaz, start=1):
        pesma = katalog_po_id.loc[track_id]
        prikaz.kartica(mesto, pesma, skor=skor)

        pozicija = prva_pozicija_pogotka(indeks, track_id, termini)
        if pozicija is not None:
            st.write(napravi_isecak(pesma["lyrics"], pozicija, pozicija))

        st.button(
            "Slične pesme",
            key=f"rangirano_slicne_{track_id}",
            on_click=_izaberi_pesmu,
            args=(kljuc_upita, track_id),
        )

        if izbor == (kljuc_upita, track_id):
            _prikazi_slicne(indeks, model, katalog_po_id, track_id, kljuc_upita)