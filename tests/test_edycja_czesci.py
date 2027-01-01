# SPDX-License-Identifier: MIT
"""Wersja 1.7: pokrętła, bieżnik, wzmocnienie, uchwyt z przekładnią, budowa i kolory elementów systemowych."""
import math, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import statywy
import stw_przegub as g
import stw_system as s
import stw_bryly as bryly
import stw_ramie as ramie
import stw_system_wymiary as wym
import stw_telefon as telefon
from statywy_wymiary import PARAMETRY, DOMYSLNE, OPCJE, WARIANTY, KSZTALTY_STOPKI, dopasuj


def nastawy(wariant, wymiary=None, **zmiany):
    wp, wo = WARIANTY[wariant]
    o = {**DOMYSLNE, **wo, **zmiany}
    p, uwagi = dopasuj({**{k: v for k, v, *_ in PARAMETRY}, **wp, **(wymiary or {})}, o)
    return p, o, uwagi


def dobra(b):
    return b.isValid() and len(b.Solids) == 1


class Pokretla(unittest.TestCase):
    def test_osobne_srednice_gora_i_dol(self):
        p, o, _ = nastawy('Heavy duty – cały moletowany', dict(MotylekSzer=24, MotylekSzerDol=18), Wzor='Gładki')
        gora, dol = (statywy.generuj_czesc(n, p, o, False) for n in ('PokretlaGora', 'PokretlaDol'))
        self.assertAlmostEqual(gora.BoundBox.XLength, 24, delta=.2)
        self.assertAlmostEqual(dol.BoundBox.XLength, 18, delta=.2)

    def test_grubosc_zeby_i_brak_kolizji(self):
        for rodzaj, zeby in (('Moletowany', 20), ('Żebrowany', 8)):
            p, o, _ = nastawy('Heavy duty – cały moletowany', dict(PokretloGr=5, PokretloZeby=zeby, PokretloRelief=1.2),
                              Wzor='Gładki', NakretkaGora=rodzaj, NakretkaDol=rodzaj)
            cienkie = nastawy('Heavy duty – cały moletowany', Wzor='Gładki', NakretkaGora=rodzaj, NakretkaDol=rodzaj)
            a = statywy.generuj_czesc('PokretlaGora', p, o, False)
            b = statywy.generuj_czesc('PokretlaGora', cienkie[0], cienkie[1], False)
            self.assertTrue(dobra(a), rodzaj)
            self.assertAlmostEqual(a.BoundBox.ZLength-b.BoundBox.ZLength, 3, delta=.01)
            cz = statywy.generuj(p, o, False)
            for kat in (0, p['Kat']):
                self.assertEqual(statywy.kolizje(p, cz, kat, 0), [], (rodzaj, kat))

    def test_grube_dno_nie_wydluza_sruby(self):
        p, _, uwagi = nastawy('Mini – do anteny', dict(PokretloGr=8))
        self.assertEqual(p['DlugoscGora'], 25)
        self.assertEqual(p['DlugoscDol'], 25)
        self.assertLess(p['PokretloGr'], 8)
        self.assertTrue(any('Grubość dna pokrętła' in u for u in uwagi))


