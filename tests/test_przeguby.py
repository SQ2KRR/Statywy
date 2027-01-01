# SPDX-License-Identifier: MIT
"""Ciężkie przeguby M6 i M8: zazębienie, blokada kąta, zestawy bez kolizji, druk i stare dokumenty."""
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import itertools
import math
import unittest
import FreeCAD as App
import stw_montaz as m
import stw_przegub as g
import stw_system as s
import stw_bryly as bryly
import stw_kolory as kolory
import stw_ramie as ramie
import stw_system_wymiary as wym
import stw_zacisk as zacisk
from stw_bryly import obwiednia
from stw_produkcja import siatka

CIEZKIE = (g.MOCNE, g.BARDZO_MOCNE)


def nastawy(**zmiany):
    return wym.sprawdz_system(zmiany)[0]


def wspolna(a, b):
    return a.common(b).Volume if a.BoundBox.intersect(b.BoundBox) else 0.


class Zazebienie(unittest.TestCase):
    def czesci(self, p, kat, wysuniecie=0.):
        z = g.zlacze(p)
        obrot = g.obrot_wkladki(0, 90, kat)
        wkladki = [g.na_osi(g.wkladka(p), z.pioro/2+z.grubosc_wkladki+wysuniecie, obrot, znak) for znak in (1, -1)]
        return g.wyjscie(p), g.obrocony(g.wejscie(p), kat, g.OS_Y), wkladki

    def test_pasuje_co_szesc_stopni(self):
        for rodzaj in CIEZKIE:
            p = nastawy(ZlaczeSys=rodzaj)
            for kat in range(-90, 91, 18):
                for przesuniecie in (0, 6, 12):
                    widelki, pioro, wkladki = self.czesci(p, kat+przesuniecie)
                    self.assertLess(wspolna(widelki, pioro), .01)
                    for w in wkladki:
                        self.assertLess(wspolna(w, pioro)+wspolna(w, widelki), .01, (rodzaj, kat+przesuniecie))
                        # Zęby dotykają zębów, więc docisk śruby idzie przez nie.
                        self.assertLess(w.distToShape(pioro)[0], .001)

    def test_zeby_blokuja_a_po_odkreceniu_puszczaja(self):
        for rodzaj in CIEZKIE:
            p = nastawy(ZlaczeSys=rodzaj)
            _, _, docisniete = self.czesci(p, 0)
            _, _, odsuniete = self.czesci(p, 0, 1.9)
            for kat in (3, 9, 15):
                pioro = g.obrocony(g.wejscie(p), kat, g.OS_Y)
                self.assertGreater(wspolna(docisniete[0], pioro), 10)
                self.assertLess(wspolna(odsuniete[0], pioro), .01)

    def test_kat_spoza_podzialki(self):
        self.assertEqual((g.kat_zebow(70.), g.kat_zebow(15.), g.kat_zebow(90.)), (72., 12., 90.))
        with self.assertRaises(ValueError):
            g.obrot_wkladki(0, 90, 4)

    def test_wkladka_wystaje_z_nogi(self):
        # Gdyby pokrętło opierało się o nogę, śruba wyginałaby widełki zamiast dociskać zęby.
        for rodzaj in CIEZKIE:
            z = g.ZLACZA[rodzaj]
            self.assertGreater(z.pioro/2+z.grubosc_wkladki, z.szer/2+1)

    def test_dwa_ramiona_zginaja_sie_do_90_stopni(self):
        for rodzaj in g.ZLACZA:
            p = nastawy(ZlaczeSys=rodzaj, BudowaSys=wym.BUDOWY_SYS[1], ProfilWys=wym.PROFILE_WYS[5], ZebroBelki=10.)
            belka = ramie.wysiegnik(p)
            for kat in (-90, -54, 0, 54, 90):
                druga = g.obrocony(belka, kat, g.OS_Y).translated(g.V(p['DlugoscWys'], 0, 0))
                self.assertLess(wspolna(belka, druga), .02, (rodzaj, kat))


