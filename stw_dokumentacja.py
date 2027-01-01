# SPDX-License-Identifier: MIT
"""Dokumentacja projektu Statywów we wspólnym układzie dodatków SQ2KRR.

Części biorą się z tych samych generatorów, z których powstaje obiekt w dokumencie, więc rysunek złożeniowy,
wykaz i zakupy nie mogą się rozejść z modelem. Instrukcja zestawu systemowego z rysunkami podzespołów
(stw_montaz.dokumentacja) zostaje osobnym zapisem w tym samym oknie.
"""
from collections import OrderedDict

import Part

import stw_dokumentacja_wspolna as wspolna
from stw_jezyk import T
from statywy_wymiary import WERSJA

# Nazwy części w generatorach są identyfikatorami bez polskich znaków; na rysunku i w wykazie mają być słowami.
NAZWY = {'Uchwyt_wkladki': 'Uchwyt wkładki', 'Nakladka_lewa': 'Nakładka lewa', 'Nakladka_prawa': 'Nakładka prawa', 'Pokretlo': 'Pokrętło',
         'Noga': 'Noga', 'Stopka': 'Stopka', 'Podeszwa': 'Podeszwa', 'Podstawa': 'Podstawa'}
KUPNE = ('Kupne', 'Elastomer', 'Filc/TPU')
# Kolejność odpowiada statywy.zlozenie: podstawa, a potem dla każdej z trzech nóg te same elementy.
NOGA_STATYWU = ('Śruba górna', 'Noga', None, 'Stopka', 'Podeszwa', 'Śruba dolna', None)
STALOWE = ('Śruba górna', 'Śruba dolna', 'Nakrętka górna', 'Nakrętka dolna')


def _nazwa(identyfikator):
    rdzen = identyfikator.split('_')[0] if identyfikator.rsplit('_', 1)[-1].isdigit() else identyfikator
    return T(NAZWY.get(rdzen) or rdzen.replace('_', ' '))


def _zlacz(bryly):
    return bryly[0] if len(bryly) == 1 else Part.makeCompound(bryly)


def _pozycje(elementy, rozsuniete=None):
    """Jedna pozycja wykazu na nazwę i materiał, jak w wykazie zestawu; sztuki jednej pozycji są na rysunku razem."""
    grupy = OrderedDict()
    for numer, (nazwa, material, bryla, kolor) in enumerate(elementy):
        grupy.setdefault((nazwa, material), []).append((bryla, kolor, rozsuniete[numer] if rozsuniete else None))
    wynik = []
    for (nazwa, material), sztuki in grupy.items():
        kupna = material in KUPNE
        wynik.append(wspolna.Czesc(nazwa, _zlacz([b for b, _, _ in sztuki]), tuple(sztuki[0][1][:3]), '' if material == 'Kupne' else material,
                                   len(sztuki), 'zakup' if kupna else 'druk', wymiary=wspolna._wymiary(sztuki[0][0]),
                                   rozsunieta=_zlacz([r for _, _, r in sztuki]) if rozsuniete else None))
    return wynik


def _statyw(obj):
    import statywy
    from statywy_wymiary import kolor_czesci, material_czesci
    p, o, _ = statywy.odczytaj(obj)
    cz = statywy.generuj(p, o, bool(obj.GwintRzeczywisty))
    w = cz['w']
    # Dokumentacja pokazuje statyw rozłożony do pracy, także gdy obiekt jest akurat ułożony do druku.
    zlozone = statywy.zlozenie(p, cz, 'Rozłożony', o)
    noga = [n or (('Pokrętło' if zlacze['motylek'] else 'Nakrętka') + koniec)
            for n, zlacze, koniec in zip(NOGA_STATYWU, (None, None, w.g, None, None, None, w.d), ('', '', ' górna', '', '', '', ' dolna'))]
    nazwy = ['Podstawa'] + noga * 3
    if len(nazwy) != len(zlozone):
        nazwy = [T('Część {0}').format(i + 1) for i in range(len(zlozone))]      # generator zmienił skład: wykaz zostaje prawdziwy, choć bez nazw
    klucze = {'Podstawa': 'Podstawa', 'Noga': 'Nogi', 'Stopka': 'Stopki', 'Podeszwa': 'Podeszwy', 'Pokrętło górna': 'PokretlaGora', 'Pokrętło dolna': 'PokretlaDol'}
    elementy = []
    for nazwa, (bryla, kolor) in zip(nazwy, zlozone):
        material = 'Kupne' if nazwa in STALOWE else material_czesci(o, klucze[nazwa]) if nazwa in klucze else ''
        elementy.append((T(nazwa.replace('Pokrętło górna', 'Pokrętło górne').replace('Pokrętło dolna', 'Pokrętło dolne')), material, bryla, kolor))
    return _pozycje(elementy), [], [], None


