# SPDX-License-Identifier: MIT
"""Edytor elementów systemowych: zacisku, wysięgników, podstawy, uchwytu telefonu, kosza i przejściówek."""
from stw_edytor import GOTOWE, ZESTAW_KOLOROW, Edytor, Nastawy
from stw_jezyk import T, Tn
from stw_kolory import STAL
from stw_montaz import NAZWY, TELEFON, ZACISK, widok
from stw_przegub import BARDZO_MOCNE, LEKKIE, MOCNE
from stw_ramie import przekroj_ramienia
from stw_system import generuj_system, opis_systemu
from stw_system_wymiary import (BUDOWY_SYS, ETYKIETY_SYS, KOLORY_ROL_SYS, MOCOWANIA_SYS, OD_PRZEGUBU, OPCJE_SYS, PARAMETRY_SYS, PODPOWIEDZI_SYS, POLA_PRZEGUBU,
                                POLA_RODZAJU, POLA_WSPOLNE, POLA_WYS, POLA_ZACISKU, PROFILE_WYS, PROFILE_ZAC, PRZEJSCIOWKA, TEKSTY_SYS, ZESTAWY)
from stw_zacisk import wymiary_zacisku
from statywy_wymiary import LUZ_WLASNY

AUTOMATYCZNE = ('SzerRamienia', 'WysRamienia', 'SzerZacisku', 'GrGoryZacisku', 'GrGrzbietuZacisku')
_KLUCZE_BUDOWY = ('BudowaSys', 'ZlaczeSys', 'ProfilWys', 'ProfilZac', 'ChwytSys', 'ZebroBelki', 'ZebroRamy', 'GumaBlatu')
BUDOWY = {nazwa: {**dict(zip(_KLUCZE_BUDOWY, wartosci)), **dict.fromkeys(AUTOMATYCZNE, 0.)} for nazwa, wartosci in {
    'Lekka': (BUDOWY_SYS[2], LEKKIE, PROFILE_WYS[3], PROFILE_ZAC[1], 'Ramiona', 5., 9., 0.),
    'Warsztatowa': (BUDOWY_SYS[0], LEKKIE, PROFILE_WYS[1], PROFILE_ZAC[2], 'Ramiona', 5., 9., 0.),
    'Terenowa': (BUDOWY_SYS[1], MOCNE, PROFILE_WYS[4], PROFILE_ZAC[3], 'Ramiona', 5., 9., 0.),
    'Mech + TPU': (BUDOWY_SYS[1], BARDZO_MOCNE, PROFILE_WYS[5], PROFILE_ZAC[3], 'Molet rombowy', 7., 13., 2.)}.items()}
# Widok złożenia: (rozstrzelony, bez pokrywy, podzespół).
WIDOKI = {'CALOSC': (False, False, None), 'ROZSTRZELONY': (True, False, None), 'BEZ_POKRYWY': (False, True, None),
          'TEL_ROZSTRZELONY': (True, False, TELEFON), 'ZAC_ROZSTRZELONY': (True, False, ZACISK)}
JEDNAKOWE = ('Pokretlo_', 'PokretloPrzegubu_', 'Wkladka_')

NASTAWY = Nastawy(
    parametry=PARAMETRY_SYS, opcje=OPCJE_SYS, teksty=TEKSTY_SYS, etykiety=ETYKIETY_SYS, podpowiedzi=PODPOWIEDZI_SYS, kolory_rol=KOLORY_ROL_SYS,
    sekcje=((T('Najważniejsze'), True, ('RodzajSys', GOTOWE, 'MocowanieSys', 'LiczbaWys', 'DlugoscWys', 'GruboscBlatu', 'GlebokoscZacisku', 'SrubaZacisku', 'ZlaczeSys',
                                        'DolPrzejsciowki', 'GoraPrzejsciowki', 'PodwyzszeniePrz')),
            (T('Telefon'), True, ('MechanizmTelSys', 'UstawienieTelSys', 'SzerokoscTelSys', 'GruboscTelSys')),
            (T('Mikrofon'), True, ('SrednicaMikSys', 'WysokoscKosza', 'StylKosza')),
            (T('Wygląd i kolory'), True, (ZESTAW_KOLOROW, 'WstawkiSys', 'NapisSys', 'KolorSys', 'KolorRuchomychSys', 'KolorPokretelSys', 'KolorWstawekSys', 'KolorGumySys', 'ChwytSys')),
            (T('Wzmocnienia i przekroje'), False, ('BudowaSys', 'ProfilWys', 'SzerRamienia', 'WysRamienia', 'ZebroBelki', 'ProfilZac', 'SzerZacisku', 'GrGoryZacisku', 'GrGrzbietuZacisku',
                                                   'ZebroRamy', 'GumaBlatu')),
            (T('Druk i materiały'), False, ('GrupowanieSys', 'MaterialSys', 'MaterialPokretelSys', 'StolSys', 'StolDlSys', 'LuzSys', 'LuzGwintuSys', 'GwintSys'))),
    podstawowe=frozenset({'RodzajSys', 'GrupowanieSys', 'MaterialSys', 'WstawkiSys', 'NapisSys', 'LuzGwintuSys', *(k for pola in POLA_RODZAJU.values() for k in pola)}),
    gotowe=BUDOWY,
    opis_gotowych=(T('Budowa zestawu'), T('Ustawia budowę, przeguby, profile, żebra, pokrętła i okładziny. Własne wymiary przekrojów wracają do automatycznych.')),
    liczby={'LiczbaWys': ('', '', 0, 1.)}, automatyczne=frozenset(AUTOMATYCZNE))


