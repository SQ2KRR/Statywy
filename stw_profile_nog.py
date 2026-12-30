# SPDX-License-Identifier: MIT
"""Przekroje i kieszenie nóg. Układ X wzdłuż nogi, Z na zewnątrz."""
import math
import FreeCAD as App
import Part
from stw_jezyk import T

V = App.Vector

from statywy_wymiary import PROFILE, KONSTRUKCJE, PRZEBIEGI


def zaokraglony_obrys(x, punkty, udzial):
    """Łuki styczne do sąsiednich boków, bez ostrych naroży przekroju."""
    wejscia, wyjscia, luki = [], [], []
    for i, (y,z) in enumerate(punkty):
        a, b, c = V(x,*punkty[i-1]), V(x,y,z), V(x,*punkty[(i+1)%len(punkty)])
        # Równe odległości od naroża dają łuk styczny do obu boków.
        d = udzial*min((a-b).Length,(c-b).Length)
        u, v = (a-b).normalize(), (c-b).normalize()
        wej, wyj = b+u*d, b+v*d
        pol = math.acos(max(-1.,min(1.,u.dot(v))))/2
        dwusieczna = (u+v).normalize()
        promien = d*math.tan(pol)
        srodek = b+dwusieczna*(d/math.cos(pol))
        srodek_luku = srodek-dwusieczna*promien
        wejscia.append(wej); wyjscia.append(wyj)
        luki.append(Part.Arc(wej,srodek_luku,wyj).toShape())
    krawedzie = []
    for i, luk in enumerate(luki):
        krawedzie.extend((luk,Part.makeLine(wyjscia[i],wejscia[(i+1)%len(luki)])))
    return Part.Wire(krawedzie)


def przekroj(x, pol, z_dol, z_gora, profil):
    if profil == PROFILE[1]:
        sr = (z_dol+z_gora)/2
        h = (z_gora-z_dol)/2
        # Łuki i krótkie odcinki zamiast okresowej powierzchni loftu:
        # OpenCASCADE bywa niestabilny w operacjach wspólnych na okresowych elipsach.
        pts = [(pol*math.cos(i*math.pi/6),sr+h*math.sin(i*math.pi/6)) for i in range(12)]
        return zaokraglony_obrys(x,pts,.45)
    if profil == PROFILE[2]:
        pts = [(-pol,z_dol),(pol,z_dol),(0,z_gora)]
        return zaokraglony_obrys(x,pts,.20)
    pts = [(-pol,z_dol),(pol,z_dol),(pol,z_gora),(-pol,z_gora)]
    return zaokraglony_obrys(x,pts,.23)


def trzon_profilowy(otoczka, w, p, o):
    """Loft ograniczony dotychczasową obwiednią (miejsce na zawiasy i składanie)."""
    profil = o['ProfilNogi']
    if profil == PROFILE[0] and o['PrzebiegNogi'] == PRZEBIEGI[0]:
        return otoczka
    wys = w.a-w.z_plecow
    heavy = o['BudowaNogi'] == KONSTRUKCJE[1]
    # Proporcje przekroju, nie wymiar śruby. Szerokość nadal ogranicza użytkownik.
    wsp = {PROFILE[0]: 10., PROFILE[1]: .72, PROFILE[2]: .90, PROFILE[3]: .75}[profil]
    pol = min(w.y, wys*wsp*(1.22 if heavy else 1.))
    z_dol = w.z_plecow-.22*wys  # płaskie cięcie spodu daje powierzchnię styku ze stołem
    z_gora = w.a + (.06*wys if profil == PROFILE[2] else 0.)
    zwezenie = p['ZwezenieNogi']/100 if o['PrzebiegNogi'] == PRZEBIEGI[1] else 0.
    # Gładki trzon jest połączony z pełnymi końcami przy zawiasach. Zachowujemy
    # oryginalną strefę oporu i pełną szerokość języków.
    x0,x1 = w.x0,w.x1
    odcinek = x1-x0
    if odcinek <= 2:
        return otoczka
    pol0 = max(min(w.g['jezyk']/2, w.y),pol)
    pol1 = max(min(w.d['jezyk']/2, w.y),pol*(1-zwezenie))
    # Loft zawiera wszystkie języki w przejściu, ale nie poszerza starej obwiedni.
    if profil == PROFILE[0]:
        # Dla klasycznego przekroju zwężenie jest liniową zmianą szerokości,
        # powierzchnia walcowa i płaskie plecy pozostają niezmienione.
        p0,p1 = w.y, max(w.d['jezyk']/2,w.y*(1-zwezenie))
        pts = [V(x0-.1,-p0,z_dol),V(x1+.1,-p1,z_dol),
               V(x1+.1,p1,z_dol),V(x0-.1,p0,z_dol)]
        ograniczenie = Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,2*wys))
    else:
        ograniczenie = Part.makeLoft([przekroj(x0-.1,pol0,z_dol,z_gora,profil),
                                      przekroj(x1+.1,pol1,z_dol,z_gora,profil)],True,True)
    nowy = otoczka.common(ograniczenie)
    # Ostatnie 1 mm przed językiem pozostawiamy niezmienione, by nie naruszyć
    # powierzchni oporowych. Minimalne nakładanie zapewnia jedno ciało.
    for pocz, zlacze in ((x0,w.g),(x1-1.,w.d)):
        pol_konca = min(w.y, zlacze['jezyk']/2+1.5)
        strefa = Part.makeBox(1.,2*pol_konca,2*wys,V(pocz,-pol_konca,w.z_plecow-.1))
        nowy = nowy.fuse(otoczka.common(strefa))
    return nowy.removeSplitter()


