# SPDX-License-Identifier: MIT
"""Polecenia paska i menu. Wszystko prowadzi do jednego panelu bocznego."""
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui

from stw_jezyk import T

IKONY = Path(__file__).with_name('ikony')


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
    from stw_panel import rodzaj_obiektu
    return next((x for x in Gui.Selection.getSelection() if rodzaj_obiektu(x)), None)


def _do_druku():
    obj = _zaznaczony()
    panel = _panel(edytuj=obj) if obj is not None else _panel()
    panel.do_druku()


def _edytuj_zaznaczony():
    _panel(edytuj=_zaznaczony())


def _modele_mikrofonow():
    from stw_modele_mikrofonow_gui import wybierz_model
    return wybierz_model()


def polecenia():
    from stw_panel import GALERIA
    wynik = {
        'Statywy_Panel': _Polecenie(T('Panel Statywów'), T('Otwiera panel boczny: wybór projektu z obrazkami, wymiary z podglądem i druk.'),
                                    IKONY / 'statywy.svg', _panel),
        'Statywy_DoDruku': _Polecenie(T('Do druku (3MF)'), T('Układa części zaznaczonego albo edytowanego projektu na stołach i zapisuje 3MF.'),
                                      IKONY / 'druk.svg', _do_druku),
    }
    wynik['Statywy_ModeleMikrofonow'] = _Polecenie(T('Modele mikrofonów – Soyuz / Shure'), T('Wstawia model odniesienia do aktywnego dokumentu.'), IKONY / 'galeria' / 'mik_butelka.png', _modele_mikrofonow)
    menu_nowy = []
    for grupa, karty in GALERIA:
        nazwy = []
        for klucz, _, _, nazwa, opis in karty:
            wynik[f'Statywy_Nowy_{klucz}'] = _Polecenie(T(nazwa), T(opis), IKONY / 'galeria' / f'{klucz}.png',
                                                        lambda k=klucz: _panel(karta=k))
            nazwy.append(f'Statywy_Nowy_{klucz}')
        menu_nowy.append((T(grupa), nazwy))
    # Stare nazwy poleceń zostają dla makr i skrótów; otwierają teraz panel zamiast osobnego okna.
    for nazwa, karta in (('Statywy_MiniQFH', 'statyw_mini'), ('Statywy_Uchwyt', 'tel_statyw'),
                         ('Statywy_Mikrofon', 'mik_studyjny'), ('Statywy_System', 'sys_zacisk')):
        wynik[nazwa] = _Polecenie(T('Nowy projekt'), T('Otwiera panel Statywów z nowym projektem.'), IKONY / 'statywy.svg',
                                  lambda k=karta: _panel(karta=k))
    for nazwa in ('Statywy_Zmien', 'Statywy_ZmienUchwyt', 'Statywy_ZmienMikrofon', 'Statywy_ZmienSystem'):
        wynik[nazwa] = _Polecenie(T('Edytuj zaznaczony projekt'), T('Otwiera zaznaczony projekt w panelu Statywów.'),
                                  IKONY / 'statywy.svg', _edytuj_zaznaczony)
    return wynik, menu_nowy


def zarejestruj(srodowisko):
    import statywy_gui
    wynik, menu_nowy = polecenia()
    statywy_gui.zarejestruj(pomin=set(wynik))   # zostają polecenia druku i eksportu poszczególnych rodzajów
    for nazwa, polecenie in wynik.items():
        Gui.addCommand(nazwa, polecenie)
    srodowisko.appendToolbar('Statywy', ['Statywy_Panel', 'Statywy_DoDruku'])
    srodowisko.appendMenu(srodowisko.MenuText, ['Statywy_Panel', 'Separator'])
    for grupa, nazwy in menu_nowy:
        srodowisko.appendMenu([srodowisko.MenuText, T('Nowy'), grupa], nazwy)
    srodowisko.appendMenu(srodowisko.MenuText, ['Separator', 'Statywy_ModeleMikrofonow', 'Statywy_DoDruku', 'Statywy_Zapisz3MF'])
