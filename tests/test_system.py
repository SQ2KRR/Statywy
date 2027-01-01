# SPDX-License-Identifier: MIT
"""Elementy systemowe: zgodność złączy, bryły, zestawy, druk i dokument."""
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import itertools
import tempfile
import unittest
from pathlib import Path
import FreeCAD as App
import stw_przegub as g
import stw_system as s
import statywy_wymiary as sw
import stw_bryly as bryly
import stw_kosz as kosz
import stw_ramie as ramie
import stw_system_wymiary as wym
import stw_telefon as telefon
import stw_zacisk as zacisk
from stw_bryly import obwiednia
from stw_produkcja import eksportuj_plan, siatka

V = App.Vector


def stale(czesci):
    return [c for c in czesci if not c.nazwa.startswith('Pokretlo_')]


class Zlacze(unittest.TestCase):
    def test_palce_zazebiaja_sie_w_calym_zakresie(self):
        dwa, trzy = g.palce(2, -1, .15), g.palce(3, 1, .15)
        # Elementy ustawione w linii i zgięte do 95° w obie strony: palce się mijają,
        # a nasada jednego nie dotyka końców drugiego.
        for kat in (0, 45, 90, 95, -45, -90, -95):
            nasada = bryly.pudlo(g.BAZA, -g.SZER/2, -g.R_PALCA, 20, g.SZER, g.SZER)
            ruchomy = bryly.obrocony(dwa.fuse(nasada), kat, bryly.OS_Y)
            stala = trzy.fuse(bryly.pudlo(-g.BAZA-20, -g.SZER/2, -g.R_PALCA, 20, g.SZER, g.SZER))
            self.assertLess(ruchomy.common(stala).Volume, .01, kat)
        # Szczeliny mają luz 0,15 mm na stronę, a otwory leżą na jednej osi.
        self.assertAlmostEqual(dwa.distToShape(trzy)[0], .30, delta=.02)
        for palce in (dwa, trzy):
            for y in (-6, -3, 0, 3, 6):
                self.assertFalse(palce.cut(g.otwor({})).isInside(V(0, y, 0), 1e-6, True))

    def test_wymiary_standardu(self):
        self.assertEqual((g.R_PALCA, g.PODZIALKA, g.SZER), (7.5, 3., 15.))
        trzy = g.palce(3, 1, .15)
        self.assertAlmostEqual(trzy.BoundBox.YLength, 15-.3, delta=.01)


