"""Preuzimanje, robots.txt i trajni kes; samo standardna biblioteka."""

import json
import time
from hashlib import sha256
from math import isfinite
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.robotparser import RobotFileParser

from .wiki_stranice import OSNOVA, normalizuj_url, obradi_stranicu


KONTAKT = "https://github.com/vsikic8425rn"


class _BezAutomatskihPreusmerenja(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class WikiPreuzimac:
    def __init__(self, kontakt=KONTAKT, direktorijum="artifacts/wiki_kes", pauza=1.0):
        if not kontakt.strip() or "\r" in kontakt or "\n" in kontakt:
            raise ValueError("Unesi kontakt: GitHub profil ili mailto adresu.")
        if not isfinite(pauza) or pauza < 0:
            raise ValueError("Pauza mora biti nenegativna i konacna.")

        self.direktorijum = Path(direktorijum)
        self.direktorijum.mkdir(parents=True, exist_ok=True)
        self.pauza = max(1.0, pauza)
        self.poslednji_zahtev = None
        self.robots = None
        self.ime_bota = "MrVectorbeatStudentBot"
        self.user_agent = f"{self.ime_bota}/1.0 ({kontakt})"
        self.otvarac = build_opener(_BezAutomatskihPreusmerenja())
        self.broj_preuzimanja = 0
        self.broj_iz_kesa = 0

    def _putanja(self, url):
        naziv = sha256(url.encode("utf-8")).hexdigest()
        return self.direktorijum / f"{naziv}.json"

    def _zahtev(self, url):
        if self.poslednji_zahtev is not None:
            preostalo = self.pauza - (time.monotonic() - self.poslednji_zahtev)
            if preostalo > 0:
                time.sleep(preostalo)

        zahtev = Request(url, headers={"User-Agent": self.user_agent})
        try:
            try:
                with self.otvarac.open(zahtev, timeout=30) as odgovor:
                    return odgovor.status, odgovor.headers, odgovor.read()
            except HTTPError as greska:
                # HTTPError predstavlja i rucno obradjena preusmerenja.
                with greska:
                    return greska.code, greska.headers, b""
        finally:
            self.poslednji_zahtev = time.monotonic()

    def _ucitaj_robots(self):
        if self.robots is not None:
            return

        putanja = self.direktorijum / "robots.json"
        sacuvano = None
        if putanja.exists():
            sacuvano = json.loads(putanja.read_text(encoding="utf-8"))

        if sacuvano and 0 <= time.time() - sacuvano["vreme"] < 86400:
            sadrzaj = sacuvano["tekst"]
        else:
            status, _, telo = self._zahtev(OSNOVA + "/robots.txt")
            if status == 404:
                sadrzaj = "User-agent: *\nDisallow:\n"
            elif status == 200:
                sadrzaj = telo.decode("utf-8-sig")
                if "user-agent:" not in sadrzaj.lower():
                    raise RuntimeError("Odgovor ne izgleda kao robots.txt.")
            else:
                raise RuntimeError(f"HTTP {status} pri preuzimanju robots.txt.")

            putanja.write_text(json.dumps({
                "vreme": time.time(), "tekst": sadrzaj,
            }, ensure_ascii=False), encoding="utf-8")

        robots = RobotFileParser()
        robots.parse(sadrzaj.splitlines())
        dodatna_pauza = robots.crawl_delay(self.ime_bota)
        if dodatna_pauza:
            self.pauza = max(self.pauza, dodatna_pauza)
        ogranicenje = robots.request_rate(self.ime_bota)
        if ogranicenje and ogranicenje.requests > 0:
            self.pauza = max(self.pauza, ogranicenje.seconds / ogranicenje.requests)
        self.robots = robots

    def _procitaj_kes(self, url):
        for _ in range(10):
            putanja = self._putanja(url)
            if not putanja.exists():
                return None
            podaci = json.loads(putanja.read_text(encoding="utf-8"))
            if "preusmerenje" in podaci:
                url = podaci["preusmerenje"]
            else:
                return podaci
        raise RuntimeError("Petlja u sacuvanim preusmerenjima.")

    def _sacuvaj(self, podaci, adrese):
        kanonski_url = podaci["url"]
        self._putanja(kanonski_url).write_text(
            json.dumps(podaci, ensure_ascii=False), encoding="utf-8",
        )
        for adresa in set(adrese):
            if adresa != kanonski_url:
                self._putanja(adresa).write_text(
                    json.dumps({"preusmerenje": kanonski_url}), encoding="utf-8",
                )

    def preuzmi(self, url):
        url = normalizuj_url(url)
        if url is None:
            raise ValueError("Adresa nije podrzan Wikipedia clanak.")

        posecene_adrese = []
        for _ in range(10):
            if url in posecene_adrese:
                raise RuntimeError("Otkrivena petlja preusmeravanja.")
            posecene_adrese.append(url)

            sacuvano = self._procitaj_kes(url)
            if sacuvano is not None:
                self.broj_iz_kesa += 1
                self._sacuvaj(sacuvano, posecene_adrese)
                return {**sacuvano, "iz_kesa": True}

            self._ucitaj_robots()
            if not self.robots.can_fetch(self.ime_bota, url):
                raise PermissionError(f"robots.txt ne dozvoljava: {url}")

            status, zaglavlja, telo = self._zahtev(url)
            if status in (301, 302, 303, 307, 308):
                nova_adresa = normalizuj_url(zaglavlja.get("Location"), url)
                if nova_adresa is None:
                    raise ValueError("Preusmerenje ne vodi na podrzan clanak.")
                url = nova_adresa
                continue

            if status != 200:
                raise RuntimeError(f"HTTP {status} pri preuzimanju {url}.")
            if "text/html" not in zaglavlja.get("Content-Type", "").lower():
                raise ValueError("Odgovor nije HTML stranica.")

            html = telo.decode("utf-8")
            stranica = obradi_stranicu(html, url)
            podaci = {"url": stranica["url"], "html": html}
            self._sacuvaj(podaci, posecene_adrese)
            self.broj_preuzimanja += 1
            return {**podaci, "iz_kesa": False}

        raise RuntimeError("Previse preusmeravanja.")

    def zatvori(self):
        # Svaki HTTP odgovor vec se zatvara u _zahtev().
        pass
