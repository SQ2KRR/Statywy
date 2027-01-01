# SPDX-License-Identifier: MIT
"""Przekroje i kieszenie nóg. Układ X wzdłuż nogi, Z na zewnątrz."""
import math

import Part

from stw_bryly import V, graniastoslup, pudlo
from stw_jezyk import T
from statywy_wymiary import KONSTRUKCJE, PROFILE, PRZEBIEGI

# Połowa szerokości przekroju względem jego wysokości; szerokość i tak ogranicza użytkownik.
PROPORCJE = {PROFILE[1]: .72, PROFILE[2]: .90, PROFILE[3]: .75}


# ---------------------------------------------------------------- przekrój

def zaokraglony_obrys(x, punkty, udzial):
    """Wielokąt z narożami zamienionymi na łuki styczne do obu boków."""
    wejscia, wyjscia, luki = [], [], []
    for i, (y, z) in enumerate(punkty):
        a, b, c = V(x, *punkty[i-1]), V(x, y, z), V(x, *punkty[(i+1) % len(punkty)])
        # Równe odległości od naroża dają łuk styczny do obu boków.
        d = udzial*min((a-b).Length, (c-b).Length)
        u, v = (a-b).normalize(), (c-b).normalize()
        pol = math.acos(max(-1., min(1., u.dot(v))))/2
        dwusieczna = (u+v).normalize()
        srodek_luku = b+dwusieczna*(d/math.cos(pol)-d*math.tan(pol))
        wejscia.append(b+u*d)
        wyjscia.append(b+v*d)
        luki.append(Part.Arc(wejscia[-1], srodek_luku, wyjscia[-1]).toShape())
    krawedzie = []
    for i, luk in enumerate(luki):
        krawedzie += [luk, Part.makeLine(wyjscia[i], wejscia[(i+1) % len(luki)])]
    return Part.Wire(krawedzie)


def przekroj(x, pol, z_dol, z_gora, profil):
    if profil == PROFILE[1]:
        srodek, h = (z_dol+z_gora)/2, (z_gora-z_dol)/2
        # Łuki i krótkie odcinki zamiast elipsy: OpenCASCADE bywa niestabilny przy cięciu powierzchni okresowych.
        return zaokraglony_obrys(x, [(pol*math.cos(i*math.pi/6), srodek+h*math.sin(i*math.pi/6)) for i in range(12)], .45)
    if profil == PROFILE[2]:
        return zaokraglony_obrys(x, [(-pol, z_dol), (pol, z_dol), (0, z_gora)], .20)
    return zaokraglony_obrys(x, [(-pol, z_dol), (pol, z_dol), (pol, z_gora), (-pol, z_gora)], .23)


def ograniczenie_przekroju(w, p, o):
    """Bryła, która z obwiedni nogi zostawia wybrany przekrój; przy końcach szeroka na całe języki zawiasów."""
    profil, wys = o['ProfilNogi'], w.a-w.z_plecow
    zwezenie = p['ZwezenieNogi']/100 if o['PrzebiegNogi'] == PRZEBIEGI[1] else 0.
    x0, x1, z_dol = w.x0-.1, w.x1+.1, w.z_plecow-.22*wys     # cięcie poniżej pleców, więc noga dalej leży na stole płasko
    if profil == PROFILE[0]:
        # Klasyczny przekrój tylko się zwęża; powierzchnia walcowa i plecy zostają.
        b = max(w.d['jezyk']/2, w.y*(1-zwezenie))
        return graniastoslup([V(x0, -w.y, z_dol), V(x1, -b, z_dol), V(x1, b, z_dol), V(x0, w.y, z_dol)], V(0, 0, 2*wys))
    pol = min(w.y, wys*PROPORCJE[profil]*(1.22 if o['BudowaNogi'] == KONSTRUKCJE[1] else 1.))
    z_gora = w.a+(.06*wys if profil == PROFILE[2] else 0.)
    konce = ((x0, max(min(w.g['jezyk']/2, w.y), pol)), (x1, max(min(w.d['jezyk']/2, w.y), pol*(1-zwezenie))))
    return Part.makeLoft([przekroj(x, b, z_dol, z_gora, profil) for x, b in konce], True, True)


def trzon_profilowy(otoczka, w, p, o):
    """Noga o wybranym przekroju, zawsze w dotychczasowej obwiedni, bo od niej zależą zawiasy i składanie."""
    klasyczna = o['ProfilNogi'] == PROFILE[0] and o['PrzebiegNogi'] == PRZEBIEGI[0]
    if klasyczna or w.x1-w.x0 <= 2:
        return otoczka
    trzon = otoczka.common(ograniczenie_przekroju(w, p, o))
    # Ostatni milimetr przy językach zostaje bez zmian: to powierzchnie oporowe, a nakładka łączy wszystko w jedną bryłę.
    for pocz, zlacze in ((w.x0, w.g), (w.x1-1., w.d)):
        pol = min(w.y, zlacze['jezyk']/2+1.5)
        trzon = trzon.fuse(otoczka.common(pudlo(pocz, -pol, w.z_plecow-.1, 1., 2*pol, 2*(w.a-w.z_plecow))))
    return trzon.removeSplitter()


