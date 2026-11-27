# app.py
#
# SABLON aplikacije. Bocna traka i sve strane vec postoje, ali su strane
# prazne - na svakoj je samo naslov i komentar koje gotove funkcije tu
# mozete koristiti.
#
# Funkcije za ucitavanje (ucitaj_X ispod) pozivaju pipeline.ucitaj_X().
# Dok su one u pipeline.py prazne, vracaju None - aplikacija se pokrece
# bez greske, samo jos nema sta da prikaze.
#
# VAZNO: ovo nije fiksno - imena funkcija, sta primaju i sta vracaju su
# samo PREDLOG, menjajte ih kako vam odgovara.
#
# Pokretanje iz korena projekta:
#   streamlit run app.py

import streamlit as st
from st_keyup import st_keyup

from mrvectorbeat import pipeline, prikaz, tekst
from mrvectorbeat.imena import normalizuj_ime
from mrvectorbeat.rangirani_prikaz import prikazi_rangirano
from mrvectorbeat.evaluacioni_prikaz import prikazi_evaluaciju
from mrvectorbeat.jezicki_prikaz import prikazi_jezicki
from mrvectorbeat.izvodjaci_prikaz import prikazi_izvodjace
from mrvectorbeat.pretraga_imena import (
    pretrazi_pocetak,
    pretrazi_zavrsetak
)
from mrvectorbeat.pretraga_stihova import (
    napravi_isecak,
    prva_pozicija_pogotka
)

# OVDE IDU importi vasih modula, npr.:
#   from mrvectorbeat import tekst, upit, indeks, tfidf, bm25, ...

st.set_page_config(page_title="Mr Vectorbeat", layout="wide")
st.markdown(prikaz.CSS, unsafe_allow_html=True)


# --- Ucitavanje modela ---------------------------------------------------
#
# Svaka funkcija je obavijena dekoratorom da se ucita SAMO JEDNOM, a ne
# pri svakom kliku:
#   @st.cache_data      - za tabele i recnike (pandas DataFrame, dict)
#   @st.cache_resource  - za modele (objekti klasa, FAISS indeks, ...)

@st.cache_resource
def ucitaj_indeks():
    return pipeline.ucitaj_indeks()


@st.cache_resource
def ucitaj_trie():
    return pipeline.ucitaj_trie()

@st.cache_resource
def ucitaj_obrnuti_trie():
    return pipeline.ucitaj_obrnuti_trie()

@st.cache_data
def ucitaj_katalog():
    return pipeline.ucitaj_katalog()


@st.cache_data
def ucitaj_izvodjace():
    pass


@st.cache_data
def broj_reci():
    pass


@st.cache_resource
def ucitaj_tfidf():
    return pipeline.ucitaj_tfidf()


@st.cache_resource
def ucitaj_bm25():
    return pipeline.ucitaj_bm25()


@st.cache_data
def ucitaj_evaluaciju():
    return pipeline.ucitaj_evaluaciju()


@st.cache_data
def ucitaj_qrels():
    return pipeline.ucitaj_qrels()


@st.cache_data
def ucitaj_graf():
    return pipeline.ucitaj_graf()


@st.cache_resource
def ucitaj_kgram():
    return pipeline.ucitaj_kgram()


@st.cache_data
def ucitaj_porodice():
    return pipeline.ucitaj_porodice()


@st.cache_data
def ucitaj_popularnost():
    return pipeline.ucitaj_popularnost()


@st.cache_resource
def ucitaj_kdrvo():
    return pipeline.ucitaj_kdrvo()


@st.cache_resource
def ucitaj_semantiku():
    return pipeline.ucitaj_semantiku()


@st.cache_resource
def ucitaj_rag_korpus():
    return pipeline.ucitaj_rag_korpus()


@st.cache_resource
def ucitaj_autoplay():
    return pipeline.ucitaj_autoplay()


@st.cache_data
def ucitaj_hibrid_evaluaciju():
    return pipeline.ucitaj_hibrid_evaluaciju()


@st.cache_resource
def ucitaj_sbert():
    pass


@st.cache_resource
def zagrej_ollama():
    pass


@st.cache_data
def ucitaj_labele_pesama():
    pass


