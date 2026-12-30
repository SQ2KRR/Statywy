# SPDX-License-Identifier: MIT
"""Niezależne części, stoły i eksport otwartego formatu 3MF Core."""
from dataclasses import dataclass, replace
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as ET
import csv
from statywy_wymiary import material_czesci, kolor_czesci, tryb_czesci, typ_podeszwy, TRYBY
from stw_nawisy import orientuj
import FreeCAD as App
import MeshPart

from statywy import (obrocony, obwiednia, OS_X, OS_Z,
                      POMARANCZOWY, SZARY, CZARNY)
from stw_jezyk import T

@dataclass(frozen=True)
class Czesc:
    nazwa: str
    material: str
    bryla: object
    kolor: tuple
    tryb: str = TRYBY[0]
    ocena: object = None

def czesci(p, o, cz):
    def nowa(nazwa,klucz,bryla):
        tryb = tryb_czesci(o,klucz)
        ocena = None
        if tryb != TRYBY[0]:
            zalecana = bryla
            bryla, ocena = orientuj(bryla, o.get('OrientacjaDruku','Zalecana'), p['KatNawisu'])
            b = obwiednia(bryla)
            szer, dl = p['Stol']-2*p['OdstepDruku'], p['StolDl']-2*p['OdstepDruku']
            if not ((b.XLength <= szer and b.YLength <= dl) or (b.YLength <= szer and b.XLength <= dl)):
                bryla, ocena = orientuj(zalecana,'Zalecana',p['KatNawisu'])
        return Czesc(nazwa,material_czesci(o,klucz),bryla,kolor_czesci(o,klucz),tryb,ocena)
    podstawa = nowa('Podstawa','Podstawa',obrocony(cz['podstawa'],180,OS_X))
    guma = cz['tpu'] if typ_podeszwy(o) == 'Płaska' else obrocony(cz['tpu'],90,OS_X)
    wzory = [nowa('Noga','Nogi',cz['noga']), nowa('Stopka','Stopki',cz['stopka']),
             nowa('Podeszwa','Podeszwy',guma)]
    for strona,bryla in cz['pokretla'].items():
        wzory.append(nowa('Pokretlo_'+strona,'Pokretla'+strona,bryla))
    return [podstawa]+[replace(c,nazwa=f'{c.nazwa}_{i}') for i in range(1,4) for c in wzory]

def kod_koloru(kolor):
    return ''.join(f'{round(x*255):02X}' for x in kolor)

def nazwa_filamentu(c):
    return f'{c.material} #{kod_koloru(c.kolor)}'


def pakuj(grupa, szer, dl, odstep):
    """Pakowanie prostokątów obwiedni. Dwie orientacje w XY, ponowienie na nowym stole."""
    przygotowane = []
    for c in grupa:
        warianty = [(s, obwiednia(s)) for s in (c.bryla, obrocony(c.bryla, 90, OS_Z))]
        warianty = [(s,b) for s,b in warianty if b.XLength+2*odstep <= szer+1e-7 and b.YLength+2*odstep <= dl+1e-7]
        if not warianty:
            raise ValueError(T("{0} nie mieści się na stole {1:g} × {2:g} mm. Zwiększ pole druku.").format(c.nazwa, szer, dl))
        przygotowane.append((c, warianty))
    przygotowane.sort(key=lambda t: -max(t[1][0][1].XLength, t[1][0][1].YLength))
    stoly = []
    for c, warianty in przygotowane:
        # Każdy stół przechowuje wolne prostokąty. Podział bez nakładania.
        najlepszy = None
        for nr, (_, wolne) in enumerate(stoly):
            for j, (x,y,w,h) in enumerate(wolne):
                for s,b in warianty:
                    a, d = b.XLength+odstep, b.YLength+odstep
                    if a <= w+1e-7 and d <= h+1e-7:
                        ocena = (nr, w*h-a*d, min(w-a,h-d))
                        if najlepszy is None or ocena < najlepszy[0]:
                            najlepszy = (ocena, nr, j, s, b)
        if najlepszy is None:
            stoly.append(([], [(odstep,odstep,szer-odstep,dl-odstep)]))
            s,b = min(warianty, key=lambda t: t[1].YLength)
            najlepszy = (None, len(stoly)-1, 0, s, b)
        _, nr, j, s,b = najlepszy
        elementy, wolne = stoly[nr]
        x,y,w,h = wolne.pop(j)
        a,d = b.XLength+odstep, b.YLength+odstep
        if w-a > 1e-7: wolne.append((x+a,y,w-a,d))
        if h-d > 1e-7: wolne.append((x,y+d,w,h-d))
        t = s.copy()
        t.translate(App.Vector(x-b.XMin,y-b.YMin,-b.ZMin))
        elementy.append(replace(c,bryla=t))
    return [e for e,_ in stoly]

