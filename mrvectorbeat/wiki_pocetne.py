POCETNE_STRANICE = {
    "Queen": "https://en.wikipedia.org/wiki/Queen_(band)",
    "David Guetta": "https://en.wikipedia.org/wiki/David_Guetta",
    "Drake": "https://en.wikipedia.org/wiki/Drake_(musician)",
    "Guns N' Roses": "https://en.wikipedia.org/wiki/Guns_N%27_Roses",
    "Logic": "https://en.wikipedia.org/wiki/Logic_(rapper)",
    "The Chainsmokers": "https://en.wikipedia.org/wiki/The_Chainsmokers",
    "2PAC": "https://en.wikipedia.org/wiki/Tupac_Shakur",
    "Martin Garrix": "https://en.wikipedia.org/wiki/Martin_Garrix",
    "The Weeknd": "https://en.wikipedia.org/wiki/The_Weeknd",
    "Eminem": "https://en.wikipedia.org/wiki/Eminem",
}


def izaberi_pocetne(katalog):
    imena = sorted({
        ime
        for ime in katalog["track_artist"].dropna()
        if isinstance(ime, str) and ime.strip()
    })
    po_imenu = {ime.casefold(): ime for ime in imena}

    pocetne = {
        po_imenu[ime.casefold()]: url
        for ime, url in POCETNE_STRANICE.items()
        if ime.casefold() in po_imenu
    }

    if not pocetne:
        raise ValueError("Nijedan pocetni izvodjac nije pronadjen u katalogu.")

    return pocetne, imena