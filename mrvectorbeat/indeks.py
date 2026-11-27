from .operacije import presek, unija, razlika, pozicioni_presek, bliski_parovi

class PozicioniIndeks:
    def __init__(self, tokeni_po_pesmi):
        self.postings = {}

        for track_id in sorted(tokeni_po_pesmi):
            tokeni = tokeni_po_pesmi[track_id]
            pozicije_po_terminu = {}

            for pozicija, termin in enumerate(tokeni):
                if termin not in pozicije_po_terminu:
                    pozicije_po_terminu[termin] = []

                pozicije_po_terminu[termin].append(pozicija)

            for termin, pozicije in pozicije_po_terminu.items():
                if termin not in self.postings:
                    self.postings[termin] = []

                self.postings[termin].append((track_id, pozicije))


    def postings_za(self, termin):
        return self.postings.get(termin, [])

    def pesme_za(self, termin):
        pesme = []

        for track_id, pozicije in self.postings_za(termin):
            pesme.append(track_id)

        return pesme

    def bulova(self, termini, operator="AND"):
        operator = operator.upper()

        if operator not in ("AND", "OR", "RAZLIKA"):
            raise ValueError("Nepoznat operator.")

        if not termini:
            return []

        liste = []

        for termin in termini:
            liste.append(self.pesme_za(termin))

        if operator == "AND":
            liste.sort(key=len)

        rezultat = liste[0].copy()

        if operator != "OR" and not rezultat:
            return []

        for lista in liste[1:]:
            if operator == "AND":
                rezultat = presek(rezultat, lista)

            elif operator == "OR":
                rezultat = unija(rezultat, lista)

            else:
                rezultat = razlika(rezultat, lista)

            if operator != "OR" and not rezultat:
                break

        return rezultat

    def frazna(self, termini):
        if not termini:
            return []

        rezultat = self.postings_za(termini[0]).copy()

        if not rezultat:
            return []

        for pomeraj, termin in enumerate(termini[1:], start=1):
            rezultat = pozicioni_presek(
                rezultat,
                self.postings_za(termin),
                pomeraj
            )

            if not rezultat:
                break

        return rezultat

    def blizina(self, prvi_termin, drugi_termin, prag):
        prva = self.postings_za(prvi_termin)
        druga = self.postings_za(drugi_termin)

        rezultat = []
        i = 0
        j = 0

        while i < len(prva) and j < len(druga):
            id_prve, pozicije_prve = prva[i]
            id_druge, pozicije_druge = druga[j]

            if id_prve == id_druge:
                parovi = bliski_parovi(
                    pozicije_prve, pozicije_druge, prag
                )

                if prvi_termin == drugi_termin:
                    parovi = [(p, q) for p, q in parovi if p < q]

                if parovi:
                    rezultat.append((id_prve, parovi))

                i += 1
                j += 1

            elif id_prve < id_druge:
                i += 1

            else:
                j += 1

        return rezultat