def stoly(p, o, cz):
    return stoly_czesci(p,o,czesci(p,o,cz))

def stoly_czesci(p, o, elementy):
    grupy = {}
    for c in elementy:
        klucz = {'Według materiału': c.material, 'Według koloru': kod_koloru(c.kolor),
                 'Według materiału i koloru': c.material+'_'+kod_koloru(c.kolor),
                 'Wspólny stół': 'wspolny'}[o['Grupowanie']]
        grupy.setdefault(klucz, []).append(c)
    return [(f'{nazwa}_{i:02d}', elementy)
            for nazwa, grupa in grupy.items()
            for i, elementy in enumerate(pakuj(grupa,p['Stol'],p['StolDl'],p['OdstepDruku']),1)]

def podglad(stoly, p):
    wynik = []
    for i, (_, grupa) in enumerate(stoly):
        for c in grupa:
            s = c.bryla.copy()
            s.translate(App.Vector(i*(p['Stol']+15),0,0))
            wynik.append((s,c.kolor))
    return wynik

def siatka(c):
    # Siatkę liczymy w układzie własnym części i dopiero gotową ustawiamy na stole. Po obrocie współrzędne
    # wspólnych wierzchołków zaokrąglają się różnie i siatka z gwintem rozchodzi się o tysięczne milimetra.
    ksztalt = c.bryla.copy()
    polozenie = ksztalt.Placement.toMatrix()
    ksztalt.Placement = App.Placement()
    m = MeshPart.meshFromShape(Shape=ksztalt, LinearDeflection=.03, AngularDeflection=.15)
    m.transform(polozenie)
    if not m.isSolid():
        raise ValueError(T("Siatka {0} nie jest zamknięta.").format(c.nazwa))
    return m

NS = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
def zapisz_3mf(grupa, plik):
    """Jeden zasób i jeden element build na każdą część. Bez nadrzędnego komponentu."""
    ET.register_namespace('', NS)
    def dodaj(rodzic, nazwa, **atrybuty):
        return ET.SubElement(rodzic, '{'+NS+'}'+nazwa, atrybuty)
    model = ET.Element('{'+NS+'}model', {'unit':'millimeter','{http://www.w3.org/XML/1998/namespace}lang':'pl-PL'})
    zasoby = dodaj(model,'resources')
    budowa = dodaj(model,'build')
    materialy = dodaj(zasoby,'basematerials',id='1')
    indeksy = {}
    for c in grupa:
        klucz = nazwa_filamentu(c)
        if klucz not in indeksy:
            indeksy[klucz] = len(indeksy)
            dodaj(materialy,'base',name=klucz,displaycolor='#'+kod_koloru(c.kolor)+'FF')
    for i,c in enumerate(grupa,2):
        # Każdy detal ma własny lokalny układ, a jego położenie na stole
        # zapisujemy jako oddzielną translację w elemencie build.
        b = obwiednia(c.bryla)
        x,y,z = (b.XMin+b.XMax)/2, (b.YMin+b.YMax)/2, b.ZMin
        lokalna = c.bryla.copy()
        lokalna.translate(App.Vector(-x,-y,-z))
        punkty, trojkaty = siatka(replace(c,bryla=lokalna)).Topology
        obiekt = dodaj(zasoby,'object',id=str(i),type='model',name=f'{c.nazwa} ({nazwa_filamentu(c)})',pid='1',pindex=str(indeksy[nazwa_filamentu(c)]))
        mesh = dodaj(obiekt,'mesh')
        wierzcholki = dodaj(mesh,'vertices')
        for v in punkty:
            dodaj(wierzcholki,'vertex',x=f'{v.x:.8f}',y=f'{v.y:.8f}',z=f'{v.z:.8f}')
        tris = dodaj(mesh,'triangles')
        for a,b,d in trojkaty:
            dodaj(tris,'triangle',v1=str(a),v2=str(b),v3=str(d))
        transform = f'1 0 0 0 1 0 0 0 1 {x:.8f} {y:.8f} {z:.8f}'
        dodaj(budowa,'item',objectid=str(i),transform=transform)
    with ZipFile(plik,'w',ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))

