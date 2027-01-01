# SPDX-License-Identifier: MIT
"""Edytor statywu: pola, widoki i podsumowanie."""
from statywy import GWINT, generuj, generuj_czesc, rozdziel, zlozenie
from statywy_wymiary import (CZESCI, DETALE, KOLORY_ROL, KONSTRUKCJE, KSZTALTY_STOPKI, LUZ_WLASNY, MOLETY, OPCJE, OPIS_OPCJI, OPIS_WARIANTOW, PARAMETRY, PRZEBIEGI,
                             WARIANTY, ZAKRESY, kolor_czesci, material_czesci, opis_statywu, wylicz, wzor_nogi)
from stw_edytor import GOTOWE, ZESTAW_KOLOROW, Edytor, Nastawy
from stw_jezyk import T
from stw_produkcja import Czesc, podglad, stoly

ZAKRESY_POL = {**ZAKRESY, 'SrubaGora': (3, 4), 'SrubaDol': (3, 4), 'KatStopki': (-45, 75), 'Relief': (.2, 4),
               'Mufa': (20, 200), 'StopkaSzer': (6, 200), 'MotylekSzer': (10, 100), 'MotylekSzerDol': (10, 100)}
_KAT, _SRUBA, _ZEBY = ('', ' °', 1, 1.), ('M', '', 0, 1.), ('', '', 0, 1.)
_WIDOKI = OPCJE['Widok']
# Wymiary, które zmieniają daną część; wspólne dla zawiasu są przy każdej z nich.
POLA_CZESCI = {
    'Podstawa': {'Wzmocnienie', 'Srednica', 'Plyta', 'Mufa', GWINT, 'Gwint', 'LuzGwintu', 'Kompensacja', 'MoletPodstawy', 'Podzialka', 'Relief', 'Kat', 'Jezyk', 'Ucho', 'Grubosc',
                 'Luz', 'Szczelina', 'SrubaGora', 'DlugoscGora', 'LebGora', 'NakretkaGora', 'MotylekSzer', 'LuzNakretki', 'Podkladka', 'Detale', 'StylPlyty'},
    'Nogi': {'Dlugosc', 'Szerokosc', 'ProfilNogi', 'BudowaNogi', 'PrzebiegNogi', 'ZwezenieNogi', 'SciankaNogi', 'ZebroNogi', 'RozstawZeber', 'Wzor', 'Podzialka', 'Relief',
             'Ramka', 'Grubosc', 'Jezyk', 'JezykDol', 'Ucho', 'UchoDol', 'Srednica', 'Szczelina', 'Luz', 'Kat', 'SrubaGora', 'SrubaDol', 'Detale'},
    'Stopki': {'Wzmocnienie', 'MotylekSzerDol', 'MoletStopek', 'Podzialka', 'Relief', 'KsztaltStopki', 'TypStopki', 'StopkaSzer', 'StopkaDl', 'StopkaGr', 'TPU', 'PioroSzer',
               'PioroWys', 'UchoDol', 'JezykDol', 'Grubosc', 'KatStopki', 'SrubaDol', 'DlugoscDol', 'LebDol', 'NakretkaDol', 'Luz', 'LuzNakretki', 'KieszenieStopek'},
    'Podeszwy': {'Bieznik', 'BieznikPodzialka', 'BieznikGlebokosc', 'KsztaltStopki', 'TypStopki', 'StopkaSzer', 'StopkaDl', 'StopkaGr', 'TPU', 'PioroSzer', 'PioroWys'},
    'PokretlaGora': {'PokretloGr', 'PokretloZeby', 'PokretloRelief', 'NakretkaGora', 'LebGora', 'SrubaGora', 'DlugoscGora', 'MotylekSzer', 'LuzNakretki', 'Podkladka', 'Jezyk', 'Ucho'},
    'PokretlaDol': {'PokretloGr', 'PokretloZeby', 'PokretloRelief', 'NakretkaDol', 'LebDol', 'SrubaDol', 'DlugoscDol', 'MotylekSzerDol', 'LuzNakretki', 'Podkladka', 'JezykDol', 'UchoDol'},
    'Pierscien': {'Detale', 'Srednica'},
    'Wstawki': {'Detale', 'Dlugosc', 'Srednica'},
}


def _osobno(rodzaj):
    """Pola „Tryb…”, „Material…” albo „Kolor…” wszystkich części, które je mają."""
    return tuple(rodzaj+k for k in CZESCI if rodzaj+k in OPCJE)


