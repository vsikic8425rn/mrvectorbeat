from .imena import normalizuj_ime


def izdvoji_kgrame(ime, k=3):
    tekst = "$" + normalizuj_ime(ime) + "$"
    grami = set()

    for i in range(len(tekst) - k + 1):
        gram = tekst[i:i + k]
        grami.add(gram)

    return grami

class KGramIndeks:
    def __init__(self, imena):
        self.imena = imena
        self.postings = {}
        self.grami_po_imenu = {}

        for ime in sorted(imena):
            grami = izdvoji_kgrame(ime)

            self.grami_po_imenu[ime] = grami

            for gram in grami:
                if gram not in self.postings:
                    self.postings[gram] = []

                self.postings[gram].append(ime)

        self.rangirana_imena = sorted(
            self.imena.values(),
            key=lambda podatak: podatak["ucestalost"],
            reverse=True
        )

    def kandidati_iz_trigrama(self, obrazac):
        grami = kgrami_obrasca(obrazac)

        if not grami:
            raise ValueError(
                "Obrazac nema pun trigram za ovaj postupak."
            )

        liste = []

        for gram in grami:
            lista = self.postings.get(gram, [])

            if not lista:
                return []

            liste.append(lista)

        liste.sort(key=len)
        kandidati = liste[0].copy()

        for lista in liste[1:]:
            kandidati = presek_sortiranih(kandidati, lista)

            if not kandidati:
                break

        return kandidati

    def kandidati_kratkog_obrasca(self, obrazac):
        tekst = "$" + obrazac + "$"
        fragmenti = []

        for deo in tekst.split("*"):
            if deo and deo != "$":
                fragmenti.append(deo)

        liste = []

        for fragment in fragmenti:
            imena = set()

            for gram, postings_lista in self.postings.items():
                if fragment in gram:
                    imena.update(postings_lista)

            if not imena:
                return []

            liste.append(sorted(imena))

        if not liste:
            return []

        liste.sort(key=len)
        kandidati = liste[0].copy()

        for lista in liste[1:]:
            kandidati = presek_sortiranih(kandidati, lista)

            if not kandidati:
                break

        return kandidati

    def pretrazi(self, obrazac, k=5):
        obrazac = normalizuj_ime(obrazac)

        if not obrazac or k <= 0:
            return []

        if obrazac.replace("*", "") == "":
            return self.rangirana_imena[:k]

        if kgrami_obrasca(obrazac):
            kandidati = self.kandidati_iz_trigrama(obrazac)
        else:
            kandidati = self.kandidati_kratkog_obrasca(obrazac)

        pogoci = []

        for ime in kandidati:
            if odgovara_obrascu(ime, obrazac):
                pogoci.append(self.imena[ime])

        pogoci.sort(
            key=lambda podatak: podatak["ucestalost"],
            reverse=True
        )

        return pogoci[:k]

    def ispravi(self, unos, prag=0.3):
        unos = normalizuj_ime(unos)

        if not unos or "*" in unos:
            return None

        grami_unosa = izdvoji_kgrame(unos)
        kandidati = set()

        for gram in grami_unosa:
            kandidati.update(self.postings.get(gram, []))

        najbolje_ime = None
        najbolja_slicnost = 0.0

        for ime in sorted(kandidati):
            slicnost = zakard(
                grami_unosa,
                self.grami_po_imenu[ime]
            )

            if slicnost > najbolja_slicnost:
                najbolje_ime = ime
                najbolja_slicnost = slicnost

        if najbolje_ime is None or najbolja_slicnost <= prag:
            return None

        predlog = self.imena[najbolje_ime].copy()
        predlog["slicnost"] = najbolja_slicnost

        return predlog


def kgrami_obrasca(obrazac, k=3):
    tekst = "$" + normalizuj_ime(obrazac) + "$"
    grami = set()

    for deo in tekst.split("*"):
        for i in range(len(deo) - k + 1):
            grami.add(deo[i:i + k])

    return grami

def presek_sortiranih(prva, druga):
    rezultat = []
    i = 0
    j = 0

    while i < len(prva) and j < len(druga):
        if prva[i] == druga[j]:
            rezultat.append(prva[i])
            i += 1
            j += 1

        elif prva[i] < druga[j]:
            i += 1

        else:
            j += 1

    return rezultat

def odgovara_obrascu(ime, obrazac):
    delovi = obrazac.split("*")

    if len(delovi) == 1:
        return ime == obrazac

    if not ime.startswith(delovi[0]):
        return False

    pozicija = len(delovi[0])

    for deo in delovi[1:-1]:
        pronadjeno = ime.find(deo, pozicija)

        if pronadjeno == -1:
            return False

        pozicija = pronadjeno + len(deo)

    poslednji = delovi[-1]

    return (
        ime.endswith(poslednji)
        and len(ime) - len(poslednji) >= pozicija
    )

def zakard(prvi, drugi):
    presek = prvi & drugi
    unija = prvi | drugi

    if not unija:
        return 0.0

    return len(presek) / len(unija)