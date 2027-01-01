# SPDX-License-Identifier: MIT
"""Obudowa mikrofonu na gotową wkładkę: części według kolorów, plan druku, opis i obiekt dokumentu.

Nastawy są w `stw_mikrofony_wymiary`, geometria w `stw_mikrofon_klasyczny`.
"""
from dataclasses import replace
from functools import lru_cache

import FreeCAD as App
import Part

from stw_bryly import OS_X, OS_Y, obrocony, walec
from stw_kolory import KOLORY
from stw_mikrofony_wymiary import (BUTELKA, DOMYSLNE_MIK, ETYKIETY_MIK, MOCOWANIA_MIK, OPCJE_MIK, PARAMETRY_MIK, PODPOWIEDZI_MIK, STUDYJNY,
                                   USTAWIENIA, WPUST, sprawdz_mikrofon, srednica_wkladki)
from stw_mikrofon_klasyczny import (butelka_dol, butelka_gora, glowica, korpus, kosz, lacznik, pierscien_zlacza, siatka_przednia, uchwyt_wkladki,
                                    ustaw_glowice, wymiary_butelki)
from stw_produkcja import Czesc, stoly_czesci
from stw_wlasciwosci import uzupelnij_wlasciwosci
from stw_jezyk import T, przecinek

# Pole nastaw z kolorem części; kolory nie zmieniają brył, więc dochodzą dopiero na końcu.
KORPUS, DETAL, PIERSCIEN, UCHWYT = 'KolorKorpusuMik', 'KolorDetaliMik', 'KolorPierscieniaMik', 'KolorUchwytuMik'
WKLADKA = (.65, .67, .69)
# Nazwy części w plikach nie mają ogonków; w oknie i na rysunkach pokazujemy je po polsku.
NAZWY = {'Uchwyt_wkladki': 'Uchwyt wkładki', 'Korpus_dolny': 'Korpus dolny', 'Korpus_gorny': 'Korpus górny', 'Lacznik': 'Łącznik', 'Glowica': 'Głowica', 'Siatka': 'Siatka',
         'Korpus': 'Korpus', 'Kosz': 'Kosz', 'Pierscien': 'Pierścień', 'Wkladka': 'Wkładka mikrofonowa'}
# Rysunek rozsunięty: części nakładane jedna na drugą od dołu, część, do której wkłada się coś od przodu, i to, co się wkłada.
ROZLOZENIE = {
    STUDYJNY: (('Korpus', 'Pierscien', 'Uchwyt_wkladki', 'Wkladka', 'Kosz'), 'Kosz', ()),
    BUTELKA: (('Korpus_dolny', 'Lacznik', 'Pierscien', 'Korpus_gorny', 'Glowica'), 'Glowica', ('Wkladka', 'Siatka'))}


def _pierscien(p, z):
    return [('Pierscien', pierscien_zlacza(p, z), PIERSCIEN)] if p['DetaleMik'] == 'Tak' else []


def _studyjny(p, dokladny):
    """[(nazwa, bryła, kolor)] i kupna wkładka do podglądu."""
    d, g = srednica_wkladki(p), p['GniazdoMik']
    czesci = [('Korpus', korpus(p, dokladny), KORPUS), ('Kosz', kosz(p), DETAL), ('Uchwyt_wkladki', uchwyt_wkladki(p), UCHWYT)]+_pierscien(p, p['DlugoscMik'])
    if p['UstawienieMik'] == USTAWIENIA[0]:
        return czesci, walec(d/2, g, 0, -g/2, p['DlugoscMik']+p['KoszMik']/2, OS_Y)
    return czesci, walec(d/2, g, z=p['DlugoscMik']+WPUST-g)


def _butelka(p, dokladny):
    czesci = [('Korpus_dolny', butelka_dol(p, dokladny), KORPUS), ('Korpus_gorny', butelka_gora(p), KORPUS),
              ('Lacznik', lacznik(p), UCHWYT), ('Glowica', glowica(p), DETAL), ('Siatka', siatka_przednia(p), DETAL)]+_pierscien(p, wymiary_butelki(p)['szew'])
    return czesci, ustaw_glowice(walec(srednica_wkladki(p)/2, p['GniazdoMik'], z=1.2), wymiary_butelki(p))


@lru_cache(maxsize=8)
def _generuj(dane, dokladny):
    p = dict(dane)
    return (_butelka if p['StylMik'] == BUTELKA else _studyjny)(p, dokladny)


def generuj_mikrofon(p, dokladny=True):
    """Części na swoich miejscach, wkładka do podglądu i lista poprawek."""
    p, uwagi = sprawdz_mikrofon(p)
    klucz = tuple((k, v) for k, v in p.items() if not k.startswith(('Kolor', 'Grupowanie', 'Stol', 'MaterialMik')))
    czesci, wkladka = _generuj(klucz, bool(dokladny))
    return [Czesc(nazwa, p['MaterialUchwytuMik' if pole == UCHWYT else 'MaterialMik'], b, KOLORY[p[pole]]) for nazwa, b, pole in czesci], wkladka, uwagi


