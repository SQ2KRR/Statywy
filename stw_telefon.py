# SPDX-License-Identifier: MIT
"""Uchwyt telefonu na przegub: szczęka na śrubie albo dwie szczęki z przekładnią zębatą i gumką. Jednostki: mm.

Układ własny pleców: X kierunek zacisku, Z grubość. `ustaw_plecy` przenosi go na element, w którym łapa zaczyna się w osi przegubu.
"""
import math

import Part

from stw_bryly import V, OS_X, OS_Y, bryla, graniastoslup, obrocony, obrotowa, prostokat, pudlo, szesciokat, walec, warstwy
from stw_produkcja import Czesc
from stw_przegub import OTWOR_M5, otwor, wejscie, zlacze
from stw_ramie import KLUCZ_M5, LEB_M5
from stw_system_wymiary import AKCENT, BUDOWY_SYS, GUMA, KORPUS, MECHANIZMY_TEL, RUCHOME, USTAWIENIA_TEL, WSTAWKI, ze_wstawkami
from stw_jezyk import T

SZER_PLECOW, GR_PLECOW = 40., 6.
SZYJKA_LAPY, R_LAPY, GR_LAPY = 6., 12., 9.
# Przekładnia uchwytu: koło 12 zębów o module 1,25 mm (średnica podziałowa 15 mm) i dwie listwy zębate.
MODUL, ZEBY_KOLA, KAT_ZARYSU, LUZ_ZEBOW = 1.25, 12, math.radians(20), .12
R_KOLA = MODUL*ZEBY_KOLA/2
WYS_KANALU, GR_POKRYWY, SCIANA_KANALU = 6., 5.5, 16.3     # kanał listew, pokrywa pod telefonem, wewnętrzna ściana kanału
NAKLADKA = 1.2                                            # grubość miękkiej nakładki w klinie szczęki
GLEBIEJ = NAKLADKA*math.sqrt(2)                           # o tyle nakładka odsuwa telefon od wierzchołka klina


def gr_plecow(p):
    return (GR_PLECOW, 8., 5.)[BUDOWY_SYS.index(p.get('BudowaSys', BUDOWY_SYS[0]))]


def sruba_szczeki(p):
    return 'M5×20' if gr_plecow(p) > 6 else 'M5×16'


def przekladnia(p):
    return p.get('MechanizmTelSys') == MECHANIZMY_TEL[1]


def rozwarcie_klina(p):
    """Klin jest o 3 mm szerszy od telefonu, żeby dało się go wsunąć; miękkie nakładki zabierają swoją grubość."""
    return p['GruboscTelSys']+3+(2*GLEBIEJ if ze_wstawkami(p) else 0)


def odstep_klinow(p):
    """Odległość wierzchołków klinów: krawędź telefonu opiera się o ściany klina pół grubości przed jego wierzchołkiem."""
    return p['SzerokoscTelSys']+p['GruboscTelSys']+(2*GLEBIEJ if ze_wstawkami(p) else 0)


# ---------------------------------------------------------------- szczęka na śrubie

def wymiary_uchwytu(p):
    m = rozwarcie_klina(p)          # rozwarcie klina u wylotu
    lj = m/2+4                      # długość szczęki w kierunku zacisku
    xa = lj-m/2                     # wierzchołek klina stałej szczęki
    wa = odstep_klinow(p)
    xs0, xs1 = xa+wa-12+11-OTWOR_M5, xa+wa+6+11+OTWOR_M5    # szczelina na śrubę szczęki
    return dict(W=p['SzerokoscTelSys'], t=p['GruboscTelSys'], m=m, lj=lj, xa=xa, wa=wa, hj=m+3, xs0=xs0, xs1=xs1, lp=xs1+6, xl=xa+wa/2)


def klin(x_wierzcholka, kier, m, z0):
    """Wycięcie w kształcie V: obie ściany pod 45°, więc trzyma telefony o różnej grubości i drukuje się bez podpór."""
    return graniastoslup([V(x_wierzcholka, -SZER_PLECOW, z0+m/2), V(x_wierzcholka+kier*(m/2+.01), -SZER_PLECOW, z0-.01),
                          V(x_wierzcholka+kier*(m/2+.01), -SZER_PLECOW, z0+m+.01)], V(0, 2*SZER_PLECOW, 0))


