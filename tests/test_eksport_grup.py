# SPDX-License-Identifier: MIT
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import FreeCAD as App
import stw_3mf
from stw_bryly import obwiednia
import statywy
import stw_produkcja as produkcja
import stw_dokumenty_produkcji as dp
from statywy_wymiary import DOMYSLNE, PARAMETRY, dopasuj

def plan_domyslny(**opcje):
    o=dict(DOMYSLNE,Wzor='Gładki')
    o.update(opcje)
    p,_=dopasuj({k:v for k,v,*_ in PARAMETRY},o)
    cz=statywy.generuj(p,o,False)
    return produkcja.stoly(p,o,cz)

def czytaj(plik):
    with ZipFile(plik) as z:
        assert z.testzip() is None
        return ET.fromstring(z.read('3D/3dmodel.model'))

NS={'m':stw_3mf.RDZEN}

class EksportGrup(unittest.TestCase):
    def test_trzy_grupy_i_translacje(self):
        plan = plan_domyslny()
        self.assertEqual({n:len(g) for n,g in plan},{'PETG_01':7,'PLA_01':6,'TPU_01':3})
        with tempfile.TemporaryDirectory() as d:
            pliki = produkcja.eksportuj_plan(plan,d,osobne_stl=False)
            self.assertEqual(len(pliki),3)
            self.assertEqual(len(list(Path(d).glob('*.3mf'))),3)
            for (nazwa,grupa),plik in zip(plan,pliki):
                model=czytaj(plik)
                obiekty=model.findall('m:resources/m:object',NS)
                build=model.findall('m:build/m:item',NS)
                self.assertEqual(len(build),len(grupa))
                self.assertEqual(len(obiekty),len(grupa))
                self.assertEqual(len(model.findall('m:resources/m:object/m:components',NS)),0)
                transformacje=[]
                kolejne=dict(produkcja.w_kolejnosci_kolorow(plan))[nazwa]
                for obiekt,item,c in zip(obiekty,build,kolejne):
                    self.assertEqual(obiekt.attrib['id'],item.attrib['objectid'])
                    self.assertIn(c.nazwa,obiekt.attrib['name'])
                    tr=[float(x) for x in item.attrib['transform'].split()]
                    transformacje.append(tuple(tr[9:]))
                    self.assertEqual(tr[:9],[1,0,0,0,1,0,0,0,1])
                    w=obiekt.findall('m:mesh/m:vertices/m:vertex',NS)
                    x=[float(v.attrib['x']) for v in w]; y=[float(v.attrib['y']) for v in w]; z=[float(v.attrib['z']) for v in w]
                    # Każda siatka ma lokalny środek XY i spód Z=0.
                    self.assertAlmostEqual((min(x)+max(x))/2,0,delta=.1)
                    self.assertAlmostEqual((min(y)+max(y))/2,0,delta=.1)
                    self.assertAlmostEqual(min(z),0,delta=.03)
                    b=obwiednia(c.bryla)
                    self.assertAlmostEqual(min(x)+tr[9],b.XMin,delta=.1)
                    self.assertAlmostEqual(max(y)+tr[10],b.YMax,delta=.1)
                    self.assertAlmostEqual(min(z)+tr[11],0,delta=.03)
                self.assertEqual(len(set(transformacje)),len(grupa))

    def test_wybrane_i_osobne(self):
        plan = plan_domyslny()
        wybrane=produkcja.wybierz_czesci(plan,{('PLA_01','Pokretlo_Gora_2'),('TPU_01','Podeszwa_1')})
        self.assertEqual(len(wybrane),2)
        with tempfile.TemporaryDirectory() as d:
            cel=produkcja.nowy_folder_eksportu(d)
            drugi=produkcja.nowy_folder_eksportu(d)
            self.assertNotEqual(cel,drugi)
            produkcja.eksportuj_plan(wybrane,cel,osobne_stl=True,osobne_3mf=True)
            self.assertEqual(len(list(cel.glob('*.3mf'))),2)
            self.assertEqual(len(list((cel/'Osobne_3MF').glob('*.3mf'))),2)
            self.assertEqual(len(list((cel/'STL').glob('*.stl'))),2)
            for plik in cel.rglob('*.3mf'):
                self.assertEqual(len(czytaj(plik).findall('m:build/m:item',NS)),1)
            with self.assertRaises(ValueError):
                produkcja.eksportuj_plan([],drugi)
        self.assertEqual(produkcja.wybierz_czesci(plan,[]),[])

    def test_osobne_dokumenty(self):
        plan = plan_domyslny()
        docs = dp.utworz_dokumenty(plan)
        try:
            self.assertEqual(len(docs),3)
            for doc,(nazwa,grupa) in zip(docs,plan):
                self.assertEqual(len(dp.grupy_dokumentu(doc)),1)
                odczyt=dp.plan_z_dokumentu(doc)
                self.assertEqual(odczyt[0][0],nazwa)
                self.assertEqual(len(odczyt[0][1]),len(grupa))
                for a,b in zip(grupa,odczyt[0][1]):
                    self.assertEqual(a.nazwa,b.nazwa)
                    self.assertEqual(a.material,b.material)
                    self.assertAlmostEqual(a.bryla.Volume,b.bryla.Volume,places=5)
                    self.assertAlmostEqual(obwiednia(a.bryla).XMin,obwiednia(b.bryla).XMin,places=5)
                for obj in dp.grupy_dokumentu(doc)[0][1].Group:
                    self.assertEqual(len(obj.Shape.Solids),1)
        finally:
            for doc in docs:
                App.closeDocument(doc.Name)

    def test_grupowanie_kolor(self):
        for wariant in ('Według koloru','Według materiału i koloru','Wspólny stół'):
            plan=plan_domyslny(Grupowanie=wariant)
            with tempfile.TemporaryDirectory() as d:
                pliki=produkcja.eksportuj_plan(plan,d,osobne_stl=False)
                self.assertEqual(len(pliki),len(plan))
                self.assertEqual(sum(len(czytaj(f).findall('m:build/m:item',NS)) for f in pliki),16)

    def test_kolejnosc_kolorow_wspolna_dla_plikow(self):
        """Slicer numeruje filamenty według pliku, więc kolejność kolorów musi być wszędzie ta sama."""
        plan=plan_domyslny(Grupowanie='Wspólny stół',KolorNogi='Zielony',KolorPodeszwy='Czerwony')
        plan+=[('drugi_01',list(reversed(plan[0][1])))]
        kolejnosci=[list(dict.fromkeys(c.kolor for c in grupa)) for _,grupa in produkcja.w_kolejnosci_kolorow(plan)]
        self.assertGreater(len(kolejnosci[0]),2)
        self.assertEqual(kolejnosci[0],kolejnosci[1])

    def test_nazwy_plikow_mowia_o_kolorze(self):
        plan=plan_domyslny(Grupowanie='Według materiału i koloru')
        with tempfile.TemporaryDirectory() as d:
            nazwy=[Path(f).name for f in produkcja.eksportuj_plan(plan,d)]
        self.assertTrue(any(n.startswith('Statyw_PETG_pomaranczowy_01-') and n.endswith('.3mf') for n in nazwy),nazwy)
        self.assertIn('PETG_pomaranczowy_01_Podstawa.stl',nazwy)
