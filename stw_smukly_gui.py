# SPDX-License-Identifier: MIT
"""Edytor smukłego statywu na śrubach M6 i M8: pola, widoki i podsumowanie."""
from stw_edytor import GOTOWE, ZESTAW_KOLOROW, Edytor, Nastawy
from stw_jezyk import T
from stw_kolory import STAL
from stw_smukly import NAZWY, okucia, opis_smukly, zloz
from stw_smukly_wymiary import (ETYKIETY_SMU, G12, KOLORY_ROL_SMU, KRATOWNICA, ODMIANY_SMU, OPCJE_SMU, PARAMETRY_SMU, PLYTA, PODPOWIEDZI_SMU)
from statywy_wymiary import LUZ_WLASNY

_KOLORY = tuple(k for pola in KOLORY_ROL_SMU.values() for k in pola)

NASTAWY = Nastawy(
    parametry=PARAMETRY_SMU, opcje=OPCJE_SMU, etykiety=ETYKIETY_SMU, podpowiedzi=PODPOWIEDZI_SMU, kolory_rol=KOLORY_ROL_SMU,
    sekcje=((T('Najważniejsze'), True, (GOTOWE, 'DlugoscSmu', 'KatSmu', 'GoraSmu', 'BudowaSmu', 'ZawiasSmu', 'StopkaSmu')),
            (T('Wygląd i kolory'), True, (ZESTAW_KOLOROW, *_KOLORY, 'NakretkaSmu', 'TarczaKsztaltSmu')),
            (T('Przekroje i zawiasy'), False, ('SrubaSmu', 'WysokoscSmu', 'ZebroSmu', 'SrednicaSmu', 'TarczaSmu', 'PlytaSmu', 'GumaSmu', 'LuzSmu', 'LuzGwintuSmu', 'GwintSmu')),
            (T('Druk i materiały'), False, ('GrupowanieSmu', 'MaterialSmu', 'MaterialPokretelSmu', 'MaterialGumySmu', 'StolSmu', 'StolDlSmu'))),
    podstawowe=frozenset({'DlugoscSmu', 'KatSmu', 'GoraSmu', 'BudowaSmu', 'ZawiasSmu', 'StopkaSmu', 'NakretkaSmu', 'TarczaKsztaltSmu', 'SrubaSmu', 'WysokoscSmu', 'ZebroSmu', 'SrednicaSmu',
                          'LuzGwintuSmu', 'GwintSmu', 'GrupowanieSmu', 'MaterialSmu', 'MaterialPokretelSmu', 'MaterialGumySmu'}),
    gotowe=ODMIANY_SMU, opis_gotowych=(T('Odmiana statywu'), T('Gotowy zestaw wymiarów i kształtów. Wpisuje wartości w pola poniżej; każdą możesz potem zmienić.')),
    liczby={'KatSmu': ('', ' °', 1, 1.)})


class EdytorSmuklego(Edytor):
    NASTAWY = NASTAWY
    KAMERA = (-52., 18.)

    def potrzebne(self, p):
        zbedne = set()
        if p['BudowaSmu'] != KRATOWNICA:
            zbedne.add('ZebroSmu')
        if p['StopkaSmu'] != PLYTA:
            zbedne.add('PlytaSmu')
        if p['GoraSmu'] == G12:
            zbedne |= {'TarczaSmu', 'TarczaKsztaltSmu'}
        else:
            zbedne |= {'LuzGwintuSmu', 'GwintSmu'}
        if p['LuzGwintuSmu'] != LUZ_WLASNY:
            zbedne.add('GwintSmu')
        return self.wszystkie-zbedne

    def widoki(self, p):
        nazwy = dict.fromkeys(c.nazwa.rsplit('_', 1)[0] if c.nazwa[-1].isdigit() else c.nazwa for c in self.czesci(p))
        return [(T('Rozłożony'), 'ROZLOZONY'), (T('Złożony'), 'ZLOZONY')]+[(T(NAZWY[n]), n) for n in nazwy]

    def bryly(self, widok, p, dokladnie):
        if widok in ('ROZLOZONY', 'ZLOZONY'):
            rozlozony = widok == 'ROZLOZONY'
            return [(c.bryla, c.kolor) for c in zloz(p, dokladnie, rozlozony)]+[(b, STAL) for _, b in okucia(p, rozlozony)]
        return [next((c.na_stole, c.kolor) for c in zloz(p, dokladnie) if c.nazwa.startswith(widok))]

    def dorysowac(self, widok, p):
        return widok == 'Glowica' and p['GoraSmu'] == G12

    def czesci(self, p):
        return zloz(p, False)

    def opis(self, p):
        return opis_smukly(p)
