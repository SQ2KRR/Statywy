# SPDX-License-Identifier: MIT
"""Edytor uchwytu telefonu na statyw: pola, widoki i podsumowanie."""
from stw_bryly import V
from stw_edytor import ZESTAW_KOLOROW, Edytor, Nastawy
from stw_jezyk import T
from stw_podglad import QtCore, QtWidgets
from stw_uchwyty import (BEZ_ADAPTERA, DRUKOWANE, ETYKIETY_TEL, KOLORY_ROL_TEL, NA_G12, NAZWY, OPCJE_TELEFONU, PARAMETRY_TELEFONU, PODPOWIEDZI_TEL, generuj_uchwyt, opis)
from statywy_wymiary import LUZ_WLASNY

KOLOR_TELEFONU = (.16, .19, .23)
RUCHOME = ('Suwak', 'Nakladka_prawa', 'Wstawka_prawa', 'Pokretlo')
_KOLORY = tuple(k for pola in KOLORY_ROL_TEL.values() for k in pola)
_SZCZEKA = {'SzerokoscTel', 'GruboscTel', 'SkokTel', 'LuzTel', 'GumaTel', 'ZaciskTel', 'WstawkiTel', 'MaterialTel'}
POLA_CZESCI = {'Korpus': _SZCZEKA | {'DlugoscTel', 'KolorTel'}, 'Suwak': _SZCZEKA | {'KolorSuwakaTel'},
               'Adapter': {'DlugoscTel', 'MocowanieTel', 'LuzGwintuTel', 'GwintTel', 'MaterialTel', 'KolorTel'},
               **dict.fromkeys(('Nakladka_lewa', 'Nakladka_prawa'), {'GruboscTel', 'GumaTel', 'MaterialGumyTel', 'KolorGumyTel'}),
               **dict.fromkeys(('Sprezyna_1', 'Sprezyna_3'), {'SprezynaTel', 'ZaciskTel', 'MaterialSprezynyTel', 'KolorDetaliTel'}),
               **dict.fromkeys(('Wstawka_lewa', 'Wstawka_prawa'), {'WstawkiTel', 'GruboscTel', 'KolorWstawekTel', 'MaterialTel'}),
               'Pokretlo': {'WstawkiTel', 'ZaciskTel', 'KolorDetaliTel', 'MaterialTel'}}

NASTAWY = Nastawy(
    parametry=PARAMETRY_TELEFONU, opcje=OPCJE_TELEFONU, etykiety=ETYKIETY_TEL, podpowiedzi=PODPOWIEDZI_TEL, kolory_rol=KOLORY_ROL_TEL,
    sekcje=((T('Najważniejsze'), True, ('ZaciskTel', 'MocowanieTel', 'SzerokoscTel', 'DlugoscTel', 'GruboscTel')),
            (T('Wygląd i kolory'), True, (ZESTAW_KOLOROW, 'WstawkiTel', *_KOLORY)),
            (T('Dopasowanie'), False, ('SkokTel', 'LuzTel', 'GumaTel', 'SprezynaTel', 'LuzGwintuTel', 'GwintTel')),
            (T('Druk i materiały'), False, ('GrupowanieTel', 'MaterialTel', 'MaterialGumyTel', 'MaterialSprezynyTel', 'StolTel', 'StolDlTel'))),
    podstawowe=frozenset({'ZaciskTel', 'MocowanieTel', 'SzerokoscTel', 'DlugoscTel', 'GruboscTel', 'WstawkiTel', 'SkokTel', 'LuzGwintuTel', 'GwintTel', 'GrupowanieTel',
                          'MaterialTel', 'MaterialGumyTel'}))


class EdytorUchwytu(Edytor):
    NASTAWY = NASTAWY
    KAMERA = (-55., 28.)

    def potrzebne(self, p):
        zbedne = set()
        if p['ZaciskTel'] != DRUKOWANE:
            zbedne |= {'SprezynaTel', 'MaterialSprezynyTel'}
        if p['MocowanieTel'] != NA_G12:
            zbedne |= {'LuzGwintuTel', 'GwintTel'}
        if p['LuzGwintuTel'] != LUZ_WLASNY:
            zbedne.add('GwintTel')
        if p['WstawkiTel'] == 'Nie':
            zbedne |= {'KolorWstawekTel'} | ({'KolorDetaliTel'} if p['ZaciskTel'] != DRUKOWANE else set())
        return self.wszystkie-zbedne

    def pola_widoku(self, widok):
        return POLA_CZESCI.get(widok)

    def pod_podgladem(self):
        self.otwarcie = QtWidgets.QSlider(QtCore.Qt.Horizontal)
        self.otwarcie.setRange(0, 100)
        self.otwarcie.setToolTip(T('Rozsuwa suwak w podglądzie. Nie zmienia części.'))
        self.otwarcie.valueChanged.connect(lambda *_: self.czas.start(60))
        return [self.otwarcie]

    def widoki(self, p):
        zlozenia = [(T('Złożenie z telefonem'), 'CALOSC'), (T('Złożenie bez telefonu'), 'CZESCI')]
        return zlozenia+[(T(NAZWY[c.nazwa]), c.nazwa) for c in self.czesci(p)]

    def bryly(self, widok, p, dokladnie):
        czesci, telefon, metal, _ = generuj_uchwyt(p, dokladnie)
        self.otwarcie.setVisible(widok in ('CALOSC', 'CZESCI'))
        if widok in POLA_CZESCI:
            return [(c.bryla, c.kolor) for c in czesci if c.nazwa == widok]
        skok = V(p['SkokTel']*self.otwarcie.value()/100, 0, 0)
        # Sprężyn i okuć w otwartym uchwycie nie rysujemy, bo ich odkształcenia nikt nie liczył.
        otwarty = skok.x > 0
        wynik = [(c.bryla.translated(skok) if c.nazwa in RUCHOME else c.bryla, c.kolor) for c in czesci if not (otwarty and c.nazwa.startswith('Sprezyna'))]
        okucia = [] if otwarty else [(c.bryla, c.kolor) for c in metal if c.bryla is not None]
        return wynik+okucia+([(telefon, KOLOR_TELEFONU)] if widok == 'CALOSC' else [])

    def dorysowac(self, widok, p):
        return widok == 'Adapter' and p['MocowanieTel'] == NA_G12

    def czesci(self, p):
        return generuj_uchwyt(p, False)[0]

    def opis(self, p):
        wiersze = [opis(p, generuj_uchwyt(p, False)[3]), T('Sprężyny i nośność wymagają prób.')]
        return wiersze if p['MocowanieTel'] != BEZ_ADAPTERA else wiersze+[T('Bez adaptera uchwyt przykręca się dwiema śrubami M4 przez otwory w płycie.')]
