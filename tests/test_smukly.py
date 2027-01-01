# SPDX-License-Identifier: MIT
"""Smukły statyw na śrubach M6 i M8: odmiany, zawias, dopasowanie wymiarów i plan druku."""
import itertools
import math
import os
import unittest
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import FreeCAD as App
import stw_smukly as s
from stw_bryly import OS_Y, V, obrocony
from stw_kratownica import szprychy
from stw_projekty import rodzaj
from stw_smukly_wymiary import (DOMYSLNE_SMU, G12, KRATOWNICA, ODMIANY_SMU, OPCJE_SMU, PANEL, PARAMETRY_SMU, STOPKI, UNC38, ZDERZAK, ZEBY, sprawdz_smukly)


def odmiana(nazwa, **zmiany):
    return {**DOMYSLNE_SMU, **ODMIANY_SMU[nazwa], **zmiany}


def kolizje(elementy, prog=.05):
    return [(a, b) for (a, x, _), (b, y, _) in itertools.combinations(elementy, 2) if x.BoundBox.intersect(y.BoundBox) and x.common(y).Volume > prog]


class Odmiany(unittest.TestCase):
    def test_odmiany_bez_poprawek_i_kolizji(self):
        for nazwa in ODMIANY_SMU:
            p = odmiana(nazwa)
            with self.subTest(odmiana=nazwa):
                self.assertEqual(sprawdz_smukly(p)[1], [])
                for c in s.zloz(p):
                    self.assertTrue(c.bryla.isValid() and len(c.bryla.Solids) == 1, c.nazwa)
                    self.assertAlmostEqual(c.na_stole.BoundBox.ZLength, c.bryla.BoundBox.ZLength if c.druk is None else c.druk.BoundBox.ZLength, places=3)
                for rozlozony in (True, False):
                    self.assertEqual(kolizje(s.elementy_zlozenia(p, False, rozlozony)), [], rozlozony)

    def test_gniazdo_na_nasze_anteny_i_uchwyty(self):
        for nazwa in ODMIANY_SMU:
            p = odmiana(nazwa, GoraSmu=G12)
            with self.subTest(odmiana=nazwa):
                czesci = s.zloz(p)
                self.assertNotIn('Tarcza', [c.nazwa for c in czesci])
                self.assertTrue(all(c.bryla.isValid() and len(c.bryla.Solids) == 1 for c in czesci))
                # Przewód ma przejść środkiem głowicy od góry do dołu.
                glowica = next(c.bryla for c in czesci if c.nazwa == 'Glowica')
                self.assertFalse(glowica.isInside(V(0, 0, -20), .1, True) or glowica.isInside(V(8, 0, -30), .1, True))
                self.assertEqual(kolizje(s.elementy_zlozenia(p, False)), [])


class Zawias(unittest.TestCase):
    def noga_pod_katem(self, p, kat):
        w = s.wymiary(p)
        noga = next(c.bryla for c in s.zloz(p, False) if c.nazwa == 'Noga_1')
        os = V(w['Ro'], 0, w['z_osi'])
        return obrocony(noga.translated(os*-1), p['KatSmu']-kat, OS_Y).translated(os)

    def test_noga_obraca_sie_swobodnie_i_opiera_o_zderzak(self):
        for nazwa, (zawias, opis) in itertools.product(ODMIANY_SMU, ((ZDERZAK, 'zderzak'), (ZEBY, 'zęby'))):
            p = sprawdz_smukly(odmiana(nazwa, ZawiasSmu=zawias))[0]
            glowica = next(c.bryla for c in s.zloz(p, False) if c.nazwa == 'Glowica')
            with self.subTest(odmiana=nazwa, zawias=opis):
                for kat in range(0, int(p['KatSmu']), 6):
                    self.assertLess(self.noga_pod_katem(p, kat).common(glowica).Volume, .05, kat)
                self.assertLess(self.noga_pod_katem(p, p['KatSmu']).common(glowica).Volume, .05)
                # Trochę dalej pięta nogi wchodzi w głowicę: to jest zderzak.
                self.assertGreater(self.noga_pod_katem(p, p['KatSmu']+2).common(glowica).Volume, .5)

    def test_zeby_daja_kat_podzielny_przez_szesc(self):
        for kat, wynik in ((20., 18.), (32., 30.), (34., 36.), (60., 60.)):
            self.assertEqual(sprawdz_smukly(odmiana('Mech', KatSmu=kat))[0]['KatSmu'], wynik)
        self.assertEqual(sprawdz_smukly(odmiana('Standardowy', KatSmu=33.))[0]['KatSmu'], 33.)


