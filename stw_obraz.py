# SPDX-License-Identifier: MIT
"""Rysowanie brył na obrazie: gładkie cieniowanie, połysk metalu, kontury i miękki cień. Tylko numpy, bez karty graficznej.

Osobny moduł, bo tym samym kodem rysuje się podgląd w panelu i miniatury galerii: to, co widać na karcie,
wygląda tak samo po otwarciu projektu.
"""
import math

import numpy as np

from stw_kolory import METALICZNE

KAT_ZAGIECIA = math.cos(math.radians(38))     # ściany pod mniejszym kątem uważamy za jedną gładką powierzchnię
SWIATLO = np.array([-.42, .62, .66])          # z lewej, z góry i od patrzącego; układ ekranu: x w prawo, y w górę, z do patrzącego
DOSWIETLENIE = np.array([.75, .05, .66])


def jednostkowe(w):
    return w/np.maximum(1e-9, np.linalg.norm(w, axis=-1, keepdims=True))


# ---------------------------------------------------------------- siatka

def gladkie_normalne(punkty, sciany):
    """Normalna w każdym narożniku trójkąta: średnia ze ścian, które schodzą się w tym punkcie bez ostrej krawędzi."""
    plaskie = np.cross(punkty[sciany[:, 1]]-punkty[sciany[:, 0]], punkty[sciany[:, 2]]-punkty[sciany[:, 0]])
    kierunki, wierzcholki = jednostkowe(plaskie), sciany.ravel()
    # Narożniki posortowane według punktu; pary to każdy narożnik ze wszystkimi trójkątami w tym samym punkcie.
    kolejnosc = np.argsort(wierzcholki, kind='stable')
    ile = np.bincount(wierzcholki, minlength=len(punkty))
    poczatek = np.cumsum(ile)-ile
    moj = wierzcholki[kolejnosc]
    numer, pozycja = _rozwin(poczatek[moj], poczatek[moj]+ile[moj])
    narozniki, sasiedzi = kolejnosc[numer], kolejnosc[pozycja]//3
    zgodne = np.einsum('ij,ij->i', kierunki[narozniki//3], kierunki[sasiedzi]) > KAT_ZAGIECIA
    narozniki, sasiedzi = narozniki[zgodne], sasiedzi[zgodne]
    suma = np.column_stack([np.bincount(narozniki, plaskie[sasiedzi, k], sciany.size) for k in range(3)])
    return jednostkowe(suma).reshape(-1, 3, 3)


def siatka(bryly, dokladnosc=.25):
    """(trójkąty, normalne, kolory) dla listy (bryła, kolor) albo None, gdy nie ma czego rysować."""
    czesci = []
    for bryla, kolor in bryly:
        punkty, sciany = bryla.tessellate(dokladnosc)
        if not sciany:
            continue
        punkty, sciany = np.array([tuple(v) for v in punkty]), np.array(sciany)
        czesci.append((punkty[sciany], gladkie_normalne(punkty, sciany), np.tile(np.array(kolor[:3], float), (len(sciany), 1))))
    return tuple(np.concatenate(x) for x in zip(*czesci)) if czesci else None


def _rozwin(od, do):
    """Dla każdego przedziału [od, do) jego numer powtórzony tyle razy, ile ma liczb, i same te liczby."""
    ile = np.maximum(0, do-od)
    numery = np.repeat(np.arange(len(od)), ile)
    poczatki = np.repeat(np.cumsum(ile)-ile, ile)
    return numery, od[numery]+np.arange(len(numery))-poczatki


# ---------------------------------------------------------------- rzut i widoczność

def obrot_widoku(azymut, elewacja):
    """Wiersze: w prawo, w górę i do patrzącego, w układzie modelu."""
    a, b = math.radians(azymut), math.radians(elewacja)
    ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    return np.array([[-sa, ca, 0], [-sb*ca, -sb*sa, cb], [cb*ca, cb*sa, sb]])


def widoczne(xy, z, w, h):
    """Który trójkąt widać w każdym pikselu (−1: żaden) i jak blisko leży. Rzut równoległy, bufor głębokości.

    Trójkąty rozkładamy na odcinki poziome, a odcinki na piksele. Dzięki temu liczymy tylko to, co naprawdę zakryte,
    a sąsiednie trójkąty nie zostawiają szczelin ani nie dublują pikseli na wspólnej krawędzi.
    """
    numer, glebia = np.full(w*h, -1), np.full(w*h, -np.inf)
    gora = np.clip(np.ceil(xy[..., 1].min(1)-.5), 0, h).astype(int)
    dol = np.clip(np.ceil(xy[..., 1].max(1)-.5), 0, h).astype(int)
    t, y = _rozwin(gora, dol)
    od, do = _przeciecia(xy[t], y+.5)
    od, do = np.clip(np.ceil(od-.5), 0, w).astype(int), np.clip(np.ceil(do-.5), 0, w).astype(int)
    rzad, x = _rozwin(od, do)
    if not len(rzad):
        return numer.reshape(h, w), glebia.reshape(h, w)
    t, y = t[rzad], y[rzad]
    a, b, c = _plaszczyzny(xy, z)
    blisko, piksel = a[t]*(x+.5)+b[t]*(y+.5)+c[t], y*w+x
    # Przy powtórzonym indeksie zostaje ostatni zapis, więc od najdalszego do najbliższego.
    kolejnosc = np.argsort(blisko, kind='stable')
    glebia[piksel[kolejnosc]], numer[piksel[kolejnosc]] = blisko[kolejnosc], t[kolejnosc]
    return numer.reshape(h, w), glebia.reshape(h, w)


def _przeciecia(xy, y):
    """Lewy i prawy koniec trójkąta na poziomie y."""
    od, do = np.full(len(y), np.inf), np.full(len(y), -np.inf)
    for i in range(3):
        a, b = xy[:, i], xy[:, i-2]
        przecina = (a[:, 1] <= y) != (b[:, 1] <= y)
        dy = np.where(przecina, b[:, 1]-a[:, 1], 1.)
        x = a[:, 0]+(y-a[:, 1])*(b[:, 0]-a[:, 0])/dy
        od, do = np.where(przecina, np.minimum(od, x), od), np.where(przecina, np.maximum(do, x), do)
    return np.where(np.isfinite(od), od, 0), np.where(np.isfinite(do), do, 0)


def _plaszczyzny(xy, z):
    """Współczynniki głębokości z = a·x + b·y + c każdego trójkąta."""
    p, q = xy[:, 1]-xy[:, 0], xy[:, 2]-xy[:, 0]
    pole = p[:, 0]*q[:, 1]-p[:, 1]*q[:, 0]
    pole = np.where(np.abs(pole) < 1e-9, np.inf, pole)
    dp, dq = z[:, 1]-z[:, 0], z[:, 2]-z[:, 0]
    a, b = (dp*q[:, 1]-dq*p[:, 1])/pole, (dq*p[:, 0]-dp*q[:, 0])/pole
    return a, b, z[:, 0]-a*xy[:, 0, 0]-b*xy[:, 0, 1]


def _barycentryczne(xy, x, y):
    """Udział pierwszego i drugiego narożnika trójkąta w punkcie (x, y)."""
    x0, y0, x1, y1, x2, y2 = (xy[:, i, k] for i in range(3) for k in range(2))
    pole = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
    pole = np.where(np.abs(pole) < 1e-9, np.inf, pole)
    return ((y1-y2)*(x-x2)+(x2-x1)*(y-y2))/pole, ((y2-y0)*(x-x2)+(x0-x2)*(y-y2))/pole


# ---------------------------------------------------------------- światło

def _metal(kolory):
    return np.any([(np.abs(kolory-np.array(m)) < .01).all(-1) for m in METALICZNE], axis=0)


def oswietlenie(n, kolory):
    """Kolor punktów o normalnych `n`: plastik matowy z lekkim połyskiem, metal z odbiciem jasnego nieba i ciemnej ziemi."""
    swiatlo, drugie = jednostkowe(SWIATLO), jednostkowe(DOSWIETLENIE)
    polowa = jednostkowe(swiatlo+np.array([0, 0, 1.]))
    rozproszone = .34+.10*n[..., 1]+.62*np.clip(n@swiatlo, 0, 1)+.20*np.clip(n@drugie, 0, 1)
    blysk = np.clip(n@polowa, 0, 1)
    # Jaśniejsza krawędź sylwetki, żeby czarne części nie znikały na ciemnym tle.
    krawedz = .10*(1-np.clip(n[..., 2], 0, 1))**3
    plastik = kolory*rozproszone[..., None]+(.22*blysk**42+.05*blysk**8+krawedz)[..., None]
    # Kierunek odbicia patrzenia: im bardziej w górę, tym jaśniejsze „okno” nad modelem.
    odbicie = 2*n[..., 2]*n[..., 1]
    otoczenie = .42-.20*_przejscie(-odbicie, .55, .95)+.28*_przejscie(odbicie, -.4, .6)+.22*_przejscie(odbicie, .35, .55)*_przejscie(-odbicie, -.95, -.75)
    metal = kolory*(otoczenie+.32*np.clip(n@swiatlo, 0, 1))[..., None]+(kolory*.5+.4)*(blysk**34)[..., None]*.45
    return np.where(_metal(kolory)[..., None], metal, plastik)


def _przejscie(x, od, do):
    t = np.clip((x-od)/(do-od), 0, 1)
    return t*t*(3-2*t)


def rozmyj(obraz, r):
    """Trzykrotna średnia w kwadracie: prawie rozmycie Gaussa, a koszt nie zależy od promienia."""
    for _ in range(3):
        for os in (0, 1):
            dopelnienie = [(0, 0)]*2
            dopelnienie[os] = (r+1, r)
            suma = np.cumsum(np.pad(obraz, dopelnienie, mode='edge'), axis=os)
            n = obraz.shape[os]
            obraz = (np.take(suma, np.arange(2*r+1, 2*r+1+n), os)-np.take(suma, np.arange(n), os))/(2*r+1)
    return obraz


def _zaglebienia(glebia, maska, r):
    """Miejsca leżące głębiej niż okolica dostają mniej światła; daje to cień w szczelinach i pod częściami."""
    waga = rozmyj(maska.astype(float), r)
    okolica = rozmyj(np.where(maska, glebia, 0), r)/np.maximum(waga, 1e-6)
    return np.clip(okolica-np.where(maska, glebia, 0), 0, None)


def _kontury(n, glebia, maska, piksel):
    """0…1: krawędzie, na których skręca powierzchnia albo skacze odległość."""
    linia = np.zeros(maska.shape)
    for os in (0, 1):
        a, b = [slice(None)]*2, [slice(None)]*2
        a[os], b[os] = slice(None, -1), slice(1, None)
        a, b = tuple(a), tuple(b)
        oba = maska[a] & maska[b]
        skret = 1-np.einsum('ijk,ijk->ij', n[a], n[b])
        with np.errstate(invalid='ignore'):
            skok = np.where(oba, glebia[a]-glebia[b], 0)
        # Przy pochyłej ścianie sąsiednie piksele też leżą na różnej głębokości, więc próg rośnie z pochyleniem.
        prog = piksel*(2.5+4/np.maximum(.12, np.minimum(n[a][..., 2], n[b][..., 2])))
        uskok, zagiecie = oba & (np.abs(skok) > prog), .5*_przejscie(skret, .12, .45)*oba
        obrys = .7*(maska[a] != maska[b])
        # Linia uskoku leży tylko po stronie dalszej powierzchni, więc nie zjada drobnych liter i drutów siatki.
        linia[a] = np.maximum(linia[a], np.maximum(np.where(uskok & (skok < 0), .9, zagiecie), obrys))
        linia[b] = np.maximum(linia[b], np.maximum(np.where(uskok & (skok > 0), .9, zagiecie), obrys))
    return linia


def _cien(xyz, uklad, rozmiar, r):
    """Miękki cień na podłodze pod modelem: rzut wzdłuż światła na płaszczyznę najniższego punktu."""
    model, obrot, skala, srodek = uklad
    kierunek = obrot.T@jednostkowe(SWIATLO)
    if obrot[2, 2] < .05 or kierunek[2] < .15:
        return np.zeros(rozmiar[::-1])
    podloga = model[..., 2].min()
    rzut = model-(model[..., 2:]-podloga)*kierunek/kierunek[2]
    ekran = _na_ekran(rzut@obrot.T, skala, srodek, rozmiar)
    numer, _ = widoczne(ekran[..., :2], ekran[..., 2], *rozmiar)
    return rozmyj((numer >= 0).astype(float), r)


def _na_ekran(xyz, skala, srodek, rozmiar):
    wynik = xyz.copy()
    wynik[..., 0] = (xyz[..., 0]-srodek[0])*skala+rozmiar[0]/2
    wynik[..., 1] = (srodek[1]-xyz[..., 1])*skala+rozmiar[1]/2
    return wynik


# ---------------------------------------------------------------- całość

def _kadr(xyz, rozmiar, margines, kadr):
    """(piksele na milimetr, środek obrazu w milimetrach, większy bok modelu) dla modelu już obróconego do widoku."""
    dol, gora = xyz.reshape(-1, 3).min(0), xyz.reshape(-1, 3).max(0)
    boki = gora-dol
    skala = min(r*(1-2*margines)/max(1e-6, bok) for r, bok in zip(rozmiar, boki))*kadr[0]
    srodek = (gora+dol)/2
    srodek[:2] += np.array([-kadr[1], kadr[2]])*rozmiar[0]/skala
    return skala, srodek, max(boki[0], boki[1])


def _pomaluj(ekran, normalne, kolory, sciany, glebia, skala, bok):
    """Kolor każdego piksela, na którym widać ścianę (numer ≥ 0): światło, a potem przyciemnione zagłębienia i kontury."""
    maska = sciany >= 0
    barwa, gladka = np.zeros(maska.shape+(3,)), np.zeros(maska.shape+(3,))
    t = sciany[maska]
    y, x = np.nonzero(maska)
    u, v = _barycentryczne(ekran[t, :, :2], x+.5, y+.5)
    gladka[maska] = jednostkowe(u[:, None]*normalne[t, 0]+v[:, None]*normalne[t, 1]+(1-u-v)[:, None]*normalne[t, 2])
    barwa[maska] = oswietlenie(gladka[maska], kolory[t])
    zaglebienie = _zaglebienia(glebia, maska, max(2, round(.018*max(maska.shape))))/bok
    cieniowanie = (1-.5*_przejscie(zaglebienie, .002, .07))*(1-.62*_kontury(gladka, glebia, maska, 1/skala))
    return np.clip(barwa*cieniowanie[..., None], 0, 1)*maska[..., None]


def narysuj(dane, szer, wys, azymut, elewacja, nadprobkowanie=2, cien=True, margines=.06, kadr=(1., 0., 0.)):
    """Obraz RGBA (uint8) o wymiarach wys × szer; tło przezroczyste, żeby pasował do każdego motywu.

    `kadr` to powiększenie oraz przesunięcie w prawo i w dół, liczone w szerokościach obrazu.
    """
    trojkaty, normalne, kolory = dane
    w, h = szer*nadprobkowanie, wys*nadprobkowanie
    obrot = obrot_widoku(azymut, elewacja)
    xyz, n = trojkaty@obrot.T, normalne@obrot.T
    skala, srodek, bok = _kadr(xyz, (w, h), margines, kadr)
    ekran = _na_ekran(xyz, skala, srodek, (w, h))
    # Tylne ściany zamkniętych brył i tak są zasłonięte; pominięcie ich to połowa pracy mniej.
    przod = np.flatnonzero(np.cross(xyz[:, 1]-xyz[:, 0], xyz[:, 2]-xyz[:, 0])[:, 2] > 0)
    numer, glebia = widoczne(ekran[przod, :, :2], xyz[przod, :, 2], w, h)
    maska = numer >= 0
    barwa, gestosc = np.zeros((h, w, 3)), maska.astype(float)
    if maska.any():
        barwa = _pomaluj(ekran, n, kolory, np.where(maska, przod[numer], -1), glebia, skala, bok)
    if cien:
        pod = .34*_cien(xyz, (trojkaty, obrot, skala, srodek), (w, h), max(2, round(.012*max(w, h))))
        gestosc = gestosc+pod*(1-gestosc)
    return _zmniejsz(barwa, gestosc, nadprobkowanie)


def _zmniejsz(barwa, gestosc, k):
    """Uśrednia bloki k × k pikseli; kolor ważony przezroczystością, żeby brzegi nie miały ciemnej obwódki."""
    h, w = gestosc.shape[0]//k, gestosc.shape[1]//k
    a = gestosc.reshape(h, k, w, k).mean((1, 3))
    rgb = barwa.reshape(h, k, w, k, 3).mean((1, 3))/np.maximum(a, 1e-6)[..., None]
    return np.round(np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)])*255).astype(np.uint8)
