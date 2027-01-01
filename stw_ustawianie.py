# SPDX-License-Identifier: MIT
"""Gdzie w dokumencie staje nowy projekt: na pasującym gwincie, w zaznaczonym punkcie albo obok pozostałych."""
import math

import FreeCAD as App

from stw_jezyk import T
from stw_mikrofony_wymiary import MOCOWANIA_MIK
from stw_projekty import nastawy_karty, rodzaj, rodzaj_obiektu
from stw_przejsciowka import G12, SPOD_PIERSCIENIA, UNC14, UNS58, wierzch_przejsciowki

GNIAZDO = 'gniazdo G 1/2'                      # statyw: gwint wewnętrzny, do którego wkręca się przejściówkę


def ustaw_w_dokumencie(klucz, obj):
    """Ustawia nowy element i zwraca obiekt, na którym stanął, albo None.

    Bez tego wszystkie projekty nakładałyby się na siebie w początku układu. Mikrofon na samym statywie dostaje przejściówkę,
    bo bez niej nie miałby się w co wkręcić.
    """
    punkt = zaznaczony_punkt() if klucz == 'model' else None
    if punkt is not None:
        obj.Placement = punkt
        return None
    podpora = _podpora_uchwytu(obj) if klucz == 'uchwyt' else _podpora_na_gwincie(klucz, obj)
    if podpora is None:
        postaw_obok(obj)
    return podpora


def zaznaczony_punkt():
    """Położenie jedynego zaznaczonego wierzchołka; None, gdy zaznaczono co innego."""
    if not App.GuiUp:
        return None
    import FreeCADGui as Gui
    zaznaczone = [s for x in Gui.Selection.getSelectionEx() for s in x.SubObjects]
    if len(zaznaczone) != 1 or zaznaczone[0].ShapeType != 'Vertex':
        return None
    return App.Placement(zaznaczone[0].Point, App.Rotation())


# ---------------------------------------------------------------- gwinty

def gwint_elementu(klucz, obj):
    """(gwint, na którym staje element, przesunięcie jego początku układu względem tego gwintu); None, gdy na niczym nie staje."""
    if klucz == 'model':
        return UNS58, 0.
    if klucz == 'mikrofon':
        gwint = {MOCOWANIA_MIK[0]: G12, MOCOWANIA_MIK[1]: UNC14}.get(str(obj.MocowanieMik))
        return (gwint, 0.) if gwint else None
    if klucz == 'soyuz':
        from stw_soyuz_do_druku import MOCOWANIA, nastawy_obiektu
        return (G12, 0.) if nastawy_obiektu(obj).mocowanie == MOCOWANIA[0] else None
    if klucz == 'system' and str(obj.RodzajSys) == 'Przejściówka do gwintu' and str(obj.DolPrzejsciowki).startswith('Statyw'):
        return GNIAZDO, -SPOD_PIERSCIENIA
    return None


def gwint_podpory(klucz, x):
    """(gwint, który wystaje z obiektu, położenie powierzchni, na której opiera się sprzęt) albo None."""
    if klucz == 'statyw':
        return GNIAZDO, x.Placement.multiply(w_gore(x.Plyta.Value))
    if klucz == 'smukly' and str(x.GoraSmu).startswith('Gniazdo'):
        return GNIAZDO, x.Placement                # wierzch głowicy jest w początku układu
    if klucz == 'smukly' and str(x.GoraSmu).startswith('Śruba 1/4'):
        from stw_smukly import grubosc_tarczy, odczytaj_smukly
        return UNC14, x.Placement.multiply(w_gore(grubosc_tarczy(odczytaj_smukly(x))))
    if klucz == 'system':
        from stw_system import miejsce_na_gwincie, odczytaj_system
        miejsce = miejsce_na_gwincie(odczytaj_system(x))
        return (str(x.GoraPrzejsciowki), x.Placement.multiply(miejsce)) if miejsce else None
    return None


def w_gore(z, obrot=0.):
    return App.Placement(App.Vector(0, 0, z), App.Rotation(App.Vector(0, 0, 1), obrot))


def _rodzaj(x):
    return 'model' if hasattr(x, 'ModelOdniesienia') else rodzaj_obiektu(x)


