# SPDX-License-Identifier: MIT
"""Rysunki: kierunek rzutów, pełne obrysy, odnośniki i nazwy pozycji w trzech językach."""
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import re
import unittest
from unittest import mock
import Part
import stw_jezyk
import stw_arkusze as arkusze
import stw_montaz as m
import stw_rzuty as r
import stw_przegub as pg
import stw_system_wymiary as wym
from stw_galeria import KARTY
from stw_projekty import nastawy_karty
from stw_uchwyty import ZACISKI


def ramka(linie):
    xs, ys = zip(*[q for linia in linie for q in linia])
    return min(xs), max(xs), min(ys), max(ys)


def dlugosc(linie):
    return sum(((a[0]-b[0])**2+(a[1]-b[1])**2)**.5 for linia in linie for a, b in zip(linia, linia[1:]))


class Rzuty(unittest.TestCase):
    def test_pion_modelu_jest_pionem_rysunku(self):
        # Słup 10 × 20 × 100 mm: do 3.2 wszystkie rzuty leżały na boku.
        slup = Part.makeBox(10, 20, 100)
        for nazwa, szer, wys in (('Przód', 10, 100), ('Bok', 20, 100), ('Góra', 10, 20)):
            linie, _ = r.linie_rzutu([slup], r.obrot_do_widoku(r.KIERUNKI[nazwa]))
            x0, x1, y0, y1 = ramka(linie)
            self.assertAlmostEqual(x1-x0, szer, places=3, msg=nazwa)
            self.assertAlmostEqual(y1-y0, wys, places=3, msg=nazwa)
        x0, x1, y0, y1 = ramka(r.linie_rzutu([slup], r.obrot_do_widoku(r.KIERUNKI['Izometria']))[0])
        self.assertGreater(y1-y0, 2*(x1-x0))

    def test_gora_modelu_jest_u_gory(self):
        # Oś Y w SVG rośnie w dół, więc wyższy punkt ma mniejszą współrzędną.
        stozek = Part.makeCone(20, 2, 50)
        linie, _ = r.linie_rzutu([stozek], r.obrot_do_widoku(r.KIERUNKI['Przód']))
        _, _, y0, y1 = ramka(linie)
        szer_u_gory = [x for linia in linie for x, y in linia if y < y0+.01]
        self.assertLess(max(szer_u_gory)-min(szer_u_gory), 5)
        self.assertAlmostEqual(y0, -50, places=2)

    def test_przod_patrzy_od_strony_minus_y(self):
        blizej, dalej = Part.makeBox(10, 1, 10, r.V(0, -50, 0)), Part.makeBox(8, 1, 8, r.V(1, 50, 1))
        self.assertAlmostEqual(dlugosc(r.linie_rzutu([blizej, dalej], r.obrot_do_widoku(r.KIERUNKI['Przód']))[0]), 40, delta=.1)

    def test_walec_ma_caly_obrys(self):
        walec = Part.makeCylinder(10, 30)
        for kat in (0, 37):
            walec.rotate(r.V(), r.V(0, 0, 1), kat)
            linie, _ = r.linie_rzutu([walec], r.obrot_do_widoku(r.KIERUNKI['Przód']))
            for x in (-10, 10):
                boki = [linia for linia in linie if all(abs(q[0]-x) < .01 for q in linia)]
                self.assertAlmostEqual(dlugosc(boki), 30, delta=.1, msg=(kat, x))

    def test_kazda_pozycja_ma_jeden_numer(self):
        p = wym.sprawdz_system({})[0]
        elementy = m.widok(p)[0]
        numery = arkusze.arkusze_systemu(p).numery
        lista = [numery[m.nazwa(c), c.material] for c in elementy]
        tekst = r.svg(elementy, numery=lista)
        self.assertEqual(sorted(map(int, re.findall(r'>(\d+)</text>', tekst))), sorted(set(lista)))
        # Kółka w jednej kolumnie nie zachodzą na siebie.
        wysokosci = {}
        for x, y in re.findall(r'<circle cx="([\d.]+)" cy="([\d.]+)" r="12', tekst):
            wysokosci.setdefault(x, []).append(float(y))
        for kolumna in wysokosci.values():
            kolumna.sort()
            self.assertGreaterEqual(min(b-a for a, b in zip(kolumna, kolumna[1:])), 24)


WSPOLNE_SLOWA = {'adapter', 'elastomer'}       # takie same po polsku i po angielsku


def polskie_slowa(nazwa, tlumaczenie):
    """Słowa, które po tłumaczeniu zostały bez zmian."""
    slowa = re.findall(r'[^\W\d_]*[a-ząćęłńóśźż]{3,}', nazwa)
    return [s for s in slowa if s in re.findall(r'[^\W\d_]+', tlumaczenie) and s.lower() not in WSPOLNE_SLOWA]


class Nazwy(unittest.TestCase):
    def sprawdz_nazwy(self, nazwy):
        for kod in ('en', 'ru'):
            with mock.patch.object(stw_jezyk, 'jezyk', lambda kod=kod: kod):
                for nazwa in nazwy:
                    self.assertEqual(polskie_slowa(nazwa, stw_jezyk.Tn(nazwa)), [], (kod, nazwa))

    def test_wykaz_zestawow_bez_polskich_nazw_w_innych_jezykach(self):
        nazwy = set()
        for rodzaj in wym.RODZAJE:
            for przegub in pg.ZLACZA:
                for mech, moc, sruba in ((0, 0, 'Stalowa M8'), (1, 2, 'Stalowa M6'), (0, 1, 'Drukowana M12×1,75')):
                    p = {**wym.DOMYSLNE_SYS, 'WstawkiSys': 'Tak', 'RodzajSys': rodzaj, 'ZlaczeSys': przegub, 'MechanizmTelSys': wym.MECHANIZMY_TEL[mech],
                         'MocowanieSys': wym.MOCOWANIA_SYS[moc], 'SrubaZacisku': sruba, 'GumaBlatu': 2.*mech}
                    nazwy |= {n for nazwa, material in arkusze.arkusze_systemu(p).grupy for n in (nazwa, material)}
        self.assertGreater(len(nazwy), 30)
        self.sprawdz_nazwy(nazwy)

    def test_wykaz_pozostalych_projektow_bez_polskich_nazw_w_innych_jezykach(self):
        for karta, (_, rodzaj, *_) in KARTY.items():
            if rodzaj not in ('system', 'model'):
                nastawy = nastawy_karty(karta)
                odmiany = [nastawy] if rodzaj != 'uchwyt' else [{**nastawy, 'ZaciskTel': zacisk} for zacisk in ZACISKI]
                with self.subTest(karta=karta):
                    self.sprawdz_nazwy({n for o in odmiany for klucz in arkusze.ARKUSZE[rodzaj](o).grupy for n in klucz})

    def test_wykaz_statywu_mowi_co_kupic(self):
        grupy = arkusze.arkusze_statywu(nastawy_karty('statyw_heavy')).grupy
        kupne = {nazwa: len(sztuki) for (nazwa, material), sztuki in grupy.items() if material == 'Kupne'}
        self.assertEqual(kupne, {'Śruba M4×35 – zawias górny': 3, 'Śruba M4×35 – zawias dolny': 3, 'Nakrętka M4 – w pokrętle': 6, 'Podkładka M4': 6})
