# SPDX-License-Identifier: MIT
"""Gotowe warianty statywu i pancerz mecha."""
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import unittest
import statywy
from statywy_wymiary import (DOMYSLNE, KONSTRUKCJE, KSZTALTY_STOPKI, PARAMETRY, PLASKIE, PROFILE, WARIANTY, OPIS_WARIANTOW, WZOR_KRATA, WZOR_MECH,
                             WZOR_PANEL, dopasuj, wzor_nogi)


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

    def test_plaskie_wzory_mieszcza_sie_w_gladkiej_nodze(self):
        p, o, _ = self.dane(*WARIANTY['Heavy duty – cały moletowany'])
        objetosc = {}
        for wzor in PLASKIE:
            with self.subTest(wzor=wzor):
                cz = statywy.generuj(p, dict(o, Wzor=wzor), False)
                w, n = cz['w'], cz['noga']
                self.assertTrue(n.isValid() and len(n.Solids) == 1)
                gladka = statywy.noga_gladka(w, w.R, p)
                self.assertLess(n.cut(gladka).Volume, .05)
                self.assertAlmostEqual(n.BoundBox.ZMin, gladka.BoundBox.ZMin, delta=.01)
                objetosc[wzor] = n.Volume
        # Kratownica zdejmuje materiał tylko z wierzchu; plecy i zawiasy zostają pełne.
        self.assertLess(objetosc[WZOR_KRATA], objetosc[WZOR_PANEL])
        self.assertGreater(objetosc[WZOR_KRATA], .85*objetosc[WZOR_PANEL])

    def test_plaskie_wzory_na_malej_i_profilowej_nodze(self):
        for wzor in (WZOR_PANEL, WZOR_KRATA):
            for wymiary, opcje in (({}, {}), ({'Dlugosc': 40}, {}), ({'Dlugosc': 90}, {'ProfilNogi': PROFILE[1]}), ({'Dlugosc': 90, 'Srednica': 64}, {'BudowaNogi': KONSTRUKCJE[2]})):
                with self.subTest(wzor=wzor, wymiary=wymiary, opcje=opcje):
                    p, o, _ = self.dane(wymiary, dict(opcje, Wzor=wzor, Detale='Tak'))
                    cz = statywy.generuj(p, o, False)
                    self.assertTrue(cz['noga'].isValid())
                    self.assertEqual(len(cz['noga'].Solids), 1)

    def test_wierzch_podstawy_zostaje_sztywny(self):
        for srednica in (50, 64, 80, 110):
            p, o, _ = self.dane({'Srednica': srednica}, {})
            gladka = statywy.generuj(p, o, False)['podstawa']
            for styl in ('Kręgi', 'Szprychy'):
                with self.subTest(srednica=srednica, styl=styl):
                    b = statywy.generuj(p, dict(o, StylPlyty=styl), False)['podstawa']
                    self.assertTrue(b.isValid() and len(b.Solids) == 1)
                    self.assertLess(b.Volume, gladka.Volume)
                    # Kieszenie są płytkie: pod nimi zostaje co najmniej 70 % grubości płyty.
                    zdjete = gladka.cut(b).BoundBox
                    self.assertLessEqual(zdjete.ZLength, .3*p['Plyta']+.01)

    def test_kieszenie_w_duzej_stopce(self):
        p, o, _ = self.dane(*WARIANTY['Taktyczny'])
        pelna = statywy.generuj(p, o, False)['stopka']
        lzejsza = statywy.generuj(p, dict(o, KieszenieStopek='Tak'), False)['stopka']
        self.assertTrue(lzejsza.isValid() and len(lzejsza.Solids) == 1)
        self.assertLess(lzejsza.Volume, .97*pelna.Volume)
        self.assertAlmostEqual(lzejsza.BoundBox.ZMin, pelna.BoundBox.ZMin, places=3)
        # Zwykła stopka nie ma na nie miejsca, więc opcja niczego w niej nie zmienia.
        p, o, _ = self.dane({}, {'KsztaltStopki': KSZTALTY_STOPKI[0]})
        self.assertAlmostEqual(statywy.generuj(p, o, False)['stopka'].Volume, statywy.generuj(p, dict(o, KieszenieStopek='Tak'), False)['stopka'].Volume, places=3)
