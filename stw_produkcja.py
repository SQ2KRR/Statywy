# SPDX-License-Identifier: MIT
"""Niezależne części, rozmieszczenie na stołach i eksport."""
import csv
import math
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path

import FreeCAD as App
import Mesh
import MeshPart

import stw_3mf
from statywy_wymiary import TRYBY, WERSJA, kolor_czesci, material_czesci, tryb_czesci, typ_podeszwy
from stw_bryly import OS_X, OS_Z, obrocony, obwiednia
from stw_jezyk import T
from stw_kolory import do_pliku, kod_koloru, nazwa_koloru
from stw_nawisy import orientuj


@dataclass(frozen=True)
class Czesc:
    nazwa: str
    material: str
    bryla: object
    kolor: tuple
    tryb: str = TRYBY[0]
    ocena: object = None
    druk: object = None                      # ta sama część ustawiona na stole; bez niej drukuje się tak, jak stoi w złożeniu

    @property
    def na_stole(self):
        return self.bryla if self.druk is None else self.druk

    def przeniesiona(self, bryla):
        """Ta sama część w innym miejscu złożenia; drukuje się dalej tak, jak przed przeniesieniem."""
        return replace(self, bryla=bryla, druk=self.na_stole)


def _ustaw_na_stole(bryla, tryb, p, o):
    """W trybach FDM szuka położenia z mniejszymi nawisami, o ile część zmieści się wtedy na stole."""
    if tryb == TRYBY[0]:
        return bryla, None
    s, ocena = orientuj(bryla, o.get('OrientacjaDruku', 'Zalecana'), p['KatNawisu'])
    b, szer, dl = obwiednia(s), p['Stol']-2*p['OdstepDruku'], p['StolDl']-2*p['OdstepDruku']
    if (b.XLength <= szer and b.YLength <= dl) or (b.YLength <= szer and b.XLength <= dl):
        return s, ocena
    return orientuj(bryla, 'Zalecana', p['KatNawisu'])


def czesci(p, o, cz):
    """Komplet części statywu ułożonych do druku: podstawa, pierścień i po trzy sztuki reszty."""
    def nowa(nazwa, klucz, bryla):
        tryb = tryb_czesci(o, klucz)
        s, ocena = _ustaw_na_stole(bryla, tryb, p, o)
        return Czesc(nazwa, material_czesci(o, klucz), s, kolor_czesci(o, klucz), tryb, ocena)
    ozdoby = cz.get('detale', {})
    pojedyncze = [nowa('Podstawa', 'Podstawa', obrocony(cz['podstawa'], 180, OS_X))]
    if 'Pierscien' in ozdoby:
        pojedyncze.append(nowa('Pierscien', 'Pierscien', obrocony(ozdoby['Pierscien'], 180, OS_X)))
    guma = cz['tpu'] if typ_podeszwy(o) == 'Płaska' else obrocony(cz['tpu'], 90, OS_X)
    potrojne = [nowa('Noga', 'Nogi', cz['noga']), nowa('Stopka', 'Stopki', cz['stopka']), nowa('Podeszwa', 'Podeszwy', guma)]
    potrojne += [nowa('Pokretlo_'+strona, 'Pokretla'+strona, bryla) for strona, bryla in cz['pokretla'].items()]
    if 'Wstawki' in ozdoby:
        potrojne.append(nowa('Wstawka', 'Wstawki', ozdoby['Wstawki']))
    return pojedyncze+[replace(c, nazwa=f'{c.nazwa}_{i}') for i in range(1, 4) for c in potrojne]


def nazwa_filamentu(c):
    return f'{c.material} {nazwa_koloru(c.kolor)}'


def pakuj(grupa, szer, dl, odstep):
    """Układa prostokąty obwiedni na kolejnych stołach, od największych; każdy w dwóch orientacjach."""
    przygotowane = [(c, orientacje_na_stole(c, szer, dl, odstep)) for c in grupa]
    przygotowane.sort(key=lambda t: -max(t[1][0][1].XLength, t[1][0][1].YLength))
    stoly = []                                 # (ułożone części, wolne prostokąty)
    for c, warianty in przygotowane:
        miejsce = najlepsze_miejsce(stoly, warianty, odstep)
        if miejsce is None:
            stoly.append(([], [(odstep, odstep, szer-odstep, dl-odstep)]))
            miejsce = len(stoly)-1, 0, *min(warianty, key=lambda t: t[1].YLength)
        nr, j, s, b = miejsce
        elementy, wolne = stoly[nr]
        x, y, w, h = wolne.pop(j)
        wolne += reszta_miejsca(x, y, w, h, b.XLength+odstep, b.YLength+odstep)
        elementy.append(replace(c, bryla=s.translated(App.Vector(x-b.XMin, y-b.YMin, -b.ZMin))))
    return [elementy for elementy, _ in stoly]


