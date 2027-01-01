# SPDX-License-Identifier: MIT
"""Polecenia paska i menu. Wszystko prowadzi do jednego panelu bocznego."""
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui

from stw_galeria import GALERIA, obrazek
from stw_jezyk import T

IKONY = Path(__file__).with_name('ikony')
# Dawne nazwy poleceń zostają dla makr i skrótów klawiszowych; otwierają ten sam panel.
DAWNE_NOWE = {'Statywy_MiniQFH': 'statyw_mini', 'Statywy_Uchwyt': 'tel_statyw', 'Statywy_Mikrofon': 'mik_studyjny', 'Statywy_System': 'sys_zacisk',
              'Statywy_ModeleMikrofonow': 'mik_soyuz'}
DAWNE_EDYCJI = ('Statywy_Zmien', 'Statywy_ZmienUchwyt', 'Statywy_ZmienMikrofon', 'Statywy_ZmienSystem')
DAWNE_DRUKU = ('Statywy_Produkcja', 'Statywy_DrukUchwytu', 'Statywy_DrukMikrofonu', 'Statywy_DrukSystemu', 'Statywy_Zapisz3MF',
               'Statywy_EksportSoyuz')


class _Polecenie:
    def __init__(self, tekst, podpowiedz, ikona, dzialanie):
        self._zasoby = {'MenuText': tekst, 'ToolTip': podpowiedz, 'Pixmap': str(ikona)}
        self._dzialanie = dzialanie

    def GetResources(self):
        return self._zasoby

    def IsActive(self):
        return True

    def Activated(self, *_):
        self._dzialanie()


def _panel(**argumenty):
    from stw_panel import pokaz_panel
    return pokaz_panel(**argumenty)


def _zaznaczony():
    from stw_projekty import rodzaj_obiektu
    return next((x for x in Gui.Selection.getSelection() if rodzaj_obiektu(x)), None)


def _do_druku():
    from stw_eksport_gui import eksport_dokumentu
    if not eksport_dokumentu(App.ActiveDocument):
        _panel().do_druku()


def polecenia():
    """({nazwa: polecenie}, [(grupa menu „Nowy”, nazwy poleceń)])"""
    druk = _Polecenie(T('Pliki do druku (3MF)…'), T('Układa części na stołach, dzieli je według kolorów i zapisuje 3MF.'), IKONY / 'druk.svg', _do_druku)
    edycja = _Polecenie(T('Edytuj zaznaczony projekt'), T('Otwiera zaznaczony projekt w panelu Statywów.'), IKONY / 'statywy.svg', lambda: _panel(edytuj=_zaznaczony()))
    wynik = {
        'Statywy_Panel': _Polecenie(T('Panel Statywów'), T('Otwiera panel boczny: wybór projektu z obrazkami, wymiary z podglądem i druk.'), IKONY / 'statywy.svg', _panel),
        'Statywy_DoDruku': druk,
        **dict.fromkeys(DAWNE_DRUKU, druk), **dict.fromkeys(DAWNE_EDYCJI, edycja)}
    menu_nowy = []
    for grupa, karty in GALERIA:
        for klucz, _, _, nazwa, opis in karty:
            wynik[f'Statywy_Nowy_{klucz}'] = _Polecenie(T(nazwa), T(opis), obrazek(klucz), lambda k=klucz: _panel(karta=k))
        menu_nowy.append((T(grupa), [f'Statywy_Nowy_{klucz}' for klucz, *_ in karty]))
    wynik.update({nazwa: wynik[f'Statywy_Nowy_{karta}'] for nazwa, karta in DAWNE_NOWE.items()})
    return wynik, menu_nowy


def zarejestruj(srodowisko):
    wynik, menu_nowy = polecenia()
    for nazwa, polecenie in wynik.items():
        Gui.addCommand(nazwa, polecenie)
    srodowisko.appendToolbar('Statywy', ['Statywy_Panel', 'Statywy_DoDruku'])
    srodowisko.appendMenu(srodowisko.MenuText, ['Statywy_Panel', 'Separator'])
    for grupa, nazwy in menu_nowy:
        srodowisko.appendMenu([srodowisko.MenuText, T('Nowy'), grupa], nazwy)
    srodowisko.appendMenu(srodowisko.MenuText, ['Separator', 'Statywy_DoDruku'])
