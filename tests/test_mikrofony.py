# SPDX-License-Identifier: MIT
"""Obudowa mikrofonu: bryły, pasowanie części, dopasowanie wymiarów, dokument i eksport."""
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import itertools
import tempfile
import unittest
from pathlib import Path
import FreeCAD as App
import stw_mikrofon_klasyczny as mk
import stw_mikrofony as m
import stw_mikrofony_wymiary as mw
from stw_bryly import obwiednia
from stw_produkcja import eksportuj_plan, siatka


WKLADKI = list(mw.WKLADKI)


class Mikrofony(unittest.TestCase):
    def test_wszystkie_zestawienia(self):
        for ust, moc, wk in itertools.product(m.USTAWIENIA, m.MOCOWANIA_MIK, WKLADKI):
            with self.subTest(ustawienie=ust, mocowanie=moc, wkladka=wk):
                p = dict(m.DOMYSLNE_MIK, UstawienieMik=ust, MocowanieMik=moc, RodzajWkladkiMik=wk)
                czesci, wkladka, uwagi = m.generuj_mikrofon(p, False)
                self.assertEqual(uwagi, [])
                self.assertEqual([c.nazwa for c in czesci], ['Korpus', 'Kosz', 'Uchwyt_wkladki'])
                for c in czesci:
                    self.assertTrue(c.bryla.isValid() and len(c.bryla.Solids) == 1, c.nazwa)
                    # Wkładka ma luz w gnieździe i nie dotyka obudowy.
                    self.assertLess(c.bryla.common(wkladka).Volume, .02, c.nazwa)
                for a, b in itertools.combinations(czesci, 2):
                    self.assertLess(a.bryla.common(b.bryla).Volume, .02, a.nazwa+'/'+b.nazwa)

    def test_pasowanie_lacznika(self):
        p, _ = m.sprawdz_mikrofon({})
        korpus, kosz, uchwyt = (c.bryla for c in m.generuj_mikrofon(p, False)[0])
        # Łącznik stoi na progu korpusu, a kosz opiera się o korpus: odstępy rzędu luzu, nie milimetrów.
        self.assertLess(uchwyt.distToShape(korpus)[0], p['LuzMik']+.05)
        self.assertLess(uchwyt.distToShape(kosz)[0], p['LuzMik']+.05)
        self.assertLess(kosz.distToShape(korpus)[0], .01)
        self.assertAlmostEqual(uchwyt.BoundBox.ZMin, p['DlugoscMik']-m.WPUST, delta=.01)
        # Przy luzie 0 (uchwyt z TPU) części nadal się nie przenikają.
        ciasne = [c.bryla for c in m.generuj_mikrofon({'LuzMik': 0.}, False)[0]]
        self.assertLess(ciasne[2].common(ciasne[0]).Volume+ciasne[2].common(ciasne[1]).Volume, .05)

    def test_dopasowanie(self):
        p, uwagi = m.sprawdz_mikrofon({'RodzajWkladkiMik': 'Własna średnica', 'WkladkaMik': 34., 'SrednicaMik': 30., 'KoszMik': 25.})
        self.assertEqual(len(uwagi), 2)
        self.assertGreater(p['SrednicaMik'], 34+2*4)
        self.assertGreater(p['KoszMik'], 34)
        for c in m.generuj_mikrofon(p, False)[0]:
            self.assertTrue(c.bryla.isValid() and len(c.bryla.Solids) == 1, c.nazwa)
        p, uwagi = m.sprawdz_mikrofon({'SrednicaMik': 500.})
        self.assertEqual(p['SrednicaMik'], 90.)
        with self.assertRaises(ValueError):
            m.sprawdz_mikrofon({'MocowanieMik': 'nieznane'})

    def test_gwint_i_nakretka(self):
        gladki = m.korpus(m.sprawdz_mikrofon({})[0], False)
        gwint = m.korpus(m.sprawdz_mikrofon({})[0], True)
        self.assertTrue(gwint.isValid())
        # Gwint wycina się tylko w dnie: korpus nad dnem zostaje nietknięty.
        self.assertAlmostEqual(gwint.BoundBox.ZMax, gladki.BoundBox.ZMax, delta=.01)
        self.assertLess(abs(gwint.Volume-gladki.Volume), 900)
        foto = m.korpus(m.sprawdz_mikrofon({'MocowanieMik': m.MOCOWANIA_MIK[1]})[0], True)
        self.assertTrue(foto.isInside(App.Vector(0, 12, 5), 1e-6, True))
        self.assertFalse(foto.isInside(App.Vector(0, 0, 5), 1e-6, True))
        self.assertFalse(foto.isInside(App.Vector(5, 0, 8), 1e-6, True))   # gniazdo nakrętki 1/4-20

    def test_plan_i_eksport(self):
        for ust in m.USTAWIENIA:
            with self.subTest(ustawienie=ust):
                plan = m.plan_mikrofonu({'UstawienieMik': ust}, True)
                self.assertEqual({n: len(g) for n, g in plan}, {'PETG_01': 2, 'TPU_01': 1})
                self.assertEqual(len(plan), 2)
                for _, grupa in plan:
                    for c in grupa:
                        self.assertAlmostEqual(obwiednia(c.bryla).ZMin, 0, delta=.02)
                        self.assertTrue(siatka(c).isSolid())
        with tempfile.TemporaryDirectory() as d:
            eksportuj_plan(plan, d, prefiks='Mikrofon')
            self.assertEqual(len(list(Path(d).glob('*.3mf'))), 2)
            self.assertEqual(len(list((Path(d)/'STL').glob('*.stl'))), 3)

    def test_dokument(self):
        doc = App.newDocument('MikrofonTest')
        try:
            obj = doc.addObject('Part::FeaturePython', 'Mikrofon')
            m.ModelMikrofonu(obj)
            doc.recompute()
            self.assertEqual(len(obj.Shape.Solids), 3)
            self.assertIn('wkładkę Ø9,7', obj.Stan)
            m.ustaw_mikrofon(obj, {'RodzajWkladkiMik': 'Wkładka 25 mm', 'UstawienieMik': m.USTAWIENIA[1]})
            doc.recompute()
            self.assertEqual(m.odczytaj_mikrofon(obj)['RodzajWkladkiMik'], 'Wkładka 25 mm')
            self.assertEqual(len(obj.Shape.Solids), 3)
            # Każda właściwość ma opis widoczny po najechaniu.
            for k in list(m.PARAMETRY_MIK)+list(m.OPCJE_MIK):
                self.assertTrue(obj.getDocumentationOfProperty(k), k)
        finally:
            App.closeDocument(doc.Name)


