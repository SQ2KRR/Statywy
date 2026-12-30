# SPDX-License-Identifier: MIT
"""Niezależne dokumenty produkcyjne: jeden stół w każdym dokumencie."""
import FreeCAD as App
from stw_produkcja import Czesc, kod_koloru, obwiednia
from stw_nawisy import Ocena

def utworz_dokumenty(plan, czerwone=False,prefiks='Statyw'):
    dokumenty = []
    biezacy = App.ActiveDocument
    try:
        for nazwa, grupa in plan:
            if not grupa:
                continue
            doc = App.newDocument(prefiks+'_'+nazwa)
            dokumenty.append(doc)
            doc.Label = prefiks+' – '+nazwa
            stol = doc.addObject('App::DocumentObjectGroup','StolStatywu')
            stol.Label = 'Stół '+nazwa
            stol.addProperty('App::PropertyString','NazwaStoluStatywy','Druk')
            stol.NazwaStoluStatywy = nazwa
            stol.setEditorMode('NazwaStoluStatywy',1)
            for c in grupa:
                detal = doc.addObject('Part::Feature',c.nazwa)
                detal.Label = f'{c.nazwa} ({c.material})'
                for klucz, wartosc in [('NazwaCzesciStatywy',c.nazwa),('MaterialDruku',c.material),
                                       ('KolorDruku',kod_koloru(c.kolor)),('TrybDruku',c.tryb)]:
                    detal.addProperty('App::PropertyString',klucz,'Druk')
                    setattr(detal,klucz,wartosc)
                detal.Shape = c.bryla.copy()
                if c.ocena is not None:
                    detal.addProperty('App::PropertyArea','PoleNawisow','Druk')
                    detal.PoleNawisow = c.ocena.pole_nawisow
                    detal.addProperty('App::PropertyArea','PoleStyku','Druk')
                    detal.PoleStyku = c.ocena.pole_styku
                if App.GuiUp:
                    detal.ViewObject.ShapeColor = c.kolor
                    if czerwone and c.ocena is not None:
                        ryzyko = set(c.ocena.sciany)
                        detal.ViewObject.DiffuseColor = [(1.,.12,.10) if j in ryzyko else c.kolor
                                                         for j in range(len(detal.Shape.Faces))]
                stol.addObject(detal)
            doc.recompute()
    except Exception:
        for doc in dokumenty:
            App.closeDocument(doc.Name)
        if biezacy:
            App.setActiveDocument(biezacy.Name)
        raise
    return dokumenty

def grupy_dokumentu(doc):
    """Odczytuje również dokumenty produkcyjne 0.6 z wieloma stołami obok siebie."""
    if doc is None:
        return []
    wynik = []
    for g in doc.Objects:
        if hasattr(g,'NazwaStoluStatywy'):
            wynik.append((str(g.NazwaStoluStatywy),g))
        elif g.TypeId == 'App::DocumentObjectGroup' and g.Label.startswith('Stół ') and g.Group and all(hasattr(c,'MaterialDruku') for c in g.Group):
            wynik.append((g.Label[5:],g))
    return wynik

def plan_z_dokumentu(doc):
    wynik = []
    for nazwa, g in grupy_dokumentu(doc):
        elementy = [d for d in g.Group if hasattr(d,'MaterialDruku') and hasattr(d,'Shape') and not d.Shape.isNull()]
        if not elementy:
            continue
        stary = not hasattr(g,'NazwaStoluStatywy')
        # Stary podgląd rozsuwał stoły. Każdy plik ma wrócić do własnych współrzędnych.
        dx = 5-min(obwiednia(d.Shape).XMin for d in elementy) if stary else 0
        grupa = []
        for d in elementy:
            s = d.Shape.copy()
            s.translate(App.Vector(dx,0,-obwiednia(s).ZMin))
            if hasattr(d,'KolorDruku'):
                kod = d.KolorDruku
                kolor = tuple(int(kod[i:i+2],16)/255 for i in (0,2,4))
            elif App.GuiUp:
                kolor = tuple(d.ViewObject.ShapeColor)[:3]
            else:
                kolor = (.75,.79,.82)
            ocena = (Ocena(d.PoleNawisow.Value,d.PoleStyku.Value,())
                     if hasattr(d,'PoleNawisow') and hasattr(d,'PoleStyku') else None)
            grupa.append(Czesc(getattr(d,'NazwaCzesciStatywy',d.Name),d.MaterialDruku,s,kolor,
                               getattr(d,'TrybDruku','Klasyczna'),ocena))
        wynik.append((nazwa,grupa))
    return wynik
