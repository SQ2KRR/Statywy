# SPDX-License-Identifier: MIT
"""Gotowe warianty statywu i pancerz mecha."""
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import unittest
import statywy
from statywy_wymiary import (DOMYSLNE, KONSTRUKCJE, PARAMETRY, PROFILE, WARIANTY, OPIS_WARIANTOW, WZOR_MECH,
                             dopasuj, wzor_nogi)


class Warianty(unittest.TestCase):
    def dane(self, wymiary, opcje):
        o = dict(DOMYSLNE, **opcje)
        p, uwagi = dopasuj({**{k: v for k, v, *_ in PARAMETRY}, **wymiary}, o)
        return p, o, uwagi

    def test_warianty_bez_poprawek_i_kolizji(self):
        self.assertEqual(set(WARIANTY), set(OPIS_WARIANTOW))
        for nazwa, (wymiary, opcje) in WARIANTY.items():
            with self.subTest(wariant=nazwa):
                p, o, uwagi = self.dane(wymiary, opcje)
                # Wariant ma dawać dokładnie to, co obiecuje, bez cichych korekt.
                self.assertEqual(uwagi, [])
                cz = statywy.generuj(p, o, False)
                for k in ('podstawa', 'noga', 'stopka', 'tpu'):
                    self.assertTrue(cz[k].isValid() and len(cz[k].Solids) == 1, k)
                # Droga składania: stopka dochodzi do swojego położenia złożonego razem z nogą.
                zlozona = statywy.polozenie(p, 'Złożony', cz['w'])[1]
                for kat in list(range(0, int(p['Kat']), 10))+[p['Kat']]:
                    self.assertFalse(statywy.kolizje(p, cz, float(kat), zlozona*(1-kat/p['Kat'])), kat)

    def test_super_wytrzymaly_jest_mocniejszy(self):
        mini, _, _ = self.dane(*WARIANTY['Mini – do anteny'])
        mocny, _, _ = self.dane(*WARIANTY['Heavy duty – cały moletowany'])
        for k in ('Grubosc', 'Ucho', 'UchoDol', 'SrubaGora', 'SrubaDol', 'StopkaGr', 'Plyta'):
            self.assertGreater(mocny[k], mini[k], k)

    def test_pancerz_w_obwiedni(self):
        p, o, _ = self.dane(*WARIANTY['Mech'])
        cz = statywy.generuj(p, o, False)
        w = cz['w']
        self.assertEqual(wzor_nogi(o), WZOR_MECH)
        self.assertEqual(cz['zeby'], 0)
        # Pancerz zdejmuje materiał z łuku i dokłada ozdoby, ale nie wychodzi poza walec złożonego statywu
        # ani poniżej płaskich pleców, na których noga leży w druku.
        gladka = statywy.noga_gladka(w, w.R, p)
        self.assertLess(cz['noga'].cut(gladka).Volume, .05)
        self.assertLess(cz['noga'].Volume, gladka.Volume)
        self.assertGreater(cz['noga'].Volume, .85*gladka.Volume)
        self.assertAlmostEqual(cz['noga'].BoundBox.ZMin, gladka.BoundBox.ZMin, delta=.01)
        self.assertGreater(len(cz['noga'].Faces), len(gladka.Faces)+20)

    def test_pancerz_z_kieszeniami_i_na_krotkiej_nodze(self):
        for wymiary, opcje in (({'Dlugosc': 90, 'Srednica': 64}, {'BudowaNogi': KONSTRUKCJE[2]}),
                               ({}, {}), ({'Dlugosc': 90}, {'ProfilNogi': PROFILE[1]})):
            with self.subTest(wymiary=wymiary, opcje=opcje):
                p, o, _ = self.dane(wymiary, dict(opcje, Wzor=WZOR_MECH))
                cz = statywy.generuj(p, o, False)
                self.assertTrue(cz['noga'].isValid())
                self.assertEqual(len(cz['noga'].Solids), 1)
                self.assertFalse(statywy.kolizje(p, cz, *statywy.polozenie(p, 'Złożony', cz['w'])))
