# SPDX-License-Identifier: MIT
"""Przybliżony emblemat, geometria z makra Soyuz Logo 2.0."""
import math
import FreeCAD as App
import Part
SEGMENTY = 64
TOL_OBJETOSCI = 1e-5

def wyczysc(bryla):
    return bryla.removeSplitter()

def polacz(bryly):
    wynik = bryly[0]
    for b in bryly[1:]:
        wynik = wynik.fuse(b)
    return wyczysc(wynik)

def emblemat(promien=27.5, z_logo=75., szerokosc=24., wysokosc=28.,
             ramka=.85, kreska=.8, tryb="nakladka", luz=.25):
    """Trzy rozłączne objętości i opcjonalne narzędzie kieszeni."""
    if tryb not in ("nakladka","wpuszczany"): raise ValueError("Nieznany tryb emblematu")
    r = promien
    a = r * math.sin(szerokosc / (2 * r))
    b = wysokosc / 2
    # Przesunięcie boku po jego normalnej, a nie skrócenie przekątnych o 2*w.
    norma = math.hypot(1/a, 1/b)
    skala = 1 - ramka * norma
    if skala <= 0:
        raise ValueError("Ramka jest za szeroka.")
    ai, bi = a * skala, b * skala
    zasieg = r + 8
    zakres_z = b + 4

    def pryzmat(punkty):
        # Cały profil od zewnątrz do osi. Litery nie mogą kończyć się w Y=±5.
        w = [App.Vector(float(x), -zasieg, z_logo + float(z))
             for x, z in punkty]
        w.append(w[0])
        return Part.Face(Part.makePolygon(w)).extrude(App.Vector(0, zasieg, 0))

    def romb(pola, polb):
        return pryzmat([(0, polb), (pola, 0), (0, -polb), (-pola, 0)])

    def powloka(wew, zew):
        if not 0 < wew < zew:
            raise ValueError("Nieprawidłowe promienie powłoki.")
        p = App.Vector(0, 0, z_logo-zakres_z)
        walec = Part.makeCylinder(zew, 2*zakres_z, p)
        otwor = Part.makeCylinder(wew, 2*zakres_z+2,
                                 App.Vector(0, 0, p.z-1))
        return walec.cut(otwor)

    def luk(cx, cz, rx, rz, pocz, kon):
        n = max(12, int(SEGMENTY * abs(kon-pocz)/360))
        return [(cx + rx*math.cos(math.radians(pocz+(kon-pocz)*i/n)),
                 cz + rz*math.sin(math.radians(pocz+(kon-pocz)*i/n)))
                for i in range(n+1)]

    def owal(cx, cz, rx, rz, t):
        if min(rx, rz) <= t:
            raise ValueError("Za duża grubość litery względem rozmiaru logo.")
        # Odejmowanie pryzmatów zapewnia otwory w literach O i Ю.
        zew = pryzmat(luk(cx, cz, rx, rz, 0, 360)[:-1])
        wew = pryzmat(luk(cx, cz, rx-t, rz-t, 0, 360)[:-1])
        return wyczysc(zew.cut(wew))

    def pas_luku(cx, cz, rx, rz, t, pocz, kon):
        if min(rx, rz) <= t:
            raise ValueError("Za gruba kreska małej litery.")
        return pryzmat(luk(cx, cz, rx, rz, pocz, kon) +
                       luk(cx, cz, rx-t, rz-t, kon, pocz))

    def prostokat(x1, x2, z1, z2):
        return pryzmat([(x1,z1), (x2,z1), (x2,z2), (x1,z2)])

    # Proporcje znaku na podstawie zdjęć, nie oryginalnego rysunku producenta.
    # Małe skrajne litery, wysokie owale i prawie pełnej wysokości słupek Ю.
    t = kreska
    litera_c = pas_luku(-0.74*ai, 0, 0.13*ai, 0.18*bi, t, 42, 318)
    litera_o = owal(-0.34*ai, 0, 0.20*ai, 0.53*bi, t)
    rx, rz, cx = 0.20*ai, 0.53*bi, 0.34*ai
    pierscien = owal(cx, 0, rx, rz, t)
    slupek = prostokat(-t/2, t/2, -0.83*bi, 0.83*bi)
    lacznik = prostokat(0, cx-rx+t*0.6, -t/2, t/2)
    litera_ju = polacz([slupek, lacznik, pierscien])

    # Dwa zaokrąglone brzuszki З, połączone w środku.
    cx_z = 0.69*ai
    rz_z = 0.12*bi
    rx_z = 0.15*ai
    # Łuki mają wspólną strefę wokół środka. Łącznik nie może być styczny.
    gorny = pas_luku(cx_z, rz_z-t/2, rx_z, rz_z, t, -90, 90)
    dolny = pas_luku(cx_z, -rz_z+t/2, rx_z, rz_z, t, -90, 90)
    lacznik_z = prostokat(cx_z-0.18*t, cx_z+0.32*t, -0.55*t, 0.55*t)
    litera_z = polacz([gorny, dolny, lacznik_z])
    litery = [litera_c, litera_o, litera_ju, litera_z]
    wew = romb(ai, bi)
    zew = romb(a, b)
    for nazwa, litera in zip(("С", "О", "Ю", "З"), litery):
        if not litera.isValid(): raise ValueError("Niepoprawna litera: " + nazwa)
        if len(litera.Solids) != 1:
            raise RuntimeError("Litera jest rozłączona: " + nazwa)
        if litera.cut(wew).Volume > TOL_OBJETOSCI:
            raise RuntimeError("Litera wychodzi poza wnętrze ramki: " + nazwa)
    kieszen = None
    if tryb == "wpuszczany":
        spod, lico = r-1.10, r
        k = 1 + luz*norma
        kieszen = romb(a*k,b*k).common(powloka(r-1.20,r+1))
    else:
        spod, lico = r+.05,r+1.25
    zlota = wyczysc(zew.cut(wew).common(powloka(spod,lico+.6)))
    tlo = wyczysc(wew.common(powloka(spod,lico)))
    pl = powloka(lico,lico+.85)
    tekst = Part.Compound([wyczysc(l.common(pl)) for l in litery])
    return zlota,tlo,tekst,kieszen
