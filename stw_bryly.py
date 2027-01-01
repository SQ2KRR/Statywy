# SPDX-License-Identifier: MIT
"""Proste bryły i ustawianie ich w przestrzeni, wspólne dla wszystkich generatorów. Jednostki: mm i stopnie."""
import math

import FreeCAD as App
import Part

from stw_jezyk import T

V = App.Vector
OS_X, OS_Y, OS_Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)


# ---------------------------------------------------------------- bryły

def pudlo(x, y, z, a, b, c):
    return Part.makeBox(a, b, c, V(x, y, z))


def walec(r, h, x=0., y=0., z=0., os=OS_Z):
    return Part.makeCylinder(r, h, V(x, y, z), os)


def graniastoslup(punkty, wektor):
    return Part.Face(Part.makePolygon(punkty+[punkty[0]])).extrude(wektor)


def obrotowa(punkty):
    """Bryła obrotowa wokół osi Z z listy punktów (promień, wysokość).

    Cztery liczby zamiast dwóch oznaczają łuk: przez pierwszą parę do drugiej. Łuk z odcinków miałby na rysunkach złożeniowych prążki.
    """
    konce = [V(p[-2], 0, p[-1]) for p in punkty]
    if all(len(p) == 2 for p in punkty):
        return Part.Face(Part.makePolygon(konce+konce[:1])).revolve(V(), OS_Z, 360)
    krawedzie = [Part.Arc(a, V(p[0], 0, p[1]), b).toShape() if len(p) == 4 else Part.makeLine(a, b)
                 for a, b, p in zip(konce, konce[1:]+konce[:1], [*punkty[1:], punkty[0]]) if not a.isEqual(b, 1e-6)]
    return Part.Face(Part.Wire(krawedzie)).revolve(V(), OS_Z, 360)


def szesciokat(szer, wys, z=0.):
    """Graniastosłup sześciokątny o szerokości `szer` między ścianami, na przykład nakrętka."""
    r = szer/math.sqrt(3)
    return graniastoslup([V(r*math.cos(i*math.pi/3), r*math.sin(i*math.pi/3), z) for i in range(6)], V(0, 0, wys))


def wieloscian(sciany):
    """Bryła z listy płaskich wielokątów, które razem zamykają objętość."""
    s = Part.Solid(Part.Shell([Part.Face(Part.makePolygon(w+[w[0]])) for w in sciany]))
    if s.Volume < 0:
        s.reverse()
    return s


def odsun(punkty, d, ruchome=None):
    """Wielokąt [(x, y), …] podany przeciwnie do ruchu wskazówek zegara, z bokami odsuniętymi na zewnątrz o `d`.

    `ruchome` to numery odsuwanych boków; bok i biegnie od punktu i−1 do punktu i. Bez tej listy odsuwają się wszystkie.
    """
    n = len(punkty)
    normalne = []
    for (x0, y0), (x1, y1) in zip(punkty[-1:]+punkty[:-1], punkty):
        dl = math.hypot(x1-x0, y1-y0)
        normalne.append(((y1-y0)/dl, (x0-x1)/dl))
    ile = [d if ruchome is None or i in ruchome else 0. for i in range(n)]
    wynik = []
    for i, (x, y) in enumerate(punkty):
        (ax, ay), (bx, by), da, db = normalne[i], normalne[(i+1) % n], ile[i], ile[(i+1) % n]
        wyznacznik = ax*by-ay*bx
        # Przecięcie dwóch odsuniętych prostych; boki w jednej linii nie mają go, więc punkt idzie prosto na zewnątrz.
        dx, dy = ((da*by-db*ay)/wyznacznik, (ax*db-bx*da)/wyznacznik) if abs(wyznacznik) > 1e-9 else (ax*da, ay*da)
        wynik.append((x+dx, y+dy))
    return wynik


def warstwy(punkty, poziomy, ruchome=None):
    """Bryła o podstawie wielokąta; `poziomy` to [(z, odsunięcie boków), …] od dołu, `ruchome` jak w `odsun`.

    Fazy, skosy i rowki powstają od razu z płaskich ścian. Zaokrąglanie krawędzi w OpenCASCADE
    potrafi się nie udać, a tu nie ma czego zaokrąglać.
    """
    pietra = [[V(x, y, z) for x, y in odsun(punkty, d, ruchome)] for z, d in poziomy]
    sciany = [pietra[0][::-1], pietra[-1]]
    for a, b in zip(pietra, pietra[1:]):
        sciany += [[a[i-1], a[i], b[i], b[i-1]] for i in range(len(punkty))]
    return wieloscian(sciany)


def bryla(s, nazwa):
    """Sprawdza, że wyszła jedna poprawna bryła; bez tego błąd wyszedłby dopiero w slicerze."""
    s = s.removeSplitter()
    if s.isNull() or not s.isValid() or len(s.Solids) != 1:
        raise ValueError(T('Niepoprawna bryła: ')+nazwa)
    return s


# ---------------------------------------------------------------- wielokąty

def prostokat(szer, wys, sciecie=0., x=0., y=0.):
    """Prostokąt o środku (x, y) ze ściętymi narożami."""
    a, b, c = szer/2, wys/2, sciecie
    if not c:
        return [(x-a, y-b), (x+a, y-b), (x+a, y+b), (x-a, y+b)]
    return [(x+u, y+v) for u, v in ((-a+c, -b), (a-c, -b), (a, -b+c), (a, b-c), (a-c, b), (-a+c, b), (-a, b-c), (-a, -b+c))]


def foremny(n, szer, obrot=0.):
    """Wielokąt foremny o szerokości `szer` między równoległymi bokami; przy obrocie 0 jeden bok patrzy w stronę +X."""
    r, pol = szer/2/math.cos(math.pi/n), math.pi/n
    return [(r*math.cos(math.radians(obrot)+(2*i-1)*pol), r*math.sin(math.radians(obrot)+(2*i-1)*pol)) for i in range(n)]


# ---------------------------------------------------------------- ustawianie

def obrocony(s, kat, os_=OS_Z, srodek=V()):
    t = s.copy()
    t.rotate(srodek, os_, kat)
    return t


def na_scianie(s, punkt, poziomo, na_zewnatrz):
    """Przenosi bryłę z płaszczyzny XY na ścianę: oś X w stronę `poziomo`, oś Z `na_zewnatrz` od ściany."""
    t = s.copy()
    t.Placement = App.Placement(punkt, App.Rotation(poziomo, na_zewnatrz.cross(poziomo), na_zewnatrz, 'ZXY')).multiply(t.Placement)
    return t


def obwiednia(s):
    """Dokładna obwiednia. Zwykłe BoundBox zawyża bryły z gwintem o prawie 1 mm i część wisiałaby nad stołem."""
    return s.optimalBoundingBox(False, False)
