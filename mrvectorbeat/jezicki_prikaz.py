from bisect import bisect_left
from string import punctuation

import streamlit as st

from . import pipeline, prikaz, tekst
from .jezicki import rangiraj_jezicki
from .plejlista import napravi_plejlistu
from .pretraga_stihova import napravi_isecak, prva_pozicija_pogotka
from .prosirenje import prosiri_upit
from .rang_lista import izdvoji_najbolje_verzije


_OZNAKE = "jezicki_oznake"
_AKTIVNA_PLEJLISTA = "jezicki_aktivna_plejlista"
_UPIT_PLEJLISTE = "jezicki_upit_plejliste"


@st.cache_resource
def _ucitaj_model():
    return pipeline.ucitaj_jezicki()


@st.cache_resource
def _ucitaj_podatke_plejliste():
    return pipeline.ucitaj_tfidf(), pipeline.ucitaj_tokene()


def _reci_upita(upit):
    reci = []
    vidjene = set()

    for deo in upit.split():
        rec = deo.strip(punctuation).lower()
        tokeni = tekst.preprocesiraj(deo)

        if rec and tokeni and rec not in vidjene:
            reci.append((rec, tokeni))
            vidjene.add(rec)

    return reci


def _prisutni_termini(indeks, track_id, termini):
    prisutni = set()

    for termin in set(termini):
        zapisi = indeks.postings_za(termin)
        i = bisect_left(zapisi, track_id, key=lambda zapis: zapis[0])

        if i < len(zapisi) and zapisi[i][0] == track_id:
            prisutni.add(termin)

    return prisutni


def _podeli_reci(reci, prisutni):
    sadrzi = []
    nedostaje = []

    for rec, tokeni in reci:
        if all(termin in prisutni for termin in tokeni):
            sadrzi.append(rec)
        else:
            nedostaje.append(rec)

    return sadrzi, nedostaje


def _treba_prosiriti(indeks, rezultati, termini):
    razliciti = set(termini)

    if not razliciti:
        return False

    if not rezultati:
        return True

    najbolja_pokrivenost = max(
        len(_prisutni_termini(indeks, track_id, razliciti))
        / len(razliciti)
        for track_id, _ in rezultati[:5]
    )

    return najbolja_pokrivenost < 0.8


def _pretrazi(indeks, model, upit, termini, porodice):
    rezultati = rangiraj_jezicki(
        indeks, model, termini, mu=model["mu"]
    )
    rezultati = izdvoji_najbolje_verzije(rezultati, porodice)

    dodate_reci = []
    termini_za_isecak = list(termini)

    if _treba_prosiriti(indeks, rezultati, termini):
        tezine, dodate_reci = prosiri_upit(
            upit,
            model["frekvencije_kolekcije"],
        )

        if dodate_reci:
            rezultati = rangiraj_jezicki(
                indeks, model, tezine, mu=model["mu"]
            )
            rezultati = izdvoji_najbolje_verzije(rezultati, porodice)
            termini_za_isecak = list(tezine)

    return rezultati, dodate_reci, termini_za_isecak


def _promeni_oznaku(track_id):
    vrednost = st.session_state[f"jezicki_ocena_{track_id}"]
    oznake = dict(st.session_state.get(_OZNAKE, {}))

    if vrednost == "Bez oznake":
        oznake.pop(track_id, None)
    else:
        oznake[track_id] = vrednost

    st.session_state[_OZNAKE] = oznake


def _prikazi_oznaku(track_id):
    st.radio(
        "Tvoja ocena:",
        ["Bez oznake", "Dopada mi se", "Ne dopada mi se"],
        horizontal=True,
        key=f"jezicki_ocena_{track_id}",
        index=[
            "Bez oznake",
            "Dopada mi se",
            "Ne dopada mi se",
        ].index(
            st.session_state.get(_OZNAKE, {}).get(track_id, "Bez oznake")
        ),
        on_change=_promeni_oznaku,
        args=(track_id,),
    )


