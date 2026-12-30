# SPDX-License-Identifier: MIT
"""Stopki 0.9: wycinek, motylek na dole przy M3×25, pióro i zgodność ze stopką klasyczną."""
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import itertools
import unittest
import FreeCAD as App
import statywy
from statywy_wymiary import (DOMYSLNE, KSZTALTY_STOPKI, LUZ_RUCHU, PARAMETRY, POKRETLA, WARIANTY, zasieg_taktycznej,
                             dopasuj, opis_statywu, wylicz)

KLASYCZNA_08 = dict(StopkaSzer=21., StopkaDl=16., StopkaGr=3., TPU=2.5, JezykDol=8., UchoDol=4.,
                    DlugoscDol=20., PioroSzer=.32*16, PioroWys=1.5)


class Stopki(unittest.TestCase):
    def dane(self, wymiary=None, **opcje):
        o = dict(DOMYSLNE, Wzor='Gładki', **opcje)
        p, uwagi = dopasuj({**{k: v for k, v, *_ in PARAMETRY}, **(wymiary or {})}, o)
        return p, o, uwagi

    def test_domyslne_pod_sruby_m3x25(self):
        p, o, uwagi = self.dane()
        w = wylicz(p, o)
        self.assertEqual(uwagi, [])
        self.assertEqual((w.d['m'], w.d['dlugosc'], w.d['rodzaj']), (3, 25., 'Motylek'))
        # Gwint wystaje z nakrętki najwyżej 2 mm, czyli śruba 25 mm jest wykorzystana, a nie za długa.
        self.assertTrue(0 < w.d['wystawanie'] <= 2)
        # Motylek obraca się nad płytką i obok barku nogi.
        self.assertGreaterEqual(w.zs, w.d['promien']+LUZ_RUCHU-1e-6)
        self.assertGreaterEqual(w.l-w.xd, w.d['promien']+LUZ_RUCHU-1e-6)
        # Stopka nie węższa niż noga o więcej niż 2 mm.
        cz = statywy.generuj(p, o, False)
        self.assertGreater(cz['stopka'].BoundBox.YLength, cz['noga'].BoundBox.YLength-2)

    def test_ruch_bez_kolizji(self):
        proby = [({}, {}), ({}, {'NakretkaDol': 'Samohamowna'}),
                 ({'SrubaDol': 4, 'SrubaGora': 4, 'DlugoscDol': 30, 'DlugoscGora': 30}, {}),
                 ({'Srednica': 80, 'Dlugosc': 120, 'StopkaDl': 30}, {}), ({'Kat': 30}, {})]
        for wymiary, opcje in proby:
            with self.subTest(wymiary=wymiary, opcje=opcje):
                p, o, _ = self.dane(wymiary, **opcje)
                cz = statywy.generuj(p, o, False)
                # Cała droga składania ze stopką w poprzek, potem skrajne pochylenia stopki na stojąco.
                for kat in list(range(0, int(p['Kat']), 8)):
                    self.assertFalse(statywy.kolizje(p, cz, float(kat), 0.), kat)
                for pochylenie in (-45., -20., 0., 90-p['Kat']):
                    self.assertFalse(statywy.kolizje(p, cz, p['Kat'], pochylenie), pochylenie)

    def test_zlozone_stopki_w_obrysie(self):
        p, o, _ = self.dane()
        cz = statywy.generuj(p, o, False)
        w = cz['w']
        self.assertEqual(statywy.polozenie(p, 'Złożony', w), (0., 0.))
        for bryla in (cz['stopka'], cz['tpu']):
            for azymut in (0, 120, 240):
                s = statywy.ustaw_przy_stopce(bryla, w, 0., 0., azymut)
                for v in s.Vertexes:
                    self.assertLessEqual(App.Vector(v.X, v.Y, 0).Length, w.r_obrysu+1e-3)
        self.assertIn('Po złożeniu', opis_statywu(p, w)[1])

    def test_pioro_pasuje_do_wpustu(self):
        for wymiary in ({}, {'PioroSzer': 12, 'PioroWys': 3.5, 'StopkaGr': 6}, {'Srednica': 90, 'StopkaDl': 35}):
            with self.subTest(wymiary=wymiary):
                p, o, _ = self.dane(wymiary)
                cz = statywy.generuj(p, o, False)
                uchwyt, guma = cz['stopka'], cz['tpu']
                self.assertTrue(uchwyt.isValid() and guma.isValid())
                self.assertEqual((len(uchwyt.Solids), len(guma.Solids)), (1, 1))
                # Podeszwa nie wchodzi w uchwyt, a pióro wypełnia większość wpustu.
                self.assertLess(uchwyt.common(guma).Volume, .05)
                wpust = statywy.jaskolczy_ogon(p, cz['w'], 0)
                wpust.translate(App.Vector(0, 0, -cz['w'].zs-p['StopkaGr']))
                self.assertGreater(guma.common(wpust).Volume, .75*wpust.common(
                    statywy.obrys_stopki(p, cz['w'], -cz['w'].zs-p['StopkaGr'], p['StopkaGr'])).Volume)
                # Obrysy podeszwy i płytki pokrywają się.
                a, b = uchwyt.BoundBox, guma.BoundBox
                for x, y in ((a.XMin, b.XMin), (a.XMax, b.XMax), (a.YMin, b.YMin), (a.YMax, b.YMax)):
                    self.assertAlmostEqual(x, y, delta=.05)
                # Nad wpustem zostaje co najmniej 1,5 mm płytki.
                self.assertGreaterEqual(p['StopkaGr']-p['PioroWys'], 1.5-1e-6)

    def test_pokretla_na_dole(self):
        for rodzaj, m in itertools.product(POKRETLA, (3, 4)):
            with self.subTest(rodzaj=rodzaj, m=m):
                p, o, _ = self.dane({'SrubaDol': m, 'SrubaGora': m}, NakretkaDol=rodzaj)
                cz = statywy.generuj(p, o, False)
                for widok in ('Rozłożony', 'Złożony'):
                    self.assertFalse(statywy.kolizje(p, cz, *statywy.polozenie(p, widok, cz['w'])))

    def test_stopka_klasyczna_jak_w_08(self):
        p, o, uwagi = self.dane(KLASYCZNA_08, KsztaltStopki=KSZTALTY_STOPKI[1], NakretkaDol='Samohamowna')
        self.assertEqual(uwagi, [])
        cz = statywy.generuj(p, o, False)
        # Objętości zmierzone na wydaniu 0.8.0 przy jego wartościach domyślnych.
        self.assertAlmostEqual(cz['stopka'].Volume, OBJ_08['stopka'], delta=.5)
        self.assertAlmostEqual(cz['tpu'].Volume, OBJ_08['tpu'], delta=.5)
        self.assertAlmostEqual(cz['noga'].Volume, OBJ_08['noga'], delta=.5)
        self.assertEqual(statywy.polozenie(p, 'Złożony', cz['w']), (0., 90.))
        for widok in ('Rozłożony', 'Złożony'):
            self.assertFalse(statywy.kolizje(p, cz, *statywy.polozenie(p, widok, cz['w'])))

    def test_stary_dokument_zachowuje_stopke(self):
        doc = App.newDocument('StaryStatyw')
        try:
            obj = doc.addObject('Part::FeaturePython', 'Statyw')
            statywy.Model(obj)
            for k, v in KLASYCZNA_08.items():
                setattr(obj, k, v)
            for k in ('KsztaltStopki', 'PioroSzer', 'PioroWys'):
                obj.removeProperty(k)
            obj.Proxy.onDocumentRestored(obj)
            self.assertEqual(str(obj.KsztaltStopki), KSZTALTY_STOPKI[1])
            self.assertAlmostEqual(obj.PioroSzer.Value, .32*16)
            self.assertAlmostEqual(obj.PioroWys.Value, 1.5)
        finally:
            App.closeDocument(doc.Name)