class Bieznik(unittest.TestCase):
    def test_kazdy_bieznik_na_kazdej_stopce(self):
        for wariant, ksztalt in (('Mini – do anteny', 0), ('Mini – do anteny', 1), ('Taktyczny', 2)):
            objetosci = {}
            for rodzaj in OPCJE['Bieznik']:
                p, o, _ = nastawy(wariant, Bieznik=rodzaj, KsztaltStopki=KSZTALTY_STOPKI[ksztalt], Wzor='Gładki')
                b = statywy.generuj_czesc('Podeszwy', p, o, False)
                self.assertTrue(dobra(b), (rodzaj, ksztalt))
                objetosci[rodzaj] = b.Volume
            for rodzaj, v in objetosci.items():
                if rodzaj != 'Gładki':
                    self.assertLess(v, objetosci['Gładki'], rodzaj)
                    # Bieżnik jest wcięty: nie zabiera więcej niż trzeciej części gumy.
                    self.assertGreater(v, .66*objetosci['Gładki'], rodzaj)

    def test_agresywne_tna_glebiej_niz_zwykle(self):
        p, o, _ = nastawy('Taktyczny', Wzor='Gładki')
        ubytek = {}
        gladka = statywy.generuj_czesc('Podeszwy', p, dict(o, Bieznik='Gładki'), False).Volume
        for rodzaj in OPCJE['Bieznik']:
            ubytek[rodzaj] = gladka-statywy.generuj_czesc('Podeszwy', p, dict(o, Bieznik=rodzaj), False).Volume
        for rodzaj in ('Agresywny – głęboka jodełka', 'Agresywny – klocki'):
            self.assertGreater(ubytek[rodzaj], ubytek['Kostka terenowa'], rodzaj)

    def test_szczotka_ma_kolki_do_wydruku_dysza_04(self):
        p, o, _ = nastawy('Mini – do anteny', Wzor='Gładki', Bieznik='Szczotka – kołki w okręgach')
        b = statywy.generuj_czesc('Podeszwy', p, o, False)
        self.assertTrue(dobra(b))
        spod = b.BoundBox.ZMin
        przekroj = b.section(statywy.pudlo(-300, -300, spod+.05, 600, 600, 1e-3))
        kolka = [k for k in przekroj.Edges if k.Curve.TypeId == 'Part::GeomCircle']
        self.assertGreater(len(kolka), 30)
        # Za cienki kołek drukarka z dyszą 0,4 mm zrobi jako nitkę.
        self.assertGreaterEqual(min(k.Curve.Radius for k in kolka), .6-1e-6)
        # Nawet przy podziałce 1 mm z pola program nie schodzi poniżej 1,2 mm.
        p2, o2, _ = nastawy('Mini – do anteny', dict(BieznikPodzialka=1), Wzor='Gładki', Bieznik='Szczotka – kołki w okręgach')
        b2 = statywy.generuj_czesc('Podeszwy', p2, o2, False)
        k2 = [k for k in b2.section(statywy.pudlo(-300, -300, spod+.05, 600, 600, 1e-3)).Edges if k.Curve.TypeId == 'Part::GeomCircle']
        self.assertGreaterEqual(min(k.Curve.Radius for k in k2), .6-1e-6)

    def test_przyssawki_zostawiaja_gladka_krawedz(self):
        # Czasza musi być zamknięta gładką gumą dookoła, inaczej nie trzyma powietrza.
        p, o, _ = nastawy('Mini – do anteny', Wzor='Gładki', Bieznik='Przyssawki')
        b = statywy.generuj_czesc('Podeszwy', p, o, False)
        spod = b.BoundBox.ZMin
        plaskie = sum(f.Area for f in b.Faces if abs(f.BoundBox.ZMax-spod) < 1e-6 and f.BoundBox.ZLength < 1e-6)
        gladka = statywy.generuj_czesc('Podeszwy', p, dict(o, Bieznik='Gładki'), False)
        calosc = sum(f.Area for f in gladka.Faces if abs(f.BoundBox.ZMax-spod) < 1e-6 and f.BoundBox.ZLength < 1e-6)
        self.assertGreater(plaskie, .3*calosc)
        self.assertLess(plaskie, .8*calosc)

    def test_bieznik_nie_zmienia_wysokosci_podeszwy(self):
        p, o, _ = nastawy('Mini – do anteny', Wzor='Gładki')
        wys = {r: statywy.generuj_czesc('Podeszwy', p, dict(o, Bieznik=r), False).BoundBox.ZLength for r in OPCJE['Bieznik']}
        self.assertLess(max(wys.values())-min(wys.values()), 1e-6)

    def test_wlasna_podzialka_i_glebokosc(self):
        a = nastawy('Taktyczny', dict(BieznikPodzialka=10, BieznikGlebokosc=2.5), Bieznik='Kostka terenowa', Wzor='Gładki')
        b = nastawy('Taktyczny', Bieznik='Kostka terenowa', Wzor='Gładki')
        va, vb = (statywy.generuj_czesc('Podeszwy', x[0], x[1], False).Volume for x in (a, b))
        self.assertNotAlmostEqual(va, vb, delta=5)