def _system(obj):
    import stw_montaz
    import stw_system as s
    p = s.odczytaj_system(obj)
    zlozone, _ = stw_montaz.widok(p, dokladny=True)
    rozsuniete, _ = stw_montaz.widok(p, True, dokladny=True)
    elementy = [(T(stw_montaz.nazwa(c)), c.material, c.bryla, c.kolor) for c in zlozone]
    bez_bryly = OrderedDict()
    drukowane, okucia, zapas, _ = stw_montaz.model(p)
    for c in okucia + zapas:
        if c.bryla is None:
            bez_bryly[(c.nazwa, c.material)] = bez_bryly.get((c.nazwa, c.material), 0) + 1
    dodatkowe = [(T(nazwa), ilosc, material) for (nazwa, material), ilosc in bez_bryly.items()]
    zapis = (T('Instrukcja zestawu (HTML)…'),
             T('Zapisuje instrukcję zestawu z rysunkami podzespołów: uchwytu telefonu, zacisku stołowego i okuć jednego przegubu.'),
             lambda: _zapisz_instrukcje(p))
    return _pozycje(elementy, [c.bryla for c in rozsuniete]), s.opis_systemu(s.sprawdz_system(p)[0]), dodatkowe, zapis


def _zapisz_instrukcje(p):
    import stw_montaz
    from stw_podglad import QtWidgets
    plik, _ = QtWidgets.QFileDialog.getSaveFileName(None, T('Zapisz instrukcję zestawu'), 'statywy_montaz.html', 'HTML (*.html)')
    if plik:
        stw_montaz.dokumentacja(p, plik if plik.lower().endswith('.html') else plik + '.html')


def _mikrofon(obj):
    from stw_mikrofony import generuj_mikrofon, odczytaj_mikrofon
    czesci, _, _ = generuj_mikrofon(odczytaj_mikrofon(obj), True)
    return _pozycje([(_nazwa(c.nazwa), c.material, c.bryla, c.kolor) for c in czesci]), [], [], None


def _uchwyt(obj):
    from stw_uchwyty import generuj_uchwyt, odczytaj_uchwyt
    czesci, _, metal, _ = generuj_uchwyt(odczytaj_uchwyt(obj), True)
    elementy = [(_nazwa(c.nazwa), c.material, c.bryla, c.kolor) for c in czesci]
    elementy += [(T('Śruba albo pręt z okuciami'), 'Kupne', bryla, kolor) for bryla, kolor in metal]
    return _pozycje(elementy), [], [], None


RODZAJE = {'statyw': _statyw, 'system': _system, 'mikrofon': _mikrofon, 'uchwyt': _uchwyt}
# Nazwy grup właściwości zapisują się w dokumencie w języku, w którym powstał, więc ustawienia wybieramy przez wykluczenie.
POMIJANE = ('Widok', 'Stan', 'GwintRzeczywisty')


def dokument(rodzaj, obj):
    """(Dokument, dodatkowe zapisy do okna). Części stoją w układzie obiektu, razem z jego położeniem w dokumencie."""
    czesci, kroki, bez_bryly, zapis = RODZAJE[rodzaj](obj)
    polozenie = obj.getGlobalPlacement()
    for czesc in czesci:
        for pole in ('bryla', 'rozsunieta'):
            bryla = getattr(czesc, pole)
            if bryla is not None:
                kopia = bryla.copy()
                kopia.Placement = polozenie.multiply(kopia.Placement)
                setattr(czesc, pole, kopia)
    tabele = [(T('Materiały bez rysunku'), (T('Element'), T('Szt.'), T('Rodzaj')), bez_bryly)] if bez_bryly else []
    uwagi = [T('Nośności i siły docisku nikt nie mierzył. Sprawdź połączenia pod obciążeniem, zanim postawisz na statywie albo w uchwycie '
               'sprzęt, którego szkoda.')]
    dane = wspolna.Dokument(tytul=obj.Label, podtytul=T('Statywy {0}').format(WERSJA), opis=str(getattr(obj, 'Stan', '')), czesci=czesci,
                            parametry=wspolna.parametry_obiektu(obj, pomin=POMIJANE), kroki=kroki, tabele=tabele, uwagi=uwagi)
    return dane, ((zapis,) if zapis else ())
