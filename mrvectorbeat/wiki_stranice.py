"""Obrada Wikipedia HTML-a, samo pomocu standardne biblioteke."""

import re
from html.parser import HTMLParser
from unicodedata import normalize
from urllib.parse import parse_qs, quote, unquote, urljoin, urlsplit


OSNOVA = "https://en.wikipedia.org"

MUZICKE_RECI = (
    "music", "musician", "singer", "songwriter", "rapper", "band",
    "album", "song", "record label", "jazz", "hip hop", "rock music",
    "pop music", "electronic music",
)


def normalizuj_url(href, osnovni_url=OSNOVA + "/wiki/"):
    if not href or href.startswith("#"):
        return None

    try:
        adresa = urlsplit(urljoin(osnovni_url, href))
        if adresa.scheme not in ("http", "https"):
            return None
        if adresa.hostname not in ("en.wikipedia.org", "en.m.wikipedia.org"):
            return None
        if adresa.username or adresa.password or adresa.port not in (None, 80, 443):
            return None
    except ValueError:
        return None

    parametri = parse_qs(adresa.query)
    if parametri.get("action", ["view"])[0] != "view":
        return None
    if parametri.get("redlink") == ["1"]:
        return None

    if adresa.path.startswith("/wiki/"):
        naslov = unquote(adresa.path[len("/wiki/"):])
    elif adresa.path == "/w/index.php":
        naslov = parametri.get("title", [""])[0]
    else:
        return None

    naslov = normalize("NFC", naslov).replace(" ", "_").strip("_")
    if not naslov or ":" in naslov or any(ord(znak) < 32 for znak in naslov):
        return None

    naslov = naslov[0].upper() + naslov[1:]
    return OSNOVA + "/wiki/" + quote(naslov, safe="/()'_-")


def muzicki_bodovi(tekst):
    pocetak = tekst[:15000].lower()
    return sum(
        bool(re.search(r"\b" + re.escape(rec) + r"\b", pocetak))
        for rec in MUZICKE_RECI
    )


class _ParserClanka(HTMLParser):
    PRAZNI_TAGOVI = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    }
    PRESKOCI_KLASE = {
        "navbox", "vertical-navbox", "reflist", "references",
        "mw-editsection", "toc",
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stek = []
        self.delovi_teksta = []
        self.delovi_naslova = []
        self.linkovi = []
        self.kanonski_href = None
        self.pronadjen_sadrzaj = False

    def handle_starttag(self, tag, attrs):
        atributi = dict(attrs)
        klase = set((atributi.get("class") or "").split())
        roditelj = self.stek[-1] if self.stek else {
            "sadrzaj": False, "preskoci": False, "naslov": False,
        }
        sadrzaj = roditelj["sadrzaj"] or "mw-parser-output" in klase
        preskoci = (
            roditelj["preskoci"]
            or tag in ("script", "style", "nav")
            or bool(klase & self.PRESKOCI_KLASE)
            or atributi.get("id") == "toc"
        )

        if "mw-parser-output" in klase:
            self.pronadjen_sadrzaj = True

        if tag == "link":
            rel = (atributi.get("rel") or "").lower().split()
            if "canonical" in rel and self.kanonski_href is None:
                self.kanonski_href = atributi.get("href")

        if tag == "a" and sadrzaj and not preskoci:
            href = atributi.get("href")
            if href:
                self.linkovi.append(href)

        if tag not in self.PRAZNI_TAGOVI:
            self.stek.append({
                "tag": tag,
                "sadrzaj": sadrzaj,
                "preskoci": preskoci,
                "naslov": roditelj["naslov"] or tag == "h1",
            })

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in self.PRAZNI_TAGOVI:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for i in range(len(self.stek) - 1, -1, -1):
            if self.stek[i]["tag"] == tag:
                del self.stek[i:]
                break

    def handle_data(self, data):
        if not self.stek or self.stek[-1]["preskoci"]:
            return
        if self.stek[-1]["sadrzaj"]:
            self.delovi_teksta.append(data)
        if self.stek[-1]["naslov"]:
            self.delovi_naslova.append(data)


def obradi_stranicu(html, url):
    parser = _ParserClanka()
    parser.feed(html)
    parser.close()

    kanonski_url = normalizuj_url(parser.kanonski_href, url)
    kanonski_url = kanonski_url or normalizuj_url(url)
    if kanonski_url is None:
        raise ValueError("Adresa nije podrzan Wikipedia clanak.")
    if not parser.pronadjen_sadrzaj:
        raise ValueError("Nije pronadjen sadrzaj clanka.")

    naslov = " ".join(" ".join(parser.delovi_naslova).split())
    if not naslov:
        naslov = unquote(urlsplit(kanonski_url).path[len("/wiki/"):])
        naslov = naslov.replace("_", " ")

    tekst = " ".join(" ".join(parser.delovi_teksta).split())
    linkovi = {
        normalizuj_url(href, kanonski_url)
        for href in parser.linkovi
    }
    linkovi.discard(None)
    linkovi.discard(kanonski_url)
    bodovi = muzicki_bodovi(tekst)

    return {
        "url": kanonski_url,
        "naslov": naslov,
        "tekst": tekst,
        "linkovi": sorted(linkovi),
        "muzicki_bodovi": bodovi,
        "vezana_za_muziku": bodovi >= 2,
    }
