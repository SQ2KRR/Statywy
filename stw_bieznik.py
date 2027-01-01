# SPDX-License-Identifier: MIT
"""Bieżniki gumowej podeszwy. Wszystkie wzory są wcięte, więc wysokość statywu się nie zmienia.

Każdy wzór to funkcja, która z opisu pola robi listę narzędzi. Narzędzia tną po kolei, bo scalanie dwóch wiązek rowków
w jedno zjadało całą pamięć.
"""
import math
from dataclasses import dataclass

import Part

from stw_bryly import V, graniastoslup, obrocony, pudlo, walec
from statywy_wymiary import TRYBY

ROWKI = 'Rowki poprzeczne'
# Domyślna odległość między powtórzeniami wzoru; pozostałe wzory mają 2 mm, a na grubej gumie 6 mm.
PODZIALKI = {'Wypustki': 4., 'Jodełka': 4., 'Maksymalny chwyt – romby': 3., 'Przyssawki': 5., 'Agresywny – głęboka jodełka': 7.,
             'Agresywny – klocki': 8., 'Szczotka – kołki w okręgach': 2.4, 'Kolce': 5.}


@dataclass(frozen=True)
class Pole:
    """Podeszwa, środek wzoru i spód gumy, zasięg wzdłuż i w poprzek stopki oraz wymiary rowków."""
    podeszwa: object
    x0: float
    z0: float
    zasieg: float
    pol: float
    krok: float
    glebokosc: float
    b: float                                       # połowa szerokości rowka

    def wzdluz(self, zapas=0):
        n = int(self.zasieg/self.krok)+1+zapas
        return range(-n, n+1)

    def w_poprzek(self, zapas=0):
        m = int(self.pol/self.krok)+1+zapas
        return range(-m, m+1)


def pole_wzoru(podeszwa, p, rodzaj, gruby, spod, x0):
    """Zasięg wzoru wynika z obrysu podeszwy: mniej narzędzi tnących to krótsze liczenie."""
    obrys, guma = podeszwa.BoundBox, p['TPU']
    krok = max(p.get('BieznikPodzialka') or PODZIALKI.get(rodzaj, 6. if gruby else 2.), 1.5)
    # Agresywne wzory tną do granicy 40 % gumy: głęboki rowek wgryza się w miękkie podłoże i sam się czyści.
    if rodzaj.startswith(('Agresywny', 'Szczotka', 'Kolce')):
        domyslna = .4*guma
    else:
        domyslna = min(1.6, guma/3) if gruby else min(.55 if rodzaj == ROWKI else 1., guma/4)
    # W agresywnym rowek jest prawie tak szeroki jak klocek: błoto i trawa mają którędy wyjść.
    b = .24*krok if rodzaj.startswith('Agresywny') else min(.8 if gruby else .3 if rodzaj == ROWKI else .6, .3*krok)
    return Pole(podeszwa, x0, spod-guma, max(abs(obrys.XMin-x0), abs(obrys.XMax-x0))+1, max(abs(obrys.YMin), abs(obrys.YMax))+1,
                krok, min(p.get('BieznikGlebokosc') or domyslna, .4*guma), b)


# ---------------------------------------------------------------- wzory

def rowki_poprzeczne(q):
    return [Part.Compound([pudlo(q.x0+i*q.krok-q.b, -q.pol, q.z0-.1, 2*q.b, 2*q.pol, .1+q.glebokosc) for i in q.wzdluz()])]


def rowki_bez_mostkow(q, kat):
    """Rowki z daszkiem zamiast poziomego stropu; wypust i powierzchnia styku zostają bez zmian."""
    h = min(q.glebokosc, q.b/math.tan(math.radians(kat)))
    return [Part.Compound([rowek_v(q.x0+i*q.krok, q.b, q.z0, h, q.pol) for i in q.wzdluz()])]


def rowek_v(x, b, z0, h, pol):
    return graniastoslup([V(x-b, -pol, z0-.1), V(x+b, -pol, z0-.1), V(x+b, -pol, z0), V(x, -pol, z0+h), V(x-b, -pol, z0)], V(0, 2*pol, 0))


