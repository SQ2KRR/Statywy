# SPDX-License-Identifier: MIT
"""Rzuty brył jako SVG: linie z TechDraw, odnośniki z numerami pozycji."""
from dataclasses import dataclass

import FreeCAD as App
import Part

V = App.Vector
KIERUNKI = {'Izometria': V(1, -1, 1), 'Przód': V(0, -1, 0), 'Bok': V(1, 0, 0), 'Góra': V(0, 0, 1)}


@dataclass(frozen=True)
class Styl:
    """Grubości linii i wielkość odnośników w jednostkach rysunku."""
    kontur: float = 1.3
    cienka: float = .6
    odnosnik: float = .8
    promien: float = 12.


DO_DRUKU, NA_EKRAN = Styl(), Styl(kontur=1.9, cienka=.9, odnosnik=1.3, promien=16.)


def obrot_do_widoku(kierunek):
    """Obrót, po którym patrzymy wzdłuż osi Z, a góra modelu jest u góry rysunku.

    TechDraw sam wybiera oś poziomą i obraca rzuty o 90°, dlatego obracamy bryłę, zanim ją dostanie.
    """
    z = V(kierunek).normalize()
    gora = V(0, 0, 1) if abs(z.z) < .99 else V(0, 1, 0)
    x = gora.cross(z).normalize()
    return App.Rotation(x, z.cross(x), z, 'ZXY').inverted()


def linie_rzutu(bryly, obrot):
    """Widoczne krawędzie jako dwie listy łamanych: kontury i ostre krawędzie oraz przejścia gładkie."""
    import TechDraw
    calosc = Part.Compound(bryly)
    calosc.Placement = App.Placement(V(), obrot).multiply(calosc.Placement)
    # Kolejność grup: ostre, gładkie, szwy, kontury, izolinie, potem to samo dla niewidocznych.
    # Sam `project` pomija kontury i z walca zostaje kawałek obrysu.
    ostre, gladkie, _, kontury = TechDraw.projectEx(calosc, V(0, 0, 1))[:4]
    return lamane([ostre, kontury]), lamane([gladkie])


def lamane(grupy):
    return [[(q.x, -q.y) for q in e.discretize(Deflection=.08)] for g in grupy if not g.isNull() for e in g.Edges]


def pozycje_odnosnikow(elementy, numery, obrot):
    """Jeden odnośnik na pozycję wykazu, jak na rysunku złożeniowym; wskazuje pierwszy z jednakowych elementów."""
    wynik = {}
    for c, numer in zip(elementy, numery):
        q = obrot.multVec(c.bryla.BoundBox.Center)
        wynik.setdefault(numer, (q.x, -q.y))
    return [(x, y, numer) for numer, (x, y) in wynik.items()]


def kolumny(znaczniki):
    """Po połowie odnośników z lewej i z prawej, w kolejności od góry, żeby numery na siebie nie zachodziły."""
    wg_x = sorted(znaczniki)
    pol = (len(wg_x)+1)//2
    return [sorted(strona, key=lambda q: q[1]) for strona in (wg_x[:pol], wg_x[pol:])]


def rysuj_odnosniki(znaczniki, szer, wys, styl):
    out = []
    for x_numeru, strona in zip((styl.promien+4, szer-styl.promien-4), kolumny(znaczniki)):
        for i, (x, y, numer) in enumerate(strona):
            y_numeru = wys*(i+.5)/len(strona)
            out.append(f'<path d="M{x_numeru:.1f} {y_numeru:.1f}L{x:.1f} {y:.1f}" stroke="#53788c" stroke-width="{styl.odnosnik}"/>'
                       f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.4" fill="#53788c"/>'
                       f'<circle cx="{x_numeru:.1f}" cy="{y_numeru:.1f}" r="{styl.promien}" fill="white" stroke="#345567"/>'
                       f'<text x="{x_numeru:.1f}" y="{y_numeru+styl.promien*.38:.1f}" font-family="sans-serif" font-size="{styl.promien*1.1:.1f}" '
                       f'text-anchor="middle" fill="#143044">{numer}</text>')
    return out


def svg(elementy, szer=720, wys=440, numery=None, kierunek=KIERUNKI['Izometria'], styl=DO_DRUKU):
    """Rzut z niewidocznymi krawędziami usuniętymi; `numery` idą w parze z elementami."""
    elementy = [c for c in elementy if c.bryla is not None]
    if not elementy:
        return ''
    obrot = obrot_do_widoku(kierunek)
    grube, cienkie = linie_rzutu([c.bryla for c in elementy], obrot)
    xs, ys = zip(*[q for linia in grube+cienkie for q in linia])
    margines = 5*styl.promien if numery else 10
    skala = min((szer-2*margines)/max(1, max(xs)-min(xs)), (wys-20)/max(1, max(ys)-min(ys)))
    dx, dy = (szer-skala*(min(xs)+max(xs)))/2, (wys-skala*(min(ys)+max(ys)))/2

    def na_rysunek(x, y):
        return dx+skala*x, dy+skala*y

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {szer} {wys}">']
    for linie, grubosc in ((cienkie, styl.cienka), (grube, styl.kontur)):
        sciezka = ''.join('M'+'L'.join('{:.2f} {:.2f}'.format(*na_rysunek(*q)) for q in linia) for linia in linie)
        out.append(f'<path d="{sciezka}" fill="none" stroke="#243641" stroke-width="{grubosc}" stroke-linejoin="round" stroke-linecap="round"/>')
    if numery:
        znaczniki = [(*na_rysunek(x, y), n) for x, y, n in pozycje_odnosnikow(elementy, numery, obrot)]
        out += rysuj_odnosniki(znaczniki, szer, wys, styl)
    return ''.join(out)+'</svg>'
