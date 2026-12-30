# SPDX-License-Identifier: MIT
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import unittest
import tempfile
from pathlib import Path
import FreeCAD as App
import statywy
import stw_produkcja as produkcja
from statywy_wymiary import DOMYSLNE, PROFILE, KONSTRUKCJE, PRZEBIEGI, TRYBY, dopasuj

def generuj(profil, budowa, przebieg=PRZEBIEGI[0], **wymiary):
    o=dict(DOMYSLNE,Wzor='Gładki',ProfilNogi=profil,BudowaNogi=budowa,PrzebiegNogi=przebieg)
    p,_=dopasuj(wymiary,o)
    return p,o,statywy.generuj(p,o,False)

class ProfileNog(unittest.TestCase):
    def sprawdz(self,p,o,c):
        self.assertTrue(c['noga'].isValid())
        self.assertEqual(len(c['noga'].Solids),1)
        n=next(x for x in produkcja.czesci(p,o,c) if x.nazwa=='Noga_1')
        self.assertTrue(produkcja.siatka(n).isSolid())
        for widok in ('Złożony','Rozłożony'):
            self.assertFalse(statywy.kolizje(p,c,*statywy.polozenie(p,widok,c['w'])))
        w=c['w']
        # Niezmienione wymiary obu zawiasów, otwory pozostają drożne.
        for x,z in ((0,w.g),(w.l,w.d)):
            otwor=statywy.os_sruby(z['otwor']/2-.01,-z['jezyk']/2,z['jezyk']/2,x)
            self.assertLess(c['noga'].common(otwor).Volume,.01)

    def test_profile_i_konstrukcje(self):
        for profil in PROFILE:
            objetosci=[]
            for budowa in KONSTRUKCJE:
                with self.subTest(profil=profil,budowa=budowa):
                    p,o,c=generuj(profil,budowa)
                    self.sprawdz(p,o,c)
                    objetosci.append(c['noga'].Volume)
                    if budowa in KONSTRUKCJE[2:]:
                        self.assertGreaterEqual(c['kieszenie'],2)
                        self.assertGreater(c['ubytek'],0)
            if len(objetosci)==4:
                self.assertGreaterEqual(objetosci[1]+1e-4,objetosci[0])
                self.assertLess(objetosci[2],objetosci[0])
                self.assertLess(objetosci[3],objetosci[2])

    def test_zwezenie_i_fdm(self):
        for profil in PROFILE:
            with self.subTest(profil=profil):
                p,o,c=generuj(profil,KONSTRUKCJE[2],PRZEBIEGI[1],Dlugosc=90.,Srednica=55.,SrubaGora=4.,SrubaDol=4.)
                self.sprawdz(p,o,c)
                self.assertGreaterEqual(c['kieszenie'],2)
                o['TrybNogi']=TRYBY[2]
                fdm=statywy.generuj(p,o,False)
                self.sprawdz(p,o,fdm)
                self.assertGreaterEqual(fdm['kieszenie'],2)
                self.assertGreater(fdm['noga'].Volume,c['noga'].Volume)
                # Same osie i części współpracujące.
                for k in ('podstawa','stopka','tpu'):
                    self.assertAlmostEqual(c[k].Volume,fdm[k].Volume,places=5)
                if profil==PROFILE[2]:
                    with tempfile.TemporaryDirectory() as d:
                        plan=produkcja.stoly(p,o,fdm)
                        produkcja.eksportuj_plan(plan,d)
                        self.assertEqual(len(list(Path(d).glob('*.3mf'))),3)

    def test_parametry_dokumentu(self):
        doc=App.newDocument('ProfileTest')
        try:
            obj=doc.addObject('Part::FeaturePython','Statyw')
            statywy.Model(obj)
            obj.GwintRzeczywisty=False
            obj.ProfilNogi=PROFILE[2]
            obj.BudowaNogi=KONSTRUKCJE[3]
            obj.PrzebiegNogi=PRZEBIEGI[1]
            obj.ZwezenieNogi=35.
            doc.recompute()
            self.assertFalse(obj.Shape.isNull())
            self.assertEqual(statywy.odczytaj(obj)[0]['ZwezenieNogi'],35.)
            self.assertIn('Kieszenie:',obj.Stan)
            self.assertIn('Molet i pancerz działają tylko',obj.Stan)
            obj.ProfilNogi=PROFILE[0]
            obj.BudowaNogi=KONSTRUKCJE[0]
            obj.PrzebiegNogi=PRZEBIEGI[0]
            doc.recompute()
            self.assertFalse(obj.Shape.isNull())
        finally:
            App.closeDocument(doc.Name)