class Zestawy(unittest.TestCase):
    def test_bez_kolizji(self):
        for rodzaj, zestaw, n, mech in itertools.product(CIEZKIE, wym.RODZAJE[:2], (0, 1, 2, 4), wym.MECHANIZMY_TEL):
            if zestaw == wym.RODZAJE[1] and mech == wym.MECHANIZMY_TEL[1]:
                continue
            with self.subTest(przegub=rodzaj, zestaw=zestaw, n=n, mechanizm=mech):
                czesci, okucia, zapas, dodatki = m.model({'ZlaczeSys': rodzaj, 'RodzajSys': zestaw, 'LiczbaWys': n, 'MechanizmTelSys': mech,
                                                          'BudowaSys': wym.BUDOWY_SYS[1], 'SrubaZacisku': 'Stalowa M8'})
                self.assertEqual(zapas, [])
                self.assertEqual(sum(c.nazwa.startswith('Wkladka_') for c in czesci), 2*(n+1))
                self.assertEqual(sum('– przegub' in c.nazwa and c.nazwa.startswith('Śruba') for c in okucia), n+1)
                bryly = [c for c in czesci+okucia if c.bryla is not None]
                for a, b in itertools.combinations(bryly, 2):
                    # Wkręty ograniczników nacinają gwint w pokrywie, więc tam materiał ma się pokrywać.
                    if {'Pokrywa'} & {a.nazwa, b.nazwa} and 'ogranicznik' in a.nazwa+b.nazwa:
                        continue
                    self.assertLess(wspolna(a.bryla, b.bryla), .08, (a.nazwa, b.nazwa))
                for bryla in (b for b, kolor in dodatki if kolor != kolory.STAL):    # blat i telefon
                    for c in bryly:
                        self.assertLess(wspolna(c.bryla, bryla), .02, c.nazwa)

    def test_glowica_obraca_sie_nad_zebrami(self):
        # Najwęższa rama ma żebra najbliżej osi; są symetryczne, więc wystarczy ćwierć obrotu nad jednym z nich.
        for rodzaj, chwyt in itertools.product(g.ZLACZA, wym.OPCJE_SYS['ChwytSys']):
            p = nastawy(ZlaczeSys=rodzaj, ChwytSys=chwyt, SzerZacisku=46., LiczbaWys=0, BudowaSys=wym.BUDOWY_SYS[1], ZebroRamy=99.)
            self.assertEqual(p['ZebroRamy'], 13.)
            czesci, okucia, _, _ = m.model(p)
            rama = next(c.bryla for c in czesci if c.nazwa == 'Zacisk')
            ruchome = [c for c in czesci+okucia if c.nazwa == 'Glowica' or c.grupa == m.PRZEGUB or 'blokada' in c.nazwa
                       or c.nazwa.startswith('Pokretlo_') and not c.grupa]
            for c, kat in itertools.product(ruchome, range(90, 181, 10)):
                self.assertLess(wspolna(g.obrocony(c.bryla, kat), rama), .05, (rodzaj, chwyt, c.nazwa, kat))

    def test_druk(self):
        # Zestaw składa się z pochylonych ramion, a na stole każde ma leżeć płasko.
        for rodzaj, element in itertools.product(g.ZLACZA, wym.RODZAJE):
            for _, grupa in s.plan_systemu({'ZlaczeSys': rodzaj, 'RodzajSys': element, 'WstawkiSys': 'Tak', 'StylKosza': wym.STYLE_KOSZA[1]}):
                for c in grupa:
                    with self.subTest(przegub=rodzaj, element=element, czesc=c.nazwa):
                        self.assertTrue(c.bryla.isValid() and siatka(c).isSolid())
                        b = obwiednia(c.bryla)
                        self.assertAlmostEqual(b.ZMin, 0, delta=.02)
                        dol = c.bryla.common(bryly.pudlo(b.XMin-1, b.YMin-1, -.1, b.XLength+2, b.YLength+2, .3))
                        self.assertGreater(dol.Volume, 20)

    def test_okna_wkladek_maja_mostek_a_nie_skos(self):
        # Ściana nachylona do poziomu o mniej niż 45° opada w druku; poziomy mostek długości boku sześciokąta nie.
        for rodzaj in CIEZKIE:
            p = nastawy(ZlaczeSys=rodzaj)
            bok = g.zlacze(p).klucz/math.sqrt(3)
            for bryla in (ramie.wysiegnik(p), ramie.glowica_podstawy(p)):
                for sciana in bryla.Faces:
                    if sciana.Surface.TypeId != 'Part::GeomPlane':
                        continue
                    normalna = sciana.normalAt(0, 0)
                    if normalna.z < -.72:
                        self.assertLess(normalna.z, -.999, rodzaj)
                        w_oknie = sciana.BoundBox.ZMin > bryla.BoundBox.ZMin+1 and abs(sciana.CenterOfMass.y) > g.zlacze(p).pioro/2
                        if w_oknie and sciana.BoundBox.YLength < g.zlacze(p).noga+.1:
                            self.assertLess(sciana.BoundBox.XLength, bok+.5)

    def test_najkrotsze_ramie(self):
        for rodzaj, z in g.ZLACZA.items():
            p, uwagi = wym.sprawdz_system({'ZlaczeSys': rodzaj, 'RodzajSys': wym.RODZAJE[3], 'DlugoscWys': 30.})
            self.assertEqual(p['DlugoscWys'], z.najkrotsze)
            self.assertEqual(bool(uwagi), z.ciezki)
            for profil in wym.PROFILE_WYS[1:]:
                belka = ramie.wysiegnik({**p, 'ProfilWys': profil})
                self.assertTrue(belka.isValid() and len(belka.Solids) == 1, (rodzaj, profil))


class StaryDokument(unittest.TestCase):
    def test_projekt_z_3_0_zachowuje_wymiary(self):
        doc = App.newDocument('Stary30')
        try:
            obj = doc.addObject('Part::FeaturePython', 'System')
            s.ModelSystemu(obj)
            obj.RodzajSys = wym.RODZAJE[0]
            for k in ('ProfilWys', 'ProfilZac', 'ChwytSys', 'ZlaczeSys', 'SzerRamienia', 'WysRamienia', 'ZebroBelki', 'SzerZacisku',
                      'GrGoryZacisku', 'GrGrzbietuZacisku', 'ZebroRamy', 'GumaBlatu'):
                obj.removeProperty(k)
            obj.Proxy.onDocumentRestored(obj)
            p, uwagi = wym.sprawdz_system(s.odczytaj_system(obj))
            self.assertEqual(uwagi, [])
            self.assertEqual(p['ZlaczeSys'], g.LEKKIE)
            self.assertEqual(ramie.przekroj_ramienia(p)[1:], (15., 15.))
            w = zacisk.wymiary_zacisku(p)
            self.assertEqual((w['szer'], w['gora'], w['grzbiet']), (34., 12., 14.))
            # Drugie otwarcie nie może cofnąć zmian, które ktoś zrobił w międzyczasie.
            obj.SzerRamienia = 20.
            obj.Proxy.onDocumentRestored(obj)
            self.assertEqual(float(obj.SzerRamienia), 20.)
        finally:
            App.closeDocument(doc.Name)
