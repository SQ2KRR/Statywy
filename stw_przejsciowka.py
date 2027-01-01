# SPDX-License-Identifier: MIT
"""Przejściówki między statywem, przegubem ramienia i gwintami mikrofonów. Jednostki: mm.

Układ własny: oś gwintu to Z, trzpień wychodzi w górę. Od strony przegubu element ma na końcu palce albo pióro, od strony statywu
gwint G 1/2. W druku trzpień stoi na stole, więc wszystko powyżej rozszerza się pod 45° i nie potrzebuje podpór.
"""
import math

from stw_bryly import V, OS_X, OS_Y, bryla, graniastoslup, obrocony, obrotowa, pudlo, szesciokat, walec
from stw_gwinty import gwint_zewnetrzny
from stw_pokretla import karby
from stw_produkcja import Czesc
from stw_przegub import otwor, wejscie, zlacze
from stw_system_wymiary import AKCENT, GORY_PRZEJSCIOWKI, KORPUS, OD_PRZEGUBU
from statywy_wymiary import GWINT_DZ, GWINT_SKOK, luz_gwintu
from stw_jezyk import T

G12, UNS58, UNC38, UNC14 = GORY_PRZEJSCIOWKI
# Drukowany gwint zewnętrzny: średnica, skok, głębokość zarysu, płaski wierzchołek i kąt zbocza (ISO 228-1 oraz ASME B1.1).
GWINTY = {G12: dict(d=GWINT_DZ, skok=GWINT_SKOK, h=.640327*GWINT_SKOK, wierzch=GWINT_SKOK/6, zbocze=27.5),
          UNS58: dict(d=15.875, skok=25.4/27, h=.6134*25.4/27, wierzch=25.4/27/8, zbocze=30.)}
DLUGOSC_GWINTU = {G12: 13., UNS58: 12.}
# Śruba stalowa wsuwana z boku: średnica, szerokość i wysokość łba, oznaczenie. Przy takim materiale nad łbem
# wystaje 8 i 5 mm, czyli mniej, niż mają gniazda w aparatach.
SRUBY = {UNC38: (9.525, 14.29, 6.2, '3/8"-16 × 1/2"'), UNC14: (6.35, 11.11, 4.3, '1/4"-20 × 3/8"')}
NAD_LBEM = 4.3
R_KOLNIERZA, H_KOLNIERZA, H_SZYJKI = 15., 4., 13.
R_KANALU, R_WYLOTU = 4., 3.                  # kanał na przewód przez środek trzpienia i jego boczny wylot


def gwint(rodzaj, luz, dlugosc):
    """Trzpień z gwintem od z = 0 do z = dlugosc, z fazą na końcu ułatwiającą trafienie w gniazdo."""
    wzor = GWINTY[rodzaj]
    d = srednica_trzpienia(rodzaj, luz)
    r, h = d/2, wzor['h']
    s = gwint_zewnetrzny({**wzor, 'd': d}, dlugosc)
    return s.common(obrotowa([(0, 0), (r+.1, 0), (r+.1, dlugosc-h-.4), (r-h-.4, dlugosc), (0, dlugosc)]))


def srednica_trzpienia(rodzaj, luz):
    # Obie części są z druku, więc trzpień jest o 0,1 mm cieńszy, a przy ciaśniejszym albo luźniejszym gnieździe jeszcze o zmianę luzu.
    return GWINTY[rodzaj]['d']-2*max(.05, luz-.1)


def rdzen(rodzaj):
    return GWINTY[rodzaj]['d']/2-GWINTY[rodzaj]['h']-.2


def rdzen_pod_gwintem(rodzaj, luz):
    """Promień szyjki tuż przy gwincie, zawsze wewnątrz dna zwojów.

    Przy luzie 0,30 mm `rdzen` miał dokładnie promień dna: powierzchnie się nakładały, bryła pękała i nie dało się jej wydrukować.
    """
    return min(rdzen(rodzaj), srednica_trzpienia(rodzaj, luz)/2-GWINTY[rodzaj]['h']-.1)


