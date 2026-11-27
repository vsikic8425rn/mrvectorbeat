import heapq
from itertools import count

from .imena import normalizuj_ime

class Cvor:
    def __init__(self):
        self.deca = {}
        self.podaci = None
        self.max_ucestalost = 0

class Trie:
    def __init__(self):
        self.koren = Cvor()

    def dodaj(self, ime, podaci):
        trenutni = self.koren
        ucestalost = podaci["ucestalost"]

        trenutni.max_ucestalost = max(trenutni.max_ucestalost, ucestalost)

        for znak in ime:
            if znak not in trenutni.deca:
                trenutni.deca[znak] = Cvor()

            trenutni = trenutni.deca[znak]

            trenutni.max_ucestalost = max(trenutni.max_ucestalost, ucestalost)

        trenutni.podaci = podaci


    def pronadji_cvor(self, prefiks):
        trenutni = self.koren

        for znak in prefiks:
            if znak not in trenutni.deca:
                return None

            trenutni = trenutni.deca[znak]

        return trenutni

    def dopuni(self, prefiks, k=5):
        if k <= 0:
            return []

        prefiks = normalizuj_ime(prefiks)
        pocetni = self.pronadji_cvor(prefiks)

        if pocetni is None:
            return []

        red = []
        brojac = count()
        predlozi = []

        #tip 0 ime, tip 1 cvor
        heapq.heappush(red, (-pocetni.max_ucestalost, 1, next(brojac), pocetni))

        while red and len(predlozi) < k:
            prioritet, tip, redni_broj, element = heapq.heappop(red)

            if tip == 0:
                predlozi.append(element)
                continue

            cvor = element

            if cvor.podaci is not None:
                heapq.heappush(red, (-cvor.podaci["ucestalost"], 0, next(brojac), cvor.podaci))

            for dete in cvor.deca.values():
                heapq.heappush(red, (-dete.max_ucestalost, 1, next(brojac), dete))

        return predlozi
        