@st.cache_data
def ucitaj_labele_autoplay():
    pass


@st.cache_data
def ucitaj_katalog_po_id():
    pass


@st.cache_resource
def ucitaj_jezicki(mu):
    pass


@st.cache_data
def ucitaj_tokene_po_pesmi():
    pass


@st.cache_data
def ucitaj_audio_vektore():
    pass


@st.cache_data
def ucitaj_sbert_vektore():
    pass


ind = ucitaj_indeks()
stablo = ucitaj_trie()
obrnuto_stablo = ucitaj_obrnuti_trie()
kgram_indeks = ucitaj_kgram()
porodice = ucitaj_porodice()
df = ucitaj_katalog()
izvodjaci = ucitaj_izvodjace()
# SBERT i Ollama se ucitavaju odmah pri pokretanju - trebaju i "Po smislu"
# i "AI DJ Bot", pa cekanje ide na start, a ne na prvi upit.
ucitaj_sbert()
zagrej_ollama()


# --- Bocna traka -------------------------------------------------------

with st.sidebar:
    st.markdown(prikaz.LOGO, unsafe_allow_html=True)

    strana = st.radio("Izaberite stranu", ["Obrada teksta", "Pretraga", "Stihovi", "Jezicki model", "Evaluacija",
                                           "Izvodjaci", "Katalog", "Radio", "Po smislu", "AI DJ Bot",
                                           "Hibridna pretraga", "Klasteri", "Autoplay"])

    st.divider()
    st.caption("Ucitani indeksi")
    # OVDE IDE statistika preko prikaz.statistika(labela, broj):
    #   prikaz.statistika("Pesama", len(df))
    #   prikaz.statistika("Izvodjaca", len(izvodjaci))
    #   prikaz.statistika("Reci u indeksu", broj_reci())


# --- Pretraga ----------------------------------------------------------

if strana == "Pretraga":
    st.title("Pretraga")
    st.caption(
        "Kucaj naziv pesme ili izvodjaca. "
        "Podrzani su i obrasci poput lov* i *ing."
    )

    unos = st_keyup(
        "Naziv ili obrazac:",
        debounce=200,
        key="pretraga_imena"
    )

    if unos and unos.strip():
        obrazac = normalizuj_ime(unos)
        broj_zvezdica = obrazac.count("*")

        try:
            if broj_zvezdica == 0:
                predlozi = stablo.dopuni(obrazac, k=5)

            elif broj_zvezdica == 1 and obrazac.endswith("*"):
                predlozi = pretrazi_pocetak(
                    stablo, obrazac, k=5
                )

            elif broj_zvezdica == 1 and obrazac.startswith("*"):
                predlozi = pretrazi_zavrsetak(
                    obrnuto_stablo, obrazac, k=5
                )

            else:
                predlozi = kgram_indeks.pretrazi(
                    obrazac, k=5
                )

        except ValueError as greska:
            st.info(str(greska))

        else:
            if predlozi:
                for podatak in predlozi:
                    tip = ", ".join(podatak["tipovi"])

                    prikaz.sugestija(
                        podatak["ime"],
                        obrazac,
                        tip
                    )

            elif broj_zvezdica == 0:
                predlog = kgram_indeks.ispravi(
                    obrazac,
                    prag=0.3
                )

                if predlog is not None:
                    st.info(
                        f"Da li si mislio na: {predlog['ime']}?"
                    )

                    st.caption(
                        f"Zakardova slicnost: "
                        f"{predlog['slicnost']:.3f}"
                    )
                else:
                    st.info(
                        "Nema predloga niti dovoljno slicnog imena."
                    )

            else:
                st.info("Nema rezultata za uneti obrazac.")
    else:
        st.caption(
        "Kucaj naziv pesme ili izvodjaca. "
        "Zvezdicu mozes koristiti na pocetku, "
        "u sredini ili na kraju naziva."
    )


# --- Katalog -----------------------------------------------------------

