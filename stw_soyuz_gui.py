# SPDX-License-Identifier: MIT
"""Obudowa Soyuz do druku w panelu: pola, podgląd, obiekt w dokumencie i kolejność montażu.

Geometria jest w `stw_soyuz_do_druku`. Nazwy pól są te same co w `NastawySoyuz`, więc dokumenty
z wcześniejszej obudowy otwierają się bez przeliczania nazw.
"""
from dataclasses import asdict, replace

import Part

from stw_bryly import V
from stw_edytor import ZESTAW_KOLOROW, Edytor, Nastawy
from stw_jezyk import T
from stw_kolory import KOLORY
from statywy_wymiary import LUZ_WLASNY, LUZY_GWINTU, OPCJE, OPIS_LUZU_GWINTU
from stw_soyuz_do_druku import (EMBLEMATY, MATERIALY, MOCOWANIA, POLACZENIA, NastawySoyuz, czesci_z_dokumentu, elementy, kupne, nastawy_obiektu,
                                stoly_druku, wstaw_obudowe, wypelnij)

DOMYSLNE = asdict(NastawySoyuz())
KOLORY_ROL = {'korpus': ('kolor_korpus',), 'akcent': ('kolor_zloto',), 'wstawki': ('kolor_tlo',), 'guma': ('kolor_wnetrze',)}
NAZWY = {'Przednia_ramka_siatki': 'Przednia ramka siatki', 'Tylna_ramka_siatki': 'Tylna ramka siatki', 'Adapter_kapsuly': 'Adapter kapsuły',
         'Docisk_kapsuly': 'Docisk kapsuły', 'Sanki_PCB': 'Sanki płytki', 'Logo_ramka': 'Ramka emblematu', 'Logo_tlo': 'Tło emblematu',
         'Logo_litery': 'Litery emblematu', 'Korpus': 'Korpus', 'Dolna_kopula': 'Dolna kopuła', 'Gorna_kopula': 'Górna kopuła',
         'Szyjka': 'Szyjka', 'Glowica': 'Głowica', 'Spod_z_otworem': 'Spód z otworem',
         'Spod_z_gwintem': 'Spód z gwintem'}

# Klucz: (najmniej, najwięcej, opis, podpowiedź); wartości domyślne bierzemy z NastawySoyuz.
_ZAKRESY = {
    'luz': (.15, .55, T('Luz połączeń'), T('Luz na stronę w gwincie, tulejach i kieszeniach. Większy dla drukarki, która drukuje grubo.')),
    'kapsula': (6., 36., T('Średnica kapsuły'), T('Zmierz wkładkę suwmiarką. Adapter kapsuły dopasuje się do niej.')),
    'grubosc_kapsuly': (2., 12., T('Grubość kapsuły'), T('Głębokość kieszeni w adapterze.')),
    'pcb_szer': (12., 30., T('Szerokość płytki'), T('Płytka elektroniki na wyjmowanych sankach.')),
    'pcb_dl': (25., 70., T('Długość płytki'), T('Płytka elektroniki na wyjmowanych sankach.')),
    'pcb_gr': (.8, 3., T('Grubość płytki'), T('Używana w podglądzie do oceny miejsca.')),
    'pcb_otwory_x': (5., 27., T('Rozstaw otworów w poprzek'), T('Rozstaw otworów M2 w płytce; zostaje co najmniej 1,5 mm do krawędzi.')),
    'pcb_otwory_z': (8., 67., T('Rozstaw otworów wzdłuż'), T('Rozstaw otworów M2 w płytce; zostaje co najmniej 1,5 mm do krawędzi.')),
    'przewod': (1.5, 3.5, T('Kanał przewodu'), T('Średnica kanału w szyjce, którym przewód idzie z głowicy do korpusu.')),
    'gwint_wlasny': (0., .6, T('Luz promieniowy gwintu'), T('Działa przy wyborze „Własny” w polu „Luz gwintu”. Dotyczy gwintu G 1/2 w spodzie.')),
    'otwor_spodu': (5., 18., T('Otwór w spodzie'), T('Wyjście przewodu albo miejsce na gniazdo.')),
    'stol_szer': (100., 500., T('Szerokość stołu'), T('Szerokość pola druku do rozmieszczenia części.')),
    'stol_dl': (100., 500., T('Długość stołu'), T('Długość pola druku do rozmieszczenia części.')),
}
_MATERIALOWE = {'material_korpus': T('Materiał korpusu'), 'material_zloto': T('Materiał części ozdobnych'), 'material_logo': T('Materiał tła emblematu'),
                'material_uchwyty': T('Materiał uchwytów w środku'), 'material_kapsula': T('Materiał adaptera kapsuły')}
_KOLOROWE = {'kolor_korpus': T('Kolor korpusu'), 'kolor_zloto': T('Kolor części ozdobnych'), 'kolor_tlo': T('Kolor tła emblematu'),
             'kolor_wnetrze': T('Kolor wnętrza')}