class Butelka(unittest.TestCase):
    NAZWY = ['Korpus_dolny', 'Korpus_gorny', 'Lacznik', 'Glowica', 'Siatka']

    def dane(self, **zmiany):
        return dict(m.DOMYSLNE_MIK, StylMik=mw.STYLE_MIK[1], **zmiany)

    def test_zestawienia(self):
        for moc, wk in itertools.product(m.MOCOWANIA_MIK, WKLADKI):
            with self.subTest(mocowanie=moc, wkladka=wk):
                czesci, wkladka, uwagi = m.generuj_mikrofon(self.dane(MocowanieMik=moc, RodzajWkladkiMik=wk), False)
                self.assertEqual(uwagi, [])
                self.assertEqual([c.nazwa for c in czesci], self.NAZWY)
                for c in czesci:
                    self.assertTrue(c.bryla.isValid() and len(c.bryla.Solids) == 1, c.nazwa)
                    self.assertLess(c.bryla.common(wkladka).Volume, .02, c.nazwa)
                for a, b in itertools.combinations(czesci, 2):
                    self.assertLess(a.bryla.common(b.bryla).Volume, .02, a.nazwa+'/'+b.nazwa)

    def test_pasowania(self):
        p, _ = m.sprawdz_mikrofon(self.dane())
        dol, gora, lacznik, glowica, siatka = (c.bryla for c in m.generuj_mikrofon(p, False)[0])
        luz = p['LuzMik']+.05
        self.assertLess(gora.distToShape(dol)[0], .01)          # skorupy stykają się na szwie
        self.assertLess(lacznik.distToShape(dol)[0], luz)
        self.assertLess(lacznik.distToShape(gora)[0], luz)
        self.assertLess(glowica.distToShape(gora)[0], luz)      # kołnierz na czopie szyjki
        self.assertLess(siatka.distToShape(glowica)[0], luz)
        # Kanał przewodu jest drożny od wnętrza korpusu do wnętrza głowicy.
        w = m.wymiary_butelki(p)
        for z in (w['zc2'], w['L']+5, w['zk']+5, w['zk']+mk.CZOP_WYS+1.5):
            self.assertFalse(any(b.isInside(App.Vector(0, 0, z), 1e-6, True) for b in (gora, glowica)), z)

    def test_dopasowanie(self):
        p, uwagi = m.sprawdz_mikrofon(self.dane(RodzajWkladkiMik='Własna średnica', WkladkaMik=34., KoszMik=25., DlugoscMik=40.))
        self.assertEqual(len(uwagi), 3)
        for c in m.generuj_mikrofon(p, False)[0]:
            self.assertTrue(c.bryla.isValid() and len(c.bryla.Solids) == 1, c.nazwa)

    def test_druk_i_eksport(self):
        plan = m.plan_mikrofonu(self.dane(), True)
        self.assertEqual({n: len(g) for n, g in plan}, {'PETG_01': 4, 'TPU_01': 1})
        for _, grupa in plan:
            for c in grupa:
                b = obwiednia(c.bryla)   # zwykłe BoundBox zawyża bryły z gwintem
                self.assertAlmostEqual(b.ZMin, 0, delta=.02)
                self.assertTrue(siatka(c).isSolid())
                if c.nazwa in ('Glowica', 'Siatka'):
                    self.assertLess(b.ZLength, 20)   # leżą płasko, osią do góry
        with tempfile.TemporaryDirectory() as d:
            eksportuj_plan(plan, d, prefiks='Mikrofon')
            self.assertEqual(len(list((Path(d)/'STL').glob('*.stl'))), 5)

    def test_dokument(self):
        doc = App.newDocument('ButelkaTest')
        try:
            obj = doc.addObject('Part::FeaturePython', 'Mikrofon')
            m.ModelMikrofonu(obj)
            m.ustaw_mikrofon(obj, self.dane())
            doc.recompute()
            self.assertEqual(len(obj.Shape.Solids), 5)
            self.assertIn('czop szyjki', obj.Stan)
        finally:
            App.closeDocument(doc.Name)
