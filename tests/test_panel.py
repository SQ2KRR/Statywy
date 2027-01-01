# SPDX-License-Identifier: MIT
"""Panel 3.0: galeria, rodzaje projektów i tłumaczenia nowych napisów. Sam panel sprawdza próba w FreeCAD z oknem."""
import ast
import json
import os
import sys
import unittest
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import stw_panel as sp
from statywy_wymiary import OPCJE, WARIANTY
from stw_mikrofony import OPCJE_MIK
from stw_system import OPCJE_SYS

KATALOG = Path(sp.__file__).parent


class Galeria(unittest.TestCase):
    def test_kazda_karta_ma_obrazek_i_poprawne_nastawy(self):
        for klucz, (_, rodzaj, zmiany, nazwa, opis) in sp.KARTY.items():
            self.assertTrue((sp.GALERIA_KATALOG / f'{klucz}.png').exists(), klucz)
            self.assertIn(rodzaj, sp.OBIEKTY, klucz)
            nastawy = sp.nastawy_karty(klucz)
            if rodzaj == 'statyw':
                self.assertIn(zmiany['wariant'], WARIANTY)
                self.assertEqual(nastawy[1]['Bieznik'] in OPCJE['Bieznik'], True)
                continue
            opcje = {'system': OPCJE_SYS, 'mikrofon': OPCJE_MIK}.get(rodzaj, {})
            for k, v in zmiany.items():
                self.assertIn(v, opcje[k], (klucz, k))
                self.assertEqual(nastawy[k], v)

    def test_uchwyt_z_przekladnia_jest_osobna_karta(self):
        karta = sp.KARTY['tel_przekladnia']
        self.assertEqual(karta[2]['MechanizmTelSys'], 'Przekładnia zębata i gumka')

    def test_kazdy_rodzaj_ma_polecenie_druku(self):
        self.assertEqual(set(sp.POLECENIA_DRUKU), set(sp.OBIEKTY))


class Tlumaczenia(unittest.TestCase):
    def napisy(self):
        wynik = set()
        for plik in ('stw_panel.py', 'stw_polecenia.py', 'stw_dokumentacja.py'):
            for x in ast.walk(ast.parse((KATALOG / plik).read_text(encoding='utf-8'))):
                if isinstance(x, ast.Call) and getattr(x.func, 'id', '') == 'T' and x.args and isinstance(x.args[0], ast.Constant):
                    wynik.add(x.args[0].value)
        for grupa, karty in sp.GALERIA:
            wynik |= {grupa, *(k[3] for k in karty), *(k[4] for k in karty)}
        return wynik

    def test_nowe_napisy_maja_tlumaczenia_z_tymi_samymi_polami(self):
        for kod in ('en', 'ru'):
            katalog = json.loads((KATALOG / 'jezyki' / f'{kod}.json').read_text(encoding='utf-8'))
            for napis in self.napisy():
                self.assertIn(napis, katalog, (kod, napis))
                self.assertEqual(napis.count('{0}'), katalog[napis].count('{0}'), (kod, napis))


class ModulJezyka(unittest.TestCase):
    def test_kopia_wspolnego_modulu(self):
        import stw_jezyk
        for nazwa in ('przycisk_jezyka', 'wybierz_jezyk', 'zapytaj_o_restart', 'sciezka_flagi', 'dodaj_menu_jezyka', 'Lista', 'Tn'):
            self.assertTrue(callable(getattr(stw_jezyk, nazwa)), nazwa)
        self.assertEqual(set(stw_jezyk.FLAGI), {'', 'pl', 'en', 'ru'})
        self.assertEqual(stw_jezyk.WSPOLNE, 'User parameter:BaseApp/Preferences/Mod/SQ2KRR')

    def test_flaga_jest_poprawnym_svg(self):
        import xml.dom.minidom
        import stw_jezyk
        for kod in stw_jezyk.FLAGI:
            xml.dom.minidom.parseString(open(stw_jezyk.sciezka_flagi(kod), encoding='utf-8').read())


if __name__ == '__main__':
    unittest.main()