def kostka_terenowa(q):
    wzdluzne = [pudlo(q.x0-q.zasieg-q.krok, j*q.krok-q.b, q.z0-.1, 2*(q.zasieg+q.krok), 2*q.b, .1+q.glebokosc) for j in q.w_poprzek()]
    return [rowki_poprzeczne(q)[0].fuse(Part.Compound(wzdluzne))]


def klocki(q):
    """Klocki w co drugim rzędzie przesunięte o pół podziałki, jak w oponie terenowej: zawsze któryś zaczepia krawędzią."""
    # Odcinki wzdłużne kończą się w środku rowków poprzecznych, więc nie stykają się ze sobą.
    odcinki = [pudlo(q.x0+i*q.krok+q.b/2, (j+(.5 if i % 2 else 0))*q.krok-q.b, q.z0-.1, q.krok-q.b, 2*q.b, .1+q.glebokosc)
               for i in q.wzdluz(1) for j in q.w_poprzek(1)]
    return rowki_poprzeczne(q)+[Part.Compound(odcinki)]


def jodelka(q):
    """Dwa ramiona pod 35° spotykają się na osi stopki, jak w podeszwie buta."""
    dl = q.pol/math.cos(math.radians(35))+2
    ramiona = [obrocony(pudlo(-q.b, y, q.z0-.1, 2*q.b, dl, .1+q.glebokosc), kat) for y, kat in ((0, 35), (-dl, -35))]
    # Ramiona jednej jodełki stykają się tylko ze sobą, więc scala się parę, a nie wszystkie naraz.
    para = ramiona[0].fuse(ramiona[1])
    n = q.wzdluz().stop-1
    return [Part.Compound([para.translated(V(q.x0+i*q.krok, 0, 0)) for i in range(-n, n+int(q.pol*.7/q.krok)+2)])]


def wypustki(q):
    """Zostają okrągłe słupki ułożone w szachownicę, a reszta spodu cofa się o głębokość bieżnika."""
    slupki = [walec(.32*q.krok, q.glebokosc+.2, q.x0+i*q.krok+(q.krok/2 if j % 2 else 0), j*q.krok*.87, q.z0-.15)
              for i in q.wzdluz(1) for j in q.w_poprzek(1)]
    warstwa = pudlo(q.x0-q.zasieg-q.krok, -q.pol-q.krok, q.z0-.1, 2*(q.zasieg+q.krok), 2*(q.pol+q.krok), .1+q.glebokosc)
    return [warstwa.cut(Part.Compound(slupki))]


def romby_chwytu(q):
    """Krzyżujące się rowki V pod ±45°: zostają ostre romby jak w molecie, które wciskają się w nierówności podłoża."""
    zasieg = math.hypot(q.zasieg, q.pol)
    b = min(.5*q.krok-.2, q.glebokosc)             # rowek V pod 45°: tyle samo w bok, co w głąb
    ile = int(1.05*zasieg/q.krok)+1
    wiazka = Part.Compound([rowek_v(i*q.krok, b, q.z0, b, 1.05*zasieg) for i in range(-ile, ile+1)])
    return [obrocony(wiazka, kat).translated(V(q.x0, 0, 0)) for kat in (45, -45)]


def kolce(q):
    """Dwie wiązki rowków w kształcie V, wzdłuż i w poprzek: między nimi zostają tępo zakończone ostrosłupy."""
    b = q.krok/2-.45                               # czubek kolca ma 0,9 mm, czyli dwie ścieżki dyszy
    poszerzenie = 1+.1/q.glebokosc                 # 0,1 mm poniżej spodu gumy, z zachowaniem nachylenia ścian

    def rowek(dl):
        return graniastoslup([V(-b*poszerzenie, -dl, q.z0-.1), V(b*poszerzenie, -dl, q.z0-.1), V(0, -dl, q.z0+q.glebokosc)], V(0, 2*dl, 0))
    w_poprzek, wzdluz = rowek(q.pol+q.krok), obrocony(rowek(q.zasieg+q.krok), 90)
    return [Part.Compound([w_poprzek.translated(V(q.x0+(i+.5)*q.krok, 0, 0)) for i in q.wzdluz(1)]),
            Part.Compound([wzdluz.translated(V(q.x0, (j+.5)*q.krok, 0)) for j in q.w_poprzek(1)])]


