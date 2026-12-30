# SPDX-License-Identifier: MIT
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import unittest
from stw_podglad import Historia

class HistoriaUstawien(unittest.TestCase):
    def test_cofnij_ponow_i_nowa_galaz(self):
        h=Historia({'x':0})
        h.zapisz({'x':1});h.zapisz({'x':2});h.zapisz({'x':2})
        self.assertEqual(len(h.stany),3)
        self.assertEqual(h.krok(-1),{'x':1})
        self.assertEqual(h.krok(1),{'x':2})
        h.krok(-1);h.zapisz({'x':3})
        self.assertEqual(h.krok(1),{'x':3})
        self.assertEqual(len(h.stany),3)

    def test_limit(self):
        h=Historia(0,limit=3)
        for i in range(1,10):h.zapisz(i)
        self.assertEqual(h.stany,[7,8,9])
        self.assertEqual(h.krok(-1),8)
        self.assertEqual(h.krok(-1),7)
        self.assertEqual(h.krok(-1),7)