def nakladka(x_wierzcholka, kier, m, z0):
    """Miękka wyściółka klina, w położeniu szczęki. Zastępuje przyklejaną piankę."""
    x1, zc = x_wierzcholka+kier*(m/2-.4), z0+m/2
    a, b = m/2-.4, SZER_PLECOW/2-2.5
    obrys = [(x_wierzcholka+kier*.1, zc), (x1, zc-a+.1), (x1, zc-a+GLEBIEJ), (x_wierzcholka+kier*GLEBIEJ, zc), (x1, zc+a-GLEBIEJ), (x1, zc+a-.1)]
    return bryla(graniastoslup([V(x, -b, z) for x, z in obrys], V(0, 2*b, 0)), T('nakładka szczęki'))


def blok(x0, x1, poziomy, na_koncu):
    """Klocek na szerokość pleców ze ściętymi narożami po stronie `na_koncu` (−1: x0, 1: x1); `poziomy` jak w `warstwy`.

    Odsunięcia nie dotyczą ściany od strony telefonu, bo musi zostać prosta.
    """
    b, c = SZER_PLECOW/2, 3.
    if na_koncu < 0:
        return warstwy([(x1, -b), (x1, b), (x0+c, b), (x0, b-c), (x0, -b+c), (x0+c, -b)], poziomy, {0, 2, 3, 4, 5})
    return warstwy([(x0, b), (x0, -b), (x1-c, -b), (x1, -b+c), (x1, b-c), (x1-c, b)], poziomy, {0, 2, 3, 4, 5})


def z_faza(z0, z1, faza=1.2):
    return [(z0, 0), (z1-faza, 0), (z1, -faza)]


def plecy_uchwytu(p):
    """Płyta ze stałą szczęką, szyną i szczeliną dla szczęki ruchomej."""
    w, g, b = wymiary_uchwytu(p), gr_plecow(p), SZER_PLECOW/2
    budowa = BUDOWY_SYS.index(p.get('BudowaSys', BUDOWY_SYS[0]))
    c = 3.
    obrys = [(c, -b), (w['lp']-c, -b), (w['lp'], -b+c), (w['lp'], b-c), (w['lp']-c, b), (c, b), (0, b-c), (0, -b+c)]
    s = warstwy(obrys, [(0, -.8), (.8, 0), (g, 0)]).fuse(blok(0, w['lj'], z_faza(g-1, g+w['hj']), -1))
    s = s.cut(klin(w['xa'], 1, w['m'], g+1.5))
    # Dwie szyny prowadzą szczękę prosto i nie pozwalają jej się obrócić przy dokręcaniu.
    for y in (-12, 12):
        s = s.fuse(pudlo(w['xs0']-12, y-2, g-.01, w['lp']-w['xs0']+12, 4, 2.01))
    if budowa == 1:
        # Żebra na krawędziach usztywniają płytę na zginanie; są od strony telefonu, więc spód zostaje płaski do druku.
        for y in (-b, b-3):
            s = s.fuse(pudlo(w['lj']-.01, y, g-.01, w['lp']-w['lj']-c+.01, 3, 2.51))
    szczelina = pudlo(w['xs0']+OTWOR_M5, -OTWOR_M5, -1, w['xs1']-w['xs0']-2*OTWOR_M5, 2*OTWOR_M5, g+2)
    s = s.cut(szczelina.fuse([walec(OTWOR_M5, g+2, x, 0, -1) for x in (w['xs0']+OTWOR_M5, w['xs1']-OTWOR_M5)]))
    # Śruba łapy: łeb chowa się pod telefonem.
    s = s.cut(walec(OTWOR_M5, g+2, w['xl'], 0, -1)).cut(szesciokat(KLUCZ_M5+.3, LEB_M5+1, g-LEB_M5).translated(V(w['xl'], 0, 0)))
    if budowa == 2:
        # Okrągłe okna między szczeliną a szynami; omijają gniazdo łba śruby łapy.
        okna = [walec(2.6, g+2, x, y, -1) for y in (-6.4, 6.4)
                for x in [w['lj']+6+i*9. for i in range(int((w['xs0']-18-w['lj'])/9)+1)] if abs(x-w['xl']) > 8.5]
        if okna:
            s = s.cut(Part.Compound(okna))
    return bryla(s, T('plecy uchwytu'))


