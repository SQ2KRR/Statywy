# SPDX-License-Identifier: MIT
"""Dokumentacja projektu Statywów we wspólnym układzie dodatków SQ2KRR.

Części, numery i kolejność montażu biorą się z tych samych arkuszy, z których powstaje rysunek złożeniowy,
więc oba dokumenty nie mogą się różnić, a nowy rodzaj projektu dostaje dokumentację bez osobnego kodu.
"""
import Part

import stw_dokumentacja_wspolna as wspolna
from stw_arkusze import ARKUSZE, zapisz_html
from stw_jezyk import T, Tn
from statywy_wymiary import WERSJA

KUPNE = ('Kupne', 'Elastomer', 'Filc/TPU')


def dokument(rodzaj, edytor, tytul):
    """(Dokument, dodatkowe zapisy do okna) dla nastaw widocznych w panelu, także przed utworzeniem obiektu."""
    nastawy = edytor.dane()
    arkusze = ARKUSZE[rodzaj](nastawy)
    czesci, bez_bryly = _pozycje(arkusze)
    tabele = [(T('Materiały bez rysunku'), (T('Element'), T('Szt.'), T('Rodzaj')), bez_bryly)] if bez_bryly else []
    uwagi = [T('Nośności i siły docisku nikt nie mierzył. Sprawdź połączenia pod obciążeniem, zanim postawisz na statywie albo w uchwycie '
               'sprzęt, którego szkoda.')]
    dane = wspolna.Dokument(tytul=tytul, podtytul=T('Statywy {0}').format(WERSJA), opis='\n'.join(edytor.opis(nastawy)), czesci=czesci,
                            parametry=_ustawienia(edytor), kroki=list(arkusze.kroki), tabele=tabele, uwagi=uwagi)
    return dane, (_zapis_instrukcji(arkusze),)


def _ustawienia(edytor):
    """Tylko pola, które przy obecnych wyborach coś zmieniają; pozostałe myliłyby przy odtwarzaniu projektu."""
    return [(opis, _napis(edytor.pola[k].czytaj())) for opis, k in edytor.wiersze()]


def _napis(wartosc):
    return f'{wartosc:g}' if isinstance(wartosc, float) else T(str(wartosc))


def _pozycje(arkusze):
    """(części z bryłą, wiersze okuć bez bryły). Sztuki jednej pozycji wykazu są na rysunku razem."""
    zlozenie = arkusze.widoki['Złożenie']
    rozsuniete = arkusze.widoki.get('Widok rozstrzelony')
    # Widok rozstrzelony ma te same elementy w tej samej kolejności; bez tej pewności zostaje automat.
    rozsuniete = rozsuniete if rozsuniete and len(rozsuniete) == len(zlozenie) else None
    czesci, bez_bryly = [], []
    for klucz, sztuki in arkusze.grupy.items():
        numery = [i for i, c in enumerate(zlozenie) if arkusze.numer(c) == arkusze.numery[klucz]]
        if numery:
            czesci.append(_czesc(klucz, len(sztuki), [zlozenie[i] for i in numery], [rozsuniete[i] for i in numery] if rozsuniete else None))
        else:
            bez_bryly.append((Tn(klucz[0]), len(sztuki), T(klucz[1])))
    return czesci, bez_bryly


def _czesc(klucz, ilosc, widoczne, rozsuniete):
    nazwa, material = klucz
    kupna = material in KUPNE
    return wspolna.Czesc(Tn(nazwa), _zlacz(widoczne), tuple(widoczne[0].kolor[:3]), '' if material == 'Kupne' else T(material), ilosc,
                         'zakup' if kupna else 'druk', wymiary=wspolna._wymiary(widoczne[0].bryla), rozsunieta=_zlacz(rozsuniete) if rozsuniete else None)


def _zlacz(elementy):
    return elementy[0].bryla if len(elementy) == 1 else Part.makeCompound([c.bryla for c in elementy])


def _zapis_instrukcji(arkusze):
    """Instrukcja z rzutami i rysunkiem każdej części zostaje osobnym zapisem w tym samym oknie."""
    return (T('Instrukcja montażu (HTML)…'), T('Zapisuje rzuty, wykaz, kolejność montażu i rysunek każdej części w jednym pliku.'),
            lambda: _zapisz_instrukcje(arkusze))


def _zapisz_instrukcje(arkusze):
    from stw_podglad import QtWidgets
    plik, _ = QtWidgets.QFileDialog.getSaveFileName(None, T('Zapisz instrukcję montażu'), 'statywy_montaz.html', 'HTML (*.html)')
    if plik:
        zapisz_html(arkusze, plik if plik.lower().endswith('.html') else plik + '.html')
