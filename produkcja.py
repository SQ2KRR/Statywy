# SPDX-License-Identifier: MIT
"""Niezależne części, stoły i eksport otwartego formatu 3MF Core."""
from dataclasses import dataclass, replace
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import xml.etree.ElementTree as ET
import FreeCAD as App
import MeshPart

from statywy import (obrocony, obwiednia, OS_X, OS_Z,
                      POMARANCZOWY, SZARY, CZARNY)

@dataclass(frozen=True)
class Czesc:
    nazwa: str
    material: str
    bryla: object
    kolor: tuple

def czesci(p, o, cz):
    konstrukcja, pokretla, podeszwy = (o[k] for k in
        ('MaterialKonstrukcji', 'MaterialPokretel', 'MaterialPodeszew'))
    wynik = [Czesc('Podstawa', konstrukcja, obrocony(cz['podstawa'], 180, OS_X), POMARANCZOWY)]
    guma = cz['tpu'] if o['TypStopki'] == 'Płaska' else obrocony(cz['tpu'], 90, OS_X)
    for i in range(1, 4):
        wynik.extend([Czesc(f'Noga_{i}', konstrukcja, cz['noga'], SZARY),
                      Czesc(f'Stopka_{i}', konstrukcja, cz['stopka'], POMARANCZOWY),
                      Czesc(f'Podeszwa_{i}', podeszwy, guma, CZARNY)])
    for strona, bryla in zip((n for n, z in [('Gora', cz['w'].g), ('Dol', cz['w'].d)] if z['motylek']), cz['motylki']):
        wynik.extend(Czesc(f'Pokretlo_{strona}_{i}', pokretla, bryla, POMARANCZOWY) for i in range(1, 4))
    return wynik

def pakuj(grupa, szer, dl, odstep):
    """Pakowanie prostokątów obwiedni. Dwie orientacje w XY, ponowienie na nowym stole."""
    przygotowane = []
    for c in grupa:
        warianty = [(s, obwiednia(s)) for s in (c.bryla, obrocony(c.bryla, 90, OS_Z))]
        warianty = [(s,b) for s,b in warianty if b.XLength+2*odstep <= szer+1e-7 and b.YLength+2*odstep <= dl+1e-7]
        if not warianty:
            raise ValueError(f'{c.nazwa} nie mieści się na stole {szer:g} × {dl:g} mm. Zwiększ pole druku.')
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
    grupy = {}
    for c in czesci(p,o,cz):
        klucz = c.material if o['Grupowanie'] == 'Według materiału' else 'wspolny'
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
    m = MeshPart.meshFromShape(Shape=c.bryla, LinearDeflection=.03, AngularDeflection=.15)
    if not m.isSolid():
        raise ValueError(f'Siatka {c.nazwa} nie jest zamknięta.')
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
        if c.material not in indeksy:
            indeksy[c.material] = len(indeksy)
            kolor = '#'+''.join(f'{round(x*255):02X}' for x in c.kolor)+'FF'
            dodaj(materialy,'base',name=c.material,displaycolor=kolor)
    for i,c in enumerate(grupa,2):
        punkty, trojkaty = siatka(c).Topology
        obiekt = dodaj(zasoby,'object',id=str(i),type='model',name=f'{c.nazwa} ({c.material})',pid='1',pindex=str(indeksy[c.material]))
        mesh = dodaj(obiekt,'mesh')
        wierzcholki = dodaj(mesh,'vertices')
        for v in punkty:
            dodaj(wierzcholki,'vertex',x=f'{v.x:.8f}',y=f'{v.y:.8f}',z=f'{v.z:.8f}')
        tris = dodaj(mesh,'triangles')
        for a,b,d in trojkaty:
            dodaj(tris,'triangle',v1=str(a),v2=str(b),v3=str(d))
        dodaj(budowa,'item',objectid=str(i))
    with ZipFile(plik,'w',ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model',ET.tostring(model,encoding='utf-8',xml_declaration=True))

def eksportuj(p,o,cz,folder):
    from statywy_wymiary import WERSJA
    plan = stoly(p,o,cz)
    folder = Path(folder)
    katalog_stl = folder/'STL'
    katalog_stl.mkdir(exist_ok=True,parents=True)
    pliki = []
    for nazwa, grupa in plan:
        plik = folder/f'Statyw_{nazwa}-{WERSJA}.3mf'
        zapisz_3mf(grupa,plik)
        pliki.append(str(plik))
        for c in grupa:
            b = c.bryla.copy()
            bb = obwiednia(b)
            b.translate(App.Vector(-bb.XMin,-bb.YMin,-bb.ZMin))
            plik_stl = katalog_stl/f'{c.nazwa}_{c.material}.stl'
            siatka(replace(c,bryla=b)).write(str(plik_stl))
            pliki.append(str(plik_stl))
    return pliki
