# SPDX-License-Identifier: MIT
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import itertools
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import FreeCAD as App
import Part
import Mesh
import stw_3mf
from stw_bryly import obwiednia
import statywy
import stw_produkcja as produkcja
from statywy_wymiary import DOMYSLNE, PARAMETRY, POKRETLA, dopasuj, wylicz

class Produkcja(unittest.TestCase):
    def dane(self, **zmiany):
        o = dict(DOMYSLNE, Wzor='Gładki', **{})
        o.update(zmiany)
        p, _ = dopasuj({k:v for k,v,*_ in PARAMETRY},o)
        return p,o

    def test_pokretla(self):
        for rodzaj, m in itertools.product(POKRETLA,(3,4)):
            with self.subTest(rodzaj=rodzaj,m=m):
                p,o = self.dane(NakretkaGora=rodzaj, NakretkaDol=rodzaj)
                p.update(SrubaGora=m,SrubaDol=m)
                p,_ = dopasuj(p,o)
                w = wylicz(p,o)
                for z in (w.g,w.d):
                    s = statywy.motylek(p,z)
                    self.assertTrue(s.isValid())
                    self.assertEqual(len(s.Solids),1)
                    self.assertTrue(produkcja.siatka(produkcja.Czesc('test','PLA',s,(1,1,1))).isSolid())

    def sprawdz_plan(self,p,plan):
        for _,grupa in plan:
            obwiednie = [obwiednia(c.bryla) for c in grupa]
            for b in obwiednie:
                self.assertAlmostEqual(b.ZMin,0,places=5)
                self.assertGreaterEqual(b.XMin, p['OdstepDruku']-1e-5)
                self.assertGreaterEqual(b.YMin, p['OdstepDruku']-1e-5)
                self.assertLessEqual(b.XMax, p['Stol']-p['OdstepDruku']+1e-5)
                self.assertLessEqual(b.YMax, p['StolDl']-p['OdstepDruku']+1e-5)
            for a,b in itertools.combinations(obwiednie,2):
                self.assertGreaterEqual(max(b.XMin-a.XMax,a.XMin-b.XMax,b.YMin-a.YMax,a.YMin-b.YMax),p['OdstepDruku']-1e-5)

    def test_eksport(self):
        p,o = self.dane(NakretkaGora='Trójramienny',NakretkaDol='Moletowany')
        cz = statywy.generuj(p,o,False)
        plan = produkcja.stoly(p,o,cz)
        self.assertEqual(len(plan),3)
        self.sprawdz_plan(p,plan)
        with tempfile.TemporaryDirectory() as d:
            produkcja.eksportuj_plan(plan,d)
            self.assertEqual(len(list(Path(d).glob('STL/*.stl'))),16)
            ns = {'m':stw_3mf.RDZEN}
            razem = 0
            for plik in Path(d).glob('*.3mf'):
                with ZipFile(plik) as z:
                    self.assertIsNone(z.testzip())
                    root = ET.fromstring(z.read('3D/3dmodel.model'))
                    obiekty = root.findall('m:resources/m:object',ns)
                    build = root.findall('m:build/m:item',ns)
                    self.assertEqual({x.attrib['id'] for x in obiekty},{x.attrib['objectid'] for x in build})
                    self.assertTrue(all(x.find('m:mesh',ns) is not None for x in obiekty))
                    razem += len(obiekty)
            self.assertEqual(razem,16)
            for plik in Path(d).glob('STL/*.stl'):
                self.assertTrue(Mesh.Mesh(str(plik)).isSolid())
        p.update(Stol=100.,StolDl=100.)
        o['Grupowanie']='Wspólny stół'
        plan=produkcja.stoly(p,o,cz)
        self.assertGreater(len(plan),1)
        self.sprawdz_plan(p,plan)
        self.assertEqual(sum(len(g) for _,g in plan),16)

    def test_za_duza(self):
        c=produkcja.Czesc('za_duza','PLA',Part.makeBox(101,110,1),(1,1,1))
        with self.assertRaises(ValueError):
            produkcja.pakuj([c],100,100,5)

    def test_dokument(self):
        doc = App.newDocument('TestStatywy')
        try:
            obj = doc.addObject('Part::FeaturePython','MiniQFH')
            statywy.Model(obj)
            obj.Wzor = 'Gładki'
            obj.GwintRzeczywisty = False
            doc.recompute()
            self.assertEqual(len(obj.Shape.Solids),22)
            self.assertIn('Kolizji brak',obj.Stan)
            obj.Widok = 'Do druku'
            doc.recompute()
            self.assertEqual(len(obj.Shape.Solids),16)
            obj.removeProperty('StolDl')
            obj.removeProperty('MaterialPokretel')
            obj.Proxy.onDocumentRestored(obj)
            self.assertEqual(obj.StolDl.Value,220)
            self.assertEqual(str(obj.MaterialPokretel),'PLA')
        finally:
            App.closeDocument(doc.Name)

    def test_domyslny_gwint_i_molet(self):
        p,o = self.dane(Wzor='Rombowy')
        cz=statywy.generuj(p,o,True)
        self.assertGreater(cz['zeby'],0)
        plan=produkcja.stoly(p,o,cz)
        self.sprawdz_plan(p,plan)
        for _,g in plan:
            for c in g:
                self.assertTrue(produkcja.siatka(c).isSolid())

class Przejsciowki(unittest.TestCase):
    def test_kazdy_gwint_i_luz_daje_zamknieta_siatke(self):
        """Do 4.0 przejściówka G 1/2 na G 1/2 kończyła się komunikatem „Siatka nie jest zamknięta”, a przy luzie 0,30 pękała sama bryła."""
        from stw_projekty import nastawy_karty, rodzaj
        from stw_system_wymiary import OPCJE_SYS
        p = nastawy_karty('sys_przejsciowka')
        for dol, gora, luz in itertools.product(OPCJE_SYS['DolPrzejsciowki'], OPCJE_SYS['GoraPrzejsciowki'], OPCJE_SYS['LuzGwintuSys'][:3]):
            with self.subTest(dol=dol, gora=gora, luz=luz):
                plan = rodzaj('system').plan({**p, 'DolPrzejsciowki': dol, 'GoraPrzejsciowki': gora, 'LuzGwintuSys': luz})
                for c in (c for _, grupa in plan for c in grupa if c.nazwa == 'Przejsciowka'):
                    m = produkcja.siatka(c)
                    self.assertTrue(m.isSolid() and not m.hasNonManifolds())
                    self.assertAlmostEqual(m.Volume/c.bryla.Volume, 1, delta=.01)


if __name__ == '__main__':
    unittest.main()