# ---------------------------------------------------------------- kieszenie

def wymiary_scianek(p, budowa):
    """(ścianka, żebro); lekka budowa ma trzy czwarte ustawionych grubości, ale nie mniej niż trzy ścieżki dyszy."""
    wsp = .75 if budowa == KONSTRUKCJE[3] else 1.
    scianka = max(1.2, p['SciankaNogi']*wsp)
    return scianka, max(scianka, p['ZebroNogi']*wsp)


def pola_kieszeni(w, p, budowa):
    """[(początek, długość)] kieszeni wzdłuż nogi; puste, gdy nie ma na nie miejsca."""
    scianka, zebro = wymiary_scianek(p, budowa)
    margines = max(2.5, 1.5*scianka)
    dl = w.x1-w.x0-2*margines
    if dl < 3. or w.a-w.z_plecow < 2*scianka+1.:
        return []
    rozstaw = p['RozstawZeber']*(1.5 if budowa == KONSTRUKCJE[3] else 1.)
    # Dwa pola dopiero wtedy, gdy rozdzielone pełnym żebrem mają jeszcze sensowną długość.
    n = max(2 if dl >= 8+zebro else 1, math.ceil((dl+zebro)/(rozstaw+zebro)))
    n = min(n, max(1, int((dl+zebro)/(3+zebro))))
    szer = (dl-(n-1)*zebro)/n
    return [(w.x0+margines+i*(szer+zebro), szer) for i in range(n)] if szer >= 2.5 else []


def wnetrze_powloki(trzon, scianka):
    """Część wspólna kopii nogi przesuniętych do środka; None, gdy nic nie zostaje. Od pleców ścianki nie ma, bo tam kieszenie są otwarte."""
    wnetrze = trzon.copy()
    for kat in (0, 45, 90, 135, 180):
        a = math.radians(kat)
        wnetrze = wnetrze.common(trzon.translated(V(0, -scianka*math.cos(a), -scianka*math.sin(a))))
        if wnetrze.isNull() or wnetrze.Volume < 1e-5:
            return None
    return wnetrze


def ksztalt_pola(x, szer, w, p):
    """Prostopadłościan, a w trybach FDM klin z dachem, który skraca mostek między żebrami."""
    y, z = -w.y-1, w.z_plecow-.1
    if p.get('_tryb', 'Klasyczna') == 'Klasyczna':
        return pudlo(x, y, z, szer, -2*y, 2*(w.a-w.z_plecow))
    dach = szer/2/math.tan(math.radians(p['KatNawisu']))
    return graniastoslup([V(x, y, z), V(x+szer, y, z), V(x+szer/2, y, z+dach)], V(0, -2*y, 0))


def otwarta(kieszen, w):
    """Kieszeń, która nie dochodzi do pleców, byłaby zamkniętą pustką, więc takiej nie wycinamy."""
    if kieszen.isNull() or kieszen.Volume <= .5:
        return False
    b = kieszen.BoundBox
    return kieszen.common(pudlo(b.XMin-1, b.YMin-1, w.z_plecow-.1, b.XLength+2, b.YLength+2, .2)).Volume > .01


def kieszenie(trzon, w, p, o):
    """(noga, liczba kieszeni, ubytek objętości). Kieszenie są otwarte od pleców; zostają powłoka, końce i poprzeczne żebra.

    To nie jest obliczenie wytrzymałości ani gwarancja najmniejszej ścianki na krzywiznach.
    """
    budowa = o['BudowaNogi']
    pola = pola_kieszeni(w, p, budowa) if budowa in KONSTRUKCJE[2:] else []
    wnetrze = wnetrze_powloki(trzon, wymiary_scianek(p, budowa)[0]) if pola else None
    wyciecia = [c for c in (wnetrze.common(ksztalt_pola(x, szer, w, p)) for x, szer in pola) if otwarta(c, w)] if wnetrze else []
    if not wyciecia:
        return trzon, 0, 0.
    wynik = trzon.cut(Part.Compound(wyciecia)).removeSplitter()
    if not wynik.isValid() or len(wynik.Solids) != 1:
        raise ValueError(T('Kieszenie naruszyły ciągłość nogi. Zwiększ ściankę lub zmień profil.'))
    return wynik, len(wyciecia), trzon.Volume-wynik.Volume
