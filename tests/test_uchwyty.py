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
import stw_uchwyty as u
import stw_produkcja as pr
import statywy as s
from statywy_wymiary import DOMYSLNE,dopasuj

class Uchwyty(unittest.TestCase):
    def sprawdz(self,p,dokladny=False):
        cz,t,metal,dl=u.generuj_uchwyt(p,dokladny)
        for c in cz:
            self.assertTrue(c.bryla.isValid(),c.nazwa)
            self.assertEqual(len(c.bryla.Solids),1,c.nazwa)
            self.assertTrue(pr.siatka(c).isSolid(),c.nazwa)
            self.assertLess(c.bryla.common(t).Volume,.03,c.nazwa)
        for a,b in itertools.combinations(cz,2):
            self.assertLess(a.bryla.common(b.bryla).Volume,.03,(a.nazwa,b.nazwa))
        k=next(c.bryla for c in cz if c.nazwa=='Korpus')
        suwak=next(c.bryla for c in cz if c.nazwa=='Suwak').copy()
        suwak.translate(App.Vector(p['SkokTel'],0,0))
        self.assertLess(k.common(suwak).Volume,.03,'pełne otwarcie')
        pin=u.walec(1.5,3,p['SzerokoscTel']/2+p['GumaTel']-12,8.5,-11.5)
        self.assertLess(pin.common(suwak).Volume,.03,'szczelina ogranicznika przy pełnym otwarciu')
        self.assertEqual(len(cz),4+(2 if p['ZaciskTel']==u.ZACISKI[3] else 0)+(p['MocowanieTel']!=u.MOCOWANIA[3]))
        return cz

    def test_mechanizmy_i_mocowania(self):
        for zacisk,moc in itertools.product(u.ZACISKI,u.MOCOWANIA):
            with self.subTest(zacisk=zacisk,moc=moc):
                self.sprawdz(dict(u.DOMYSLNE_TEL,ZaciskTel=zacisk,MocowanieTel=moc),True)

    def test_wymiary_i_eksport(self):
        for w,l,t in ((55.,100.,6.),(105.,190.,22.)):
            for zacisk in u.ZACISKI:
                p=dict(u.DOMYSLNE_TEL,SzerokoscTel=w,DlugoscTel=l,GruboscTel=t,SkokTel=18.,ZaciskTel=zacisk)
                with self.subTest(w=w,zacisk=zacisk):
                    self.sprawdz(p)
        p=dict(u.DOMYSLNE_TEL,ZaciskTel=u.ZACISKI[3])
        plan=u.plan_uchwytu(p)
        self.assertEqual({n:len(c) for n,c in plan},{'PETG_01':3,'TPU_01':2,'PA_01':2})
        with tempfile.TemporaryDirectory() as d:
            pr.eksportuj_plan(plan,d,osobne_stl=True,osobne_3mf=True)
            self.assertEqual(len(list(Path(d).glob('*.3mf'))),3)
            self.assertEqual(len(list((Path(d)/'STL').glob('*.stl'))),7)
            for n,grupa in plan:
                f=next(Path(d).glob('*'+n+'*.3mf'))
                with ZipFile(f) as z:
                    model=ET.fromstring(z.read('3D/3dmodel.model'))
                self.assertEqual(len(model.findall('m:build/m:item',{'m':pr.NS})),len(grupa))

    def test_dokument_i_statyw(self):
        doc=App.newDocument('TestUchwyt')
        try:
            st=doc.addObject('Part::FeaturePython','Statyw')
            s.Model(st);st.GwintRzeczywisty=False;st.Wzor='Gładki'
            obj=doc.addObject('Part::FeaturePython','Telefon')
            u.ModelUchwytu(obj);p=dict(u.DOMYSLNE_TEL)
            u.ustaw_uchwyt(obj,p)
            obj.StatywReferencyjny=st
            obj.Placement=u.polozenie_na_statywie(st,p)
            doc.recompute()
            self.assertFalse(obj.Shape.isNull())
            self.assertAlmostEqual(obj.Placement.Base.z,u.polozenie_na_statywie(st,p).Base.z)
            self.assertLess(st.Shape.common(obj.Shape).Volume,.03)
            self.assertGreater(obj.Shape.BoundBox.ZMin,st.Plyta.Value)
            obj.DlugoscTel=170.
            doc.recompute()
            self.assertAlmostEqual(obj.Placement.Base.z,u.polozenie_na_statywie(st,u.odczytaj_uchwyt(obj)).Base.z)
            obj.ZaciskTel=u.ZACISKI[3]
            doc.recompute()
            self.assertTrue(obj.Shape.isValid())
            with tempfile.TemporaryDirectory() as d:
                f=str(Path(d)/'uchwyt.FCStd')
                doc.saveAs(f);App.closeDocument(doc.Name)
                doc=App.openDocument(f)
                self.assertEqual(str(doc.getObject('Telefon').ZaciskTel),u.ZACISKI[3])
                doc.recompute()
                self.assertTrue(doc.getObject('Telefon').Shape.isValid())
        finally:
            App.closeDocument(doc.Name)