_ETYKIETY = {'mocowanie': T('Mocowanie'), 'luz_gwintu': T('Luz gwintu'), 'polaczenie': T('Połączenie części'), 'logo': T('Emblemat'), 'grupowanie': T('Grupowanie druku'), **_MATERIALOWE, **_KOLOROWE}
_PODPOWIEDZI = {
    **{k: v[3] for k, v in _ZAKRESY.items()},
    'mocowanie': T('Gwint pasuje do przejściówki ze statywu i wysięgnika; przewód przechodzi jego środkiem. Bez gwintu w spodzie zostaje sam otwór.'),
    'luz_gwintu': OPIS_LUZU_GWINTU,
    'polaczenie': T('Czym trzymają się kopuły i korpus: drukowany gwint, trzy wkręty albo klej.'),
    'logo': T('Emblemat wpuszczony w korpus, nakładany na wierzch albo żaden.'),
    'grupowanie': T('Jak rozdzielić części na stoły i pliki 3MF. „Według materiału i koloru” daje osobny plik na każdy filament.'),
    **{k: T('Wpisywany do plików druku; w slicerze dobierz do niego filament.') for k in _MATERIALOWE},
    **{k: T('Kolor w podglądzie, w dokumencie i w plikach 3MF.') for k in _KOLOROWE},
}
NASTAWY = Nastawy(
    parametry={k: (DOMYSLNE[k], *v) for k, v in _ZAKRESY.items()},
    opcje={'mocowanie': list(MOCOWANIA), 'luz_gwintu': list(LUZY_GWINTU), 'polaczenie': list(POLACZENIA), 'logo': list(EMBLEMATY), 'grupowanie': OPCJE['Grupowanie'],
           **{k: list(MATERIALY) for k in _MATERIALOWE}, **{k: list(KOLORY) for k in _KOLOROWE}},
    etykiety=_ETYKIETY, podpowiedzi=_PODPOWIEDZI, kolory_rol=KOLORY_ROL,
    sekcje=((T('Najważniejsze'), True, ('mocowanie', 'otwor_spodu', 'polaczenie', 'kapsula', 'grubosc_kapsuly', 'logo')),
            (T('Płytka i przewody'), False, ('pcb_szer', 'pcb_dl', 'pcb_gr', 'pcb_otwory_x', 'pcb_otwory_z', 'przewod')),
            (T('Wygląd i kolory'), True, (ZESTAW_KOLOROW, *_KOLOROWE)),
            (T('Druk i materiały'), False, ('grupowanie', 'luz_gwintu', 'gwint_wlasny', 'luz', *_MATERIALOWE, 'stol_szer', 'stol_dl'))),
    podstawowe=frozenset({'mocowanie', 'polaczenie', 'kapsula', 'grubosc_kapsuly', 'logo', 'pcb_szer', 'pcb_dl', 'grupowanie'}),
    liczby={'luz': ('', ' mm', 2, .05), 'gwint_wlasny': ('', ' mm', 2, .05)})


def nastawy(p):
    """Nastawy z pól panelu. Rozstaw otworów szerszy niż płytka przycinamy, zamiast przerywać pracę błędem."""
    n = NastawySoyuz(**{k: p[k] for k in DOMYSLNE})
    return replace(n, pcb_otwory_x=min(n.pcb_otwory_x, n.pcb_szer-3), pcb_otwory_z=min(n.pcb_otwory_z, n.pcb_dl-3))


# ---------------------------------------------------------------- dokument i druk

def nowy(doc, p):
    n = nastawy(p)
    return wstaw_obudowe(doc, 'Soyuz 017', n, elementy(n))


def odczytaj(grupa):
    return asdict(nastawy_obiektu(grupa))


def ustaw(grupa, p):
    wypelnij(grupa, nastawy(p))


def plan(p):
    n = nastawy(p)
    return stoly_druku(elementy(n), n)


def plan_obiektu(grupa, podzial):
    """Z obiektu, a nie z nastaw: użytkownik mógł w drzewie zmienić kolor albo materiał pojedynczej części."""
    czesci, n = czesci_z_dokumentu(grupa)
    return stoly_druku(czesci, replace(n, grupowanie=podzial))


# ---------------------------------------------------------------- rysunki i opis

# Części jedna nad drugą w kolejności składania; głowica z ramkami i kapsułą rozsuwa się w głąb.
_W_GORE = {'Spod_z_otworem': -45, 'Spod_z_gwintem': -50, 'Dolna_kopula': -20, 'Korpus': 40, 'Gorna_kopula': 105, 'Szyjka': 135, 'Glowica': 185}
_W_GLOWICY = {'Przednia_ramka_siatki': -75, 'Docisk_kapsuly': -50, 'Kapsuła – obwiednia': -30, 'Adapter_kapsuly': -12, 'Tylna_ramka_siatki': 40}


