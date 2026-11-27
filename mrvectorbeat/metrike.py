from math import log2


def preciznost_at_5(rang_lista, ocene, prag=1):
    pogoci = sum(
        ocene.get(track_id, 0) >= prag
        for track_id in rang_lista[:5]
    )
    return pogoci / 5


def reciprocni_rang(rang_lista, ocene, prag=1):
    for mesto, track_id in enumerate(rang_lista, start=1):
        if ocene.get(track_id, 0) >= prag:
            return 1 / mesto

    return 0.0


def prosecna_preciznost(rang_lista, ocene, prag=1):
    ukupno_relevantnih = sum(ocena >= prag for ocena in ocene.values())
    if not ukupno_relevantnih:
        return 0.0

    pogoci = 0
    zbir = 0.0

    for mesto, track_id in enumerate(rang_lista, start=1):
        if ocene.get(track_id, 0) >= prag:
            pogoci += 1
            zbir += pogoci / mesto

    return zbir / ukupno_relevantnih


def ndcg_at_5(rang_lista, ocene, prag=1):
    if not any(ocena >= prag for ocena in ocene.values()):
        return 0.0

    stvarne_ocene = [ocene.get(track_id, 0) for track_id in rang_lista[:5]]
    idealne_ocene = sorted(ocene.values(), reverse=True)[:5]

    return _dcg(stvarne_ocene) / _dcg(idealne_ocene)


def _dcg(ocene_po_redosledu):
    return sum(
        (2 ** ocena - 1) / log2(mesto + 1)
        for mesto, ocena in enumerate(ocene_po_redosledu, start=1)
    )