def szczeka_uchwytu(p, przesuw=0.):
    """Ruchoma szczęka w układzie pleców, w położeniu dla zadanej szerokości telefonu plus `przesuw`."""
    w, g, b = wymiary_uchwytu(p), gr_plecow(p), SZER_PLECOW/2
    x0 = w['xa']+w['wa']+przesuw           # wierzchołek klina
    s = blok(x0-w['m']/2, x0-w['m']/2+w['lj'], z_faza(g, g+w['hj']), 1).fuse(blok(x0+4-.5, x0+18, z_faza(g, g+6), 1))
    s = s.cut(klin(x0, -1, w['m'], g+1.5))
    for y in (-12, 12):
        s = s.cut(pudlo(x0-w['m']/2-1, y-2.2, g-.01, w['lj']+16, 4.4, 2.3))
    if p.get('BudowaSys') == BUDOWY_SYS[1]:
        for y in (-b-1, b-3.25):
            s = s.cut(pudlo(x0-w['m']/2-1, y, g-.01, w['lj']+16, 4.25, 2.8))
    xb = x0+11
    s = s.cut(walec(OTWOR_M5, 8, xb, 0, g-1)).cut(szesciokat(KLUCZ_M5+.3, LEB_M5+1, g+6-LEB_M5).translated(V(xb, 0, 0)))
    return bryla(s, T('szczęka uchwytu'))


# ---------------------------------------------------------------- przekładnia zębata; początek układu leży w osi koła

def wymiary_przekladni(p):
    budowa = BUDOWY_SYS.index(p.get('BudowaSys', BUDOWY_SYS[0]))
    m, wa = rozwarcie_klina(p), odstep_klinow(p)
    g = (3., 4.5, 2.4)[budowa]                # płyta korpusu
    zk = g+WYS_KANALU                         # wierzch kanału
    # Korpus kończy się 1 mm przed szczęką dosuniętą do najwęższego telefonu (6 mm do środka).
    hl = wa/2-m/2-7
    return dict(W=p['SzerokoscTelSys'], t=p['GruboscTelSys'], m=m, wa=wa, g=g, zk=zk, zt=zk+GR_POKRYWY, hl=hl, hj=m+3, dod=(0., 3., 0.)[budowa], budowa=budowa,
                zr=g+.2, hr=WYS_KANALU-.4, koniec=min(12., hl-7.5))


def zarys_kola():
    """Zarys ewolwentowy koła, ząb w osi +Y. Poniżej koła zasadniczego bok zęba jest promieniowy."""
    r, rb = R_KOLA, R_KOLA*math.cos(KAT_ZARYSU)
    ra, rf = r+MODUL, r-1.25*MODUL
    inw = lambda a: math.tan(a)-a
    pol = math.pi/(2*ZEBY_KOLA)-LUZ_ZEBOW/r
    def bok(ro):
        return pol+inw(KAT_ZARYSU)-inw(math.acos(min(1., rb/ro)))
    promienie = [rf]+[rb+(ra-rb)*i/6 for i in range(7)]
    punkty = []
    for k in range(ZEBY_KOLA):
        srodek = math.pi/2+k*2*math.pi/ZEBY_KOLA
        for znak, ciag in ((-1, promienie), (1, promienie[::-1])):
            punkty += [V(ro*math.cos(srodek+znak*bok(max(ro, rb))), ro*math.sin(srodek+znak*bok(max(ro, rb))), 0) for ro in ciag]
    return punkty


def kolo_zebate(p, obrot=0.):
    w = wymiary_przekladni(p)
    s = graniastoslup(zarys_kola(), V(0, 0, w['hr'])).cut(walec(OTWOR_M5+.1, w['hr']+2, z=-1))
    s.translate(V(0, 0, w['zr']))
    return bryla(obrocony(s, obrot) if obrot else s, T('koło zębate'))


