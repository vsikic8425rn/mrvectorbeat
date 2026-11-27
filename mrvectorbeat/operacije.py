def presek(prva, druga):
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


def unija(prva, druga):
    rezultat = []
    i = 0
    j = 0

    while i < len(prva) and j < len(druga):
        if prva[i] == druga[j]:
            rezultat.append(prva[i])
            i += 1
            j += 1

        elif prva[i] < druga[j]:
            rezultat.append(prva[i])
            i += 1

        else:
            rezultat.append(druga[j])
            j += 1

    rezultat.extend(prva[i:])
    rezultat.extend(druga[j:])

    return rezultat


def razlika(prva, druga):
    rezultat = []
    i = 0
    j = 0

    while i < len(prva) and j < len(druga):
        if prva[i] == druga[j]:
            i += 1
            j += 1

        elif prva[i] < druga[j]:
            rezultat.append(prva[i])
            i += 1

        else:
            j += 1

    rezultat.extend(prva[i:])

    return rezultat

def presek_pozicija(pocetci, pozicije, pomeraj):
    rezultat = []
    i = 0
    j = 0

    while i < len(pocetci) and j < len(pozicije):
        trazena_pozicija = pocetci[i] + pomeraj

        if trazena_pozicija == pozicije[j]:
            rezultat.append(pocetci[i])
            i += 1
            j += 1

        elif trazena_pozicija < pozicije[j]:
            i += 1

        else:
            j += 1

    return rezultat

def pozicioni_presek(prva, druga, pomeraj):
    rezultat = []
    i = 0
    j = 0

    while i < len(prva) and j < len(druga):
        id_prve, pocetci = prva[i]
        id_druge, pozicije = druga[j]

        if id_prve == id_druge:
            odgovarajuci_pocetci = presek_pozicija(
                pocetci,
                pozicije,
                pomeraj
            )

            if odgovarajuci_pocetci:
                rezultat.append(
                    (id_prve, odgovarajuci_pocetci)
                )

            i += 1
            j += 1

        elif id_prve < id_druge:
            i += 1

        else:
            j += 1

    return rezultat

def bliski_parovi(prva, druga, prag):
    parovi = []

    if prag <= 0:
        return parovi

    levo = 0

    for p in prva:
        #preskocimo pozicije koje su previse levo od p
        while levo < len(druga) and druga[levo] <= p - prag:
            levo += 1

        j = levo

        while j < len(druga) and druga[j] < p + prag:
            q = druga[j]

            if p != q:
                parovi.append((p, q))

            j += 1

    return parovi