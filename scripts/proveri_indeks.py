from mrvectorbeat.indeks import PozicioniIndeks

tokeni = {
    "pesma_1": ["love", "night", "love"],
    "pesma_2": ["night", "rain"],
    "pesma_3": ["love", "rain"]
}

indeks = PozicioniIndeks(tokeni)

for termin in ["love", "night", "rain", "sun"]:
    print(termin, "->", indeks.postings_za(termin))

print("\nAND love, rain:")
print(indeks.bulova(["love", "rain"], "AND"))

print("\nOR love, rain:")
print(indeks.bulova(["love", "rain"], "OR"))

print("\nRAZLIKA love, rain:")
print(indeks.bulova(["love", "rain"], "RAZLIKA"))

print("\nAND love, rain, night:")
print(indeks.bulova(["love", "rain", "night"], "AND"))

print("\nPrazan upit:")
print(indeks.bulova([], "AND"))