def _prikazi_plejlistu(indeks, katalog_po_id, porodice, prikazane):
    st.subheader("Plejlista po mom ukusu")

    oznake = st.session_state.get(_OZNAKE, {})
    pozitivne = [
        track_id
        for track_id, oznaka in oznake.items()
        if oznaka == "Dopada mi se"
    ]
    negativne = [
        track_id
        for track_id, oznaka in oznake.items()
        if oznaka == "Ne dopada mi se"
    ]

    st.caption(
        f"Pozitivne oznake: {len(pozitivne)} · "
        f"Negativne oznake: {len(negativne)}"
    )
    st.write(
        "Označi pesme iz rezultata. Ako nema pozitivnih oznaka, "
        "koristićemo do tri prve pesme koje nisi negativno označio."
    )

    if st.button("Napravi plejlistu", key="jezicki_napravi_plejlistu"):
        st.session_state[_AKTIVNA_PLEJLISTA] = True

    if not st.session_state.get(_AKTIVNA_PLEJLISTA, False):
        return

    model, tokeni = _ucitaj_podatke_plejliste()

    rezultat = napravi_plejlistu(
        indeks,
        model,
        tokeni,
        porodice,
        pozitivne,
        negativne,
        prikazane,
    )

    if rezultat["pretpostavljene"]:
        imena = [
            str(katalog_po_id.loc[track_id, "track_name"])
            for track_id in rezultat["pretpostavljene"]
        ]
        st.info("Kao pozitivni primeri korišćene su: " + ", ".join(imena))

    if not rezultat["pesme"]:
        st.info(
            "Nema dovoljno podataka za nove preporuke. "
            "Probaj da pozitivno označiš još neku pesmu."
        )
        return

    st.markdown("**Reči na osnovu kojih je napravljena plejlista:**")
    st.write(", ".join(termin for termin, _ in rezultat["termini"]))
    st.caption(
        "Reči su prikazane posle obrade teksta. "
        "Promena oznaka automatski osvežava plejlistu."
    )

    for mesto, (track_id, skor) in enumerate(rezultat["pesme"], start=1):
        prikaz.kartica(mesto, katalog_po_id.loc[track_id], skor=skor)


def prikazi_jezicki(indeks, katalog):
    st.title("Jezički model")
    st.subheader("Koja je ovo pesma?")
    st.write("Unesi deo stiha kojeg se sećaš. Neke reči mogu da nedostaju.")

    upit = st.text_input("Deo stiha:", key="jezicki_upit")

    # Novi upit trazi novi klik na dugme za pravljenje plejliste.
    # Oznake pesama ostaju sacuvane tokom sesije.
    if st.session_state.get(_UPIT_PLEJLISTE) != upit:
        st.session_state[_UPIT_PLEJLISTE] = upit
        st.session_state[_AKTIVNA_PLEJLISTA] = False

    if not upit.strip():
        return

    termini = tekst.preprocesiraj(upit)
    if not termini:
        st.info("Posle obrade upita nije ostao nijedan termin.")
        return

    model = _ucitaj_model()
    reci = _reci_upita(upit)
    katalog_po_id = katalog.set_index("track_id")
    porodice = katalog_po_id["porodica"].to_dict()

    nepoznate = [
        rec
        for rec, tokeni in reci
        if any(
            termin not in model["frekvencije_kolekcije"]
            for termin in tokeni
        )
    ]

    if nepoznate:
        st.caption(
            "Reči koje se ne pojavljuju u katalogu: "
            + ", ".join(nepoznate)
            + ". One se preskaču pri računanju skora."
        )

    try:
        rezultati, dodate_reci, termini_za_isecak = _pretrazi(
            indeks, model, upit, termini, porodice
        )
    except LookupError:
        st.error("Nedostaju WordNet podaci. Preuzmi ih u terminalu:")
        st.code("python -m nltk.downloader wordnet", language="bash")
        return

    if dodate_reci:
        st.info("Uključeni su i rezultati za: " + ", ".join(dodate_reci))

    if not rezultati:
        st.info(
            "Nema rezultata ni nakon pokušaja proširenja upita sinonimima."
        )
        return

    za_prikaz = rezultati[:20]

    st.caption(
        f"Prikazano: {len(za_prikaz)}. "
        f"Dirihleovo ublažavanje, mu = {model['mu']:g}. "
        "Veći skor znači bolje poklapanje."
    )
    st.caption(
        "Oznake „Sadrži“ i „Nedostaje“ odnose se na originalni upit, "
        "nakon uklanjanja stop reči i stemovanja."
    )

    for mesto, (track_id, skor) in enumerate(za_prikaz, start=1):
        pesma = katalog_po_id.loc[track_id]
        prikaz.kartica(mesto, pesma, skor=skor)

        prisutni = _prisutni_termini(indeks, track_id, termini)
        sadrzi, nedostaje = _podeli_reci(reci, prisutni)

        st.write("Sadrži: " + (", ".join(sadrzi) or "—"))
        st.write("Nedostaje: " + (", ".join(nedostaje) or "—"))

        pozicija = prva_pozicija_pogotka(
            indeks, track_id, termini_za_isecak
        )
        if pozicija is not None:
            st.write(napravi_isecak(pesma["lyrics"], pozicija, pozicija))

        _prikazi_oznaku(track_id)

    _prikazi_plejlistu(
        indeks,
        katalog_po_id,
        porodice,
        [track_id for track_id, _ in za_prikaz],
    )