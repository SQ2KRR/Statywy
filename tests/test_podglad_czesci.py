# SPDX-License-Identifier: MIT
"""Podgląd pojedynczej części i molet na całym statywie (wersja 1.6)."""
import os, sys, time, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import statywy
from statywy_wymiary import PARAMETRY, DOMYSLNE, WARIANTY, dopasuj


def nastawy(wariant, **zmiany):
    wp, wo = WARIANTY[wariant]
    o = {**DOMYSLNE, **wo, **zmiany}
    p, _ = dopasuj({**{k: v for k, v, *_ in PARAMETRY}, **wp}, o)
    return p, o


class PodgladCzesci(unittest.TestCase):
    def test_czesc_buduje_sie_bez_pozostalych(self):
        p, o = nastawy('Mini – do anteny', Wzor='Gładki')
        statywy._czesc.cache_clear()
        statywy.generuj_czesc('Stopki', p, o, False)
        rodzaje = statywy._czesc.cache_info().currsize
        self.assertEqual(rodzaje, 1, 'wybór stopki nie może budować nogi ani podstawy')

    def test_kazda_pozycja_listy_daje_bryle(self):
        p, o = nastawy('Heavy duty – cały moletowany', Wzor='Gładki', Detale='Tak')
        for nazwa in statywy.CZESCI_PODGLADU:
            s = statywy.generuj_czesc(nazwa, p, o, False)
            self.assertTrue(s is not None and s.isValid() and s.Volume > 1, nazwa)

    def test_szybki_podglad_czesci_ponizej_dwoch_sekund(self):
        p, o = nastawy('Heavy duty – cały moletowany', Wzor='Gładki')
        statywy._czesc.cache_clear()
        for nazwa in ('Podstawa', 'Stopki', 'PokretlaGora'):
            t = time.time()
            statywy.generuj_czesc(nazwa, p, o, False)
            self.assertLess(time.time()-t, 2.0, nazwa)

    def test_zmiana_moletu_nog_nie_przelicza_podstawy(self):
        p, o = nastawy('Mini – do anteny')
        a = statywy.generuj_czesc('Podstawa', p, dict(o, Wzor='Rombowy'), False)
        b = statywy.generuj_czesc('Podstawa', p, dict(o, Wzor='Skośny'), False)
        self.assertIs(a, b)


class MoletCalosci(unittest.TestCase):
    def test_heavy_duty_kompletny_i_bez_kolizji(self):
        p, o = nastawy('Heavy duty – cały moletowany')
        cz = statywy.generuj(p, o, True)
        for k in ('podstawa', 'noga', 'stopka', 'tpu'):
            self.assertTrue(cz[k].isValid() and len(cz[k].Solids) == 1, k)
        self.assertGreater(cz['zeby'], 50)
        self.assertEqual(len(cz['motylki']), 2)
        for kat in (0, p['Kat']):
            self.assertEqual(statywy.kolizje(p, cz, kat, 0), [], kat)

    def test_rowki_zmniejszaja_objetosc_podstawy_i_stopki(self):
        for wariant in ('Mini – do anteny', 'Heavy duty – cały moletowany'):
            p, o = nastawy(wariant, Wzor='Gładki')
            for nazwa, opcja in (('Podstawa', 'MoletPodstawy'), ('Stopki', 'MoletStopek')):
                gladka = statywy.generuj_czesc(nazwa, p, dict(o, **{opcja: 'Nie'}), False)
                rowki = statywy.generuj_czesc(nazwa, p, dict(o, **{opcja: 'Tak'}), False)
                self.assertTrue(rowki.isValid() and len(rowki.Solids) == 1, (wariant, nazwa))
                ubytek = gladka.Volume-rowki.Volume
                self.assertGreater(ubytek, 5, (wariant, nazwa))
                self.assertLess(ubytek, .08*gladka.Volume, (wariant, nazwa))
                # Rowki nie mogą powiększyć obrysu: złożony statyw dalej mieści się w walcu.
                self.assertLessEqual(rowki.BoundBox.DiagonalLength, gladka.BoundBox.DiagonalLength+1e-6)

    def test_molet_podstawy_z_prawdziwym_gwintem(self):
        p, o = nastawy('Mini – do anteny', MoletPodstawy='Tak', Wzor='Gładki')
        s = statywy.generuj_czesc('Podstawa', p, o, True)
        self.assertTrue(s.isValid() and len(s.Solids) == 1)

    def test_wzor_prazkowany_na_nodze(self):
        p, o = nastawy('Mini – do anteny', Wzor='Prążkowany')
        cz = statywy.generuj(p, o, False)
        self.assertTrue(cz['noga'].isValid())
        self.assertGreater(cz['zeby'], 20)
        self.assertGreater(cz['noga'].Volume, 0)


if __name__ == '__main__':
    unittest.main()
