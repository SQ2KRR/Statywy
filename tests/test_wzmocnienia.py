# SPDX-License-Identifier: MIT
import unittest
import stw_system as s
import stw_ramie as ramie
import stw_system_wymiary as wym
import stw_zacisk as zacisk
import stw_montaz as m

class Wzmocnienia(unittest.TestCase):
    def test_tpu_i_molet(self):
        p=dict(wym.DOMYSLNE_SYS,BudowaSys=wym.BUDOWY_SYS[1],ProfilWys=wym.PROFILE_WYS[5],
               ChwytSys='Molet rombowy',GumaBlatu=2.,ZebroRamy=13.,ZebroBelki=7.,
               SrubaZacisku='Stalowa M8',MechanizmTelSys=wym.MECHANIZMY_TEL[1])
        cz,ok,_,d=m.model(p)
        self.assertTrue(all(c.bryla.isValid() and len(c.bryla.Solids)==1 for c in cz))
        gumy=[c for c in cz if c.material=='TPU']
        self.assertEqual(len(gumy),2)
        blat=d[1][0]
        for c in gumy:
            self.assertLess(c.bryla.common(blat).Volume,.001)
            self.assertAlmostEqual(c.bryla.distToShape(blat)[0],0.,delta=.01)
        self.assertEqual(ramie.przekroj_ramienia(p)[1:],(24.,26.))
        plan=s.plan_systemu(p)
        self.assertEqual(sum(c.material=='TPU' for _,gr in plan for c in gr),2)
    def test_zebra(self):
        p=dict(wym.DOMYSLNE_SYS,ProfilWys=wym.PROFILE_WYS[5],ProfilZac=wym.PROFILE_ZAC[3])
        self.assertGreater(ramie.wysiegnik(dict(p,ZebroBelki=8.)).Volume,ramie.wysiegnik(p).Volume)
        self.assertGreater(zacisk.rama_zacisku(dict(p,ZebroRamy=14.)).Volume,zacisk.rama_zacisku(p).Volume)