def zeby_listwy(x0, x1, z0, wys):
    """Zęby listwy po stronie +Y koła, skierowane w dół osi Y. Wrąb wypada w x = 0, naprzeciw zęba koła."""
    skok = math.pi*MODUL
    pol = skok/4-LUZ_ZEBOW
    # Wierzchołek zęba skrócony do 0,8 modułu: koło o 12 zębach ma podcięte stopy i pełny ząb listwy by o nie zawadzał.
    gl, st = .8*MODUL, 1.25*MODUL
    t = math.tan(KAT_ZARYSU)
    zab = graniastoslup([V(-pol-st*t, R_KOLA+st+.01, z0), V(-pol+gl*t, R_KOLA-gl, z0), V(pol-gl*t, R_KOLA-gl, z0), V(pol+st*t, R_KOLA+st+.01, z0)], V(0, 0, wys))
    k0, k1 = math.ceil(x0/skok-.5+.3), math.floor(x1/skok-.5-.3)
    return [zab.translated(V((k+.5)*skok, 0, 0)) for k in range(k0, k1+1)]


def pin_przekladni(p):
    # Punkt stałego ogranicznika na grzbiecie listwy, poza torem zazębienia.
    return -wymiary_przekladni(p)['hl']/2, 13.


def szczeka_zebata(p, przesuw=0.):
    """Szczęka z listwą zębatą po stronie −X; druga to ta sama część obrócona o 180°. `przesuw` > 0 rozsuwa szczęki."""
    w = wymiary_przekladni(p)
    zr, hr = w['zr'], w['hr']
    xw = -w['wa']/2                           # wierzchołek klina
    # Rowek na gumkę obiega szczękę z trzech stron w połowie wysokości korpusu; ściany pod 45° drukują się bez podpór.
    zg, c, wierzch = (zr+w['zt'])/2, 1.7, w['zt']+w['hj']
    x_zew, x_wew = xw-4-w['dod'], xw+w['m']/2
    szczeka = blok(x_zew, x_wew, [(zr, 0), (zg-c, 0), (zg, -c), (zg+c, 0), (wierzch-1.2, 0), (wierzch, -1.2)], -1)
    szczeka = szczeka.cut(klin(xw, 1, w['m'], w['zt']+1.5))
    # Listwa: przy szczęce pełna na całą szerokość kanału, w strefie koła z zębami.
    y_grzbiet, y_wierzch, y_stopa = SCIANA_KANALU-.25, R_KOLA-.8*MODUL, R_KOLA+1.25*MODUL
    x_zebow = -14.
    listwa = pudlo(x_wew-.01, y_stopa, zr, w['koniec']-x_wew+.01, y_grzbiet-y_stopa, hr)
    if x_zebow > x_wew:
        listwa = listwa.fuse(pudlo(x_wew-.01, y_wierzch, zr, x_zebow-x_wew+.01, y_stopa-y_wierzch+.01, hr))
    s = szczeka.fuse(listwa).fuse(zeby_listwy(max(x_zebow, x_wew), w['koniec'], zr, hr)).removeSplitter()
    # Otwór podłużny: zakres jednej szczęki −6…+3 mm względem nominalnego wymiaru.
    xp, yp = pin_przekladni(p)
    r = 1.8
    szczelina = pudlo(xp-6, yp-r, zr-1, 9., 2*r, hr+2).fuse(
        [walec(r, hr+2, x, yp, zr-1) for x in (xp-6, xp+3)])
    s = s.cut(szczelina)
    if przesuw:
        s.translate(V(-przesuw, 0, 0))
    return bryla(s, T('szczęka z listwą'))


