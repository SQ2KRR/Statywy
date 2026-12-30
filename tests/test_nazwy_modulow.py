# SPDX-License-Identifier: MIT
"""Moduły dodatku nie mogą nosić nazw, które łatwo powtórzyć w innym dodatku FreeCAD-a."""
import os
# Testy sprawdzają polskie komunikaty; bez tego język wziąłby się z systemu.
os.environ.setdefault('SQ2KRR_JEZYK', 'pl')
import os
import sys
import tempfile
import unittest
from pathlib import Path

KATALOG = Path(__file__).resolve().parent.parent
# Dwa moduły zgodności dla dokumentów sprzed 1.5; tylko przekierowują do stw_*.
ZGODNOSC = {'uchwyty.py', 'mikrofony.py'}


class NazwyModulow(unittest.TestCase):
    def test_unikalne_przedrostki(self):
        for plik in KATALOG.glob('*.py'):
            if plik.name in ZGODNOSC | {'Init.py', 'InitGui.py'}:
                continue
            self.assertTrue(plik.name.startswith(('statywy', 'stw_')), plik.name)

    def test_obcy_modul_o_starej_nazwie_nie_przeszkadza(self):
        # Inny dodatek z własnym podglad.py przed nami na ścieżce: dokładnie ten przypadek zgłosił błąd w 1.4.
        with tempfile.TemporaryDirectory() as obcy:
            for nazwa in ('podglad', 'produkcja', 'system', 'zlacza', 'nawisy'):
                Path(obcy, nazwa+'.py').write_text('# obcy dodatek\n', encoding='utf-8')
            sys.path.insert(0, obcy)
            try:
                for nazwa in ('podglad', 'produkcja', 'system', 'zlacza', 'nawisy'):
                    sys.modules.pop(nazwa, None)
                import stw_podglad, stw_produkcja, stw_system, stw_mikrofony, stw_uchwyty, statywy
                self.assertTrue(hasattr(stw_podglad, 'Historia'))
                for modul in (stw_podglad, stw_produkcja, stw_system, stw_mikrofony, stw_uchwyty, statywy):
                    self.assertEqual(Path(modul.__file__).resolve().parent, KATALOG)
                # Żaden plik dodatku nie importuje modułu o starej, ogólnej nazwie.
                wzorce = ('from podglad ', 'import podglad', 'from produkcja ', 'from system ', 'import system', 'from zlacza ',
                          'from nawisy ', 'from profile_nog ', 'from dokumenty_produkcji ', 'from geometria_')
                for plik in KATALOG.glob('*.py'):
                    tekst = plik.read_text(encoding='utf-8')
                    for wzorzec in wzorce:
                        self.assertNotIn('\n'+wzorzec, tekst, plik.name)
            finally:
                sys.path.remove(obcy)

    def test_stare_dokumenty_znajduja_modele(self):
        import uchwyty, mikrofony, stw_uchwyty, stw_mikrofony
        self.assertIs(uchwyty.ModelUchwytu, stw_uchwyty.ModelUchwytu)
        self.assertIs(mikrofony.ModelMikrofonu, stw_mikrofony.ModelMikrofonu)
