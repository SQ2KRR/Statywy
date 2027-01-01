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
import Part
import stw_3mf
from stw_bryly import obwiednia
import statywy
import stw_produkcja as produkcja
import stw_nawisy as nawisy
from statywy_wymiary import DOMYSLNE, PARAMETRY, TRYBY, dopasuj

def dane(**zmiany):
    o=dict(DOMYSLNE,Wzor='Gładki',LebGora='Imbusowy',LebDol='Imbusowy')
    o.update(zmiany)
    p,_=dopasuj({k:v for k,v,*_ in PARAMETRY},o)
    return p,o

class FDM(unittest.TestCase):
    def test_tryby_i_powrot(self):
        p,o=dane()
        klasyczna=statywy.generuj(p,o,False)
        klasyczne=produkcja.czesci(p,o,klasyczna)
        self.assertTrue(all(c.ocena is None for c in klasyczne))
        # Tylko noga: nie zmieniaj innych pasowań ani objętości.
        o['TrybNogi']=TRYBY[2]
        zmieniona=statywy.generuj(p,o,False)
        self.assertLess(zmieniona['noga'].Volume,klasyczna['noga'].Volume)
        for k in ('podstawa','stopka','tpu'):
            self.assertAlmostEqual(zmieniona[k].Volume,klasyczna[k].Volume,places=5)
        self.assertAlmostEqual(obwiednia(zmieniona['noga']).XLength,obwiednia(klasyczna['noga']).XLength,places=5)
        wynik=produkcja.czesci(p,o,zmieniona)
        self.assertEqual(sum(c.ocena is not None for c in wynik),3)
        noga0 = next(c for c in klasyczne if c.nazwa=='Noga_1')
        noga1 = next(c for c in wynik if c.nazwa=='Noga_1')
        self.assertLess(noga1.ocena.pole_nawisow,nawisy.ocen(noga0.bryla,45).pole_nawisow)
        o['TrybNogi']='Jak globalny'
        self.assertIs(statywy.generuj(p,o,False),klasyczna)
        for mode in TRYBY[1:]:
            o['Priorytet']=mode
            c=statywy.generuj(p,o,False)
            for x in produkcja.czesci(p,o,c):
                self.assertIsNotNone(x.ocena)
                self.assertTrue(x.bryla.isValid())
                self.assertTrue(produkcja.siatka(x).isSolid())
            self.assertFalse(statywy.kolizje(p,c,*statywy.polozenie(p,'Rozłożony')))
        o['Priorytet']=TRYBY[0]
        self.assertAlmostEqual(statywy.generuj(p,o,False)['noga'].Volume,klasyczna['noga'].Volume,places=6)

    def test_kolor_i_material(self):
        p,o=dane(MaterialNogi='ASA',KolorNogi='Niebieski',KolorStopki='Czerwony',
                 KolorPodstawa='Niebieski',MaterialPodstawa='ASA')
        c=statywy.generuj(p,o,False)
        czesci=produkcja.czesci(p,o,c)
        self.assertEqual(next(x for x in czesci if x.nazwa=='Noga_1').material,'ASA')
        for tryb in ('Według materiału','Według koloru','Według materiału i koloru','Wspólny stół'):
            o['Grupowanie']=tryb
            plan=produkcja.stoly(p,o,c)
            self.assertEqual(sum(len(g) for _,g in plan),16)
            for _,g in plan:
                if tryb in ('Według koloru','Według materiału i koloru'):
                    self.assertEqual(len({x.kolor for x in g}),1)
                if tryb in ('Według materiału','Według materiału i koloru'):
                    self.assertEqual(len({x.material for x in g}),1)
        with tempfile.TemporaryDirectory() as d:
            plik=Path(d)/'kolory.3mf'
            produkcja.zapisz_3mf(czesci,plik)
            with ZipFile(plik) as z:
                tekst=z.read('3D/3dmodel.model').decode()
            # Bambu Studio i OrcaSlicer szukają dosłownie przedrostka „m:”.
            self.assertIn('<m:colorgroup id=',tekst)
            model=ET.fromstring(tekst.encode())
            ns={'r':stw_3mf.RDZEN,'m':stw_3mf.MATERIALY}
            grupy=model.findall('r:resources/m:colorgroup',ns)
            self.assertEqual(len(grupy),len({x.kolor for x in czesci}))
            # Slicery czytają tylko pierwszy kolor grupy, więc każdy filament ma własną.
            barwy={g.attrib['id']:[k.attrib['color'] for k in g] for g in grupy}
            obiekty=model.findall('r:resources/r:object',ns)
            self.assertEqual(len(obiekty),len(czesci))
            for obj,x in zip(obiekty,czesci):
                self.assertEqual(barwy[obj.attrib['pid']],['#'+produkcja.kod_koloru(x.kolor)+'FF'])
                self.assertEqual(obj.attrib['pindex'],'0')
        o['KolorNogi']='Zielony'
        self.assertIs(statywy.generuj(p,o,False),c)

    def test_analiza_i_raport(self):
        self.assertEqual(nawisy.ocen(Part.makeBox(5,6,7),45).pole_nawisow,0.)
        # Półka podparta tylko z jednej strony: wykryj powierzchnię nieleżącą na stole.
        ksztalt=Part.makeBox(2,5,8).fuse(Part.makeBox(8,5,2,App.Vector(0,0,6)))
        self.assertGreater(nawisy.ocen(ksztalt,45).pole_nawisow,25.)
        _, ocena=nawisy.orientuj(ksztalt,'Szukaj mniejszych nawisów',45)
        self.assertLess(ocena.pole_nawisow,25.)
        p,o=dane(TrybNogi=TRYBY[2])
        c=statywy.generuj(p,o,False)
        with tempfile.TemporaryDirectory() as d:
            pliki = produkcja.eksportuj_plan(produkcja.stoly(p,o,c),d)
            raport = next(Path(f) for f in pliki if f.endswith('.csv'))
            tekst=raport.read_text(encoding='utf-8-sig')
            self.assertIn('Noga_1',tekst)
            self.assertIn('Ryzyko nawisu',tekst)

    def test_katy_i_sruby(self):
        # Skrajne kąty oraz obie śruby; otwory nie mogą wyjść poza bryłę.
        for kat in (30,60):
            p,o=dane(Priorytet=TRYBY[2])
            p.update(KatNawisu=kat,SrubaGora=4.,SrubaDol=4.)
            p,_=dopasuj(p,o)
            c=statywy.generuj(p,o,False)
            for k in ('podstawa','noga','stopka','tpu'):
                self.assertEqual(len(c[k].Solids),1)
                self.assertTrue(c[k].isValid())
