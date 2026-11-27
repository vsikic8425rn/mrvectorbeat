"""Obilazak Wikipedia clanaka i gradnja grafa; standardna biblioteka."""

import heapq
import json
import re
from hashlib import sha256
from itertools import count
from pathlib import Path
from urllib.parse import unquote, urlsplit

from .wiki_preuzimanje import WikiPreuzimac
from .wiki_stranice import muzicki_bodovi, normalizuj_url, obradi_stranicu


def _ime_za_poredjenje(ime):
    ime = re.sub(
        r"\s*\((?:band|singer|rapper|musician|dj)\)\s*$",
        "", str(ime), flags=re.IGNORECASE,
    )
    return " ".join(ime.casefold().split())


def _razresi(url, aliasi):
    vidjene = set()
    while url in aliasi and aliasi[url] != url:
        if url in vidjene:
            raise ValueError("Petlja u adresama istog clanka.")
        vidjene.add(url)
        url = aliasi[url]
    return url


def _dopuni_aliase_iz_kesa(preuzimac, linkovi, aliasi):
    # Provera ne salje mrezne zahteve. Tako i link ka ranije
    # preusmerenoj adresi povezujemo sa pravim cvorom grafa.
    datoteke = {p.name for p in preuzimac.direktorijum.glob("*.json")}
    for url in sorted(linkovi):
        if url in aliasi:
            continue
        naziv = sha256(url.encode("utf-8")).hexdigest() + ".json"
        if naziv not in datoteke:
            continue
        podaci = preuzimac._procitaj_kes(url)
        if podaci and podaci["url"] != url:
            aliasi[url] = podaci["url"]


