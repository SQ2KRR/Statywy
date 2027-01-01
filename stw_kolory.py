# SPDX-License-Identifier: MIT
"""Kolory filamentów i zestawy kolorów wspólne dla statywów, wysięgników, uchwytów i mikrofonów. Bez FreeCAD-a.

Każda część ma jeden kolor. Zestaw podaje kolory według roli części, a nie według nazwy, więc statyw i mikrofon
wydrukowane z tych samych rolek wyglądają jak jeden komplet.
"""
import unicodedata

KOLORY = {'Pomarańczowy': (.9, .35, .08), 'Jasnoszary': (.75, .79, .82), 'Czarny': (.2, .2, .2), 'Oliwkowy': (.36, .40, .22),
          'Biały': (1., 1., 1.), 'Szary': (.5, .5, .5), 'Czerwony': (.85, .12, .1),
          'Niebieski': (.1, .35, .8), 'Zielony': (.15, .65, .25), 'Żółty': (.95, .8, .1),
          'Brązowy': (.45, .25, .12), 'Fioletowy': (.55, .25, .72), 'Różowy': (.92, .44, .63),
          'Turkusowy': (.05, .7, .7), 'Beżowy': (.82, .73, .56),
          'Kremowy': (.93, .90, .82), 'Grafitowy': (.27, .29, .33), 'Granatowy': (.10, .17, .40),
          'Złoty': (.83, .64, .24), 'Srebrny': (.74, .76, .79), 'Miedziany': (.72, .44, .28)}
STAL = (.65, .67, .69)
# Te kolory podgląd rysuje z odbiciem otoczenia, a nie matowo.
METALICZNE = {KOLORY['Złoty'], KOLORY['Srebrny'], KOLORY['Miedziany'], STAL}

ROLE = ('korpus', 'ruchome', 'akcent', 'wstawki', 'guma')
# Najwyżej cztery filamenty w zestawie, żeby zmieścił się w jednym podajniku.
ZESTAWY = {
    'Grafit i pomarańcz': ('Grafitowy', 'Jasnoszary', 'Pomarańczowy', 'Pomarańczowy', 'Czarny'),
    'Krem i złoto': ('Kremowy', 'Kremowy', 'Złoty', 'Granatowy', 'Czarny'),
    'Biel i złoto': ('Biały', 'Biały', 'Złoty', 'Czarny', 'Czarny'),
    'Grafit i złoto': ('Grafitowy', 'Grafitowy', 'Złoty', 'Czarny', 'Czarny'),
    'Czerń i srebro': ('Czarny', 'Czarny', 'Srebrny', 'Czerwony', 'Czarny'),
    'Biel i miedź': ('Biały', 'Biały', 'Miedziany', 'Grafitowy', 'Czarny'),
    'Granat i srebro': ('Granatowy', 'Srebrny', 'Srebrny', 'Granatowy', 'Czarny'),
    'Oliwka i piasek': ('Oliwkowy', 'Beżowy', 'Pomarańczowy', 'Czarny', 'Czarny'),
    'Żółty i czarny': ('Szary', 'Żółty', 'Czarny', 'Czarny', 'Czarny'),
}


def zestaw(nazwa):
    """{rola: nazwa koloru}"""
    return dict(zip(ROLE, ZESTAWY[nazwa]))


def pola_zestawu(nazwa, pola_rol):
    """{pole nastaw: kolor} dla rodzaju projektu, którego mapa {rola: pola} to `pola_rol`."""
    return {pole: kolor for rola, kolor in zestaw(nazwa).items() for pole in pola_rol.get(rola, ())}


def tlo_tabliczki(wstawki, napis, korpus):
    """Napis musi odcinać się od tła, więc gdy wstawki mają jego kolor, tło bierze kolor korpusu."""
    return korpus if wstawki == napis else wstawki


def kod_koloru(kolor):
    return ''.join(f'{round(x*255):02X}' for x in kolor[:3])


def nazwa_koloru(kolor):
    """Polska nazwa z listy albo kod #RRGGBB, gdy koloru na niej nie ma."""
    kod = kod_koloru(kolor)
    return next((nazwa for nazwa, wzor in KOLORY.items() if kod_koloru(wzor) == kod), '#'+kod)


def do_pliku(nazwa):
    """Nazwa bez ogonków i znaków, które bywają kłopotliwe w nazwach plików."""
    zwykla = unicodedata.normalize('NFKD', nazwa.replace('ł', 'l').replace('Ł', 'L'))
    return ''.join(c for c in zwykla if c.isascii() and (c.isalnum() or c in '-_')).lower()