def czasze_przyssawek(q):
    """Płytkie czasze w gładkim spodzie. Dociśnięta guma wypycha z nich powietrze i trzyma się gładkiego stołu."""
    d = .78*q.krok                                 # średnica czaszy; między czaszami zostaje gładka krawędź uszczelniająca
    r = (d*d/4+q.glebokosc**2)/(2*q.glebokosc)
    rzedy = int(q.pol/(.87*q.krok))+2
    return [Part.Compound([Part.makeSphere(r, V(q.x0+i*q.krok+(q.krok/2 if j % 2 else 0), j*.87*q.krok, q.z0-r+q.glebokosc))
                           for i in q.wzdluz(1) for j in range(-rzedy, rzedy+1)])]


def szczotka(q):
    """Kołki na współśrodkowych okręgach, jak w silikonowej myjce.

    Kołek ma co najmniej 1,2 mm średnicy, czyli trzy ścieżki dyszy 0,4 mm; cieńszy drukarka FDM zrobi jako
    nitkę albo pominie. Wysokość do dwóch średnic, bo wyższy kołek z TPU kładzie się przy druku i przy użyciu.
    Podeszwa drukuje się spodem na stole, więc kołki rosną od stołu, a płyta nad nimi przerzuca mostki
    o długości odstępu między kołkami.
    """
    obrys, krok = q.podeszwa.BoundBox, max(q.krok, 2.4)
    d = max(1.2, .5*krok)
    wys = min(q.glebokosc, 2*d)
    # Kołek przecięty brzegiem podeszwy zostawiłby skrawek węższy niż ścieżka dyszy, więc zostają tylko całe.
    kolki = [walec(d/2, wys+.2, x, y, q.z0-.15) for x, y in srodki_kolkow(obrys, krok) if _miesci_sie(q.podeszwa, x, y, d/2+.4, q.z0+.05)]
    warstwa = pudlo(obrys.XMin-1, obrys.YMin-1, q.z0-.1, obrys.XLength+2, obrys.YLength+2, .1+wys)
    return [warstwa.cut(Part.Compound(kolki))]


def srodki_kolkow(obrys, krok):
    sx, sy = (obrys.XMin+obrys.XMax)/2, (obrys.YMin+obrys.YMax)/2
    srodki = [(sx, sy)]
    for k in range(1, int((math.hypot(obrys.XLength, obrys.YLength)/2+krok)/krok)+1):
        ile = max(6, round(2*math.pi*k))
        # Co drugi okrąg obrócony o pół kroku, żeby kołki nie układały się w promieniste rzędy.
        a0 = math.pi/ile if k % 2 else 0.
        srodki += [(sx+k*krok*math.cos(a0+2*math.pi*i/ile), sy+k*krok*math.sin(a0+2*math.pi*i/ile)) for i in range(ile)]
    return srodki


def _miesci_sie(podeszwa, x, y, r, z):
    return all(podeszwa.isInside(V(x+r*math.cos(a), y+r*math.sin(a), z), 1e-4, True) for a in (i*math.pi/4 for i in range(8)))


WZORY = {ROWKI: rowki_poprzeczne, 'Wypustki': wypustki, 'Jodełka': jodelka, 'Kostka terenowa': kostka_terenowa, 'Maksymalny chwyt – romby': romby_chwytu,
         'Przyssawki': czasze_przyssawek, 'Agresywny – głęboka jodełka': jodelka, 'Agresywny – klocki': klocki, 'Szczotka – kołki w okręgach': szczotka, 'Kolce': kolce}


def bieznik(s, p, w, typ, spod, x0):
    """Podeszwa z wyciętym wzorem."""
    rodzaj = p.get('_bieznik', ROWKI)
    if rodzaj == 'Gładki':
        return s
    # Taktyczna ma grube klocki jak gąsienica; zwykła drobny bieżnik, żeby cienka guma się nie rozdarła.
    q = pole_wzoru(s, p, rodzaj, w.taktyczna or rodzaj == 'Kostka terenowa', spod, x0)
    bez_mostkow = rodzaj == ROWKI and p.get('_tryb') == TRYBY[2] and typ == 'Płaska'
    for narzedzie in rowki_bez_mostkow(q, p['KatNawisu']) if bez_mostkow else WZORY[rodzaj](q):
        s = s.cut(narzedzie)
    return s
