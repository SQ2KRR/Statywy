# SPDX-License-Identifier: MIT
"""Dokumentacja projektu we wspólnym układzie dodatków SQ2KRR i panel we wspólnym standardzie. Wymaga okna FreeCAD."""
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Testy sprawdzają polskie nazwy; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')

try:
    import FreeCAD as App
    import stw_dokumentacja
    import stw_panel as sp
    from stw_galeria import KARTY
    from stw_projekty import rodzaj
except ImportError:
    App = None


def panel():
    return sp.pokaz_panel()


def dokument(karta):
    p = panel()
    p.nowy_projekt(karta)
    return p, stw_dokumentacja.dokument(p.rodzaj, p.edytor, 'Próba')


@unittest.skipUnless(App and App.GuiUp, 'Wymaga okna FreeCAD')
class DokumentacjaProjektow(unittest.TestCase):
    def test_kazdy_rodzaj_do_druku_ma_czesci_kroki_i_ustawienia(self):
        karty = {}
        for klucz, (_, nazwa, _, _, _) in KARTY.items():
            if rodzaj(nazwa).plan is not None:
                karty.setdefault(nazwa, klucz)
        self.assertEqual(set(karty), {'statyw', 'smukly', 'system', 'mikrofon', 'uchwyt', 'soyuz'})
        for nazwa, klucz in karty.items():
            with self.subTest(nazwa):
                _, (dane, zapisy) = dokument(klucz)
                self.assertTrue(dane.czesci and dane.kroki and len(dane.parametry) > 3)
                self.assertTrue(all(c.bryla is not None and c.rozsunieta is not None for c in dane.czesci))
                self.assertEqual(len(zapisy), 1)

    def test_soyuz_ma_polskie_nazwy_i_kupne_wkladki(self):
        _, (dane, _) = dokument('mik_soyuz_druk')
        nazwy = {c.nazwa: c for c in dane.czesci}
        self.assertEqual(nazwy['Dolna kopuła'].pochodzenie, 'druk')
        self.assertEqual(nazwy['Kapsuła – obwiednia'].pochodzenie, 'zakup')


@unittest.skipUnless(App and App.GuiUp, 'Wymaga okna FreeCAD')
class PanelWStandardzie(unittest.TestCase):
    def test_tryb_i_kroki_ze_wspolnego_modulu(self):
        p = panel()
        p.ustaw_tryb(False)
        self.assertEqual(p.naglowek_kroku1._krok[1], 1)
        p.ustaw_tryb(True)
        self.assertEqual(p.naglowek_kroku1._krok[1], 0)
        self.assertTrue(p.jest_zaawansowany and p.zaawansowany.isChecked())
        p.ustaw_tryb(False)

    def test_panel_nie_wymusza_wysokosci_okna(self):
        p = panel()
        p.nowy_projekt('statyw_mini')
        self.assertLess(p.minimumSizeHint().height(), 800)

    def test_kontrolki_maja_opisy(self):
        from stw_panel_wspolny import bez_podpowiedzi
        self.assertEqual(bez_podpowiedzi(panel()), [])

    def test_soyuz_mozna_utworzyc_i_edytowac(self):
        doc = App.newDocument('ProbaSoyuz')
        try:
            p = panel()
            p.nowy_projekt('mik_soyuz_druk')
            p.zatwierdz()
            grupa = p.obiekt
            self.assertTrue(grupa.NastawySoyuz)
            p.edytor.wpisz({'kolor_korpus': 'Czarny'})
            p.zatwierdz()
            korpus = next(x for x in grupa.Group if getattr(x, 'KodCzesci', '') == 'Korpus')
            self.assertAlmostEqual(korpus.KolorDruku[0], .2, places=2)
            plan = rodzaj('soyuz').plan_obiektu(grupa, 'Według koloru')
            self.assertTrue(any(nazwa.startswith('Emblemat') for nazwa, _ in plan))
        finally:
            App.closeDocument(doc.Name)


if __name__ == '__main__':
    unittest.main()