def korpus_przekladni(p):
    """Płyta z kanałem na dwie listwy, środkowymi prowadnicami i obrzeżem, w które wpada pokrywa. Druk płytą na stole."""
    w = wymiary_przekladni(p)
    b, hl, g = SZER_PLECOW/2, w['hl'], w['g']
    s = warstwy(prostokat(2*hl, 2*b), [(0, -.8), (.8, 0), (g, 0)])
    for znak in (-1, 1):
        y = SCIANA_KANALU if znak > 0 else -b
        s = s.fuse(pudlo(-hl, y, g-.01, 2*hl, b-SCIANA_KANALU, WYS_KANALU+.01))
        s = s.fuse(pudlo(-hl, 18. if znak > 0 else -b, w['zk']-.01, 2*hl, 2, GR_POKRYWY+.01))
        # Prowadnice trzymają wierzchołki zębów listew przy ścianach i podpierają pokrywę.
        x0 = R_KOLA+MODUL+1
        if hl-x0 > 1:
            s = s.fuse(pudlo(x0 if znak > 0 else -hl, -(R_KOLA-.8*MODUL-.3), g-.01, hl-x0, 2*(R_KOLA-.8*MODUL-.3), WYS_KANALU+.01))
    s = s.cut(walec(OTWOR_M5, g+2, z=-1))
    if w['budowa'] == 2:
        okna = [walec(2.6, g+2, x, y, -1) for y in (-11.5, 11.5) for x in [(-hl+7)+i*9. for i in range(int((2*hl-14)/9)+1)]]
        if okna:
            s = s.cut(Part.Compound(okna))
    return bryla(s, T('korpus uchwytu'))


def pokrywa_przekladni(p):
    """Leży na ścianach kanału, nie na kole, więc dokręcona śruba nie hamuje przekładni. Łeb śruby chowa się pod telefonem."""
    w = wymiary_przekladni(p)
    s = pudlo(-w['hl'], -17.8, w['zk'], 2*w['hl'], 35.6, GR_POKRYWY)
    s = s.cut(walec(OTWOR_M5, GR_POKRYWY+2, z=w['zk']-1)).cut(szesciokat(KLUCZ_M5+.3, LEB_M5+1, w['zt']-LEB_M5-.3))
    # Dwa zagłębione wkręty M3×8 (łeb do Ø6 mm, wysokość do 2 mm).
    xp, yp = pin_przekladni(p)
    for znak in (-1, 1):
        x,y = znak*xp,znak*yp
        s = s.cut(walec(1.3, GR_POKRYWY+2, x, y, w['zk']-1))
        s = s.cut(walec(3.2, 2.3, x, y, w['zt']-2.2))
    if w['budowa'] == 2:
        okna = [walec(3.2, GR_POKRYWY+2, x, y, w['zk']-1) for y in (-10.5, 10.5) for x in [(-w['hl']+7)+i*10. for i in range(int((2*w['hl']-14)/10)+1)] if min(math.hypot(x-xp,y-yp),math.hypot(x+xp,y+yp)) > 7.5]
        if okna:
            s = s.cut(Part.Compound(okna))
    return bryla(s, T('pokrywa uchwytu'))


def nakladki(p):
    """Miękkie nakładki obu szczęk w układzie własnym uchwytu."""
    if not ze_wstawkami(p):
        return []
    if przekladnia(p):
        w = wymiary_przekladni(p)
        s = nakladka(-w['wa']/2, 1, w['m'], w['zt']+1.5)
        return [s, obrocony(s, 180)]
    w, z0 = wymiary_uchwytu(p), gr_plecow(p)+1.5
    return [nakladka(w['xa'], 1, w['m'], z0), nakladka(w['xa']+w['wa'], -1, w['m'], z0)]


def uchwyt_z_przekladnia(p):
    """Części w układzie własnym uchwytu: (nazwa, bryła, rola koloru)."""
    szczeka = szczeka_zebata(p)
    kolorowe = ze_wstawkami(p)
    return [('Korpus', korpus_przekladni(p), KORPUS), ('Pokrywa', pokrywa_przekladni(p), WSTAWKI if kolorowe else RUCHOME),
            ('Kolo', kolo_zebate(p), AKCENT if kolorowe else RUCHOME),
            ('SzczekaZebata_1', szczeka, RUCHOME), ('SzczekaZebata_2', obrocony(szczeka, 180), RUCHOME)]


# ---------------------------------------------------------------- łapa i składanie

def dlugosc_lapy(p):
    """Odległość pleców uchwytu od osi przegubu."""
    return zlacze(p).baza+SZYJKA_LAPY+GR_LAPY