def napravi_graf(pocetne_stranice, izvodjaci_kataloga, limit=150, preuzimac=None):
    """
    pocetne_stranice: recnik ime_izvodjaca -> Wikipedia URL.
    Graf sadrzi samo obidjene clanke i veze izmedju njih.
    """
    if not isinstance(limit, int) or limit < 1:
        raise ValueError("Limit mora biti pozitivan ceo broj.")

    katalog_imena = {}
    for ime in izvodjaci_kataloga:
        if isinstance(ime, str) and ime.strip():
            katalog_imena.setdefault(_ime_za_poredjenje(ime), set()).add(ime)

    pocetne = {}
    for ime, url in pocetne_stranice.items():
        if _ime_za_poredjenje(ime) not in katalog_imena:
            raise ValueError(f"Izvodjac nije u katalogu: {ime}")
        normalizovan = normalizuj_url(url)
        if normalizovan is None:
            raise ValueError(f"Neispravna pocetna adresa: {url}")
        pocetne[ime] = normalizovan

    if not pocetne:
        raise ValueError("Potrebna je bar jedna pocetna stranica.")
    if limit < len(set(pocetne.values())):
        raise ValueError("Limit mora obuhvatiti sve pocetne adrese.")

    sopstveni_preuzimac = preuzimac is None
    preuzimac = preuzimac or WikiPreuzimac()
    pre_mreze = preuzimac.broj_preuzimanja
    pre_kesa = preuzimac.broj_iz_kesa

    red = []
    redni_brojevi = count()
    najbolji_prioriteti = {}
    pokusane = set()
    stranice = {}
    sirovi_linkovi = {}
    aliasi = {}
    preskoceno = []

    def zakazi(url, bodovi, dubina):
        if url in pokusane:
            return
        kvalitet = (bodovi, -dubina)
        prethodni = najbolji_prioriteti.get(url)
        if prethodni is not None and prethodni >= kvalitet:
            return
        najbolji_prioriteti[url] = kvalitet
        heapq.heappush(red, (-bodovi, dubina, next(redni_brojevi), url))

    # Sve pocetne izvodjace obidjemo pre pracenja njihovih linkova.
    for url in pocetne.values():
        zakazi(url, 1000000, 0)

    try:
        while red and len(stranice) < limit:
            negativni_bodovi, dubina, _, url = heapq.heappop(red)
            if url in pokusane:
                continue
            if najbolji_prioriteti[url] != (-negativni_bodovi, -dubina):
                continue
            pokusane.add(url)

            try:
                odgovor = preuzimac.preuzmi(url)
                stranica = obradi_stranicu(odgovor["html"], odgovor["url"])
            except (PermissionError, ValueError) as greska:
                preskoceno.append({"url": url, "razlog": str(greska)})
                print(f"Preskoceno: {url} | {greska}", flush=True)
                continue
            except RuntimeError as greska:
                # Nepostojeci clanci mogu se preskociti. Za HTTP 403,
                # 429 i druge probleme zaustavljamo obilazak.
                if str(greska).startswith("HTTP 404 pri preuzimanju https:"):
                    preskoceno.append({"url": url, "razlog": str(greska)})
                    print(f"Preskoceno: {url} | HTTP 404", flush=True)
                    continue
                raise

            kanonski = stranica["url"]
            aliasi[url] = kanonski
            if kanonski in stranice:
                continue

            stranice[kanonski] = {
                "url": kanonski,
                "naslov": stranica["naslov"],
                "muzicki_bodovi": stranica["muzicki_bodovi"],
                "vezana_za_muziku": stranica["vezana_za_muziku"],
                "izvodjaci": [],
            }
            sirovi_linkovi[kanonski] = stranica["linkovi"]

            print(
                f"Obidjeno {len(stranice)}/{limit}: {stranica['naslov']} "
                f"| muzicki bodovi: {stranica['muzicki_bodovi']} "
                f"| {'kes' if odgovor['iz_kesa'] else 'mreza'}",
                flush=True,
            )

            # Dok ne preuzmemo cilj, njegov sadrzaj jos nije poznat.
            # Zato prioritet nasledjujemo iz sadrzaja izvornog clanka.
            # Muzicki izrazi u naslovu cilja daju jos mali bonus;
            # stvarna klasifikacija cilja radi se tek iz njegovog teksta.
            for link in stranica["linkovi"]:
                naslov_cilja = unquote(urlsplit(link).path).replace("_", " ")
                bonus = 2 * muzicki_bodovi(naslov_cilja)
                zakazi(link, stranica["muzicki_bodovi"] + bonus, dubina + 1)

        svi_linkovi = {
            link for linkovi in sirovi_linkovi.values() for link in linkovi
        }
        _dopuni_aliase_iz_kesa(preuzimac, svi_linkovi, aliasi)

        veze = {}
        for izvor, linkovi in sirovi_linkovi.items():
            ciljevi = {_razresi(link, aliasi) for link in linkovi}
            veze[izvor] = sorted((ciljevi & stranice.keys()) - {izvor})

        izvodjaci = {}
        for url, stranica in stranice.items():
            if stranica["vezana_za_muziku"]:
                ime = _ime_za_poredjenje(stranica["naslov"])
                for izvodjac in sorted(katalog_imena.get(ime, ())):
                    izvodjaci[izvodjac] = url

        for ime, url in pocetne.items():
            kanonski = _razresi(url, aliasi)
            if kanonski in stranice:
                izvodjaci[ime] = kanonski

        for ime, url in izvodjaci.items():
            stranice[url]["izvodjaci"].append(ime)
        for stranica in stranice.values():
            stranica["izvodjaci"].sort()

        broj_muzickih = sum(
            stranica["vezana_za_muziku"] for stranica in stranice.values()
        )
        statistika = {
            "broj_stranica": len(stranice),
            "broj_veza": sum(map(len, veze.values())),
            "broj_muzickih": broj_muzickih,
            "udeo_muzickih": broj_muzickih / len(stranice) if stranice else 0.0,
            "broj_izvodjaca": len(izvodjaci),
            "preuzeto_sa_mreze": preuzimac.broj_preuzimanja - pre_mreze,
            "procitano_iz_kesa": preuzimac.broj_iz_kesa - pre_kesa,
            "broj_preskocenih": len(preskoceno),
        }
        print(
            f"Gotovo: {statistika['broj_stranica']} clanaka, "
            f"{statistika['broj_veza']} veza, "
            f"muzicki udeo: {statistika['udeo_muzickih']:.1%}.",
            flush=True,
        )

        return {
            "stranice": stranice,
            "veze": veze,
            "izvodjaci": izvodjaci,
            "aliasi": aliasi,
            "statistika": statistika,
            "preskoceno": preskoceno,
            "parametri": {"limit": limit, "pocetne_stranice": pocetne},
        }
    finally:
        if sopstveni_preuzimac:
            preuzimac.zatvori()


def sacuvaj_graf(graf, putanja="artifacts/graf.json"):
    putanja = Path(putanja)
    putanja.parent.mkdir(parents=True, exist_ok=True)
    privremena = putanja.with_suffix(putanja.suffix + ".tmp")
    privremena.write_text(json.dumps(graf, ensure_ascii=False), encoding="utf-8")
    privremena.replace(putanja)


def ucitaj_graf(putanja="artifacts/graf.json"):
    return json.loads(Path(putanja).read_text(encoding="utf-8"))
