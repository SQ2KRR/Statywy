# SPDX-License-Identifier: MIT
"""Nowy projekt staje na pasującym gwincie, a gdy go nie ma, obok pozostałych."""
import os
import unittest
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import FreeCAD as App
from stw_przejsciowka import G12, SPOD_PIERSCIENIA, UNS58
from stw_projekty import nastawy_karty, rodzaj
from stw_bryly import walec
from stw_galeria import KARTY
from stw_mikrofony_wymiary import MOCOWANIA_MIK
from stw_ustawianie import obwiednia, ustaw_w_dokumencie


class Ustawianie(unittest.TestCase):
    def setUp(self):
        self.doc = App.newDocument('Ustawianie')

    def tearDown(self):
        App.closeDocument(self.doc.Name)

    def dodaj(self, karta, **zmiany):
        klucz = KARTY[karta][1]
        szybkie = {'model': {'SzczegolyModelu': 'Nie'}}.get(klucz, {})
        obj = rodzaj(klucz).nowy(self.doc, {**nastawy_karty(karta), **szybkie, **zmiany})
        self.doc.recompute()
        return obj, ustaw_w_dokumencie(klucz, obj)

    def przejsciowki(self):
        return [x for x in self.doc.Objects if getattr(x, 'RodzajSys', '') == 'Przejściówka do gwintu']

    def test_mikrofon_na_samym_statywie_dostaje_przejsciowke(self):
        statyw, podpora = self.dodaj('statyw_mini')
        self.assertIsNone(podpora)
        for karta, gwint in (('mik_soyuz', UNS58), ('mik_studyjny', G12)):
            with self.subTest(karta=karta):
                mikrofon, podpora = self.dodaj(karta)
                self.assertEqual([podpora], self.przejsciowki())
                self.assertEqual(str(podpora.GoraPrzejsciowki), gwint)
                self.assertAlmostEqual(podpora.Placement.Base.z, statyw.Plyta.Value-SPOD_PIERSCIENIA, places=3)
                # Nic z mikrofonu nie sięga płyty statywu, choć koszyk Soyuza zwisa 43 mm poniżej gwintu.
                self.assertGreater(obwiednia(mikrofon).ZMin, statyw.Plyta.Value+2.9)
                self.assertLess(mikrofon.Placement.Base.z, podpora.Shape.BoundBox.ZMax)
                self.assertEqual(podpora.PodwyzszeniePrz.Value, {'mik_soyuz': 40, 'mik_studyjny': 0}[karta])
                self.doc.removeObject(podpora.Name)
                self.doc.removeObject(mikrofon.Name)

    def test_koszyk_mikrofonu_omija_szyjke_i_wisi_nad_noga(self):
        self.dodaj('statyw_mini')
        mikrofon, przejsciowka = self.dodaj('mik_soyuz')
        obrecze = [x.Shape.transformed(mikrofon.Placement.toMatrix()) for x in mikrofon.Group if x.Label.startswith('Obręcz')]
        self.assertEqual(len(obrecze), 2)
        for obrecz in obrecze:
            self.assertLess(obrecz.common(przejsciowka.Shape).Volume, .01)
            # Pierwsza noga statywu jest na azymucie 0.
            self.assertGreater(obrecz.BoundBox.Center.x, 50)
            self.assertAlmostEqual(obrecz.BoundBox.Center.y, 0, delta=1)

    def test_zajety_gwint_nie_przyjmuje_drugiego_mikrofonu(self):
        self.dodaj('statyw_mini')
        pierwszy, _ = self.dodaj('mik_studyjny')
        drugi, podpora = self.dodaj('mik_studyjny')
        self.assertIsNone(podpora)
        self.assertEqual(len(self.przejsciowki()), 1)
        self.assertGreater(drugi.Shape.BoundBox.XMin, pierwszy.Shape.BoundBox.XMax)

    def test_soyuz_do_druku_staje_na_statywie(self):
        statyw, _ = self.dodaj('statyw_mini')
        mikrofon, podpora = self.dodaj('mik_soyuz_druk', logo='Bez emblematu', polaczenie='Klej')
        self.assertEqual([podpora], self.przejsciowki())
        self.assertEqual(str(podpora.GoraPrzejsciowki), G12)
        self.assertGreater(obwiednia(mikrofon).ZMin, statyw.Plyta.Value+2.9)
        spod = next(x for x in mikrofon.Group if getattr(x, 'KodCzesci', '') == 'Spod_z_gwintem')
        # Zwoje ustawione bez wkręcania nakładają się na siebie, więc pytamy tylko o materiał poza gwintem.
        wspolne = spod.Shape.transformed(mikrofon.Placement.toMatrix()).common(podpora.Shape)
        gwint = walec(11.2, 20, z=mikrofon.Placement.Base.z-1)
        self.assertLess(wspolne.cut(gwint).Volume, .01)
        bez, podpora = self.dodaj('mik_soyuz_druk', mocowanie='Bez – otwór na przewód', logo='Bez emblematu', polaczenie='Klej')
        self.assertIsNone(podpora)

    def test_mikrofon_staje_na_wysiegniku(self):
        ramie, _ = self.dodaj('mik_ramie', GoraPrzejsciowki=G12)
        mikrofon, podpora = self.dodaj('mik_studyjny', StylMik='Butelka z okrągłą głowicą')
        self.assertIs(podpora, ramie)
        self.assertGreater(mikrofon.Placement.Base.z, 100)
        self.assertFalse(self.przejsciowki())

    def test_nakretka_foto_na_srubie_statywu_smuklego(self):
        statyw, _ = self.dodaj('smukly_standard')
        mikrofon, podpora = self.dodaj('mik_studyjny', MocowanieMik=MOCOWANIA_MIK[1])
        self.assertIs(podpora, statyw)
        self.assertGreater(mikrofon.Placement.Base.z, 8)
        # Gwint G 1/2 na tę śrubę nie wejdzie, więc taki mikrofon staje obok.
        self.assertIsNone(self.dodaj('mik_studyjny')[1])

    def test_uchwyt_telefonu_idzie_za_statywem(self):
        statyw, _ = self.dodaj('statyw_mini')
        uchwyt, podpora = self.dodaj('tel_statyw')
        self.assertIs(podpora, statyw)
        self.assertIs(uchwyt.StatywReferencyjny, statyw)
        self.assertIsNone(self.dodaj('mik_studyjny')[1])

    def test_dwa_wolne_statywy_i_projekty_obok_siebie(self):
        self.dodaj('statyw_mini')
        drugi, _ = self.dodaj('statyw_mini')
        self.assertIsNone(self.dodaj('mik_soyuz')[1])
        granice = sorted((obwiednia(x) for x in self.doc.Objects if hasattr(x, 'Plyta') or hasattr(x, 'ModelOdniesienia')), key=lambda b: b.XMin)
        self.assertEqual(len(granice), 3)
        for lewy, prawy in zip(granice, granice[1:]):
            self.assertAlmostEqual(prawy.XMin-lewy.XMax, 40, delta=.5)


if __name__ == '__main__':
    unittest.main()