def eksportuj(p,o,cz,folder):
    return eksportuj_plan(stoly(p,o,cz),folder)

def wybierz_czesci(plan, wybrane):
    """Puste grupy są pomijane. Identyfikator części jest parą (stół, nazwa)."""
    wybrane = set(wybrane)
    wynik = []
    for nazwa, grupa in plan:
        detale = [c for c in grupa if (nazwa,c.nazwa) in wybrane]
        if detale:
            wynik.append((nazwa,detale))
    return wynik

def nowy_folder_eksportu(folder,prefiks='Statyw'):
    """Nowa sesja eksportu nie miesza plików z poprzednim grupowaniem."""
    from statywy_wymiary import WERSJA
    katalog = Path(folder)
    for i in range(1,10000):
        cel = katalog/f'{prefiks}-{WERSJA}-{i:03d}'
        try:
            cel.mkdir()
            return cel
        except FileExistsError:
            continue
    raise RuntimeError(T('Brak wolnej nazwy katalogu eksportu.'))

def eksportuj_plan(plan, folder, osobne_stl=True, osobne_3mf=False,prefiks='Statyw'):
    """Jeden 3MF na każdą niepustą grupę; dodatkowe pliki detali w podkatalogach."""
    from statywy_wymiary import WERSJA
    if not plan or not any(g for _,g in plan):
        raise ValueError(T('Nie wybrano części do druku.'))
    folder = Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    katalog_stl = folder/'STL'
    katalog_3mf = folder/'Osobne_3MF'
    if osobne_stl:
        katalog_stl.mkdir(exist_ok=True,parents=True)
    if osobne_3mf:
        katalog_3mf.mkdir(exist_ok=True,parents=True)
    pliki = []
    for nazwa, grupa in plan:
        if not grupa:
            continue
        plik = folder/f'{prefiks}_{nazwa}-{WERSJA}.3mf'
        zapisz_3mf(grupa,plik)
        pliki.append(str(plik))
        for c in grupa:
            if not (osobne_stl or osobne_3mf):
                continue
            b = c.bryla.copy()
            bb = obwiednia(b)
            b.translate(App.Vector(-bb.XMin,-bb.YMin,-bb.ZMin))
            nazwa_detalu = f'{nazwa}_{c.nazwa}_{c.material}_{kod_koloru(c.kolor)}'
            lokalna = replace(c,bryla=b)
            if osobne_stl:
                plik_stl = katalog_stl/f'{nazwa_detalu}.stl'
                siatka(lokalna).write(str(plik_stl))
                pliki.append(str(plik_stl))
            if osobne_3mf:
                plik_3mf = katalog_3mf/f'{nazwa_detalu}.3mf'
                zapisz_3mf([lokalna],plik_3mf)
                pliki.append(str(plik_3mf))
    if any(c.ocena is not None for _,grupa in plan for c in grupa):
        raport = folder/f'Nawisy-{WERSJA}.csv'
        with raport.open('w',encoding='utf-8-sig',newline='') as f:
            w = csv.writer(f,delimiter=';')
            w.writerow([T('Stół'),T('Część'),T('Materiał'),T('Kolor'),T('Tryb'),T('Ryzyko nawisu [mm²]'),T('Styk [mm²]')])
            for nazwa,grupa in plan:
                for c in grupa:
                    w.writerow([nazwa,c.nazwa,c.material,kod_koloru(c.kolor),T(c.tryb),
                                round(c.ocena.pole_nawisow,2) if c.ocena else '',
                                round(c.ocena.pole_styku,2) if c.ocena else ''])
        pliki.append(str(raport))
    return pliki