def orientacje_na_stole(c, szer, dl, odstep):
    """[(bryła, obwiednia)] tylko tych położeń, które mieszczą się na stole."""
    warianty = [(s, obwiednia(s)) for s in (c.bryla, obrocony(c.bryla, 90, OS_Z))]
    pasuja = [(s, b) for s, b in warianty if b.XLength+2*odstep <= szer+1e-7 and b.YLength+2*odstep <= dl+1e-7]
    if not pasuja:
        raise ValueError(T("{0} nie mieści się na stole {1:g} × {2:g} mm. Zwiększ pole druku.").format(c.nazwa, szer, dl))
    return pasuja


def najlepsze_miejsce(stoly, warianty, odstep):
    """(stół, wolny prostokąt, bryła, obwiednia): na najwcześniejszym stole, z najmniejszą stratą miejsca. None: trzeba nowego stołu."""
    miejsca = []
    for nr, (_, wolne) in enumerate(stoly):
        for j, (_, _, w, h) in enumerate(wolne):
            for i, (_, b) in enumerate(warianty):
                a, d = b.XLength+odstep, b.YLength+odstep
                if a <= w+1e-7 and d <= h+1e-7:
                    miejsca.append((nr, w*h-a*d, min(w-a, h-d), j, i))
    if not miejsca:
        return None
    nr, _, _, j, i = min(miejsca)
    return nr, j, *warianty[i]


def reszta_miejsca(x, y, w, h, a, d):
    """Dwa rozłączne prostokąty, które zostają po ułożeniu części a × d w narożniku."""
    prawy, gorny = (x+a, y, w-a, d), (x, y+d, w, h-d)
    return [p for p, zostaje in ((prawy, w-a), (gorny, h-d)) if zostaje > 1e-7]


def stoly(p, o, cz):
    return stoly_czesci(p, o, czesci(p, o, cz))


def stoly_czesci(p, o, elementy):
    grupy = {}
    for c in elementy:
        kolor = do_pliku(nazwa_koloru(c.kolor))
        klucz = {'Według materiału': c.material, 'Według koloru': kolor, 'Według materiału i koloru': f'{c.material}_{kolor}',
                 'Wspólny stół': 'wspolny'}[o['Grupowanie']]
        grupy.setdefault(klucz, []).append(c)
    return [(f'{nazwa}_{i:02d}', elementy)
            for nazwa, grupa in grupy.items()
            for i, elementy in enumerate(pakuj(grupa,p['Stol'],p['StolDl'],p['OdstepDruku']),1)]


def podglad(stoly, p):
    """Wszystkie stoły obok siebie."""
    return [(c.bryla.translated(App.Vector(i*(p['Stol']+15), 0, 0)), c.kolor) for i, (_, grupa) in enumerate(stoly) for c in grupa]


SPAWANIE = 1e-4                            # mm; dużo mniej niż dokładność siatki i dużo więcej niż błąd zaokrągleń


def _zamknieta(m):
    return m.isSolid() and not m.hasNonManifolds()


def _zespawana(m):
    """Siatka, w której punkty leżące w tym samym miejscu są jednym punktem."""
    komorki, nowe, punkty = {}, [], []
    stare, trojkaty = m.Topology
    for punkt in stare:
        x, y, z = (math.floor(w/SPAWANIE) for w in punkt)
        # Bliźniaczy punkt bywa tuż za granicą komórki, dlatego szukamy też w sąsiednich.
        sasiedzi = (komorki.get((x+i, y+j, z+k)) for i, j, k in product((0, -1, 1), repeat=3))
        numer = next((n for n in sasiedzi if n is not None and (punkty[n]-punkt).Length < SPAWANIE), None)
        if numer is None:
            numer = komorki[x, y, z] = len(punkty)
            punkty.append(punkt)
        nowe.append(numer)
    sciany = [tuple(nowe[i] for i in t) for t in trojkaty]
    # Z samych trójkątów FreeCAD składa punkty po swojemu i potrafi te same rozdzielić na nowo, więc dostaje gotowe numery.
    wynik = Mesh.Mesh()
    wynik.addFacets((punkty, [t for t in sciany if len(set(t)) == 3]))
    return wynik


def siatka(c):
    # Siatkę liczymy w układzie własnym części i dopiero gotową ustawiamy na stole. Po obrocie współrzędne
    # wspólnych wierzchołków zaokrąglają się różnie i siatka z gwintem rozchodzi się o tysięczne milimetra.
    ksztalt = c.bryla.copy()
    polozenie = ksztalt.Placement.toMatrix()
    ksztalt.Placement = App.Placement()
    m = MeshPart.meshFromShape(Shape=ksztalt, LinearDeflection=.03, AngularDeflection=.15)
    if not _zamknieta(m):
        # Na styku zwoju z walcem OpenCASCADE podaje czasem ten sam punkt dwa razy, z różnicą rzędu 1e-15 mm.
        # Bryła jest poprawna, a siatka wygląda wtedy na rozciętą; do 4.0 eksport przejściówki kończył się na tym błędem.
        m = _zespawana(m)
    m.transform(polozenie)
    if not _zamknieta(m):
        raise ValueError(T("Siatka {0} nie jest zamknięta.").format(c.nazwa))
    return m


