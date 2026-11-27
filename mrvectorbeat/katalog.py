import pandas as pd
import re

def ukloni_oznaku_verzije(poklapanje):
    deo = poklapanje.group(0)

    oznake = r"\b(remix|remaster|remastered|live|feat|featuring|ft)\b"

    if re.search(oznake, deo):
        return " "

    return deo

def osnovni_naziv(naziv):
    naziv = naziv.lower()

    obrazac = r"\([^)]*\)|\[[^\]]*\]|\s+[-–—]\s+.*$"

    naziv = re.sub(obrazac, ukloni_oznaku_verzije, naziv)

    return " ".join(naziv.split())

def napravi_porodicu(red):
    izvodjac = red["track_artist"].lower()
    izvodjac = " ".join(izvodjac.split())

    naziv = osnovni_naziv(red["track_name"])

    return f"{izvodjac} | {naziv}"

def pripremi_katalog(putanja):
    katalog = pd.read_csv(putanja)

    engleske = katalog[katalog["language"] == "en"]

    ima_stihove = engleske["lyrics"].notna()
    nisu_prazni = engleske["lyrics"].str.strip() != ""

    prociscen = engleske[ima_stihove & nisu_prazni].copy()

    godine = prociscen["track_album_release_date"].str[:4]

    prociscen["godina"] = pd.to_numeric(
        godine,
        errors="coerce"
    ).astype("Int64")

    prociscen["porodica"] = prociscen.apply(
        napravi_porodicu,
        axis=1
    )

    return prociscen