class Dopasowanie(unittest.TestCase):
    def test_skrajne_wymiary_daja_poprawne_czesci(self):
        for klucz, (_, dol, gora, *_) in PARAMETRY_SMU.items():
            if klucz.startswith(('Stol', 'Gwint')):
                continue
            for wartosc, nazwa in itertools.product((dol, gora), ('Standardowy', 'Mech')):
                with self.subTest(klucz=klucz, wartosc=wartosc, odmiana=nazwa):
                    czesci = s.zloz(odmiana(nazwa, **{klucz: wartosc}), False)
                    self.assertEqual([c.nazwa for c in czesci if not c.bryla.isValid() or len(c.bryla.Solids) != 1], [])

    def test_budowy_i_stopki_w_kazdym_polaczeniu(self):
        for budowa, stopka, sruba in itertools.product((PANEL, KRATOWNICA), STOPKI, ('M6', 'M8')):
            p = odmiana('Standardowy', BudowaSmu=budowa, StopkaSmu=stopka, SrubaSmu=sruba, GoraSmu=UNC38)
            with self.subTest(budowa=budowa, stopka=stopka, sruba=sruba):
                self.assertEqual(kolizje(s.elementy_zlozenia(p, False)), [])

    def test_bledne_wartosci(self):
        with self.assertRaises(ValueError):
            sprawdz_smukly({'KatSmu': math.nan})
        with self.assertRaises(ValueError):
            sprawdz_smukly({'StopkaSmu': 'Koło'})

    def test_szprychy_tylko_gdy_jest_miejsce(self):
        self.assertIsNone(szprychy(20, 22))
        self.assertEqual(len(szprychy(15, 22).Solids), 8)
        self.assertEqual(len(szprychy(15, 35).Solids), 16)


class Projekt(unittest.TestCase):
    def test_plan_druku_ma_wszystkie_czesci_plasko_na_stole(self):
        p = odmiana('Mech')
        w_planie = [c for _, grupa in s.plan_smukly(p) for c in grupa]
        self.assertEqual(sorted(c.nazwa for c in w_planie), sorted(c.nazwa for c in s.zloz(p, False)))
        for _, grupa in s.plan_smukly(p):
            self.assertEqual(len({c.kolor for c in grupa}), 1)
            for c in grupa:
                b = c.bryla.BoundBox
                self.assertAlmostEqual(b.ZMin, 0, places=3, msg=c.nazwa)
                self.assertTrue(b.XMin >= -.01 and b.YMin >= -.01 and b.XMax <= p['StolSmu']+.01 and b.YMax <= p['StolDlSmu']+.01, c.nazwa)

    def test_opis_wymienia_sruby_i_wymiary(self):
        opis = ' '.join(s.opis_smukly(odmiana('Super heavy duty')))
        for fragment in ('M8×', 'M5×', '3/8"-16', 'Wysokość', 'Po złożeniu'):
            self.assertIn(fragment, opis)

    def test_obiekt_pamieta_nastawy(self):
        doc = App.newDocument('Smukly')
        try:
            r, nastawy = rodzaj('smukly'), odmiana('Taktyczny', DlugoscSmu=99., KolorNogSmu='Zielony')
            obj = r.nowy(doc, nastawy)
            doc.recompute()
            self.assertTrue(obj.Shape.isValid())
            self.assertIn('M6', obj.Stan)
            odczytane = r.odczytaj(obj)
            self.assertEqual({k: odczytane[k] for k in nastawy}, nastawy)
            self.assertEqual(set(odczytane), set(PARAMETRY_SMU) | set(OPCJE_SMU))
        finally:
            App.closeDocument(doc.Name)


if __name__ == '__main__':
    unittest.main()