elif strana == "Katalog":
    st.title("Katalog")

    zanrovi = sorted(
        df["playlist_genre"].dropna().unique().tolist()
    )

    izabrani_zanr = st.selectbox(
        "Zanr:",
        ["Svi"] + zanrovi
    )

    if izabrani_zanr == "Svi":
        izbor = df
    else:
        izbor = df[df["playlist_genre"] == izabrani_zanr]

    # Sortiranje
    opcije_sortiranja = {
        "Popularnost": "track_popularity",
        "Godina izdanja": "godina",
        "Tempo": "tempo"
    }

    sortiranje = st.selectbox(
        "Sortiraj po:",
        list(opcije_sortiranja.keys())
    )

    rastuce = st.checkbox("Rastuci redosled", value=False)

    kolona_sortiranja = opcije_sortiranja[sortiranje]

    izbor = izbor.sort_values(
        by=kolona_sortiranja,
        ascending=rastuce,
        na_position="last"
    )

    # Stranicenje
    po_strani = st.selectbox(
        "Pesama po strani:",
        [12, 24, 48]
    )

    ukupno = len(izbor)
    broj_strana = max(1, (ukupno + po_strani - 1) // po_strani)

    broj_strane = st.selectbox(
        "Strana:",
        list(range(1, broj_strana + 1))
    )

    pocetak = (broj_strane - 1) * po_strani
    kraj = pocetak + po_strani

    pesme_na_strani = izbor.iloc[pocetak:kraj]

    st.caption(
        f"Ukupno pesama: {ukupno} · "
        f"Strana {broj_strane} od {broj_strana}"
    )

    kolone = st.columns(3)

    for pozicija in range(len(pesme_na_strani)):
        red = pesme_na_strani.iloc[pozicija]

        with kolone[pozicija % 3]:
            prikaz.plocica(red)


# --- Stihovi -----------------------------------------------------------

elif strana == "Stihovi":
    st.title("Pretraga po stihovima")

    rezim = st.radio("Rezim:", ["Bulova", "Frazna", "Blizina", "Rangirano"])
    upit = st.text_input("Unesi reci iz stihova:")

    operator = "AND"
    prag = 3

    if rezim == "Bulova":
        operator = st.selectbox("Operator:", ["AND", "OR", "RAZLIKA"])
    elif rezim == "Blizina":
        prag = st.number_input(
            "Rastojanje manje od:", min_value=1, value=3, step=1
        )

    if upit.strip():
        termini = tekst.preprocesiraj(upit)

        if not termini:
            st.info("Posle obrade upita nije ostao nijedan termin.")

        elif rezim == "Blizina" and len(termini) != 2:
            st.info("Za pretragu po blizini unesi dva termina.")

        elif rezim == "Rangirano":
            prikazi_rangirano(ind, ucitaj_tfidf(), df, termini)

        else:
            if rezim == "Bulova":
                rezultati = ind.bulova(termini, operator)
            elif rezim == "Frazna":
                rezultati = ind.frazna(termini)
            else:
                rezultati = ind.blizina(termini[0], termini[1], prag)

            if not rezultati:
                st.info("Nema rezultata.")
            else:
                katalog_po_id = df.set_index("track_id")

                st.caption(
                    f"Pronadjeno: {len(rezultati)}. "
                    f"Prikazano: {min(20, len(rezultati))}."
                )

                for mesto, pogodak in enumerate(rezultati[:20], start=1):
                    if rezim == "Bulova":
                        track_id = pogodak

                        # Kod razlike samo prvi termin trazimo u isecku.
                        trazeni = termini[:1] if operator == "RAZLIKA" else termini

                        pocetak = prva_pozicija_pogotka(
                            ind, track_id, trazeni
                        )
                        kraj = pocetak

                    elif rezim == "Frazna":
                        track_id, pocetci = pogodak
                        pocetak = pocetci[0]
                        kraj = pocetak + len(termini) - 1

                    else:
                        track_id, parovi = pogodak
                        p, q = parovi[0]
                        pocetak = min(p, q)
                        kraj = max(p, q)

                    pesma = katalog_po_id.loc[track_id]
                    prikaz.kartica(mesto, pesma)

                    if pocetak is not None:
                        st.write(
                            napravi_isecak(pesma["lyrics"], pocetak, kraj)
                        )

    # Koristi: ind, ucitaj_tfidf(), porodice, df, prikaz.kartica()


# --- Jezicki model -----------------------------------------------------

elif strana in ("Jezički model", "Jezicki model"):
    prikazi_jezicki(ind, df)


# --- Evaluacija --------------------------------------------------------

elif strana == "Evaluacija":
    prikazi_evaluaciju(ucitaj_evaluaciju(), df)

    # Koristi: ucitaj_evaluaciju(), ucitaj_qrels(), ucitaj_tfidf(),
    #          ucitaj_bm25(), ind, df, prikaz.kartica()


# --- Izvodjaci ---------------------------------------------------------

elif strana in ("Izvođači", "Izvodjaci"):
    prikazi_izvodjace()


# --- Radio -------------------------------------------------------------

elif strana == "Radio":
    st.title("Radio — slicne pesme po zvuku")
    st.caption("Pretraga po audio-osobinama (tempo, energija, glasnoca...), "
               "ne po tekstu ni zanru. k-d stablo + k-NN nad 9 osobina.")

    # Koristi: ucitaj_kdrvo(), ucitaj_labele_pesama(), ucitaj_katalog_po_id(),
    #          porodice, prikaz.kartica_radio()


# --- Po smislu ---------------------------------------------------------

elif strana == "Po smislu":
    st.title("Pretraga po smislu")
    st.caption("Opisi raspolozenje obicnim jezikom - sistem razume smisao, "
               "ne samo tacne reci iz stihova.")

    # Koristi: ucitaj_semantiku(), ucitaj_sbert(), ucitaj_katalog_po_id(),
    #          prikaz.kartica_smisao()


# --- AI DJ Bot ---------------------------------------------------------

elif strana == "AI DJ Bot":
    st.title("AI DJ Bot")
    st.caption("Pitaj o izvodjacima - bot odgovara na osnovu Wikipedia "
               "clanaka i pokazuje odakle je uzeo odgovor.")

    # Koristi: ucitaj_rag_korpus(), ucitaj_sbert()


# --- Klasteri ----------------------------------------------------------

elif strana == "Klasteri":
    st.title("Klasteri — grupisanje bez unapred poznatih oznaka")
    st.caption("K-means nad dva razlicita prostora: zvuk (9 audio-osobina) "
               "naspram smisla teksta (SBERT).")

    # Koristi: ucitaj_audio_vektore(), ucitaj_sbert_vektore(), df


# --- Autoplay ----------------------------------------------------------

elif strana == "Autoplay":
    st.title("Autoplay — predvidjanje sledece pesme")
    st.caption("Markovljev lanac naspram Transformera, oba obucena na "
               "stvarnoj istoriji slusanja (data/music4all_istorija.csv).")

    # Koristi: ucitaj_autoplay(), ucitaj_labele_autoplay(),
    #          ucitaj_katalog_po_id(), prikaz.kartica()


# --- Hibridna pretraga -------------------------------------------------

elif strana == "Hibridna pretraga":
    st.title("Hibridna pretraga — BM25 + SBERT (RRF)")
    st.caption("Isti upit kroz tacne reci (BM25) i kroz smisao (SBERT), pa "
               "spojeno preko Reciprocal Rank Fusion.")

    # Koristi: ucitaj_bm25(), ucitaj_semantiku(), ind, porodice,
    #          ucitaj_hibrid_evaluaciju(), prikaz.kartica()


# --- Obrada teksta -----------------------------------------------------

else:
    st.title("Obrada teksta")
    st.caption("Kako se stihovi pretvaraju u reci kojima pretrazujemo.")

    unos = st.text_area("Unesi na engleskom:", value="Don't stop, dont stop! The music is playing.")

    if unos.strip():
        mala_slova = tekst.u_mala_slova(unos)
        tokeni = tekst.tokenizuj(mala_slova)
        bez_stop_reci = tekst.ukloni_stop_reci(tokeni)
        stemovani = tekst.stemuj(bez_stop_reci)

        st.subheader("1. Mala slova")
        st.write(mala_slova)

        st.subheader("2. Tokenizacija")
        st.write(tokeni)

        st.subheader("3. Uklanjanje stop-reci")
        st.write(bez_stop_reci)

        st.subheader("4. Stemovanje")
        st.write(stemovani)
    else:
        st.info("Unesi tekst da bi video korake obrade.")
