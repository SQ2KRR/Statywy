# SPDX-License-Identifier: MIT
"""Właściwości obiektów dokumentu tworzone z tabel nastaw, wspólne dla mikrofonu, uchwytów i elementów systemowych."""


def uzupelnij_wlasciwosci(obj, grupa, parametry, opcje, domyslne, etykiety, podpowiedzi, teksty=None, calkowite=()):
    """Dodaje brakujące właściwości z wartościami domyślnymi: wszystkie nowemu obiektowi, a z dokumentu starszej wersji tylko nowości.

    Listy wyboru zapisujemy na nowo, bo dokument pamięta tylko te pozycje, które istniały w jego wersji.
    """
    for k, (wartosc, _, _, opis, podpowiedz) in parametry.items():
        if not hasattr(obj, k):
            obj.addProperty('App::PropertyInteger' if k in calkowite else 'App::PropertyLength', k, grupa, f'{opis}. {podpowiedz}')
            setattr(obj, k, int(wartosc) if k in calkowite else wartosc)
    for k, lista in opcje.items():
        stara = str(getattr(obj, k)) if hasattr(obj, k) else domyslne[k]
        if not hasattr(obj, k):
            obj.addProperty('App::PropertyEnumeration', k, grupa, f'{etykiety[k]}. {podpowiedzi[k]}')
        setattr(obj, k, lista)
        setattr(obj, k, stara if stara in lista else domyslne[k])
    for k, (wartosc, opis, podpowiedz) in (teksty or {}).items():
        if not hasattr(obj, k):
            obj.addProperty('App::PropertyString', k, grupa, f'{opis}. {podpowiedz}')
            setattr(obj, k, wartosc)
