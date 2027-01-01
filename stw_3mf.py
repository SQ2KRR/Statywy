# SPDX-License-Identifier: MIT
"""Zapis otwartego formatu 3MF: każda część to osobny obiekt, a jej kolor to numer filamentu w slicerze.

Bambu Studio i OrcaSlicer rozdzielają części na filamenty według rozszerzenia „materials”: szukają dosłownie znaczników
`m:colorgroup` i `m:color`, po jednym kolorze w grupie, wskazanych z obiektu przez `pid`. Zapis `basematerials`, którego używaliśmy
do wersji 3.4, czyta tylko najnowsze Bambu Studio, a w OrcaSlicerze wszystkie części miały ten sam filament.
Slicery bez tego rozszerzenia pomijają kolory; dla nich jest podział na osobne pliki.
"""
from xml.sax.saxutils import quoteattr
from zipfile import ZIP_DEFLATED, ZipFile

RDZEN = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
MATERIALY = 'http://schemas.microsoft.com/3dmanufacturing/material/2015/02'
NAGLOWEK = '<?xml version="1.0" encoding="UTF-8"?>'
TYPY = (NAGLOWEK+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
POWIAZANIA = (NAGLOWEK+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
              '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')


def _siatka(punkty, trojkaty):
    wierzcholki = ''.join(f'<vertex x="{x:.8f}" y="{y:.8f}" z="{z:.8f}"/>' for x, y, z in punkty)
    sciany = ''.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in trojkaty)
    return f'<mesh><vertices>{wierzcholki}</vertices><triangles>{sciany}</triangles></mesh>'


def model(obiekty, zespol=None):
    """Treść pliku dla listy (nazwa, kod koloru RRGGBB, punkty, trójkąty, położenie na stole).

    Z nazwą zespołu części zostają jednym obiektem o wielu kolorach: slicer przesuwa je razem i nie gubi ich ułożenia.
    """
    kolory = {kod: i for i, kod in enumerate(dict.fromkeys(kod for _, kod, *_ in obiekty), 1)}
    grupy = ''.join(f'<m:colorgroup id="{i}"><m:color color="#{kod}FF"/></m:colorgroup>' for kod, i in kolory.items())
    zasoby, budowa = [], []
    for i, (nazwa, kod, punkty, trojkaty, (x, y, z)) in enumerate(obiekty, len(kolory)+1):
        zasoby.append(f'<object id="{i}" type="model" name={quoteattr(nazwa)} pid="{kolory[kod]}" pindex="0">{_siatka(punkty, trojkaty)}</object>')
        # Część ma własny układ współrzędnych, a miejsce na stole jest osobnym przesunięciem.
        budowa.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {x:.8f} {y:.8f} {z:.8f}"/>')
    if zespol:
        zasoby, budowa = _zlozony(zasoby, len(kolory)+1, obiekty, zespol)
    return (f'{NAGLOWEK}<model unit="millimeter" xml:lang="pl-PL" xmlns="{RDZEN}" xmlns:m="{MATERIALY}">'
            f'<resources>{grupy}{"".join(zasoby)}</resources><build>{"".join(budowa)}</build></model>')


def _zlozony(zasoby, pierwszy, obiekty, nazwa):
    """Jeden obiekt ze składników; położenie na stole przechodzi z listy budowy do składnika."""
    numer = pierwszy+len(obiekty)
    skladniki = ''.join(f'<component objectid="{pierwszy+i}" transform="1 0 0 0 1 0 0 0 1 {x:.8f} {y:.8f} {z:.8f}"/>'
                        for i, (*_, (x, y, z)) in enumerate(obiekty))
    zasoby = zasoby+[f'<object id="{numer}" type="model" name={quoteattr(nazwa)}><components>{skladniki}</components></object>']
    return zasoby, [f'<item objectid="{numer}"/>']


def zapisz(obiekty, plik, zespol=None):
    with ZipFile(plik, 'w', ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', TYPY)
        z.writestr('_rels/.rels', POWIAZANIA)
        z.writestr('3D/3dmodel.model', model(obiekty, zespol))
