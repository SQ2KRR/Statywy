# SPDX-License-Identifier: MIT
import math
import tempfile
import unittest
from pathlib import Path
import FreeCAD as App
import Part
import stw_modele_mikrofonow as m


class ModeleMikrofonow(unittest.TestCase):
    def test_wymiary_soyuz(self):
        for nazwa in m.MODELE[:2]:
            cz=m.bryly_modelu(nazwa,False,False)
            ob=m.compound([s for _,s,_ in cz]).BoundBox
            self.assertAlmostEqual(ob.ZLength,226,places=4)
            self.assertAlmostEqual(ob.XLength,55,places=4)
            self.assertEqual(len([s for n,s,_ in cz if 'membrana 34 mm' in n]),2)

    def test_kosz_i_gwint(self):
        cz=m.bryly_modelu(m.MODELE[0],True,True)
        s=next(s for n,s,_ in cz if n.startswith('Adapter statywowy'))
        self.assertEqual(len(s.Solids),1)
        self.assertFalse(s.isInside(App.Vector(0,0,3),.001,True))
        self.assertTrue(s.isInside(App.Vector(10,0,3),.001,True))
        self.assertEqual(len([n for n,_,_ in cz if n=='Słupek koszyka']),4)

    def test_shure(self):
        cz=m.bryly_modelu(m.MODELE[2],True,False)
        s=next(s for n,s,_ in cz if n.startswith('Chromowana klatka'))
        b=s.optimalBoundingBox()
        self.assertAlmostEqual(b.XLength,55.6,places=4)
        self.assertAlmostEqual(b.YLength,77.8,places=4)
        self.assertAlmostEqual(b.ZLength,100,places=4)
        self.assertGreater(len(s.Faces),30)
        stopka=next(s for n,s,_ in cz if n.startswith('Stopka'))
        self.assertFalse(stopka.isInside(App.Vector(0,0,3),.001,True))
        self.assertEqual(len(stopka.Solids),1)

    def test_pochylenie(self):
        cz=m.bryly_modelu(m.MODELE[2],False,False,30)
        s=next(s for n,s,_ in cz if n.startswith('Chromowana klatka'))
        self.assertGreater(s.BoundBox.YLength,77.8)

    def test_dokument_i_zapis(self):
        doc=App.newDocument('TestOdniesienia')
        try:
            grupa=m.wstaw_model(doc,m.MODELE[0],False,False)
            self.assertTrue(grupa.Group)
            self.assertAlmostEqual(grupa.MasaMikrofonu,.950)
            self.assertFalse(hasattr(grupa,'StylMik'))
            with tempfile.TemporaryDirectory() as katalog:
                sciezka=str(Path(katalog)/'Mikrofon.FCStd')
                doc.saveAs(sciezka)
                App.closeDocument(doc.Name)
                doc=App.openDocument(sciezka)
                self.assertEqual(doc.getObject('MikrofonOdniesienia').ModelOdniesienia,m.MODELE[0])
        finally:
            App.closeDocument(doc.Name)

    def test_nieprawidlowe_nastawy(self):
        with self.assertRaises(ValueError): m.bryly_modelu('brak')
        with self.assertRaises(ValueError): m.shure(False,90)