class StopkaTaktyczna(unittest.TestCase):
    T = KSZTALTY_STOPKI[2]

    def dane(self, wymiary=None, **opcje):
        o = dict(DOMYSLNE, Wzor='Gładki', KsztaltStopki=self.T, **opcje)
        p, uwagi = dopasuj({**{k: v for k, v, *_ in PARAMETRY}, **(wymiary or {})}, o)
        return p, o, uwagi

    def test_sam_wybor_daje_duza_stopke(self):
        p, o, uwagi = self.dane()
        self.assertEqual(len(uwagi), 2)
        self.assertGreaterEqual(p['StopkaSzer'], p['Srednica'])
        cz = statywy.generuj(p, o, False)
        wycinek = statywy.generuj(*Stopki.dane(self, KsztaltStopki=KSZTALTY_STOPKI[0])[:2], False)
        # Podeszwa co najmniej półtora raza większa niż w stopce-wycinku tego samego statywu.
        self.assertGreater(cz['tpu'].BoundBox.XLength*cz['tpu'].BoundBox.YLength,
                           1.5*wycinek['tpu'].BoundBox.XLength*wycinek['tpu'].BoundBox.YLength)

    def test_ruch_bez_kolizji(self):
        proby = [({}, {}), ({}, {'NakretkaDol': 'Samohamowna'}), ({}, {'NakretkaGora': 'Zwykła', 'NakretkaDol': 'Zwykła'}),
                 (WARIANTY['Taktyczny'][0], {'NakretkaGora': 'Trójramienny', 'NakretkaDol': 'Trójramienny'}),
                 (dict(WARIANTY['Heavy duty – cały moletowany'][0], StopkaSzer=90., StopkaDl=70.), {}), ({'Kat': 30}, {})]
        for wymiary, opcje in proby:
            with self.subTest(wymiary=wymiary, opcje=opcje):
                p, o, _ = self.dane(wymiary, **opcje)
                cz = statywy.generuj(p, o, False)
                self.assertEqual(statywy.polozenie(p, 'Złożony', cz['w']), (0., -90.))
                # Noga się składa, a stopka równocześnie odchyla na zewnątrz.
                for ulamek in (0, .25, .5, .75, 1):
                    kat = ulamek*p['Kat']
                    self.assertFalse(statywy.kolizje(p, cz, kat, -90*(1-ulamek)), ulamek)
                self.assertFalse(statywy.kolizje(p, cz, p['Kat'], -45.))
                # Stopka dociśnięta do nogi: własna noga jej nie blokuje. Przy wąskim rozstawie tak mocno
                # pochylone duże stopki mogą się zetknąć ze sobą, co jest granicą ruchu, a nie błędem części.
                oparta = statywy.kolizje(p, cz, p['Kat'], 90-p['Kat'])
                self.assertFalse([k for k in oparta if 'sąsiednia' not in k], oparta)

    def test_bryly_i_pioro(self):
        for wymiary in ({}, WARIANTY['Taktyczny'][0], {'StopkaSzer': 120., 'StopkaDl': 100., 'StopkaGr': 8., 'TPU': 8.}):
            with self.subTest(wymiary=wymiary):
                p, o, _ = self.dane(wymiary)
                cz = statywy.generuj(p, o, False)
                uchwyt, guma, w = cz['stopka'], cz['tpu'], cz['w']
                self.assertTrue(uchwyt.isValid() and guma.isValid())
                self.assertEqual((len(uchwyt.Solids), len(guma.Solids)), (1, 1))
                self.assertLess(uchwyt.common(guma).Volume, .05)
                xi, xo = zasieg_taktycznej(p)
                self.assertAlmostEqual(guma.BoundBox.XMin, -xi, delta=.01)
                self.assertAlmostEqual(guma.BoundBox.XMax, xo, delta=.01)
                self.assertAlmostEqual(guma.BoundBox.YLength, p['StopkaSzer'], delta=.01)
                # Dodatki na płytce zostają co najmniej 1,5 mm poniżej wierzchu złożonej nogi.
                pancerz = statywy.pancerz_stopki(p, w)
                self.assertLessEqual(pancerz.BoundBox.ZMax, -w.a-1.5+1e-6)
                # Uchwyt leży na stole całą płytką.
                self.assertAlmostEqual(uchwyt.BoundBox.ZMin, -w.zs-p['StopkaGr'], delta=.01)


OBJ_08 = {'stopka': 1676.167, 'tpu': 929.614, 'noga': 8663.503}
