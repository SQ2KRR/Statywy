# SPDX-License-Identifier: MIT
import os
os.environ.setdefault('SQ2KRR_JEZYK','pl')
import tempfile
import unittest
from pathlib import Path
from itertools import combinations
import stw_bryly as bryly
import stw_ramie as ramie
import stw_system_wymiary as wym
import stw_telefon as telefon
import stw_zacisk as zacisk
import stw_montaz as m
import stw_arkusze as arkusze

class Montaz(unittest.TestCase):
    def dane(self, **zmiany):
        return dict(wym.DOMYSLNE_SYS, **zmiany)

    def test_profile(self):
        for profil in wym.PROFILE_WYS:
            p=self.dane(ProfilWys=profil, SzerRamienia=24., WysRamienia=25.)
            b=ramie.wysiegnik(p)
            self.assertTrue(b.isValid() and len(b.Solids)==1,profil)
            self.assertAlmostEqual(b.BoundBox.ZMin,-7.5,delta=.01)
        obj=[]
        for profil in wym.PROFILE_ZAC[1:]:
            p=self.dane(ProfilZac=profil)
            b=zacisk.rama_zacisku(p)
            self.assertTrue(b.isValid() and len(b.Solids)==1,profil)
            obj.append(b.Volume)
        self.assertLess(obj[0],obj[1]); self.assertLess(obj[1],obj[2])

    def test_zestaw_okuc(self):
        p=self.dane(BudowaSys=wym.BUDOWY_SYS[1], MechanizmTelSys=wym.MECHANIZMY_TEL[1], SrubaZacisku='Stalowa M8')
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
        p=self.dane(MechanizmTelSys=wym.MECHANIZMY_TEL[1])
        w=telefon.wymiary_przekladni(p)
        x,y=telefon.pin_przekladni(p)
        sworzen=bryly.walec(1.5,4.,x,y,w['zr']+1)
        for przesuw in (-6.,0.,3.):
            self.assertLess(telefon.szczeka_zebata(p,przesuw).common(sworzen).Volume,.01)
        for przesuw in (-8.,5.):
            self.assertGreater(telefon.szczeka_zebata(p,przesuw).common(sworzen).Volume,1.)

    def test_html(self):
        p=self.dane(RodzajSys=wym.RODZAJE[4],MechanizmTelSys=wym.MECHANIZMY_TEL[1])
        with tempfile.TemporaryDirectory() as d:
            plik=Path(d)/'montaz.html'
            arkusze.zapisz_html(arkusze.arkusze_systemu(p),plik)
            html=plik.read_text(encoding='utf-8')
            for t in ('Wykaz części','Bez pokrywy przekładni','Śruba M3×8','<svg','Szczęka z listwą'):
                self.assertIn(t,html)