def zapisz_3mf(grupa, plik):
    """Jeden plik: każda część to osobny obiekt ze swoim kolorem i miejscem na stole."""
    obiekty = []
    for c in grupa:
        b = obwiednia(c.bryla)
        srodek = App.Vector((b.XMin+b.XMax)/2, (b.YMin+b.YMax)/2, b.ZMin)
        punkty, trojkaty = siatka(replace(c, bryla=c.bryla.translated(-srodek))).Topology
        obiekty.append((f'{c.nazwa} ({nazwa_filamentu(c)})', kod_koloru(c.kolor), punkty, trojkaty, tuple(srodek)))
    emblemat = len(grupa) > 1 and all(c.nazwa.startswith('Logo_') for c in grupa)
    stw_3mf.zapisz(obiekty, plik, 'Emblemat' if emblemat else None)


def wybierz_czesci(plan, wybrane):
    """Puste grupy są pomijane. Identyfikator części jest parą (stół, nazwa)."""
    wybrane = set(wybrane)
    detale = [(nazwa, [c for c in grupa if (nazwa, c.nazwa) in wybrane]) for nazwa, grupa in plan]
    return [(nazwa, grupa) for nazwa, grupa in detale if grupa]


def w_kolejnosci_kolorow(plan):
    """Części w każdym pliku ustawione według jednej kolejności kolorów z całego projektu.

    Slicer numeruje filamenty w kolejności, w jakiej pojawiają się w pliku. Bez tego ten sam kolor miałby na każdym stole inny numer.
    """
    kolejnosc = list(dict.fromkeys(c.kolor for _, grupa in plan for c in grupa))
    return [(nazwa, sorted(grupa, key=lambda c: kolejnosc.index(c.kolor))) for nazwa, grupa in plan if grupa]


def nowy_folder_eksportu(folder, prefiks='Statyw'):
    """Nowa sesja eksportu nie miesza plików z poprzednim grupowaniem."""
    for i in range(1, 10000):
        cel = Path(folder)/f'{prefiks}-{WERSJA}-{i:03d}'
        try:
            cel.mkdir()
            return cel
        except FileExistsError:
            continue
    raise RuntimeError(T('Brak wolnej nazwy katalogu eksportu.'))


def podkatalog(folder, nazwa):
    (folder/nazwa).mkdir(exist_ok=True, parents=True)
    return folder/nazwa


def eksportuj_plan(plan, folder, osobne_stl=True, osobne_3mf=False, prefiks='Statyw'):
    """Jeden 3MF na każdą niepustą grupę; dodatkowe pliki pojedynczych części trafiają do podkatalogów."""
    plan = w_kolejnosci_kolorow(plan)
    if not plan:
        raise ValueError(T('Nie wybrano części do druku.'))
    folder = Path(folder)
    folder.mkdir(exist_ok=True, parents=True)
    pliki = []
    for nazwa, grupa in plan:
        pliki.append(folder/f'{prefiks}_{nazwa}-{WERSJA}.3mf')
        zapisz_3mf(grupa, pliki[-1])
        for c in grupa:
            pliki += zapisz_osobno(c, nazwa, podkatalog(folder, 'STL') if osobne_stl else None, podkatalog(folder, 'Osobne_3MF') if osobne_3mf else None)
    if any(c.ocena is not None for _, grupa in plan for c in grupa):
        pliki.append(zapisz_raport_nawisow(plan, folder/f'Nawisy-{WERSJA}.csv'))
    return [str(plik) for plik in pliki]


def zapisz_osobno(c, stol, katalog_stl, katalog_3mf):
    """Pojedyncza część w narożniku układu, w każdym zamówionym formacie."""
    b = obwiednia(c.bryla)
    lokalna = replace(c, bryla=c.bryla.translated(App.Vector(-b.XMin, -b.YMin, -b.ZMin)))
    # Nazwa stołu bywa już materiałem albo kolorem; wtedy nie powtarzamy ich w nazwie pliku.
    opis = [x for x in (c.material, do_pliku(nazwa_koloru(c.kolor))) if x not in stol.split('_')]
    nazwa, pliki = '_'.join([stol, c.nazwa, *opis]), []
    if katalog_stl:
        pliki.append(katalog_stl/f'{nazwa}.stl')
        siatka(lokalna).write(str(pliki[-1]))
    if katalog_3mf:
        pliki.append(katalog_3mf/f'{nazwa}.3mf')
        zapisz_3mf([lokalna], pliki[-1])
    return pliki


def zapisz_raport_nawisow(plan, plik):
    with plik.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow([T('Stół'), T('Część'), T('Materiał'), T('Kolor'), T('Tryb'), T('Ryzyko nawisu [mm²]'), T('Styk [mm²]')])
        for nazwa, grupa in plan:
            for c in grupa:
                ocena = [round(c.ocena.pole_nawisow, 2), round(c.ocena.pole_styku, 2)] if c.ocena else ['', '']
                w.writerow([nazwa, c.nazwa, c.material, T(nazwa_koloru(c.kolor)), T(c.tryb), *ocena])
    return plik
