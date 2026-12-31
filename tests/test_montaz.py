# SPDX-License-Identifier: MIT
import os
os.environ.setdefault('SQ2KRR_JEZYK','pl')
import tempfile
import unittest
from pathlib import Path
from itertools import combinations
import stw_system as s
import stw_montaz as m

class Montaz(unittest.TestCase):
    def dane(self, **zmiany):
        return dict(s.DOMYSLNE_SYS, **zmiany)

    def test_profile(self):
        for profil in s.PROFILE_WYS:
            p=self.dane(ProfilWys=profil, SzerRamienia=24., WysRamienia=25.)
            b=s.wysiegnik(p)
            self.assertTrue(b.isValid() and len(b.Solids)==1,profil)
            self.assertAlmostEqual(b.BoundBox.ZMin,-7.5,delta=.01)
        obj=[]
        for profil in s.PROFILE_ZAC[1:]:
            p=self.dane(ProfilZac=profil)
            b=s.rama_zacisku(p)
            self.assertTrue(b.isValid() and len(b.Solids)==1,profil)
            obj.append(b.Volume)
        self.assertLess(obj[0],obj[1]); self.assertLess(obj[1],obj[2])

    def test_zestaw_okuc(self):
        p=self.dane(BudowaSys=s.BUDOWY_SYS[1], MechanizmTelSys=s.MECHANIZMY_TEL[1], SrubaZacisku='Stalowa M8')
        c,ok,z,_=m.model(p)
        n=int(p['LiczbaWys'])+1
        self.assertEqual(sum(b.nazwa=='Śruba M5×45' for b in ok),n)
        self.assertEqual(sum(b.nazwa=='Tulejka M5 Ø10×10 mm' for b in ok),2*n)
        self.assertEqual(sum('ogranicznik' in b.nazwa for b in ok),2)
        self.assertEqual(z,[])
        for a,b in combinations(c+ok,2):
            if a.bryla is None or b.bryla is None: continue
            if 'ogranicznik' in b.nazwa and a.nazwa=='Pokrywa':continue # samogwintowanie
            if 'ogranicznik' in a.nazwa and b.nazwa=='Pokrywa':continue
            if a.bryla.BoundBox.intersect(b.bryla.BoundBox):
                self.assertLess(a.bryla.common(b.bryla).Volume,.08,(a.nazwa,b.nazwa))

    def test_ograniczniki_ruchu(self):
        p=self.dane(MechanizmTelSys=s.MECHANIZMY_TEL[1])
        w=s.wymiary_przekladni(p)
        x,y=s.pin_przekladni(p)
        sworzen=s.walec(1.5,4.,x,y,w['zr']+1)
        for przesuw in (-6.,0.,3.):
            self.assertLess(s.szczeka_zebata(p,przesuw).common(sworzen).Volume,.01)
        for przesuw in (-8.,5.):
            self.assertGreater(s.szczeka_zebata(p,przesuw).common(sworzen).Volume,1.)

    def test_html(self):
        p=self.dane(RodzajSys=s.RODZAJE[4],MechanizmTelSys=s.MECHANIZMY_TEL[1])
        with tempfile.TemporaryDirectory() as d:
            plik=Path(d)/'montaz.html'
            m.dokumentacja(p,plik)
            html=plik.read_text()
            for t in ('Wykaz części','Mechanizm telefonu bez pokrywy','Śruba M3×8','<svg','Szczęka z listwą zębatą'):
                self.assertIn(t,html)