def _zajete(polozenie, gwint, wlasciciel, inne):
    """Czy na tym gwincie już coś stoi: element, który pasuje do niego i ma w nim początek układu, albo przypisany uchwyt telefonu."""
    for klucz, x in inne:
        if klucz == 'uchwyt' and x.StatywReferencyjny is wlasciciel:
            return True
        pasuje = gwint_elementu(klucz, x)
        if pasuje and pasuje[0] == gwint and (polozenie.multiply(w_gore(pasuje[1])).Base-x.Placement.Base).Length < 1:
            return True
    return False


def wolne_gwinty(doc, poza):
    """[(gwint, położenie, obiekt)] statywów, wysięgników i przejściówek, na których jeszcze nic nie stoi."""
    inne = [(_rodzaj(x), x) for x in doc.Objects if x is not poza and _rodzaj(x)]
    podpory = [(*miejsce, x) for klucz, x in inne if (miejsce := gwint_podpory(klucz, x))]
    return [(gwint, polozenie, x) for gwint, polozenie, x in podpory if not _zajete(polozenie, gwint, x, inne)]


def _jedyny(gwint, wolne):
    """Miejsce na tym gwincie; przy kilku nie zgadujemy, o które chodzi."""
    pasuja = [(polozenie, x) for g, polozenie, x in wolne if g == gwint]
    return pasuja[0] if len(pasuja) == 1 else None


def _podpora_na_gwincie(klucz, obj):
    pasuje = gwint_elementu(klucz, obj)
    if pasuje is None:
        return None
    gwint, przesuniecie = pasuje
    wolne = wolne_gwinty(obj.Document, obj)
    miejsce = _jedyny(gwint, wolne)
    if miejsce is None and gwint != GNIAZDO and not any(g == gwint for g, _, _ in wolne) and _jedyny(GNIAZDO, wolne):
        przejsciowka = nowa_przejsciowka(obj.Document, _jedyny(GNIAZDO, wolne)[0], gwint, obwiednia(obj).ZMin)
        miejsce = gwint_podpory('system', przejsciowka)[1], przejsciowka
    if miejsce is None:
        return None
    # Mikrofon w koszyku wisi obok gwintu. Po tym obrocie jest nad jedną z nóg statywu, a na wysięgniku po stronie przeciwnej do ramienia.
    obj.Placement = miejsce[0].multiply(w_gore(przesuniecie, 90. if klucz == 'model' else 0.))
    return miejsce[1]


def nowa_przejsciowka(doc, gniazdo, gwint, spod):
    """Przejściówka wkręcona w statyw. `spod` to najniższy punkt sprzętu względem jego gwintu: nie może sięgać płyty statywu."""
    nastawy = {**nastawy_karty('sys_przejsciowka'), 'GoraPrzejsciowki': gwint}
    brakuje = 3-spod-(wierzch_przejsciowki(nastawy)-SPOD_PIERSCIENIA)
    obj = rodzaj('system').nowy(doc, {**nastawy, 'PodwyzszeniePrz': 5.*max(0, math.ceil(brakuje/5))})
    obj.Label = T('Przejściówka')
    obj.Placement = gniazdo.multiply(w_gore(-SPOD_PIERSCIENIA))
    doc.recompute()
    return obj


def _podpora_uchwytu(obj):
    """Uchwyt telefonu sam idzie za statywem, więc wystarczy mu go wskazać."""
    miejsce = _jedyny(GNIAZDO, wolne_gwinty(obj.Document, obj)) if str(obj.MocowanieTel).startswith('G 1/2') else None
    if miejsce is None:
        return None
    obj.StatywReferencyjny = miejsce[1]
    return miejsce[1]


# ---------------------------------------------------------------- obok

def postaw_obok(obj):
    granice = obwiednia(obj)
    inne = [obwiednia(x) for x in obj.Document.Objects if x is not obj and _rodzaj(x)]
    prawe = [b.XMax for b in inne if b is not None]
    if prawe and granice is not None:
        obj.Placement.Base = App.Vector(max(prawe)+40-granice.XMin, 0, 0)


def obwiednia(obj):
    """Obwiednia bryły albo wszystkich brył grupy razem z jej położeniem; None, gdy nic jeszcze nie ma kształtu."""
    grupa = getattr(obj, 'Group', None)
    ksztalty = [x.Shape for x in grupa or [obj] if hasattr(x, 'Shape') and not x.Shape.isNull()]
    if not ksztalty:
        return None
    granice = ksztalty[0].BoundBox
    for s in ksztalty[1:]:
        granice.add(s.BoundBox)
    return granice.transformed(obj.Placement.toMatrix()) if grupa else granice