class Elementy(unittest.TestCase):
    def test_wszystkie_rodzaje(self):
        for rodzaj, moc, ust in itertools.product(wym.RODZAJE, wym.MOCOWANIA_SYS, wym.USTAWIENIA_TEL):
            with self.subTest(rodzaj=rodzaj, mocowanie=moc, ustawienie=ust):
                czesci, dodatki, uwagi = s.generuj_system({'RodzajSys': rodzaj, 'MocowanieSys': moc, 'UstawienieTelSys': ust}, False)
                self.assertEqual(uwagi, [])
                for c in czesci:
                    self.assertTrue(c.bryla.isValid() and len(c.bryla.Solids) == 1, c.nazwa)
                # Złożone części nie przenikają się ze sobą ani z telefonem.
                for a, b in itertools.combinations(stale(czesci), 2):
                    self.assertLess(a.bryla.common(b.bryla).Volume, .02, a.nazwa+'/'+b.nazwa)
                for bryla, _ in dodatki:
                    for c in stale(czesci):
                        self.assertLess(c.bryla.common(bryla).Volume, .02, c.nazwa)

    def test_zestawy_o_roznej_dlugosci(self):
        for rodzaj, n, dl in itertools.product(wym.RODZAJE[:2], (0, 1, 4), (30., 220.)):
            with self.subTest(rodzaj=rodzaj, n=n, dlugosc=dl):
                czesci, _, _ = s.generuj_system({'RodzajSys': rodzaj, 'LiczbaWys': n, 'DlugoscWys': dl}, False)
                self.assertEqual(sum(c.nazwa.startswith('Wysiegnik') for c in czesci), n)
                # Po dwa pokrętła na złącze, jedno na śrubę podstawy i jedno na szczękę telefonu.
                self.assertEqual(sum(c.nazwa.startswith('Pokretlo_') for c in czesci), 2*(n+1)+1+(rodzaj == wym.RODZAJE[0]))
                for a, b in itertools.combinations(stale(czesci), 2):
                    self.assertLess(a.bryla.common(b.bryla).Volume, .02, a.nazwa+'/'+b.nazwa)
                # Sąsiednie elementy stykają się w złączu, czyli łańcuch jest ciągły.
                lancuch = [c for c in stale(czesci) if c.nazwa.split('_')[0] in ('Glowica', 'Wysiegnik', 'Lapa', 'Obrecz')]
                for a, b in zip(lancuch, lancuch[1:]):
                    self.assertLess(a.bryla.distToShape(b.bryla)[0], .35, a.nazwa+'/'+b.nazwa)

    def test_wysiegnik(self):
        for dl in (30., 60., 220.):
            belka = ramie.wysiegnik(wym.sprawdz_system({'DlugoscWys': dl})[0])
            self.assertAlmostEqual(belka.BoundBox.XLength, dl+2*g.R_PALCA, delta=.01)
            self.assertAlmostEqual(belka.BoundBox.ZMin, -g.R_PALCA, delta=.01)     # leży płasko na stole
            # Otwory obu złączy są drożne.
            for x in (0, dl):
                self.assertFalse(belka.isInside(V(x, 0, 0), 1e-6, True))

    def test_podstawa(self):
        p, _ = wym.sprawdz_system({'MocowanieSys': wym.MOCOWANIA_SYS[0]})
        stopa, glowica = ramie.stopa_podstawy(p, True), ramie.glowica_podstawy(p)
        self.assertTrue(stopa.isValid() and glowica.isValid())
        # Głowica stoi na stopie i ma luz wokół czopa; oś złącza jest tam, gdzie liczy ją zestaw.
        self.assertLess(glowica.distToShape(stopa)[0], .01)
        self.assertFalse(glowica.isInside(V(0, 0, ramie.wysokosc_osi_podstawy()), 1e-6, True))
        self.assertTrue(glowica.isInside(V(0, 0, ramie.wysokosc_osi_podstawy()+5), 1e-6, True))
        # Śruba dociskowa trafia w rowek czopa.
        zr = ramie.H_STOPY+ramie.H_CZOPA/2
        self.assertFalse(glowica.isInside(V(ramie.R_CZOPA+4, 0, zr), 1e-6, True))
        self.assertFalse(stopa.isInside(V(ramie.R_CZOPA-.5, 0, zr), 1e-6, True))
        self.assertTrue(stopa.isInside(V(ramie.R_CZOPA-.5, 0, zr+3), 1e-6, True))
        foto = ramie.stopa_podstawy(wym.sprawdz_system({'MocowanieSys': wym.MOCOWANIA_SYS[1]})[0], True)
        self.assertFalse(foto.isInside(V(0, 0, 6), 1e-6, True))
        self.assertFalse(foto.isInside(V(12, 0, 6), 1e-6, True))        # kieszeń nakrętki otwarta z boku

    def test_uchwyt_telefonu(self):
        for W, t in ((55., 6.), (76., 11.), (110., 18.)):
            with self.subTest(szerokosc=W, grubosc=t):
                p, _ = wym.sprawdz_system({'SzerokoscTelSys': W, 'GruboscTelSys': t})
                plecy = telefon.plecy_uchwytu(p)
                # Szczęka mieści się na płycie w całym zakresie regulacji i nie wchodzi w szyny.
                for przesuw in (-12., 0., 6.):
                    szczeka = telefon.szczeka_uchwytu(p, przesuw)
                    self.assertLess(plecy.common(szczeka).Volume, .02, przesuw)
                    self.assertLessEqual(szczeka.BoundBox.XMax, plecy.BoundBox.XMax+.01)
                    self.assertAlmostEqual(szczeka.BoundBox.ZMin, telefon.GR_PLECOW, delta=.01)
                    # Śruba szczęki trafia w szczelinę płyty.
                    w = telefon.wymiary_uchwytu(p)
                    xb = w['xa']+w['wa']+przesuw+11
                    self.assertFalse(plecy.isInside(V(xb, 0, 3), 1e-6, True))
                    self.assertFalse(szczeka.isInside(V(xb, 0, telefon.GR_PLECOW+1), 1e-6, True))

    def test_kosz(self):
        for D, H in ((20., 25.), (46., 40.), (80., 80.)):
            with self.subTest(srednica=D, wysokosc=H):
                p, _ = wym.sprawdz_system({'SrednicaMikSys': D, 'WysokoscKosza': H})
                obrecz, tuleja = kosz.obrecz_kosza(p), kosz.tuleja_kosza(p)
                w = kosz.wymiary_kosza(p)
                self.assertTrue(obrecz.isValid() and tuleja.isValid())
                # Tuleja wisi w obręczy z odstępem na gumkę i wystaje po 5 mm z obu stron.
                self.assertGreater(obrecz.distToShape(tuleja)[0], 4)
                self.assertAlmostEqual(tuleja.BoundBox.XLength, H+10, delta=.01)
                # Mikrofon o zadanej średnicy wchodzi do tulei i opiera się o próg.
                mikrofon = bryly.walec(D/2, H, w['x0'], 0, w['zo'], bryly.OS_X)
                self.assertLess(tuleja.common(mikrofon).Volume, .02)
                self.assertGreater(tuleja.common(bryly.walec(D/2, 3, w['x0']-5, 0, w['zo'], bryly.OS_X)).Volume, 10)


