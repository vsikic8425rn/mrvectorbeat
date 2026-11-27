"""Pokretanje iz korena projekta: python -m scripts.proveri_wiki"""

from mrvectorbeat.wiki_preuzimanje import KONTAKT, WikiPreuzimac
from mrvectorbeat.wiki_stranice import obradi_stranicu


def main():
    url = "https://en.wikipedia.org/wiki/Queen_(band)"
    preuzimac = WikiPreuzimac()
    try:
        prvo = preuzimac.preuzmi(url)
        broj_preuzimanja = preuzimac.broj_preuzimanja
        drugo = preuzimac.preuzmi(url)
        assert drugo["iz_kesa"]
        assert prvo["html"] == drugo["html"]
        assert preuzimac.broj_preuzimanja == broj_preuzimanja
        stranica = obradi_stranicu(drugo["html"], drugo["url"])
        assert stranica["linkovi"]
        assert stranica["vezana_za_muziku"]
        print("Kontakt:", KONTAKT)
        print("Naslov:", stranica["naslov"])
        print("Broj linkova:", len(stranica["linkovi"]))
        print("Vezana za muziku:", stranica["vezana_za_muziku"])
        print("Drugo citanje iz kesa:", drugo["iz_kesa"])
        novi = WikiPreuzimac()
        try:
            assert novi.preuzmi(url)["iz_kesa"]
            assert novi.broj_preuzimanja == 0
        finally:
            novi.zatvori()
        print("Preuzimanje i trajni kes rade.")
    finally:
        preuzimac.zatvori()


if __name__ == "__main__":
    main()
