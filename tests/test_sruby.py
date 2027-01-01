# SPDX-License-Identifier: MIT
"""Kupne śruby i nakrętki: czy po skręceniu wystaje ich tyle, ile trzeba, i czy nakrętka ma się o co oprzeć."""
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import itertools
import unittest

import stw_mikrofony as m
import stw_przejsciowka as prz
import stw_ramie as ramie
import stw_smukly as s
import stw_system_wymiary as wym
import stw_uchwyty as u
from stw_bryly import V
from stw_mikrofony_wymiary import STYLE_MIK
from stw_smukly_wymiary import DOMYSLNE_SMU, NAKRETKI, ODMIANY_SMU, PLYTA, SAMOHAMOWNA, UNC14, UNC38, ZAWIASY

# Ile śruby może wejść w sprzęt: gniazdo 1/4 cala w aparacie bywa głębokie tylko na 5,5 mm, 3/8 cala na około 10 mm.
WYSTAJE = {UNC14: (4.5, 5.5), UNC38: (7., 10.)}


def wewnatrz(bryla, x, y, z):
    return bryla.isInside(V(x, y, z), 1e-6, True)


class StatywSmukly(unittest.TestCase):
    def test_sruba_w_glowicy_nie_wybije_dna_aparatu(self):
        for gora, (dol, szczyt) in WYSTAJE.items():
            p = {**DOMYSLNE_SMU, 'GoraSmu': gora}
            sruba = next(b for n, b in s.okucia(p) if n.startswith(('Śruba 1/4', 'Śruba 3/8')))
            tarcza = next(c.bryla for c in s.zloz(p, False) if c.nazwa == 'Tarcza')
            with self.subTest(gora=gora):
                self.assertAlmostEqual(tarcza.BoundBox.ZMin, 0, places=3)          # tarcza z nakrętką dociska głowicę
                self.assertTrue(dol <= sruba.BoundBox.ZMax-tarcza.BoundBox.ZMax <= szczyt)

    def test_sruby_zawiasow_i_stopek_siegaja_za_nakretki(self):
        for odmiana, zawias, dokrecanie in itertools.product(ODMIANY_SMU, ZAWIASY, NAKRETKI):
            p = {**DOMYSLNE_SMU, **ODMIANY_SMU[odmiana], 'ZawiasSmu': zawias, 'NakretkaSmu': dokrecanie, 'StopkaSmu': PLYTA}
            okucia = s.okucia(p)
            # Pierwsza noga stoi na azymucie 0, więc jej dwie śruby, w zawiasie i w stopce, leżą wzdłuż osi Y.
            sruby, nakretki = ([b.BoundBox.YMax for n, b in okucia if n.startswith(rodzaj)][:2] for rodzaj in ('Śruba M', 'Nakrętka M'))
            with self.subTest(odmiana=odmiana, zawias=zawias, dokrecanie=dokrecanie):
                wystaje = [a-b for a, b in zip(sruby, nakretki)]
                self.assertGreaterEqual(min(wystaje), 1 if dokrecanie == SAMOHAMOWNA else .5)
                self.assertLess(max(wystaje), 6.1)


class NakretkaFoto(unittest.TestCase):
    """Nakrętka 1/4 cala leży 2 mm nad spodem: wyżej nie dosięga jej śruba zwykłego statywu, a otwarta od dołu by wypadła."""

    def sprawdz(self, bryla, gdzie):
        self.assertTrue(wewnatrz(bryla, *gdzie(1.)))
        self.assertFalse(wewnatrz(bryla, *gdzie(2.3)))
        self.assertFalse(wewnatrz(bryla, *gdzie(7.)))

    def test_mikrofon(self):
        for styl in STYLE_MIK:
            p = m.sprawdz_mikrofon({'MocowanieMik': m.MOCOWANIA_MIK[1], 'StylMik': styl})[0]
            self.sprawdz(m.generuj_mikrofon(p, False)[0][0].bryla, lambda z: (0, 5, z))

    def test_stopa_podstawy(self):
        p = wym.sprawdz_system({'MocowanieSys': wym.MOCOWANIA_SYS[1]})[0]
        self.sprawdz(ramie.stopa_podstawy(p, False), lambda z: (0, 5, z))

    def test_uchwyt_telefonu(self):
        czesci = u.generuj_uchwyt({**u.DOMYSLNE_TEL, 'MocowanieTel': u.NA_FOTO}, False)[0]
        adapter = next(c.bryla for c in czesci if c.nazwa == 'Adapter')
        spod = adapter.BoundBox.YMin
        self.sprawdz(adapter, lambda z: (0, spod+z, -31))


class Przejsciowki(unittest.TestCase):
    def test_sruba_wsuwana_z_boku(self):
        dlugosci = {prz.UNC14: 9.525, prz.UNC38: 12.7}
        for gora, dol in itertools.product(dlugosci, wym.DOLY_PRZEJSCIOWKI):
            p = wym.sprawdz_system({'RodzajSys': wym.PRZEJSCIOWKA, 'GoraPrzejsciowki': gora, 'DolPrzejsciowki': dol})[0]
            bryla = prz.przejsciowka_przegubu(p) if dol == wym.OD_PRZEGUBU else prz.przejsciowka_statywu(p)
            # Punkt nad brzegiem łba, po stronie przeciwnej do szczeliny: od wierzchu schodzimy, aż trafimy w miejsce na łeb.
            x, wierzch = -prz.SRUBY[gora][1]/2+.6, bryla.BoundBox.ZMax
            nad_lbem = next(i/10 for i in range(1, 100) if not wewnatrz(bryla, x, 0, wierzch-i/10))
            z_dolu, z_gory = WYSTAJE[UNC14 if gora == prz.UNC14 else UNC38]
            with self.subTest(gora=gora, dol=dol):
                self.assertTrue(z_dolu <= dlugosci[gora]-nad_lbem+.1 <= z_gory, nad_lbem)


if __name__ == '__main__':
    unittest.main()