# Przejściówka w statywie: pierścień oporowy leży na jego płycie, a sprzęt opiera się o kołnierz powyżej.
SPOD_PIERSCIENIA = DLUGOSC_GWINTU[G12]+.7


def gniazdo_sruby(rodzaj, z0):
    """Szczelina w kształcie T: łeb śruby wjeżdża z boku, a trzpień wystaje do góry. `z0` to spód łba."""
    d, klucz, leb, _ = SRUBY[rodzaj]
    r, bok = d/2+.25, klucz/2+.2
    leb_z_kanalem = obrocony(szesciokat(2*bok, leb+.4), 30).translated(V(0, 0, z0)).fuse(pudlo(0, -bok, z0, 40, 2*bok, leb+.4))
    return leb_z_kanalem.fuse([walec(r, 40, z=z0), pudlo(0, -r, z0, 40, 2*r, 40)])


def wysokosc_szyjki(p):
    rodzaj = p['GoraPrzejsciowki']
    return (SRUBY[rodzaj][2]+8 if rodzaj in SRUBY else H_SZYJKI)+p['PodwyzszeniePrz']


def przewezenie(r, z0, z1):
    """Punkty zarysu wysokiej szyjki między kołnierzami o promieniu `r`, od z0 do z1; puste, gdy szyjka jest niska.

    Skosy kołnierzy mają 45°, więc drukują się bez podpór z obu stron. Trzon zwęża się ku górze, bo koszyk antywibracyjny
    obejmuje go tuż pod gwintem i przechodzi 8 mm od osi, a najbardziej zgina się dół.
    """
    dol, gora = 11., 7.
    if z1-z0 < 2*(r-dol)+8:
        return []
    if z1-z0 < 38:
        gora = dol
    return [(r, z0), (dol, z0+r-dol), (gora, max(z0+r-dol+6, z1-(r-gora)-19)), (gora, z1-(r-gora)), (r, z1)]


def gora(p):
    """(trzpień, narzędzie do wycięcia) dla wybranego gwintu, od z = 0 w górę; jedno z nich to None."""
    rodzaj = p['GoraPrzejsciowki']
    if rodzaj in SRUBY:
        return None, gniazdo_sruby(rodzaj, -NAD_LBEM-SRUBY[rodzaj][2]-.4)
    return gwint(rodzaj, luz_gwintu(p['LuzGwintuSys'], p['GwintSys']), DLUGOSC_GWINTU[rodzaj]), None


def przejsciowka_przegubu(p):
    """Palce albo pióro u dołu, trzpień u góry. Przewód wchodzi środkiem trzpienia i wychodzi bokiem szyjki."""
    z = zlacze(p)
    trzpien, wyciecie = gora(p)
    r = max(R_KOLNIERZA-1, math.hypot(z.r, z.pioro/2))
    z0 = wysokosc_gwintu(p)
    r1 = rdzen_pod_gwintem(p['GoraPrzejsciowki'], luz_gwintu(p['LuzGwintuSys'], p['GwintSys'])) if trzpien else r-1.5
    # Nad bocznym wylotem przewodu; pod śrubą zostaje pełny walec na jej łeb.
    waska = przewezenie(r, z.baza+11, z0-(r-r1)-(1 if trzpien else 14))
    szyjka = obrotowa([(0, z.baza), (r, z.baza), *waska, (r, z0-(r-r1)), (r1, z0), (0, z0)])
    s = obrocony(wejscie(p, False), -90, OS_Y).fuse(szyjka)
    if trzpien:
        s = s.fuse(trzpien.translated(V(0, 0, z0)).fuse(walec(r1, 1, z=z0-.5)))
        s = s.cut(walec(R_KANALU, 200, z=z.baza+5)).cut(wylot(z.baza+5))
    else:
        s = s.cut(wyciecie.translated(V(0, 0, z0)))
    return bryla(s.cut(obrocony(otwor(p), -90, OS_Y)), T('przejściówka'))