class DrukIDokument(unittest.TestCase):
    def test_plan_i_eksport(self):
        for rodzaj in wym.RODZAJE:
            with self.subTest(rodzaj=rodzaj):
                plan = s.plan_systemu({'RodzajSys': rodzaj})
                for _, grupa in plan:
                    for c in grupa:
                        self.assertAlmostEqual(obwiednia(c.bryla).ZMin, 0, delta=.02, msg=c.nazwa)
                        self.assertTrue(siatka(c).isSolid(), c.nazwa)
                        # Każda część leży na stole sporą powierzchnią, nie krawędzią.
                        b = obwiednia(c.bryla)
                        dol = c.bryla.common(bryly.pudlo(b.XMin-1, b.YMin-1, -.1, b.XLength+2, b.YLength+2, .3))
                        self.assertGreater(dol.Volume, 20, c.nazwa)
        with tempfile.TemporaryDirectory() as d:
            eksportuj_plan(s.plan_systemu({'RodzajSys': wym.RODZAJE[0]}), d, prefiks='System')
            # 4 części zacisku, 7 części łańcucha i 8 pokręteł.
            self.assertEqual(len(list((Path(d)/'STL').glob('*.stl'))), 4+7+8)

    def test_dopasowanie(self):
        p, uwagi = wym.sprawdz_system({'DlugoscWys': 900., 'LiczbaWys': 2.4})
        self.assertEqual((p['DlugoscWys'], p['LiczbaWys']), (220., 2))
        self.assertEqual(len(uwagi), 2)
        with self.assertRaises(ValueError):
            wym.sprawdz_system({'RodzajSys': 'nieznany'})

    def test_dokument(self):
        doc = App.newDocument('SystemTest')
        try:
            obj = doc.addObject('Part::FeaturePython', 'System')
            s.ModelSystemu(obj)
            doc.recompute()
            self.assertGreater(len(obj.Shape.Solids), 4+7+8)
            self.assertIn('M5×45', obj.Stan)
            s.ustaw_system(obj, {'RodzajSys': wym.RODZAJE[5]})
            doc.recompute()
            self.assertGreater(len(obj.Shape.Solids), 4)
            self.assertEqual(s.odczytaj_system(obj)['RodzajSys'], wym.RODZAJE[5])
            for k in list(wym.PARAMETRY_SYS)+list(wym.OPCJE_SYS):
                self.assertTrue(obj.getDocumentationOfProperty(k), k)
        finally:
            App.closeDocument(doc.Name)


