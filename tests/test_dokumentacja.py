# SPDX-License-Identifier: MIT
"""Dokumentacja projektu we wspólnym układzie dodatków SQ2KRR: części, nazwy i zakupy z generatorów każdego rodzaju projektu."""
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
except ImportError:
    App = None


def projekt(klucz):
    """Obiekt projektu z karty galerii w nowym dokumencie, utworzony tak samo jak z panelu."""
    doc = App.newDocument('Dokumentacja')
    rodzaj = sp.KARTY[klucz][1]
    return rodzaj, sp.utworz_obiekt(rodzaj, doc, _dane(klucz, rodzaj))


def _dane(klucz, rodzaj):
    nastawy = sp.nastawy_karty(klucz)
    return (nastawy[0], nastawy[1], False) if rodzaj == 'statyw' else nastawy


@unittest.skipUnless(App and App.GuiUp, 'Obiekty projektów powstają w FreeCAD z oknem')
class DokumentacjaProjektow(unittest.TestCase):
    def tearDown(self):
        for nazwa in [n for n in App.listDocuments() if n.startswith('Dokumentacja')]:
            App.closeDocument(nazwa)

    def dokument(self, klucz):
        rodzaj, obj = projekt(klucz)
        App.ActiveDocument.recompute()
        return obj, stw_dokumentacja.dokument(rodzaj, obj)

    def test_statyw_ma_nazwane_czesci_i_tyle_bryl_co_obiekt(self):
        obj, (dane, zapisy) = self.dokument('statyw_mini')
        nazwy = {c.nazwa: c for c in dane.czesci}
        self.assertEqual(nazwy['Podstawa'].ilosc, 1)
        for nazwa in ('Noga', 'Stopka', 'Podeszwa', 'Śruba górna', 'Śruba dolna'):
            self.assertEqual(nazwy[nazwa].ilosc, 3, nazwa)
        self.assertEqual(nazwy['Śruba górna'].pochodzenie, 'zakup')
        self.assertEqual(nazwy['Noga'].pochodzenie, 'druk')
        self.assertEqual(sum(len(c.bryla.Solids) for c in dane.czesci), len(obj.Shape.Solids))
        self.assertEqual(zapisy, ())
        self.assertGreater(len(dane.parametry), 20)
        self.assertNotIn('Widok', [opis for opis, _ in dane.parametry])

    def test_zestaw_ma_kroki_zakupy_i_wlasna_instrukcje(self):
        obj, (dane, zapisy) = self.dokument('tel_przekladnia')
        self.assertGreaterEqual(len(dane.kroki), 3)
        self.assertTrue(any(c.pochodzenie == 'zakup' for c in dane.czesci))
        self.assertTrue(all(c.rozsunieta is not None for c in dane.czesci))
        self.assertEqual(len(zapisy), 1)
        (tytul, naglowki, wiersze), = dane.tabele
        self.assertEqual(len(naglowki), 3)
        self.assertTrue(wiersze)
        # Pozycje łączą sztuki tak samo jak wykaz zestawu w stw_montaz.
        self.assertEqual(next(c.ilosc for c in dane.czesci if c.nazwa == 'Wysięgnik'), 2)

    def test_mikrofon_i_uchwyt_maja_wlasne_nazwy_a_nie_nazwy_zestawu(self):
        _, (mikrofon, _) = self.dokument('mik_studyjny')
        self.assertEqual([c.nazwa for c in mikrofon.czesci], ['Korpus', 'Kosz', 'Uchwyt wkładki'])
        _, (uchwyt, _) = self.dokument('tel_statyw')
        self.assertIn('Nakładka lewa', [c.nazwa for c in uchwyt.czesci])
        self.assertEqual(uchwyt.czesci[-1].pochodzenie, 'zakup')

    def test_czesci_stoja_tam_gdzie_obiekt(self):
        rodzaj, obj = projekt('mik_studyjny')
        obj.Placement = App.Placement(App.Vector(100, 0, 0), App.Rotation())
        App.ActiveDocument.recompute()
        dane, _ = stw_dokumentacja.dokument(rodzaj, obj)
        self.assertAlmostEqual(min(c.bryla.BoundBox.XMin for c in dane.czesci), obj.Shape.BoundBox.XMin, places=3)


@unittest.skipUnless(App and App.GuiUp, 'Wymaga okna FreeCAD')
class PanelWStandardzie(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel = sp._panel or sp.pokaz_panel()

    def test_kazda_karta_jest_widoczna_bez_poszerzania_panelu(self):
        # Do 3.4 czwarta karta grupy chowała się pod krawędzią listy o stałej wysokości.
        for lista in self.panel.galerie:
            ostatnia = lista.visualItemRect(lista.item(lista.count() - 1))
            self.assertLessEqual(ostatnia.bottom(), lista.viewport().height(), lista.item(0).text())

    def test_tryb_i_kroki_ze_wspolnego_modulu(self):
        p = self.panel
        p.ustaw_tryb(False)
        self.assertEqual(p.naglowek_kroku1._krok[1], 1)
        p.ustaw_tryb(True)
        self.assertEqual(p.naglowek_kroku1._krok[1], 0)
        self.assertTrue(p.jest_zaawansowany and p.zaawansowany.isChecked())
        p.ustaw_tryb(False)

    def test_panel_nie_wymusza_wysokosci_okna(self):
        self.panel.nowy_projekt('statyw_mini')
        self.assertLess(self.panel.minimumSizeHint().height(), 700)

    def test_kontrolki_maja_opisy(self):
        from stw_panel_wspolny import bez_podpowiedzi
        self.assertEqual(bez_podpowiedzi(self.panel), [])


if __name__ == '__main__':
    unittest.main()