NASTAWY = Nastawy(
    parametry={k: (v, *ZAKRESY_POL[k], opis, podpowiedz) for k, v, opis, podpowiedz in PARAMETRY},
    opcje={**OPCJE, GWINT: ['Nie', 'Tak']},
    etykiety={**{k: v[0] for k, v in OPIS_OPCJI.items()}, GWINT: T('Gwint G 1/2')},
    podpowiedzi={**{k: v[1] for k, v in OPIS_OPCJI.items()}, **{k: podpowiedz for k, _, _, podpowiedz in PARAMETRY},
                 GWINT: T('Wycina gwint G 1/2. Bez niego zostaje gładki otwór i podgląd liczy się szybciej.')},
    sekcje=((T('Najważniejsze'), True, (GOTOWE, 'Srednica', 'Dlugosc', 'Kat', 'KsztaltStopki', 'Wzmocnienie', 'LuzGwintu', 'Kompensacja')),
            (T('Wygląd i kolory'), True, (ZESTAW_KOLOROW, 'Detale', *_osobno('Kolor'), 'Wzor', 'StylPlyty', 'MoletPodstawy', 'MoletStopek', 'KieszenieStopek', 'Bieznik', 'NakretkaGora', 'NakretkaDol')),
            (T('Nogi'), False, ('ProfilNogi', 'BudowaNogi', 'PrzebiegNogi', 'ZwezenieNogi', 'Szerokosc', 'SciankaNogi', 'ZebroNogi', 'RozstawZeber', 'Podzialka', 'Relief', 'Ramka')),
            (T('Stopki i podeszwy'), False, ('TypStopki', 'StopkaSzer', 'StopkaDl', 'StopkaGr', 'TPU', 'KatStopki', 'PioroSzer', 'PioroWys', 'BieznikPodzialka', 'BieznikGlebokosc')),
            (T('Śruby i pokrętła'), False, ('SrubaGora', 'DlugoscGora', 'LebGora', 'MotylekSzer', 'SrubaDol', 'DlugoscDol', 'LebDol', 'MotylekSzerDol', 'Podkladka', 'LuzNakretki',
                                            'PokretloGr', 'PokretloZeby', 'PokretloRelief')),
            (T('Podstawa i zawiasy'), False, ('Plyta', 'Mufa', GWINT, 'Gwint', 'Grubosc', 'Jezyk', 'Ucho', 'JezykDol', 'UchoDol', 'Luz', 'Szczelina')),
            (T('Druk i materiały'), False, ('Grupowanie', 'MaterialKonstrukcji', 'MaterialPokretel', 'MaterialPodeszew', 'Stol', 'StolDl', 'OdstepDruku', 'Priorytet', 'KatNawisu',
                                            'OrientacjaDruku', 'PodgladNawisow')),
            (T('Osobno dla każdej części'), False, (*_osobno('Material'), *_osobno('Tryb'))),
            ('', False, ('Widok',))),                      # ustawia je lista widoków nad podglądem
    podstawowe=frozenset({'Srednica', 'Dlugosc', 'Kat', 'KsztaltStopki', 'Wzmocnienie', 'LuzGwintu', 'Kompensacja', 'Detale', 'Wzor', 'StylPlyty', 'KieszenieStopek', 'MoletPodstawy', 'MoletStopek', 'Bieznik',
                          'NakretkaGora', 'NakretkaDol', 'ProfilNogi', 'BudowaNogi', 'PrzebiegNogi', 'ZwezenieNogi', 'Szerokosc', 'Podzialka', 'Relief', 'StopkaSzer', 'StopkaDl', 'TPU',
                          'DlugoscGora', 'DlugoscDol', 'MotylekSzer', 'MotylekSzerDol', 'Grupowanie', 'MaterialKonstrukcji', 'MaterialPokretel', 'MaterialPodeszew', 'Stol', 'StolDl'}),
    kolory_rol=KOLORY_ROL,
    # Wariant ustawia wymiary i kształt, a kolory zostają takie, jakie wybrano zestawem.
    gotowe={nazwa: {**wymiary, **{k: v for k, v in opcje.items() if not k.startswith('Kolor')}} for nazwa, (wymiary, opcje) in WARIANTY.items()},
    opis_gotowych=(T('Wariant statywu'), T('Gotowy zestaw wymiarów. Wpisuje wartości w pola poniżej; każdą możesz potem zmienić.\n')+'\n'.join(f'{T(k)}: {v}' for k, v in OPIS_WARIANTOW.items())),
    liczby={**dict.fromkeys(('Kat', 'KatStopki', 'KatNawisu'), _KAT), **dict.fromkeys(('SrubaGora', 'SrubaDol'), _SRUBA), 'PokretloZeby': _ZEBY, 'ZwezenieNogi': ('', ' %', 0, 1.)},
    automatyczne=frozenset({'PokretloZeby', 'PokretloRelief', 'BieznikPodzialka', 'BieznikGlebokosc'}))


