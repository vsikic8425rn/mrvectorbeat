import string
import nltk
from nltk.corpus import stopwords
from nltk.stem import SnowballStemmer



def u_mala_slova(tekst):
    return tekst.lower()

def ukloni_interpukciju(tekst):
    rezultat = ''
    for znak in tekst:
        if znak in ("'", "’"):
            continue
        elif znak in string.punctuation:
            rezultat += ' '
        else:
            rezultat += znak

    return rezultat

def ukloni_brojeve(tekst):
    rezultat = ''
    for znak in tekst:
        if znak.isdigit():
            rezultat += ' '
        else:
            rezultat += znak

    return rezultat

def tokenizuj(tekst):
    mala_slova = u_mala_slova(tekst)
    bez_interpukcije = ukloni_interpukciju(mala_slova)
    bez_brojeva = ukloni_brojeve(bez_interpukcije)

    return bez_brojeva.split()

stop_reci = set()

for rec in stopwords.words('english'):
    obradjeni_tokeni = tokenizuj(rec)

    for token in obradjeni_tokeni:
        stop_reci.add(token)

def ukloni_stop_reci(tokeni):
    rezultat = []

    for token in tokeni:
        if token not in stop_reci:
            rezultat.append(token)

    return rezultat

stemer = SnowballStemmer('english')
recnik_stemova = {}

def stemuj(tokeni):
    rezultat = []

    for token in tokeni:
        if token not in recnik_stemova:
            recnik_stemova[token] = stemer.stem(token)

        rezultat.append(recnik_stemova[token])

    return rezultat

def preprocesiraj(tekst):
    tokeni = tokenizuj(tekst)
    bez_stop_reci = ukloni_stop_reci(tokeni)
    stemovani = stemuj(bez_stop_reci)

    return stemovani

