# SPDX-License-Identifier: MIT
"""Luz gwintu G 1/2: trzy stopnie i wartość własna, we wszystkich częściach z tym gwintem."""
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import unittest
import FreeCAD as App
import Part
import stw_mikrofony as m
import stw_mikrofony_wymiary as mw
import statywy
import stw_gwinty
import stw_system as s
import stw_ramie as ramie
import stw_system_wymiary as wym
import stw_uchwyty as u
from statywy_wymiary import (DOMYSLNE, GWINT_DZ, GWINT_SKOK, LUZ_WLASNY, LUZY_GWINTU, PARAMETRY, dopasuj, luz_gwintu)

V = App.Vector
NORMALNY, CIASNY, LUZNY = list(LUZY_GWINTU)[:3]


def promien_otworu(bryla, z, os='z', srodek=V()):
    """Największy promień, na którym punkt na wysokości gwintu leży jeszcze w otworze (z dokładnością 0,01 mm)."""
    r = GWINT_DZ/2-1
    while r < GWINT_DZ/2+1:
        punkt = srodek+(V(r, 0, z) if os == 'z' else V(r, z, 0))
        if bryla.isInside(punkt, 1e-7, True):
            return r
        r += .01
    return r


class LuzGwintu(unittest.TestCase):
    def test_stopnie(self):
        self.assertEqual(list(LUZY_GWINTU.values()), [.2, .1, .3, None])
        self.assertEqual(DOMYSLNE['LuzGwintu'], NORMALNY)
        self.assertEqual(luz_gwintu(LUZ_WLASNY, .37), .37)
        self.assertEqual(luz_gwintu('nieznany', .37), .2)

    def test_statyw(self):
        bazowe = {k: v for k, v, *_ in PARAMETRY}
        promienie = {}
        for wybor, wlasny in ((NORMALNY, .5), (CIASNY, .5), (LUZNY, .5), (LUZ_WLASNY, .45)):
            o = dict(DOMYSLNE, Wzor='Gładki', LuzGwintu=wybor)
            p, uwagi = dopasuj(dict(bazowe, Kompensacja=wlasny), o)
            # Pole własnego luzu działa tylko przy wyborze „Własny”; stopień nie jest zgłaszany jako poprawka.
            self.assertAlmostEqual(p['Kompensacja'], luz_gwintu(wybor, wlasny))
            self.assertEqual(uwagi, [])
            podstawa = statywy.generuj(p, o, False)['podstawa']
            promienie[wybor] = promien_otworu(podstawa, p['Plyta']/2)
            self.assertAlmostEqual(promienie[wybor], GWINT_DZ/2+p['Kompensacja'], delta=.02)
        self.assertLess(promienie[CIASNY], promienie[NORMALNY])
        self.assertLess(promienie[NORMALNY], promienie[LUZNY])
        self.assertLess(promienie[LUZNY], promienie[LUZ_WLASNY])

    def test_prawdziwy_gwint_statywu(self):
        objetosci = []
        for wybor in (CIASNY, NORMALNY, LUZNY):
            o = dict(DOMYSLNE, Wzor='Gładki', LuzGwintu=wybor)
            p, _ = dopasuj({k: v for k, v, *_ in PARAMETRY}, o)
            podstawa = statywy.generuj(p, o, True)['podstawa']
            self.assertTrue(podstawa.isValid())
            objetosci.append(podstawa.Volume)
        # Luźniejszy gwint to więcej wybranego materiału.
        self.assertGreater(objetosci[0], objetosci[1])
        self.assertGreater(objetosci[1], objetosci[2])

    def test_zwoje_sa_naprawde_wyciete(self):
        """FreeCAD 26.3 potrafił po cichu pominąć bruzdę; poprawna bryła nie wystarcza za dowód."""
        for dlugosc in (12., 15., 18., 24.):
            with self.subTest(dlugosc=dlugosc):
                walec = Part.makeCylinder(14, dlugosc)
                gwintowany = stw_gwinty.wytnij_gwint(walec, .2, 0, dlugosc)
                rdzen = Part.makeCylinder(GWINT_DZ/2+.2-.640327*GWINT_SKOK, dlugosc)
                ubytek = walec.cut(rdzen).Volume-gwintowany.Volume
                self.assertGreater(ubytek/dlugosc, 33)   # sama bruzda to ok. 36 mm³ na mm długości

    def test_mikrofon_podstawa_i_uchwyt(self):
        for wybor, wlasny in ((NORMALNY, .5), (CIASNY, .5), (LUZNY, .5), (LUZ_WLASNY, .45)):
            with self.subTest(wybor=wybor):
                oczekiwany = GWINT_DZ/2+luz_gwintu(wybor, wlasny)
                for styl in mw.STYLE_MIK:
                    p, _ = m.sprawdz_mikrofon({'StylMik': styl, 'LuzGwintuMik': wybor, 'GwintMik': wlasny})
                    korpus = m.generuj_mikrofon(p, False)[0][0].bryla
                    self.assertAlmostEqual(promien_otworu(korpus, 5), oczekiwany, delta=.02, msg=styl)
                p, _ = wym.sprawdz_system({'MocowanieSys': wym.MOCOWANIA_SYS[0], 'LuzGwintuSys': wybor, 'GwintSys': wlasny})
                self.assertAlmostEqual(promien_otworu(ramie.stopa_podstawy(p, False), 5), oczekiwany, delta=.02)
                p = u.sprawdz({'LuzGwintuTel': wybor, 'GwintTel': wlasny})
                y0 = -p['DlugoscTel']/2-10
                adapter = u.adapter(p, False)
                self.assertAlmostEqual(promien_otworu(adapter, 5, 'y', V(0, y0, -36)), oczekiwany, delta=.02)
        # Z prawdziwym gwintem bryły pozostają poprawne na obu krańcach.
        for wybor in (CIASNY, LUZNY):
            self.assertTrue(m.korpus(m.sprawdz_mikrofon({'LuzGwintuMik': wybor})[0], True).isValid())
            self.assertTrue(ramie.stopa_podstawy(wym.sprawdz_system({'MocowanieSys': wym.MOCOWANIA_SYS[0], 'LuzGwintuSys': wybor})[0], True).isValid())
            self.assertTrue(u.adapter(u.sprawdz({'LuzGwintuTel': wybor}), True).isValid())

    def test_stare_dokumenty(self):
        doc = App.newDocument('StareLuzy')
        try:
            # Statyw sprzed 1.3 z własnym luzem 0,35 zachowuje go; z domyślnym 0,20 dostaje stopień normalny.
            for kompensacja, oczekiwany in ((.35, LUZ_WLASNY), (.2, NORMALNY)):
                obj = doc.addObject('Part::FeaturePython', 'Statyw')
                statywy.Model(obj)
                obj.Kompensacja = kompensacja
                obj.removeProperty('LuzGwintu')
                obj.Proxy.onDocumentRestored(obj)
                self.assertEqual(str(obj.LuzGwintu), oczekiwany)
                self.assertAlmostEqual(statywy.odczytaj(obj)[0]['Kompensacja'], kompensacja)
            # Mikrofon, elementy systemowe i uchwyt telefonu ze starszych wersji dostają brakujące właściwości.
            for model, usuwane, odczyt in ((m.ModelMikrofonu, ('LuzGwintuMik', 'GwintMik', 'StylMik'), m.odczytaj_mikrofon),
                                           (s.ModelSystemu, ('LuzGwintuSys', 'GwintSys'), s.odczytaj_system),
                                           (u.ModelUchwytu, ('LuzGwintuTel', 'GwintTel'), u.odczytaj_uchwyt)):
                obj = doc.addObject('Part::FeaturePython', 'Stary')
                model(obj)
                for k in usuwane:
                    obj.removeProperty(k)
                obj.Proxy.onDocumentRestored(obj)
                p = odczyt(obj)
                for k in usuwane:
                    self.assertIn(k, p)
                    self.assertTrue(obj.getDocumentationOfProperty(k), k)
                obj.Proxy.execute(obj)
                self.assertFalse(obj.Shape.isNull())
        finally:
            App.closeDocument(doc.Name)