class Wzmocnienie(unittest.TestCase):
    def test_wsporniki_podstawy_we_wszystkich_wariantach(self):
        for wariant in WARIANTY:
            p, o, _ = nastawy(wariant, Wzmocnienie='Tak', Wzor='Gładki')
            cz = statywy.generuj(p, o, True)
            zwykla = statywy.generuj_czesc('Podstawa', p, dict(o, Wzmocnienie='Nie'), True)
            self.assertTrue(dobra(cz['podstawa']), wariant)
            self.assertGreater(cz['podstawa'].Volume, zwykla.Volume+100, wariant)
            self.assertGreaterEqual(p['Plyta'], 6)
            self.assertGreaterEqual(p['StopkaGr'], 6)
            for kat in (0, p['Kat']/2, p['Kat']):
                kolizje = [k for k in statywy.kolizje(p, cz, kat, 0) if 'podstawa' in k]
                self.assertEqual(kolizje, [], (wariant, kat))

    def test_stary_dokument_dostaje_srednice_dolnych_pokretel(self):
        import FreeCAD as App
        doc = App.newDocument('StaryStatyw')
        try:
            obj = doc.addObject('Part::FeaturePython', 'Statyw')
            statywy.Model(obj)
            obj.MotylekSzer = 24
            for k in ('MotylekSzerDol', 'Bieznik', 'Wzmocnienie', 'PokretloGr'):
                obj.removeProperty(k)
            obj.Proxy.onDocumentRestored(obj)
            self.assertAlmostEqual(float(obj.MotylekSzerDol), 24)
            self.assertEqual(str(obj.Bieznik), 'Rowki poprzeczne')
            self.assertEqual(str(obj.Wzmocnienie), 'Nie')
        finally:
            App.closeDocument(doc.Name)


class UchwytZPrzekladnia(unittest.TestCase):
    def dane(self, **zmiany):
        return dict(wym.DOMYSLNE_SYS, RodzajSys=wym.RODZAJE[4], MechanizmTelSys=wym.MECHANIZMY_TEL[1], **zmiany)

    def test_czesci_poprawne_i_bez_kolizji(self):
        for budowa in wym.BUDOWY_SYS:
            for szer, gr in ((76, 11), (55, 6), (110, 18)):
                p = self.dane(BudowaSys=budowa, SzerokoscTelSys=szer, GruboscTelSys=gr)
                cz = {n: b for n, b, _ in telefon.uchwyt_z_przekladnia(p)}
                self.assertEqual(sorted(cz), ['Kolo', 'Korpus', 'Pokrywa', 'SzczekaZebata_1', 'SzczekaZebata_2'])
                nazwy = list(cz)
                for i, a in enumerate(nazwy):
                    self.assertTrue(dobra(cz[a]), (budowa, szer, a))
                    for b in nazwy[i+1:]:
                        self.assertLess(cz[a].common(cz[b]).Volume, .01, (budowa, szer, a, b))

    def test_zazebienie_w_calym_zakresie_ruchu(self):
        p = self.dane()
        korpus, pokrywa = telefon.korpus_przekladni(p), telefon.pokrywa_przekladni(p)
        # Od telefonu o 12 mm węższego (szczęki po 6 mm do środka) do 6 mm szerszego.
        for i in range(19):
            d = -3+i*.5
            kolo = telefon.kolo_zebate(p, math.degrees(-d/telefon.R_KOLA))
            a = telefon.szczeka_zebata(p, -d)
            b = bryly.obrocony(a, 180)
            for nazwa, x, y in (('koło–listwa', kolo, a), ('koło–druga listwa', kolo, b), ('listwa–korpus', a, korpus),
                                ('listwy', a, b), ('listwa–pokrywa', a, pokrywa)):
                self.assertLess(x.common(y).Volume, .01, (d, nazwa))

    def test_obie_szczeki_ruszaja_sie_symetrycznie(self):
        p = self.dane()
        a = telefon.szczeka_zebata(p, 4)
        b = bryly.obrocony(a, 180)
        self.assertAlmostEqual(a.BoundBox.XMin, -b.BoundBox.XMax, places=6)

    def test_zestaw_ma_o_jedno_pokretlo_mniej_i_telefon_nie_koliduje(self):
        for mechanizm, ile in zip(wym.MECHANIZMY_TEL, (8, 7)):
            p = dict(wym.DOMYSLNE_SYS, RodzajSys=wym.RODZAJE[0], MechanizmTelSys=mechanizm, LiczbaWys=2)
            czesci, dodatki, _ = s.generuj_system(p, False)
            self.assertEqual(sum(c.nazwa.startswith('Pokretlo_') for c in czesci), ile, mechanizm)
            telefon = dodatki[0][0]
            for c in czesci:
                if not c.nazwa.startswith('Pokretlo'):
                    self.assertLess(c.bryla.common(telefon).Volume, .05, (mechanizm, c.nazwa))

    def test_plan_druku_i_szczeka_lezy_plasko(self):
        p = self.dane()
        plan = s.plan_systemu(p)
        nazwy = sorted(c.nazwa for _, czesci in plan for c in czesci)
        self.assertIn('Kolo', nazwy)
        self.assertEqual(sum(n.startswith('SzczekaZebata') for n in nazwy), 2)
        szczeka = telefon.szczeka_zebata(p)
        w = telefon.wymiary_przekladni(p)
        # Spód listwy i spód bloku szczęki w jednej płaszczyźnie: druk bez podpór.
        self.assertAlmostEqual(szczeka.BoundBox.ZMin, w['zr'], places=6)
        self.assertGreater(szczeka.section(bryly.pudlo(-200, -200, w['zr']-.5, 400, 400, .5+1e-3)).Length, 150)


