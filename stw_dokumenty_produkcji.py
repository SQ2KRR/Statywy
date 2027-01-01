# SPDX-License-Identifier: MIT
"""Stoły do druku jako osobne dokumenty FreeCAD: zapis i odczyt po ręcznych poprawkach."""
import FreeCAD as App

from stw_bryly import obwiednia
from stw_kolory import KOLORY, kod_koloru
from stw_nawisy import Ocena
from stw_produkcja import Czesc

CZERWONY = (1., .12, .10)


# ---------------------------------------------------------------- zapis

def utworz_dokumenty(plan, czerwone=False, prefiks='Statyw'):
    """Po jednym dokumencie na stół. Gdy któryś się nie uda, zamyka też pozostałe, żeby nie został niepełny komplet."""
    dokumenty, biezacy = [], App.ActiveDocument
    try:
        for nazwa, grupa in plan:
            if grupa:
                dokumenty.append(App.newDocument(f'{prefiks}_{nazwa}'))
                _wypelnij(dokumenty[-1], f'{prefiks} – {nazwa}', nazwa, grupa, czerwone)
    except Exception:
        for doc in dokumenty:
            App.closeDocument(doc.Name)
        if biezacy:
            App.setActiveDocument(biezacy.Name)
        raise
    return dokumenty


def _wypelnij(doc, tytul, nazwa, grupa, czerwone):
    doc.Label = tytul
    stol = doc.addObject('App::DocumentObjectGroup', 'StolStatywu')
    stol.Label = 'Stół '+nazwa
    _wlasciwosci(stol, String={'NazwaStoluStatywy': nazwa})
    stol.setEditorMode('NazwaStoluStatywy', 1)
    for c in grupa:
        stol.addObject(_dodaj_czesc(doc, c, czerwone))
    doc.recompute()


def _wlasciwosci(obj, **typy):
    for typ, wartosci in typy.items():
        for klucz, wartosc in wartosci.items():
            obj.addProperty('App::Property'+typ, klucz, 'Druk')
            setattr(obj, klucz, wartosc)


def _dodaj_czesc(doc, c, czerwone):
    obj = doc.addObject('Part::Feature', c.nazwa)
    obj.Label = f'{c.nazwa} ({c.material})'
    obj.Shape = c.bryla.copy()
    _wlasciwosci(obj, String={'NazwaCzesciStatywy': c.nazwa, 'MaterialDruku': c.material, 'KolorDruku': kod_koloru(c.kolor), 'TrybDruku': c.tryb},
                 Area={} if c.ocena is None else {'PoleNawisow': c.ocena.pole_nawisow, 'PoleStyku': c.ocena.pole_styku})
    if App.GuiUp:
        obj.ViewObject.ShapeColor = c.kolor
        if czerwone and c.ocena is not None:
            obj.ViewObject.DiffuseColor = [CZERWONY if i in c.ocena.sciany else c.kolor for i in range(len(obj.Shape.Faces))]
    return obj


# ---------------------------------------------------------------- odczyt

def grupy_dokumentu(doc):
    """[(nazwa stołu, grupa)]; dokumenty z wersji 0.6 mają wiele stołów obok siebie, rozpoznawanych po nazwie."""
    if doc is None:
        return []
    return [(str(g.NazwaStoluStatywy) if hasattr(g, 'NazwaStoluStatywy') else g.Label[5:], g)
            for g in doc.Objects if hasattr(g, 'NazwaStoluStatywy') or _dawny_stol(g)]


def _dawny_stol(g):
    return g.TypeId == 'App::DocumentObjectGroup' and g.Label.startswith('Stół ') and bool(g.Group) and all(hasattr(c, 'MaterialDruku') for c in g.Group)


def plan_z_dokumentu(doc):
    wynik = []
    for nazwa, g in grupy_dokumentu(doc):
        elementy = [x for x in g.Group if hasattr(x, 'MaterialDruku') and hasattr(x, 'Shape') and not x.Shape.isNull()]
        if not elementy:
            continue
        # Dawny podgląd rozsuwał stoły; każdy plik ma wrócić do własnych współrzędnych.
        dx = 0 if hasattr(g, 'NazwaStoluStatywy') else 5-min(obwiednia(x.Shape).XMin for x in elementy)
        wynik.append((nazwa, [_czesc_z_obiektu(x, dx) for x in elementy]))
    return wynik


def _czesc_z_obiektu(x, dx):
    bryla = x.Shape.translated(App.Vector(dx, 0, -obwiednia(x.Shape).ZMin))
    ocena = Ocena(x.PoleNawisow.Value, x.PoleStyku.Value, ()) if hasattr(x, 'PoleNawisow') and hasattr(x, 'PoleStyku') else None
    return Czesc(getattr(x, 'NazwaCzesciStatywy', x.Name), x.MaterialDruku, bryla, _kolor_obiektu(x), getattr(x, 'TrybDruku', 'Klasyczna'), ocena)


def _kolor_obiektu(x):
    if hasattr(x, 'KolorDruku'):
        return tuple(int(x.KolorDruku[i:i+2], 16)/255 for i in (0, 2, 4))
    return tuple(x.ViewObject.ShapeColor)[:3] if App.GuiUp else KOLORY['Jasnoszary']
