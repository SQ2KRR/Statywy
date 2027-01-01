# SPDX-License-Identifier: MIT
import unittest
import tempfile
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from dataclasses import replace
import FreeCAD as App
from stw_soyuz_do_druku import MOCOWANIA, NastawySoyuz, nastawy_obiektu, elementy, wstaw_obudowe, wypelnij, eksportuj, profil_zlacza, czesci_z_dokumentu, stoly_druku
from stw_3mf import RDZEN as NS
from stw_bryly import obwiednia
from stw_kolory import ZESTAWY, pola_zestawu

class SoyuzDoDruku(unittest.TestCase):
    def kontrola(self,cz):
        for i,a in enumerate(cz):
            self.assertTrue(a.bryla.isValid(),a.nazwa)
            self.assertTrue(all(s.isClosed() for s in a.bryla.Solids),a.nazwa)
            for b in cz[i+1:]:
                if a.bryla.BoundBox.intersect(b.bryla.BoundBox):
                    self.assertLess(a.bryla.common(b.bryla).Volume,.001,(a.nazwa,b.nazwa))

    def test_trzy_polaczenia(self):
        for typ in ('Gwint','Wkręty','Klej'):
            with self.subTest(typ=typ):
                cz=elementy(replace(NastawySoyuz(),polaczenie=typ))
                self.kontrola(cz)
                self.assertEqual(len(cz),14)
                d={c.nazwa:c.bryla for c in cz}
                self.assertFalse(d['Korpus'].isInside(App.Vector(0,0,75),.001,True))
                self.assertEqual(len(d['Logo_litery'].Solids),4)

    def test_gwint_g12_przyjmuje_przejsciowke(self):
        """Przejściówka wkręca się do końca przy każdym luzie, a zwoje naprawdę zachodzą na siebie."""
        import stw_przejsciowka as prz
        from statywy_wymiary import LUZY_GWINTU, luz_gwintu
        for luz in LUZY_GWINTU:
            with self.subTest(luz=luz):
                n=replace(NastawySoyuz(),luz_gwintu=luz,polaczenie='Klej',logo='Bez emblematu')
                cz=elementy(n)
                self.kontrola(cz)
                spod=next(c.bryla for c in cz if c.nazwa=='Spod_z_gwintem')
                trzpien=prz.gwint(prz.G12,luz_gwintu(luz,n.gwint_wlasny),prz.DLUGOSC_GWINTU[prz.G12])
                wspolne=[]
                for kat in range(0,360,15):
                    t=trzpien.copy();t.rotate(App.Vector(),App.Vector(0,0,1),kat)
                    wspolne.append(spod.common(t).Volume)
                self.assertLess(min(wspolne),.5)
                self.assertGreater(max(wspolne),100)
                kolnierz=prz.walec(prz.R_KOLNIERZA,4,z=-4)
                self.assertLess(spod.common(kolnierz).Volume,.001)

    def test_bez_gwintu_i_stare_dokumenty(self):
        n=replace(NastawySoyuz(),mocowanie=MOCOWANIA[1],polaczenie='Klej',logo='Bez emblematu')
        cz=elementy(n)
        self.kontrola(cz)
        self.assertIn('Spod_z_otworem',[c.nazwa for c in cz])
        class Stary:
            NastawySoyuz='{"polaczenie": "Klej", "kapsula": 20.0}'
        self.assertEqual(nastawy_obiektu(Stary).mocowanie,MOCOWANIA[1])
        self.assertEqual(nastawy_obiektu(Stary).kapsula,20)

    def test_skrajne_kapsuly_i_pcb(self):
        for d,h,w,dl in ((6,2,12,25),(36,12,30,70)):
            n=replace(NastawySoyuz(),polaczenie='Klej',logo='Nakładka',kapsula=d,
                      grubosc_kapsuly=h,pcb_szer=w,pcb_dl=dl,pcb_otwory_x=w-4,pcb_otwory_z=dl-4)
            self.kontrola(elementy(n))

    def test_gwint_fizyczny(self):
        n=NastawySoyuz()
        a,b=profil_zlacza(n,26)
        k=App.Vector(0,0,26)
        import Part,math
        rdzen=math.pi*(22.6**2-20.5**2)*9
        self.assertGreater(a.Volume,rdzen+100)
        self.assertGreater(b.Volume,math.pi*(22.9**2)*9+100)
        pierscien=Part.makeCylinder(27.5,9,k).cut(b)
        for kat in (0,90,180,270):
            c=a.copy()
            c.rotate(App.Vector(),App.Vector(0,0,1),-kat)
            c.translate(App.Vector(0,0,-3*kat/360))
            self.assertLess(pierscien.common(c).Volume,.001)

    def test_eksport_3mf(self):
        n=replace(NastawySoyuz(),polaczenie='Wkręty')
        cz=elementy(n)
        with tempfile.TemporaryDirectory() as d:
            cel=eksportuj(cz,d,n)
            self.assertTrue((cel/'nastawy.json').is_file())
            emblemat,=cel.glob('Soyuz_Emblemat_wielokolorowy-*.3mf')
            with ZipFile(emblemat) as z:
                self.assertIsNone(z.testzip())
                root=ET.fromstring(z.read('3D/3dmodel.model'))
                self.assertEqual(len(root.findall('.//{%s}component'%NS)),3)
                self.assertEqual(len(root.findall('.//{%s}item'%NS)),1)
                self.assertEqual(len(root.findall('.//{http://schemas.microsoft.com/3dmanufacturing/material/2015/02}colorgroup')),2)
            self.assertGreater(len(list(cel.glob('*.3mf'))),2)

    def test_wszystkie_czesci_trafiaja_na_stoly(self):
        cz=elementy()
        plan=stoly_druku(cz,NastawySoyuz())
        self.assertEqual(sorted(c.nazwa for _,g in plan for c in g),sorted(c.nazwa for c in cz))
        for _,grupa in plan:
            for c in grupa:
                if not c.nazwa.startswith('Logo_'):
                    self.assertAlmostEqual(obwiednia(c.bryla).ZMin,0,places=3,msg=c.nazwa)

    def test_kolory_nie_przeliczaja_geometrii(self):
        a=elementy();b=elementy(replace(NastawySoyuz(),kolor_korpus='Czarny',material_korpus='ASA'))
        self.assertIs(a[-1].bryla,b[-1].bryla)
        korpus=next(c for c in b if c.nazwa=='Korpus')
        self.assertEqual((korpus.material,korpus.kolor),('ASA',(.2,.2,.2)))

    def test_litery_odcinaja_sie_od_tla_w_kazdym_zestawie(self):
        for zestaw in ZESTAWY:
            n=NastawySoyuz(**pola_zestawu(zestaw,{'korpus':('kolor_korpus',),'akcent':('kolor_zloto',),'wstawki':('kolor_tlo',),'guma':('kolor_wnetrze',)}))
            kolory={c.nazwa:c.kolor for c in elementy(n)}
            self.assertNotEqual(kolory['Logo_litery'],kolory['Logo_tlo'],zestaw)

    def test_edycja_zostawia_te_same_obiekty(self):
        doc=App.newDocument('TestEdycja')
        try:
            grupa=wstaw_obudowe(doc,'Soyuz',NastawySoyuz())
            nazwy=lambda:{x.KodCzesci:x.Name for x in grupa.Group if hasattr(x,'KodCzesci')}
            przed=nazwy()
            wypelnij(grupa,NastawySoyuz(logo='Bez emblematu'))
            po=nazwy()
            self.assertEqual(po,{k:v for k,v in przed.items() if not k.startswith('Logo_')})
            self.assertEqual(len(doc.getObject('ElementyKupne').Group),2)
        finally:
            App.closeDocument(doc.Name)

    def test_dokument(self):
        n=replace(NastawySoyuz(),polaczenie='Klej',logo='Bez emblematu')
        doc=App.newDocument('TestObudowa')
        try:
            grupa=wstaw_obudowe(doc,'Soyuz 017 Tube',n)
            self.assertTrue(grupa.NastawySoyuz)
            self.assertEqual(len(doc.getObject('ElementyKupne').Group),2)
            self.assertEqual({c.kolor for c in czesci_z_dokumentu(grupa)[0]},{c.kolor for c in elementy(n)})
            ob=next(x for x in grupa.Group if hasattr(x,'KodCzesci'))
            ob.MaterialDruku='ASA';ob.KolorDruku=(1.,0.,0.)
            cz,_=czesci_z_dokumentu(grupa)
            self.assertEqual(cz[0].material,'ASA');self.assertEqual(cz[0].kolor,(1.,0.,0.))
        finally:
            App.closeDocument(doc.Name)