# Obrót, po którym część leży na stole bez podpór; pozostałe drukują się tak, jak stoją w mikrofonie.
DO_DRUKU = {'Kosz': (180, OS_X), 'Glowica': (-90, OS_X)}


def do_druku(c, p):
    obrot = DO_DRUKU.get(c.nazwa)
    if c.nazwa == 'Siatka' and p['StylMik'] == BUTELKA:
        obrot = DO_DRUKU['Glowica']
    if c.nazwa == 'Uchwyt_wkladki' and p['UstawienieMik'] == USTAWIENIA[1]:
        obrot = DO_DRUKU['Kosz']
    return replace(c, bryla=obrocony(c.bryla, *obrot)) if obrot else c


def plan_mikrofonu(p, dokladny=True):
    p, _ = sprawdz_mikrofon(p)
    elementy = [do_druku(c, p) for c in generuj_mikrofon(p, dokladny)[0]]
    return stoly_czesci({'Stol': p['StolMik'], 'StolDl': p['StolDlMik'], 'OdstepDruku': 5.}, {'Grupowanie': p['GrupowanieMik']}, elementy)


# ---------------------------------------------------------------- opis

def wysokosc_mikrofonu(p):
    return wymiary_butelki(p)['zg']+p['KoszMik']/2 if p['StylMik'] == BUTELKA else p['DlugoscMik']+p['KoszMik']


SKLADANIE = {
    STUDYJNY: T('Części łączą się na wcisk: uchwyt wkładki na próg w korpusie, na niego kosz.'),
    BUTELKA: T('Skorupy korpusu trzyma razem łącznik na wcisk, głowica wchodzi kołnierzem na kwadratowy czop szyjki, siatka przednia w wytoczenie głowicy. '
               'Przewód biegnie przez szyjkę; wkładkę owiń paskiem taśmy piankowej, żeby siedziała ciasno.')}


def opis_mikrofonu(p):
    p, uwagi = sprawdz_mikrofon(p)
    mocowanie = {MOCOWANIA_MIK[0]: T('Do statywu: gwint G 1/2 w dnie, na drukowaną przejściówkę albo metalowy nypel.'),
                 MOCOWANIA_MIK[1]: T('Do statywu foto: nakrętka 1/4-20 wkładana od środka w dno.'),
                 MOCOWANIA_MIK[2]: T('Stoi na płaskim dnie.')}[p['MocowanieMik']]
    wiersze = [T("Mikrofon Ø{0:g} × {1:.0f} mm na wkładkę Ø{2} mm.").format(p['SrednicaMik'], wysokosc_mikrofonu(p), przecinek(f'{srednica_wkladki(p):g}')),
               mocowanie, SKLADANIE[p['StylMik']], *([T('Pierścień nałóż na korpus, zanim złączysz części.')] if p['DetaleMik'] == 'Tak' else []),
               T('Plastik nie ekranuje: użyj przewodu ekranowanego, a przy przydźwięku wyklej korpus taśmą miedzianą połączoną z masą.'),
               T('Do kosza włóż krążek gąbki lub cienkiej tkaniny jako osłonę przed podmuchem.')]
    return wiersze+([T('Program dopasował: ')+', '.join(uwagi)] if uwagi else [])


# ---------------------------------------------------------------- dokument

NASTAWY_MIK = dict(parametry=PARAMETRY_MIK, opcje=OPCJE_MIK, domyslne=DOMYSLNE_MIK, etykiety=ETYKIETY_MIK, podpowiedzi=PODPOWIEDZI_MIK)


class ModelMikrofonu:
    def __init__(self, obj):
        obj.Proxy = self
        uzupelnij_wlasciwosci(obj, T('Mikrofon'), **NASTAWY_MIK)
        obj.addProperty('App::PropertyString', 'Stan', 'Diagnostyka', T('Wymiary, mocowanie i uwagi montażowe'))
        obj.setEditorMode('Stan', 1)

    def onDocumentRestored(self, obj):
        bez_kolorow = not hasattr(obj, 'KolorKorpusuMik')
        uzupelnij_wlasciwosci(obj, T('Mikrofon'), **NASTAWY_MIK)
        if bez_kolorow and str(obj.StylMik) == BUTELKA:
            # Do 3.4 butelka miała te kolory na stałe.
            obj.KolorKorpusuMik, obj.KolorDetaliMik = 'Kremowy', 'Złoty'

    def execute(self, obj):
        p = odczytaj_mikrofon(obj)
        czesci, _, _ = generuj_mikrofon(p, True)
        obj.Shape = Part.Compound([c.bryla for c in czesci])
        if App.GuiUp:
            obj.ViewObject.DiffuseColor = [c.kolor for c in czesci for _ in c.bryla.Faces]
        obj.Stan = ' '.join(opis_mikrofonu(p))

    def dumps(self):
        return None

    def loads(self, state):
        pass


def odczytaj_mikrofon(obj):
    return {**{k: float(getattr(obj, k).Value) for k in PARAMETRY_MIK}, **{k: str(getattr(obj, k)) for k in OPCJE_MIK}}


def ustaw_mikrofon(obj, p):
    for k, v in sprawdz_mikrofon(p)[0].items():
        setattr(obj, k, v)