def lapa_uchwytu(p):
    """Tarcza przykręcana pod plecami i dwa palce złącza. Układ elementu: palce w początku układu, tarcza w stronę +X."""
    z, f = zlacze(p), 1.2
    # Tarcza jest pierwszą warstwą wydruku, więc musi objąć cały przekrój szyjki.
    r = max(R_LAPY, math.hypot(z.pioro/2, z.r))
    tarcza = obrocony(obrotowa([(0, 0), (r-f, 0), (r, f), (r, GR_LAPY-.4), (r-.4, GR_LAPY), (0, GR_LAPY)]), 90, OS_Y).translated(V(z.baza+SZYJKA_LAPY, 0, 0))
    # Szyjka odsuwa tarczę od złącza, żeby uchwyt dał się odchylić, zanim tarcza oprze się o sąsiedni element.
    s = wejscie(p, False).fuse([pudlo(z.baza-.01, -z.pioro/2, -z.r, SZYJKA_LAPY+f+.01, z.pioro, 2*z.r), tarcza])
    # Nakrętka siedzi w kieszeni od strony pleców; śruba M5×10 wchodzi przez płytę spod telefonu.
    koniec = dlugosc_lapy(p)
    kieszen = obrocony(szesciokat(KLUCZ_M5+.3, 5.1), 90, OS_Y).translated(V(koniec-5, 0, 0))
    s = s.cut(kieszen).cut(walec(OTWOR_M5, 11, koniec-10.5, 0, 0, OS_X)).cut(otwor(p))
    return bryla(s, T('łapa uchwytu'))


def ustaw_plecy(s, p):
    """Z układu pleców na element: płyta prostopadle do osi X, środek telefonu na osi, kierunek zacisku pionowo lub poziomo."""
    t = s.translated(V(0 if przekladnia(p) else -wymiary_uchwytu(p)['xl'], 0, 0))
    t.rotate(V(), OS_Y, 90)                  # grubość płyty wzdłuż +X
    t.rotate(V(), OS_X, 180)                 # stała szczęka na dole: telefon na niej stoi
    if p['UstawienieTelSys'] == USTAWIENIA_TEL[1]:
        t.rotate(V(), OS_X, 90)
    t.translate(V(dlugosc_lapy(p), 0, 0))
    return t


def uchwyt_telefonu(p):
    if przekladnia(p):
        czesci = uchwyt_z_przekladnia(p)
    else:
        czesci = [('Plecy', plecy_uchwytu(p), KORPUS), ('Szczeka', szczeka_uchwytu(p), RUCHOME)]
    lapa = lapa_uchwytu(p)
    # Łapa: tarcza na stole, palce do góry. Plecy, korpus i szczęki leżą płasko tak, jak w swoim układzie, a nakładki na jednym ze skrzydeł.
    return ([Czesc('Lapa', p['MaterialSys'], lapa, KORPUS, druk=obrocony(lapa, 90, OS_Y))]
            + [Czesc(nazwa, p['MaterialSys'], ustaw_plecy(s, p), rola, druk=s) for nazwa, s, rola in czesci]
            + [Czesc(f'NakladkaSzczeki_{i+1}', 'TPU', ustaw_plecy(s, p), GUMA, druk=obrocony(s, (-45, 45)[i], OS_Y)) for i, s in enumerate(nakladki(p))])


def telefon(p):
    """Bryła telefonu do podglądu: leży w klinach obu szczęk."""
    if przekladnia(p):
        w = wymiary_przekladni(p)
        x0, z0 = -w['W']/2+.2, w['zt']+1.5+(w['m']-w['t'])/2
    else:
        w = wymiary_uchwytu(p)
        x0, z0 = w['xa']+(w['wa']-w['W'])/2+.2, gr_plecow(p)+1.5+(w['m']-w['t'])/2
    return ustaw_plecy(obudowa_telefonu(x0, w['W']-.4, z0, w['t']), p)


def obudowa_telefonu(x0, szer, z0, grubosc, dlugosc=150.):
    """Płytka o zaokrąglonych narożach, żeby na podglądzie było widać telefon, a nie klocek."""
    s = pudlo(x0, -dlugosc/2, z0, szer, dlugosc, grubosc)
    return s.makeFillet(min(9., szer/5), [e for e in s.Edges if abs(e.Vertexes[0].Point.z-e.Vertexes[-1].Point.z) > 1e-6])