def _przesuniecie(nazwa):
    if nazwa in _W_GLOWICY:
        return V(0, _W_GLOWICY[nazwa], _W_GORE['Glowica'])
    if nazwa.startswith('Logo_'):
        return V(0, {'Logo_ramka': -35, 'Logo_tlo': -48, 'Logo_litery': -61}[nazwa], _W_GORE['Korpus'])
    if nazwa in ('Sanki_PCB', 'Płytka PCB – obwiednia'):
        return V(75 if nazwa == 'Sanki_PCB' else 110, 0, _W_GORE['Dolna_kopula'])
    return V(0, 0, _W_GORE[nazwa])


def rozsun(lista):
    return [replace(c, bryla=c.bryla.translated(_przesuniecie(c.nazwa))) for c in lista]


def montaz(n):
    z_gwintem = n.mocowanie == MOCOWANIA[0]
    zamkniecie = {'Gwint': T('Wkręć dolną i górną kopułę w korpus.'),
                  'Wkręty': T('Wsuń kopuły w korpus i w każdej wkręć trzy wkręty Ø3 z boku.'),
                  'Klej': T('Wsuń kopuły w korpus i sklej dopiero po sprawdzeniu całości na sucho.')}[n.polaczenie]
    kroki = [T('Przykręć płytkę czterema wkrętami M2 do sanek, a sanki dwoma M3 do występów w dolnej kopule.'),
             T('Włóż kapsułę w adapter i przytrzymaj dociskiem na dwóch wkrętach M2. Przewód wyprowadź wycięciem na dole.'),
             T('Wklej tylną ramkę z siatką, włóż adapter, a przednią ramkę z siatką przykręć dwoma M2.'),
             T('Przeciągnij przewód przez szyjkę, osadź ją w górnej kopule i zabezpiecz wkrętem M2 od tyłu; tak samo przykręć głowicę.'),
             zamkniecie,
             T('Wsuń spód tuleją w dolną kopułę i przykręć trzema wkrętami M3 × 12. Łby chowają się w spodzie.') if z_gwintem
             else T('Przykręć spód trzema wkrętami M3.')]
    if n.logo != 'Bez emblematu':
        kroki.append(T('Emblemat wklej w gniazdo w korpusie.') if n.logo == 'Wpuszczany' else T('Emblemat naklej na korpus.'))
    if z_gwintem:
        kroki.append(T('Wkręć mikrofon na przejściówkę G 1/2 ze statywu albo wysięgnika. Przewód przełóż przez jej środek.'))
    return kroki


class EdytorSoyuz(Edytor):
    NASTAWY = NASTAWY
    KAMERA = (-65., 12.)

    def potrzebne(self, p):
        zbedne = set()
        if p['logo'] == 'Bez emblematu':
            zbedne |= {'material_logo', 'kolor_tlo'}
        zbedne |= {'otwor_spodu'} if p['mocowanie'] == MOCOWANIA[0] else {'luz_gwintu', 'gwint_wlasny'}
        if p['luz_gwintu'] != LUZ_WLASNY:
            zbedne.add('gwint_wlasny')
        return self.wszystkie-zbedne

    def widoki(self, p):
        return ([(T('Cały mikrofon'), 'CALOSC'), (T('Przekrój'), 'PRZEKROJ'), (T('Widok rozstrzelony'), 'ROZSUNIETY')]
                + [(T(NAZWY[c.nazwa]), c.nazwa) for c in self.czesci(p)])

    def bryly(self, widok, p, dokladnie):
        czesci = self.czesci(p)
        if widok == 'CALOSC':
            return [(c.bryla, c.kolor) for c in czesci]
        if widok == 'PRZEKROJ':
            noz = Part.makeBox(400, 400, 800, V(0, -200, -100))
            return [(c.bryla.cut(noz), c.kolor) for c in czesci]
        if widok == 'ROZSUNIETY':
            return [(c.bryla, c.kolor) for c in rozsun(czesci)]
        return [(c.bryla, c.kolor) for c in czesci if c.nazwa == widok]

    def czesci(self, p):
        return list(elementy(nastawy(p)))

    def opis(self, p):
        mocowanie = (T('Do statywu: gwint G 1/2 w spodzie, na drukowaną przejściówkę albo metalowy nypel. Wytrzymałości gwintu nikt nie mierzył.')
                     if p['mocowanie'] == MOCOWANIA[0] else T('Bez mocowania na statyw: w spodzie jest sam otwór na przewód.'))
        return [T('Obudowa hobbystyczna do prób mechanicznych. Siatki, wkładka i elektronika są kupne. Sprawdzona tylko w programie: nikt jej jeszcze nie drukował.'),
                mocowanie,
                T('Wkręty: 4 × M2 do płytki, 2 × M3 do sanek, 3 × M3 do spodu, 6 × M2 w głowicy i szyjce.')]