class Zacisk(unittest.TestCase):
    def dane(self, **zmiany):
        return wym.sprawdz_system({'RodzajSys': wym.RODZAJE[6], **zmiany})[0]

    def test_domyslnie_zestaw_stoi_na_zacisku(self):
        self.assertEqual(wym.DOMYSLNE_SYS['MocowanieSys'], wym.MOCOWANIA_SYS[2])
        czesci, dodatki, _ = s.generuj_system({}, False)
        nazwy = [c.nazwa for c in czesci]
        self.assertEqual(nazwy[:5], ['Zacisk', 'Kostka', 'Sruba', 'Stopka', 'Stopa'])
        rama, stopa = czesci[0].bryla, czesci[4].bryla
        # Stopa podstawy stoi na górnym ramieniu, a otwory na śrubę M6 w obu częściach leżą w jednej osi.
        self.assertLess(rama.distToShape(stopa)[0], .01)
        for z in (-6, -1, 1, 8):
            self.assertFalse(rama.isInside(V(0, 0, z), 1e-6, True) or stopa.isInside(V(0, 0, z), 1e-6, True), z)
        self.assertFalse(stopa.isInside(V(12, 0, 6.5), 1e-6, True))      # kieszeń nakrętki M6 otwarta z boku
        self.assertIn('M6×20', ' '.join(s.opis_systemu({})))

    def test_cztery_sruby(self):
        for sruba in wym.SRUBY_ZACISKU:
            with self.subTest(sruba=sruba):
                p = self.dane(SrubaZacisku=sruba)
                czesci, dodatki, uwagi = s.generuj_system(p, True)
                self.assertEqual(uwagi, [])
                drukowana = 'skok' in wym.SRUBY_ZACISKU[sruba]
                self.assertEqual([c.nazwa for c in czesci], ['Zacisk', 'Kostka', 'Sruba' if drukowana else 'PokretloZacisku', 'Stopka'])
                for c in czesci:
                    self.assertTrue(c.bryla.isValid() and len(c.bryla.Solids) == 1, c.nazwa)
                # Części i blat się nie przenikają; gwint śruby trafia w gwint kostki.
                bryly = [c.bryla for c in czesci]+[b for b, _ in dodatki]
                for a, b in itertools.combinations(bryly, 2):
                    self.assertLess(a.common(b).Volume, .05)
                # Rama jest ta sama dla każdej śruby: wymienia się tylko kostkę.
                self.assertAlmostEqual(czesci[0].bryla.Volume, zacisk.rama_zacisku(self.dane()).Volume, delta=.5)

    def test_gwint_drukowany(self):
        for sruba in list(wym.SRUBY_ZACISKU)[:2]:
            with self.subTest(sruba=sruba):
                g = wym.SRUBY_ZACISKU[sruba]
                p = self.dane(SrubaZacisku=sruba)
                w = zacisk.wymiary_zacisku(p)
                trzon, kostka = zacisk.sruba_zacisku(p), zacisk.kostka_zacisku(p)
                z = zacisk.faza_gwintu(p)+w['Lg']/2
                # Średnica zewnętrzna i rdzeń śruby zgodne z tabelą, zbocza nie bardziej strome niż 45° (druk na stojąco).
                przekroj = trzon.common(bryly.walec(20, .02, z=z))
                self.assertAlmostEqual(max(v.Point.x**2+v.Point.y**2 for v in przekroj.Vertexes)**.5, g['d']/2, delta=.06)
                self.assertTrue(trzon.isInside(V(0, g['d']/2-g['h']-.15, z), 1e-6, True))
                self.assertLessEqual(g['zbocze'], 45)
                # Kostka ma gwint o luzie 0,3 mm na promieniu przy stopniu normalnym.
                self.assertFalse(kostka.isInside(V(0, g['d']/2-g['h']+.25, 7), 1e-6, True))
                luzna = zacisk.kostka_zacisku(self.dane(SrubaZacisku=sruba, LuzGwintuSys=list(sw.LUZY_GWINTU)[2]))
                self.assertLess(luzna.Volume, kostka.Volume)

    def test_grubosci_blatu(self):
        for T in (10., 33., 80.):
            for sruba in list(wym.SRUBY_ZACISKU)[:2]:
                with self.subTest(blat=T, sruba=sruba):
                    p = self.dane(SrubaZacisku=sruba, GruboscBlatu=T)
                    w = zacisk.wymiary_zacisku(p)
                    trzon = zacisk.sruba_zacisku(p)
                    self.assertTrue(trzon.isValid() and len(trzon.Solids) == 1)
                    # Wysokość z siatki, bo obwiednia powierzchni śrubowych bywa zawyżona o parę milimetrów.
                    wierzcholki = trzon.tessellate(.1)[0]
                    self.assertAlmostEqual(max(v.z for v in wierzcholki)-min(v.z for v in wierzcholki),
                                           zacisk.LEB_SRUBY+zacisk.KOLNIERZ_SRUBY+w['L']+zacisk.CZOP_STOPKI, delta=.02)
                    # Szczelina między ramionami mieści blat, stopkę i zapas.
                    self.assertAlmostEqual(w['z1']-w['z2'], T+zacisk.ZAPAS_ZACISKU)
        # Drobny gwint M12 ma najwyżej 100 mm; przy grubym blacie reszta trzonu jest gładka i opis o tym mówi.
        p = self.dane(SrubaZacisku=list(wym.SRUBY_ZACISKU)[1], GruboscBlatu=80.)
        self.assertEqual(zacisk.wymiary_zacisku(p)['Lg'], 100.)
        self.assertIn('gładki', ' '.join(s.opis_systemu(p)))
        self.assertIn('M8×90', ' '.join(s.opis_systemu(self.dane(SrubaZacisku='Stalowa M8'))))

    def test_druk(self):
        for sruba in ('Drukowana trapezowa 16×4', 'Stalowa M8'):
            with self.subTest(sruba=sruba):
                plan = s.plan_systemu(self.dane(SrubaZacisku=sruba))
                czesci = {c.nazwa: c.bryla for _, grupa in plan for c in grupa}
                # Rama leży na boku (wysokość druku = szerokość ramy), śruba stoi na główce.
                self.assertAlmostEqual(obwiednia(czesci['Zacisk']).ZLength, zacisk.wymiary_zacisku(self.dane(SrubaZacisku=sruba))['szer'], delta=.01)
                for nazwa, bryla in czesci.items():
                    self.assertAlmostEqual(obwiednia(bryla).ZMin, 0, delta=.02, msg=nazwa)
                if 'Sruba' in czesci:
                    self.assertAlmostEqual(czesci['Sruba'].BoundBox.XLength, 32, delta=.5)