def wylot(z):
    """Otwór w bok (+Y) z daszkiem 45° w stronę przegubu, która w druku jest górą."""
    k = R_WYLOTU/math.sqrt(2)
    daszek = graniastoslup([V(-k, 0, z-k), V(k, 0, z-k), V(0, 0, z-2*k)], V(0, 40, 0))
    return walec(R_WYLOTU, 40, 0, 0, z, OS_Y).fuse(daszek)


def wierzch_przejsciowki(p):
    """Wysokość kołnierza przejściówki statywowej, o który opiera się sprzęt; u jej dołu z = 0."""
    trzpien = p['GoraPrzejsciowki'] in GWINTY
    return DLUGOSC_GWINTU[G12]+1+R_KOLNIERZA-rdzen(G12)+(H_KOLNIERZA+p['PodwyzszeniePrz'] if trzpien else wysokosc_szyjki(p))


def przejsciowka_statywu(p):
    """Gwint G 1/2 do statywu, stożek pod pierścień oporowy i wybrany trzpień. Przez środek przechodzi przewód."""
    trzpien, wyciecie = gora(p)
    luz = luz_gwintu(p['LuzGwintuSys'], p['GwintSys'])
    L, r0, r1, z0 = DLUGOSC_GWINTU[G12], rdzen(G12), R_KOLNIERZA, wierzch_przejsciowki(p)
    dol = obrocony(gwint(G12, luz, L), 180, OS_X).translated(V(0, 0, L))
    zk = L+1+r1-r0                           # koniec stożka, na którym leży pierścień oporowy
    rs = rdzen_pod_gwintem(G12, luz)         # przy cieńszym trzpieniu stożek zaczyna się niżej i zostaje pod 45°
    waska = przewezenie(r1, zk+1.5, z0-(H_KOLNIERZA if trzpien else 14))
    s = dol.fuse(obrotowa([(0, L-1), (rs, L-1), (rs, L+1-(r0-rs)), (r1, zk), *waska, (r1, z0-.8), (r1-.8, z0), (0, z0)]))
    if trzpien:
        s = s.fuse(trzpien.translated(V(0, 0, z0)).fuse(walec(rdzen_pod_gwintem(p['GoraPrzejsciowki'], luz), 1, z=z0-.5)))
        return bryla(s.cut(walec(R_KANALU, 200, z=-1)), T('przejściówka'))
    return bryla(s.cut(wyciecie.translated(V(0, 0, z0))), T('przejściówka'))


def pierscien_oporowy():
    """Karbowany pierścień ze stożkowym gniazdem: płaskim spodem opiera się o statyw, a stożek przejściówki sam go środkuje."""
    r0, r1, h = rdzen(G12)+.3, R_KOLNIERZA, 6.
    R = r1+2
    s = obrotowa([(r0+.9, 0), (R-.8, 0), (R, .8), (R, h-.8), (R-.8, h), (r0+h-.1, h), (r0+.9, .9)])
    return bryla(s.cut(karby(R, h)), T('pierścień oporowy'))


def przejsciowka(p):
    """Części w układzie elementu: od przegubu oś gwintu biegnie w stronę +X, od statywu w górę."""
    if p['DolPrzejsciowki'] == OD_PRZEGUBU:
        s = przejsciowka_przegubu(p)
        # Na stole stoi na trzpieniu, palcami do góry.
        return [Czesc('Przejsciowka', p['MaterialSys'], obrocony(s, 90, OS_Y), KORPUS, druk=obrocony(s, 180, OS_X))]
    return [Czesc('Przejsciowka', p['MaterialSys'], przejsciowka_statywu(p), KORPUS),
            Czesc('PierscienOporowy', p['MaterialSys'], pierscien_oporowy().translated(V(0, 0, SPOD_PIERSCIENIA)), AKCENT)]


def wysokosc_gwintu(p):
    """Odległość początku trzpienia od osi przegubu; tu opiera się dno mikrofonu."""
    return zlacze(p).baza+wysokosc_szyjki(p)


def gniazdo_na_trzpien(p):
    """(promień, głębokość) otworu, w którym mieści się drukowany trzpień z gwintem."""
    rodzaj = p['GoraPrzejsciowki']
    return GWINTY[rodzaj]['d']/2+.2, DLUGOSC_GWINTU[rodzaj]+.5
