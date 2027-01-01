# SPDX-License-Identifier: MIT
"""Krój liter do druku: kreski o stałej grubości na siatce 4 × 6 kratek. Bez FreeCAD-a.

Własny krój zamiast pliku z czcionką: nie zależy od tego, co jest zainstalowane w systemie, a każda kreska ma grubość,
którą dysza kładzie bez przerw. Kreski biegną tylko poziomo, pionowo i pod 45°, więc działania na bryłach zawsze się udają.
"""

# Litery na siatce 4 × 6 kratek; każda to lista łamanych. Kreski biegną tylko poziomo, pionowo albo pod 45°.
LITERY = {
    'A': '00 05 16 36 45 40|02 42', 'B': '00 06 36 45 44 33 03|33 42 41 30 00', 'C': '45 36 16 05 01 10 30 41',
    'D': '00 06 26 44 42 20 00', 'E': '46 06 00 40|03 33', 'F': '46 06 00|03 33', 'G': '45 36 16 05 01 10 30 41 43 23',
    'H': '00 06|40 46|03 43', 'I': '00 06', 'J': '46 41 30 10 01', 'K': '00 06|03 13 46|13 40', 'L': '06 00 40',
    'M': '00 06 33 66 60', 'N': '00 06|05 41|40 46', 'O': '10 01 05 16 36 45 41 30 10', 'P': '00 06 36 45 44 33 03',
    'Q': '10 01 05 16 36 45 41 30 10|22 40', 'R': '00 06 36 45 44 33 03|13 40', 'S': '45 36 16 05 04 13 33 42 41 30 10 01',
    'T': '06 46|26 20', 'U': '06 01 10 30 41 46', 'V': '06 02 20 42 46', 'W': '06 00 33 60 66', 'X': '06 05 41 40|46 45 01 00',
    'Y': '06 05 23 45 46|23 20', 'Z': '06 46 45 01 00 40',
    '0': '10 01 05 16 36 45 41 30 10|01 45', '1': '04 26 20', '2': '05 16 36 45 44 00 40', '3': '05 16 36 45 44 33 42 41 30 10 01|13 33',
    '4': '42 02 03 36 30', '5': '46 06 03 33 42 41 30 10 01', '6': '45 36 16 05 01 10 30 41 42 33 03', '7': '06 46 45 12 10',
    '8': '13 04 05 16 36 45 44 33 13 02 01 10 30 41 42 33', '9': '01 10 30 41 45 36 16 05 04 13 43',
    '-': '03 33', '+': '03 43|21 25', '/': '01 45', '.': '00 00', ':': '01 01|04 04', '·': '03 03'}
OGONEK, KRESKA, KROPKA = '30 4-', '27 38', '28 28'
LITERY.update({'Ą': LITERY['A']+'|40 5-', 'Ć': LITERY['C']+'|'+KRESKA, 'Ę': LITERY['E']+'|'+OGONEK, 'Ł': LITERY['L']+'|02 24',
               'Ń': LITERY['N']+'|'+KRESKA, 'Ó': LITERY['O']+'|'+KRESKA, 'Ś': LITERY['S']+'|'+KRESKA, 'Ź': LITERY['Z']+'|'+KRESKA,
               'Ż': LITERY['Z']+'|'+KROPKA})
# Przerwy w kreskach, jak w szablonie do malowania: łączą środek litery z tłem, więc nic luźnego nie wypada.
MOSTKI = {'A': '26', 'B': '16 13 10', 'D': '16 10', 'O': '26 20', 'P': '16 13', 'Q': '26', 'R': '16 13',
          '0': '26 20', '4': '22', '6': '20', '8': '26 20', '9': '26'}
MOSTKI.update({'Ą': MOSTKI['A'], 'Ó': MOSTKI['O']})
PIORO, ODSTEP, SPACJA, MOSTEK = 1.05, 1.3, 2.4, 1.15   # grubość kreski, światło między literami, spacja, przerwa; w kratkach


def lamane(znak):
    """[[(x, y), …], …]; minus zamiast cyfry to −1, potrzebne ogonkom."""
    return [[tuple(-1 if c == '-' else int(c) for c in punkt) for punkt in kreska.split()] for kreska in LITERY[znak].split('|')]


def bez_nieznanych(tekst):
    """Napis wielkimi literami; znaki spoza kroju znikają, żeby nie przerwać budowania części."""
    return ''.join(c for c in tekst.upper() if c in LITERY or c == ' ').strip()


def rozklad(tekst):
    """[(znak, przesunięcie)], szerokość całego napisu w kratkach."""
    wynik, x = [], 0.
    for znak in tekst:
        if znak == ' ':
            x += SPACJA
            continue
        wynik.append((znak, x))
        x += max(p[0] for kreska in lamane(znak) for p in kreska)+PIORO+ODSTEP
    return wynik, max(0., x-ODSTEP)


def wysokosc_liter(tekst, szer, wys):
    """Największa wysokość liter, przy której napis mieści się w polu szer × wys."""
    kratka = min(szer/max(1e-6, rozklad(tekst)[1]), wys/(6+PIORO))
    return kratka*(6+PIORO)