def kieszenie(trzon, w, p, o):
    """Otwarte od pleców kieszenie, pozostawiające powłokę, końce i poprzeczne żebra.

    Wariant FDM ma dodatkowo dach o ustawionym kącie. Nie jest to obliczenie MES
    ani gwarancja minimalnej ścianki przy wszystkich krzywiznach.
    """
    budowa = o['BudowaNogi']
    if budowa not in KONSTRUKCJE[2:]:
        return trzon, 0, 0.
    scianka = p['SciankaNogi']*(.75 if budowa == KONSTRUKCJE[3] else 1.)
    scianka = max(1.2,scianka)
    zebro = max(scianka,p['ZebroNogi']*(.75 if budowa == KONSTRUKCJE[3] else 1.))
    wys = w.a-w.z_plecow
    margines = max(2.5, 1.5*scianka)
    x0,x1 = w.x0+margines,w.x1-margines
    dl = x1-x0
    if dl < 3. or wys < 2*scianka+1.:
        return trzon, 0, 0.
    # Przesunięte kopie obwiedni wyznaczają zachowaną ściankę boczną i grzbiet.
    # Nie erodujemy od strony pleców: to otwarte, dostępne kieszenie.
    wewn = trzon.copy()
    for kat in (0,45,90,135,180):
        t = trzon.copy()
        a = math.radians(kat)
        t.translate(V(0,-scianka*math.cos(a),-scianka*math.sin(a)))
        wewn = wewn.common(t)
        if wewn.isNull() or wewn.Volume < 1e-5:
            return trzon, 0, 0.
    # Dłuższy rozstaw w wersji lekkiej; minimum dwa pola, kiedy mieszczą się
    # sensowne kieszenie rozdzielone pełnym żebrem.
    rozstaw = p['RozstawZeber']*(1.5 if budowa == KONSTRUKCJE[3] else 1.)
    n = max(1,math.ceil((dl+zebro)/(rozstaw+zebro)))
    if dl >= 8+zebro:
        n = max(2,n)
    n = min(n,max(1,int((dl+zebro)/(3+zebro))))
    szer = (dl-(n-1)*zebro)/n
    if szer < 2.5:
        return trzon, 0, 0.
    wyciecia = []
    for i in range(n):
        x = x0+i*(szer+zebro)
        if p.get('_tryb','Klasyczna') == 'Klasyczna':
            pole = Part.makeBox(szer,2*w.y+2,2*wys,V(x,-w.y-1,w.z_plecow-.1))
        else:
            # Dach V w przekroju XZ ogranicza rozpiętość mostka między żebrami.
            z = w.z_plecow-.1
            wys_dachu = (szer/2)/math.tan(math.radians(p['KatNawisu']))
            pts = [V(x,-w.y-1,z),V(x+szer,-w.y-1,z),
                   V(x+szer/2,-w.y-1,z+wys_dachu)]
            pole = Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,2*w.y+2,0))
        c = wewn.common(pole)
        if not c.isNull() and c.Volume > .5 and c.common(Part.makeBox(szer,2*w.y+2,.2,V(x,-w.y-1,w.z_plecow-.1))).Volume > .01:
            wyciecia.append(c)
    if not wyciecia:
        return trzon,0,0.
    wynik = trzon.cut(Part.Compound(wyciecia)).removeSplitter()
    if not wynik.isValid() or len(wynik.Solids) != 1:
        raise ValueError(T('Kieszenie naruszyły ciągłość nogi. Zwiększ ściankę lub zmień profil.'))
    return wynik, len(wyciecia), trzon.Volume-wynik.Volume