class EdytorSystemu(Edytor):
    NASTAWY = NASTAWY
    KAMERA = (-62., 20.)

    def potrzebne(self, p):
        rodzaj = p['RodzajSys']
        potrzebne = set(POLA_RODZAJU[rodzaj]) | POLA_WSPOLNE | {ZESTAW_KOLOROW, 'MaterialSys', 'MaterialPokretelSys', 'StolSys', 'StolDlSys', 'LuzSys', 'LuzGwintuSys', 'GwintSys'}
        if rodzaj in ZESTAWY and p['MocowanieSys'] != MOCOWANIA_SYS[2]:
            potrzebne -= POLA_ZACISKU
        if rodzaj in ZESTAWY and p['LiczbaWys'] == 0:
            potrzebne -= POLA_WYS | {'DlugoscWys'}
        if rodzaj == PRZEJSCIOWKA and p['DolPrzejsciowki'] != OD_PRZEGUBU:
            potrzebne -= POLA_PRZEGUBU
        if rodzaj == PRZEJSCIOWKA:
            potrzebne -= {'WstawkiSys', 'KolorRuchomychSys', 'KolorWstawekSys', 'KolorGumySys'}
        if potrzebne & {'ProfilWys', 'ProfilZac'}:
            potrzebne.add(GOTOWE)
        if przekroj_ramienia(p)[0] not in PROFILE_WYS[4:]:
            potrzebne.discard('ZebroBelki')
        if wymiary_zacisku(p)['profil'] != PROFILE_ZAC[3]:
            potrzebne.discard('ZebroRamy')
        if p['LuzGwintuSys'] != LUZ_WLASNY:
            potrzebne.discard('GwintSys')
        if p['WstawkiSys'] == 'Nie':
            potrzebne -= {'NapisSys', 'KolorWstawekSys'}
        return potrzebne

    def widoki(self, p):
        nazwy = [c.nazwa for c in generuj_system(p, False)[0]]
        zlozenia = [(T('Całość'), 'CALOSC', True), (T('Widok rozstrzelony'), 'ROZSTRZELONY', len(nazwy) > 1), (T('Bez pokrywy przekładni'), 'BEZ_POKRYWY', 'Korpus' in nazwy),
                    (T('Uchwyt telefonu – rozstrzelony'), 'TEL_ROZSTRZELONY', 'Lapa' in nazwy), (T('Zacisk – rozstrzelony'), 'ZAC_ROZSTRZELONY', 'Zacisk' in nazwy)]
        # Z jednakowych pokręteł i wkładek na liście wystarczy po jednym.
        czesci = [n for n in nazwy if not n.startswith(JEDNAKOWE) or n.endswith('_1')]
        return [(nazwa, klucz) for nazwa, klucz, jest in zlozenia if jest]+[(nazwa_czesci(n), n) for n in czesci]

    def bryly(self, widok_czesci, p, dokladnie):
        if widok_czesci not in WIDOKI:
            return [(c.bryla, c.kolor) for c in generuj_system(p, dokladnie)[0] if c.nazwa == widok_czesci]
        rozstrzelony, bez_pokrywy, podzespol = WIDOKI[widok_czesci]
        elementy, dodatki = widok(p, rozstrzelony, bez_pokrywy, dokladnie, podzespol)
        # Stalowa śruba zacisku jest już wśród okuć; z dodatków zostają blat, telefon i mikrofon.
        return [(c.bryla, c.kolor) for c in elementy]+([(b, kolor) for b, kolor in dodatki if kolor != STAL] if widok_czesci == 'CALOSC' else [])

    def dorysowac(self, widok_czesci, p):
        return widok_czesci in ('Sruba', 'Kostka', 'Stopa', 'Przejsciowka')

    def czesci(self, p):
        return generuj_system(p, False)[0]

    def opis(self, p):
        return opis_systemu(p)


def nazwa_czesci(n):
    rdzen, _, numer = n.partition('_')
    if n in NAZWY:
        return Tn(NAZWY[n])
    return (Tn(NAZWY.get(rdzen, rdzen))+' '+('' if n.startswith(JEDNAKOWE) else numer)).strip()