class BudowaIKolory(unittest.TestCase):
    def test_budowa_zmienia_wysiegnik_ale_nie_zlacze(self):
        objetosci = {}
        for budowa in wym.BUDOWY_SYS:
            b = ramie.wysiegnik(dict(wym.DOMYSLNE_SYS, BudowaSys=budowa))
            self.assertTrue(dobra(b), budowa)
            objetosci[budowa] = b.Volume
            # Spód płaski w każdej budowie: wysięgnik drukuje się na płasko.
            self.assertAlmostEqual(b.BoundBox.ZMin, -g.R_PALCA, places=6)
            self.assertGreaterEqual(b.BoundBox.YLength, g.SZER-.01)
        self.assertGreater(objetosci[wym.BUDOWY_SYS[1]], objetosci[wym.BUDOWY_SYS[0]])
        self.assertLess(objetosci[wym.BUDOWY_SYS[2]], objetosci[wym.BUDOWY_SYS[0]])

    def test_uchwyt_ze_sruba_w_kazdej_budowie(self):
        for budowa in wym.BUDOWY_SYS:
            p = dict(wym.DOMYSLNE_SYS, RodzajSys=wym.RODZAJE[4], BudowaSys=budowa)
            plecy, szczeka = telefon.plecy_uchwytu(p), telefon.szczeka_uchwytu(p)
            self.assertTrue(dobra(plecy) and dobra(szczeka), budowa)
            for przesuw in (-12, 0, 6):
                self.assertLess(plecy.common(telefon.szczeka_uchwytu(p, przesuw)).Volume, .01, (budowa, przesuw))

    def test_plansze_wedlug_koloru(self):
        p = dict(wym.DOMYSLNE_SYS, RodzajSys=wym.RODZAJE[0], GrupowanieSys='Według koloru',
                 KolorSys='Oliwkowy', KolorRuchomychSys='Czarny', KolorPokretelSys='Czerwony')
        plan = s.plan_systemu(p)
        kolory = {nazwa.rsplit('_', 1)[0]: {c.kolor for c in czesci} for nazwa, czesci in plan}
        self.assertEqual(len(kolory), 3)
        for zestaw in kolory.values():
            self.assertEqual(len(zestaw), 1)
        jeden = s.plan_systemu(dict(p, KolorRuchomychSys='Oliwkowy', KolorPokretelSys='Oliwkowy'))
        self.assertEqual(len({nazwa.rsplit('_', 1)[0] for nazwa, _ in jeden}), 1)


if __name__ == '__main__':
    unittest.main()