class EdytorStatywu(Edytor):
    NASTAWY = NASTAWY

    def potrzebne(self, p):
        zbedne = {'Widok'}
        if p['LuzGwintu'] != LUZ_WLASNY:
            zbedne.add('Kompensacja')
        if p['Detale'] == 'Nie':
            zbedne |= {rodzaj+k for rodzaj in ('Tryb', 'Material', 'Kolor') for k in DETALE}
        if p['KsztaltStopki'] != KSZTALTY_STOPKI[2]:
            zbedne.add('KieszenieStopek')
        if p['KsztaltStopki'] != KSZTALTY_STOPKI[0]:
            zbedne.add('MoletStopek')
        if p['PrzebiegNogi'] == PRZEBIEGI[0]:
            zbedne.add('ZwezenieNogi')
        if p['BudowaNogi'] == KONSTRUKCJE[0]:
            zbedne |= {'ZebroNogi', 'RozstawZeber', 'SciankaNogi'}
        return self.wszystkie-zbedne

    def pola_widoku(self, widok):
        return POLA_CZESCI[widok] | {'Tryb'+widok, 'Kolor'+widok, 'Material'+widok} if widok in POLA_CZESCI else None

    def widoki(self, p):
        """Trzy widoki całości i każda drukowana część osobno."""
        _, o, _, _ = rozdziel(p)
        bez = set() if o['Detale'] == 'Tak' else set(DETALE)
        return [(T(w), w) for w in _WIDOKI]+[(nazwa, k) for k, (nazwa, _) in CZESCI.items() if k not in bez]

    def _wybrano_widok(self, *_):
        # Statyw w dokumencie stoi tak, jak na podglądzie: rozłożony, złożony albo rozłożony na stole drukarki.
        if self.widok.currentData() in _WIDOKI:
            self.pola['Widok'].wpisz(self.widok.currentData())
        super()._wybrano_widok()

    def pierwszy_widok(self, p):
        return p['Widok']

    def bryly(self, widok, p, dokladnie):
        p, o, gwint, _ = rozdziel(p)
        gwint = gwint and dokladnie
        # Molet i gwint to większość czasu liczenia, a w całości i tak ich nie widać.
        szybkie = dict(o, Wzor='Gładki') if not dokladnie and o['Wzor'] in MOLETY else o
        if widok in POLA_CZESCI:
            s = generuj_czesc(widok, p, szybkie, gwint)
            return [(s, kolor_czesci(o, widok))] if s is not None else []
        if widok == 'Do druku':
            return podglad(stoly(p, szybkie, generuj(p, szybkie, gwint)), p)
        return zlozenie(p, generuj(p, szybkie, gwint), widok, o)

    def dorysowac(self, widok, p):
        return widok == 'Nogi' and p['Wzor'] in MOLETY or widok == 'Podstawa' and p[GWINT] == 'Tak'

    def czesci(self, p):
        p, o, _, _ = rozdziel(p)
        w = wylicz(p, o)
        pomin = {k for k, z in (('PokretlaGora', w.g), ('PokretlaDol', w.d)) if not z['motylek']} | (set(DETALE) if o['Detale'] == 'Nie' else set())
        return [Czesc(k, material_czesci(o, k), None, kolor_czesci(o, k)) for k in CZESCI if k not in pomin]

    def opis(self, p):
        p, o, _, uwagi = rozdziel(p)
        wiersze = opis_statywu(p, wylicz(p, o))
        if o['Wzor'] != wzor_nogi(o):
            wiersze.append(T('Molet jest dostępny dla prostego wycinka walca; nowe profile są gładkie.'))
        if o['BudowaNogi'] != KONSTRUKCJE[0]:
            wiersze.append(T('Wzmocnienie/odciążenie geometryczne, bez potwierdzonej nośności.'))
        if o['OrientacjaDruku'] != OPCJE['OrientacjaDruku'][0]:
            wiersze.append(T('Uwaga: zmiana orientacji może zmienić wytrzymałość w kierunku warstw.'))
        return wiersze+([T('Program dopasuje:'), *uwagi] if uwagi else [])
