# SPDX-License-Identifier: MIT
"""Galeria, rodzaje projektów, opis pól edytorów i tłumaczenia. Samo okno sprawdza próba w FreeCAD z interfejsem."""
import ast
import json
import os
import struct
import sys
import unittest
from importlib import import_module
from pathlib import Path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import stw_galeria as g
import stw_projekty as pr
from stw_edytor import GOTOWE, ZESTAW_KOLOROW
from stw_kolory import KOLORY, ZESTAWY, pola_zestawu

KATALOG = Path(g.__file__).parent


def opis_pol(klucz):
    """`Nastawy` edytora danego rodzaju projektu."""
    return import_module(pr.rodzaj(klucz).edytor[0]).NASTAWY


class Galeria(unittest.TestCase):
    def test_kazda_karta_ma_obrazek_jednej_wielkosci(self):
        for klucz in g.KARTY:
            naglowek = Path(g.obrazek(klucz)).read_bytes()[:26]
            szer, wys, _, barwy = struct.unpack('>IIBB', naglowek[16:26])
            self.assertEqual((szer, wys), (448, 336), klucz)
            self.assertIn(barwy, (4, 6), f'{klucz}: tło ma być przezroczyste')
        self.assertEqual({p.stem for p in g.KATALOG.glob('*.png')}, set(g.KARTY))

    def test_nastawy_karty_sa_kompletne_i_poprawne(self):
        for klucz, (_, rodzaj, zmiany, _, _) in g.KARTY.items():
            nastawy, r = pr.nastawy_karty(klucz), pr.rodzaj(rodzaj)
            self.assertEqual(set(nastawy), set(r.domyslne), klucz)
            pola = opis_pol(rodzaj)
            for k, v in nastawy.items():
                if k in pola.opcje:
                    self.assertIn(v, pola.opcje[k], (klucz, k))
                elif k in pola.parametry:
                    self.assertTrue(pola.parametry[k][1] <= v <= pola.parametry[k][2], (klucz, k))
            for k in set(zmiany)-{'wariant', 'zestaw'}:
                self.assertEqual(nastawy[k], zmiany[k], (klucz, k))
            if 'zestaw' in zmiany:
                self.assertEqual({k: nastawy[k] for k in pola_zestawu(zmiany['zestaw'], r.kolory_rol)}, pola_zestawu(zmiany['zestaw'], r.kolory_rol))

    def test_mikrofony_sa_w_swojej_grupie(self):
        grupa = next(karty for nazwa, karty in g.GALERIA if nazwa == 'Mikrofony')
        self.assertEqual([k[0] for k in grupa[:2]], ['mik_soyuz', 'mik_shure'])
        # Od 4.1 obudowa Soyuz zastępuje kartę obudowy „butelka”; sam styl zostaje w edytorze obudowy.
        self.assertIn('mik_soyuz_druk', [k[0] for k in grupa])
        self.assertNotIn('mik_butelka', g.KARTY)
        self.assertEqual(len(g.SKROTY_GRUP), len(g.GALERIA))

    def test_szukanie_po_nazwie_opisie_i_grupie(self):
        self.assertTrue(g.pasuje('mik_soyuz', 'SOYUZ') and g.pasuje('mik_soyuz', 'mikrofony') and g.pasuje('sys_przejsciowka', '5/8'))
        self.assertFalse(g.pasuje('statyw_mini', 'telefon'))
        self.assertTrue(all(g.pasuje(k, '') for k in g.KARTY))


class Edytory(unittest.TestCase):
    def test_kazde_pole_jest_w_jednej_sekcji_i_ma_podpowiedz(self):
        for klucz in (*pr.CECHY, 'model'):
            n = opis_pol(klucz)
            w_sekcjach = [k for _, _, klucze in n.sekcje for k in klucze if k not in (GOTOWE, ZESTAW_KOLOROW)]
            wszystkie = {*n.parametry, *n.opcje, *n.teksty}
            self.assertEqual(len(w_sekcjach), len(set(w_sekcjach)), klucz)
            self.assertEqual(set(w_sekcjach), wszystkie, klucz)
            self.assertLessEqual(set(n.podstawowe), wszystkie, klucz)
            for k in wszystkie:
                self.assertTrue(n.podpowiedzi.get(k), (klucz, k))
                self.assertTrue(k in n.parametry or k in n.teksty or n.etykiety.get(k), (klucz, k))

    def test_gotowe_wymiary_i_kolory_pasuja_do_pol(self):
        for klucz in pr.CECHY:
            n = opis_pol(klucz)
            for nazwa, zmiany in n.gotowe.items():
                for k, v in zmiany.items():
                    self.assertTrue(v in n.opcje[k] if k in n.opcje else k in n.parametry, (klucz, nazwa, k))
            pola_kolorow = {k for k, v in n.opcje.items() if v == list(KOLORY)}
            self.assertEqual({k for pola in n.kolory_rol.values() for k in pola}, pola_kolorow, klucz)
            for zestaw in ZESTAWY:
                self.assertEqual(set(pola_zestawu(zestaw, n.kolory_rol)), pola_kolorow, (klucz, zestaw))


class Tlumaczenia(unittest.TestCase):
    def napisy(self):
        wynik = set()
        for plik in KATALOG.glob('*.py'):
            if plik.name in ('stw_jezyk.py', 'stw_wyglad.py'):         # wspólne moduły mają tłumaczenia przy sobie
                continue
            for x in ast.walk(ast.parse(plik.read_text(encoding='utf-8'))):
                if isinstance(x, ast.Call) and getattr(x.func, 'id', '') == 'T' and x.args and isinstance(x.args[0], ast.Constant):
                    wynik.add(x.args[0].value)
        for grupa, karty in g.GALERIA:
            wynik |= {grupa, *(k[3] for k in karty), *(k[4] for k in karty)}
        for klucz in (*pr.CECHY, 'model'):
            n = opis_pol(klucz)
            wynik |= {str(x) for pozycje in n.opcje.values() for x in pozycje if any(z.isalpha() for z in str(x))} | set(n.gotowe)
        return (wynik | set(g.SKROTY_GRUP) | set(ZESTAWY))-{''}

    def test_napisy_maja_tlumaczenia_z_tymi_samymi_polami(self):
        for kod in ('en', 'ru'):
            katalog = json.loads((KATALOG / 'jezyki' / f'{kod}.json').read_text(encoding='utf-8'))
            self.assertEqual(sorted(x for x in self.napisy() if x not in katalog), [], kod)
            for napis in self.napisy():
                for pole in ('{0}', '{1}', '{2}', '{0:g}', '{1:g}', '{0:.0f}'):
                    self.assertEqual(napis.count(pole), katalog[napis].count(pole), (kod, napis))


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
