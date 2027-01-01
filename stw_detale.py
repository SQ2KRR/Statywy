# SPDX-License-Identifier: MIT
"""Kolorowe detale statywu: pierścień na krawędzi podstawy i wstawki w nogach. Jednostki: mm.

Każdy detal jest osobną częścią w jednym kolorze i siedzi w gnieździe, które nie wymaga podpór ani w części, ani w detalu.
Zawiasy, składanie i wysokość statywu zostają bez zmian.
"""
import math

from stw_bryly import V, OS_X, bryla, obrotowa, walec, warstwy
from stw_kratownica import kregi, szprychy
from stw_pokretla import karby
from statywy_wymiary import GWINT_DZ, KONSTRUKCJE, PLASKIE, PROFILE, PRZEBIEGI
from stw_jezyk import T

SZER_PIERSCIENIA, WYSTAJE_PIERSCIEN, LUZ = 2.2, .7, .12
GLEBOKOSC_WSTAWKI, WYSTAJE_GRZBIET = 1.3, 1.1


def wysokosc_pierscienia(p):
    return min(3.2, p['Plyta']-1.4)


def stopien_na_pierscien(p, w):
    """Narzędzie do krawędzi płyty. Dno pod 45° drukuje się bez podpór, bo podstawa leży na stole płytą w dół."""
    t, r = p['Plyta'], w.R-SZER_PIERSCIENIA
    dno, daleko = t-wysokosc_pierscienia(p)+SZER_PIERSCIENIA, w.r_obrysu+2
    return obrotowa([(r, t+1), (r, dno), (daleko, dno-(daleko-r)), (daleko, t+1)])


def ozdoba_podstawy(p, w, styl):
    """Narzędzie do wierzchu płyty między gniazdem gwintu a krawędzią (albo pierścieniem); None, gdy płyta zostaje gładka."""
    r0, r1 = GWINT_DZ/2+p['Kompensacja']+3., w.R-SZER_PIERSCIENIA-1.8
    glebokosc = min(1.4, .3*p['Plyta'])
    if styl == 'Szprychy':
        wzor = szprychy(r0, r1, glebokosc=glebokosc) or kregi([(r0+r1)/2-.5])
    elif styl == 'Kręgi' and r1-r0 > 6:
        wzor = kregi([r0+.2*(r1-r0), r0+.78*(r1-r0)], glebokosc=min(.8, glebokosc))
    else:
        return None
    return wzor.translated(V(0, 0, p['Plyta']))


def pierscien_podstawy(p, w):
    """Karbowany pierścień, za który łatwo złapać statyw przy wkręcaniu anteny. Druk: wierzchem na stole."""
    t, r0, r1 = p['Plyta']-.05, w.R-SZER_PIERSCIENIA+LUZ, w.R+WYSTAJE_PIERSCIEN
    dno = p['Plyta']-wysokosc_pierscienia(p)+SZER_PIERSCIENIA+LUZ
    dol = dno-(r1-.6-r0)
    s = obrotowa([(r0, t), (r0, dno), (r1-.6, dol), (r1, dol+.6), (r1, t-.6), (r1-.6, t)])
    ile = 6*max(6, round(w.R*2*math.pi/4.2/6))
    return bryla(s.cut(karby(r1, t+20, ile, .6).translated(V(0, 0, -5))), T('pierścień podstawy'))


def obrys_wstawki(p, w, o):
    """Wydłużony sześciokąt na środku nogi, w układzie (x, y), albo None, gdy noga jest za krótka, za cienka lub ma inny przekrój."""
    if o['ProfilNogi'] != PROFILE[0] or o['PrzebiegNogi'] != PRZEBIEGI[0] or o['BudowaNogi'] in KONSTRUKCJE[2:]:
        return None
    x0, x1 = max(w.xg, w.x0)+2 if o['Wzor'] in PLASKIE else w.x0+2, min(w.xd, w.x1)-2 if o['Wzor'] in PLASKIE else w.x1-2
    pol = min(6., .16*w.y if o['Wzor'] in PLASKIE else .24*w.y)
    if x1-x0 < 12 or pol < 2.5:
        return None
    return [(x0, 0), (x0+pol, -pol), (x1-pol, -pol), (x1, 0), (x1-pol, pol), (x0+pol, pol)]


def _wierzch(w, y):
    """Wysokość powierzchni nogi w odległości y od jej osi."""
    return math.sqrt(w.R**2-y*y)-w.os


def dno_wstawki(w, obrys, o):
    pol = max(y for _, y in obrys)
    # W pancerzu środek nogi to płaska płyta, a na zwykłej nodze łuk, więc liczy się wysokość przy brzegu wstawki.
    return _wierzch(w, .38*w.y if o['Wzor'] in PLASKIE else pol)-GLEBOKOSC_WSTAWKI


def gniazdo_wstawki(p, w, o):
    obrys = obrys_wstawki(p, w, o)
    return warstwy(obrys, [(dno_wstawki(w, obrys, o), 0), (w.a+3, 0)])


def wstawka_nogi(p, w, o):
    """Płaska od spodu wstawka o wierzchu zgodnym z łukiem nogi; w pancerzu wystaje ponad płytę jak grzbiet. Druk: spodem na stole."""
    obrys = obrys_wstawki(p, w, o)
    z0 = dno_wstawki(w, obrys, o)+.05
    if o['Wzor'] in PLASKIE:
        gora = z0+GLEBOKOSC_WSTAWKI+WYSTAJE_GRZBIET
        s = warstwy(obrys, [(z0, -LUZ), (gora-.8, -LUZ), (gora, -LUZ-.8)])
    else:
        s = warstwy(obrys, [(z0, -LUZ), (w.a+3, -LUZ)])
    return bryla(s.common(walec(w.R-.05, w.l+4*w.a, -2*w.a, 0, -w.os, OS_X)), T('wstawka nogi'))


def koliduje_ze_wstawka(obrys, x, y, zapas):
    """Czy ząb moletu o promieniu `zapas` w punkcie (x, y) zachodziłby na gniazdo wstawki."""
    x0, x1, pol = obrys[0][0], obrys[3][0], obrys[4][1]
    return x0-zapas < x < x1+zapas and abs(y) < pol+zapas
