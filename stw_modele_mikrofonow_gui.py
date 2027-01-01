# SPDX-License-Identifier: MIT
"""Modele odniesienia mikrofonów w panelu: wybór, podgląd i wstawianie do dokumentu. Geometria jest w `stw_modele_mikrofonow`."""
from stw_edytor import Edytor, Nastawy
from stw_jezyk import T
from stw_modele_mikrofonow import MODELE, bryly_modelu

DOMYSLNE = {'ModelMikrofonu': MODELE[0], 'KoszykModelu': 'Tak', 'SzczegolyModelu': 'Tak', 'KatModelu': 0.}
NASTAWY = Nastawy(
    parametry={'KatModelu': (0., -45., 80., T('Pochylenie główki'), T('Obrót główki na przegubie, w stopniach.'))},
    opcje={'ModelMikrofonu': list(MODELE), 'KoszykModelu': ['Nie', 'Tak'], 'SzczegolyModelu': ['Nie', 'Tak']},
    etykiety={'ModelMikrofonu': T('Model'), 'KoszykModelu': T('Z koszykiem antywibracyjnym'), 'SzczegolyModelu': T('Szczegółowy gwint i siatka')},
    podpowiedzi={'ModelMikrofonu': T('Który mikrofon wstawić. Modele służą do ustawiania i mierzenia, a nie do druku.'),
                 'KoszykModelu': T('Koszyk ma z tyłu gniazdo 5/8 cala; bez niego mikrofon nie ma czym stanąć na statywie.'),
                 'SzczegolyModelu': T('Prawdziwe zwoje gwintu i druty siatki. Dokument z nimi jest większy i wolniej się przelicza.'),
                 'KatModelu': T('Obrót główki na przegubie, w stopniach.')},
    sekcje=((T('Najważniejsze'), True, ('ModelMikrofonu', 'KoszykModelu', 'KatModelu', 'SzczegolyModelu')),),
    podstawowe=frozenset(DOMYSLNE), kolory_rol={}, liczby={'KatModelu': ('', ' °', 0, 5.)})


def argumenty(p):
    """Nastawy edytora w kolejności, której oczekują funkcje modułu z geometrią."""
    return p['ModelMikrofonu'], p['SzczegolyModelu'] == 'Tak', p['KoszykModelu'] == 'Tak', p['KatModelu']


class EdytorModelu(Edytor):
    NASTAWY = NASTAWY
    KAMERA = (-65., 12.)

    def potrzebne(self, p):
        return self.wszystkie-{'KoszykModelu' if p['ModelMikrofonu'] == MODELE[2] else 'KatModelu'}

    def widoki(self, p):
        return [(T('Cały mikrofon'), 'CALOSC')]

    def bryly(self, widok, p, dokladnie):
        # Model liczy się kilka sekund, więc od razu powstaje w wybranej dokładności, bez szybkiej wersji przed nią.
        nazwa, szczegoly, kosz, kat = argumenty(p)
        return [(s, kolor) for _, s, kolor in bryly_modelu(nazwa, szczegoly or dokladnie, kosz, kat)]

    def czesci(self, p):
        return []

    def opis(self, p):
        wiersze = [T('Model odniesienia do statywu. Nie jest projektem mikrofonu do druku ani deklaracją nośności.'),
                   T('Gniazdo ma gwint 5/8 cala. Mikrofon od razu stanie na statywie albo wysięgniku z dokumentu, a jeśli brakuje przejściówki, program ją doda. Możesz też najpierw zaznaczyć wierzchołek, w którym ma stanąć.')]
        if p['ModelMikrofonu'] != MODELE[2] and p['KoszykModelu'] == 'Tak':
            wiersze.append(T('Z koszykiem waży około 1 kg i wisi 6 cm obok gwintu. Ustaw go nad jedną z nóg, na statywie o rozstawie stopek co najmniej 150 mm.'))
        return wiersze
