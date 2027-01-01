# SPDX-License-Identifier: MIT
"""Edytor obudowy mikrofonu: pola, widoki i podsumowanie."""
import Part

from stw_bryly import V
from stw_edytor import GOTOWE, ZESTAW_KOLOROW, Edytor, Nastawy
from stw_jezyk import T
from stw_mikrofony import NAZWY, WKLADKA, generuj_mikrofon, opis_mikrofonu
from stw_mikrofony_wymiary import (BUTELKA, ETYKIETY_MIK, KOLORY_ROL_MIK, MOCOWANIA_MIK, OPCJE_MIK, PARAMETRY_MIK, PODPOWIEDZI_MIK, STUDYJNY)
from statywy_wymiary import LUZ_WLASNY

_KOLORY = tuple(k for pola in KOLORY_ROL_MIK.values() for k in pola)

NASTAWY = Nastawy(
    parametry=PARAMETRY_MIK, opcje=OPCJE_MIK, etykiety=ETYKIETY_MIK, podpowiedzi=PODPOWIEDZI_MIK, kolory_rol=KOLORY_ROL_MIK,
    sekcje=((T('Najważniejsze'), True, ('StylMik', GOTOWE, 'SrednicaMik', 'DlugoscMik', 'KoszMik')),
            (T('Wkładka i przewody'), True, ('RodzajWkladkiMik', 'WkladkaMik', 'UstawienieMik', 'GniazdoMik', 'KabelMik')),
            (T('Mocowanie'), True, ('MocowanieMik', 'LuzGwintuMik', 'GwintMik')),
            (T('Wygląd i kolory'), True, (ZESTAW_KOLOROW, 'DetaleMik', *_KOLORY)),
            (T('Druk i materiały'), False, ('GrupowanieMik', 'MaterialMik', 'MaterialUchwytuMik', 'LuzMik', 'SciankaMik', 'SzczelinaMik', 'StolMik', 'StolDlMik'))),
    podstawowe=frozenset({'StylMik', 'SrednicaMik', 'DlugoscMik', 'KoszMik', 'RodzajWkladkiMik', 'WkladkaMik', 'UstawienieMik', 'KabelMik', 'MocowanieMik', 'LuzGwintuMik', 'GwintMik', 'DetaleMik',
                          'GrupowanieMik', 'MaterialMik', 'MaterialUchwytuMik'}),
    gotowe={'Mały – elektret': {'StylMik': STUDYJNY, 'SrednicaMik': 46., 'DlugoscMik': 110., 'KoszMik': 45., 'RodzajWkladkiMik': 'Elektret 9,7 mm'},
            'Butelka': {'StylMik': BUTELKA, 'SrednicaMik': 46., 'DlugoscMik': 110., 'KoszMik': 45., 'RodzajWkladkiMik': 'Elektret 9,7 mm'}},
    opis_gotowych=(T('Gotowy mikrofon'), T('Dobiera styl, wymiary i wkładkę. Wartości wpisuje w pola poniżej; każdą możesz potem zmienić.')))


class EdytorMikrofonu(Edytor):
    NASTAWY = NASTAWY
    KAMERA = (-65., 14.)

    def potrzebne(self, p):
        styl, zbedne = p['StylMik'], set()
        if p['RodzajWkladkiMik'] != 'Własna średnica':
            zbedne.add('WkladkaMik')
        if p['LuzGwintuMik'] != LUZ_WLASNY:
            zbedne.add('GwintMik')
        if p['MocowanieMik'] != MOCOWANIA_MIK[0]:
            zbedne |= {'LuzGwintuMik', 'GwintMik'}
        if p['DetaleMik'] != 'Tak':
            zbedne.add('KolorPierscieniaMik')
        if styl != STUDYJNY:
            zbedne.add('UstawienieMik')
        if styl == BUTELKA:
            zbedne.add('SzczelinaMik')
        return self.wszystkie-zbedne

    def widoki(self, p):
        return [(T('Cały mikrofon'), 'CALOSC'), (T('Przekrój'), 'PRZEKROJ')]+[(T(NAZWY[c.nazwa]), c.nazwa) for c in self.czesci(p)]

    def bryly(self, widok, p, dokladnie):
        czesci, wkladka, _ = generuj_mikrofon(p, dokladnie)
        if widok == 'CALOSC':
            return [(c.bryla, c.kolor) for c in czesci]
        if widok == 'PRZEKROJ':
            # Nóż odcina stronę zwróconą do patrzącego, a wkładka zostaje cała, bo to ona pokazuje, ile jest miejsca.
            noz = Part.makeBox(400, 400, 800, V(0, -200, -100))
            return [(c.bryla.cut(noz), c.kolor) for c in czesci]+[(wkladka, WKLADKA)]
        return [(c.bryla, c.kolor) for c in czesci if c.nazwa == widok]

    def dorysowac(self, widok, p):
        return p['MocowanieMik'] == MOCOWANIA_MIK[0] and widok in ('Korpus', 'Korpus_dolny')

    def czesci(self, p):
        return generuj_mikrofon(p, False)[0]

    def opis(self, p):
        return opis_mikrofonu(p)
