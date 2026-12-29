# SPDX-License-Identifier: MIT
"""Polecenia i okno wymiarów statywu."""
import FreeCAD as App
import FreeCADGui as Gui

try:
    from PySide import QtCore, QtWidgets, QtGui
except ImportError:
    try:
        from PySide6 import QtCore, QtWidgets, QtGui
    except ImportError:
        from PySide2 import QtCore, QtWidgets, QtGui

from statywy import Model, odczytaj, zapisz_3mf
from statywy_wymiary import (DOMYSLNE, OPCJE, OPIS_OPCJI, PARAMETRY, WERSJA, ZAKRESY,
                             dopasuj, opis_statywu, wylicz, CZESCI, KOLORY)

PODSTAWOWE = {'Srednica', 'Dlugosc', 'Kat', 'Podzialka', 'Relief', 'DlugoscGora', 'DlugoscDol',
              'Wzor', 'Widok', 'TypStopki', 'NakretkaGora', 'NakretkaDol', 'MotylekSzer',
              'MaterialKonstrukcji', 'MaterialPokretel', 'MaterialPodeszew', 'Grupowanie', 'Stol', 'StolDl', 'OdstepDruku'}
ZAKRESY_POL = {**ZAKRESY, 'SrubaGora': (3, 4), 'SrubaDol': (3, 4), 'KatStopki': (-45, 75), 'Relief': (.2, 4),
               'Mufa': (20, 200), 'StopkaSzer': (6, 200), 'MotylekSzer': (10, 100)}
GWINT_PODPOWIEDZ = 'Wycina gwint G 1/2. Bez niego zostaje gładki otwór i podgląd liczy się szybciej.'


def wybrany_statyw():
    """Zaznaczony statyw albo jedyny w dokumencie."""
    def pasuje(obj):
        return hasattr(obj, 'Szczelina') and hasattr(obj, 'NakretkaGora')
    zaznaczone = [obj for obj in Gui.Selection.getSelection() if pasuje(obj)]
    if zaznaczone:
        return zaznaczone[0]
    wszystkie = [obj for obj in App.ActiveDocument.Objects if pasuje(obj)] if App.ActiveDocument else []
    return wszystkie[0] if len(wszystkie) == 1 else None


class OknoStatywu(QtWidgets.QDialog):
    """Najpierw najważniejsze wymiary, na życzenie wszystkie. Wynik i poprawki widać od razu na dole."""

    def __init__(self, wymiary, opcje, gwint, tytul):
        super().__init__(Gui.getMainWindow())
        self.setWindowTitle(f'Statywy {WERSJA} – {tytul}')
        self.pola, self.wybory, self.wiersze = {}, {}, {}
        self.wszystkie = QtWidgets.QCheckBox('Pokaż wszystkie wymiary')
        self.wszystkie.setToolTip('Odsłania wymiary zawiasów, śrub, stopek i pasowań.')
        self.gwint = QtWidgets.QCheckBox('Gwint G 1/2')
        self.gwint.setToolTip(GWINT_PODPOWIEDZ)
        self.gwint.setChecked(gwint)
        self.wynik = QtWidgets.QLabel()
        self.wynik.setWordWrap(True)
        self.wynik.setMinimumHeight(110)
        self.wynik.setAlignment(QtCore.Qt.AlignTop | QtCore.Qt.AlignLeft)
        self.zbuduj(wymiary, opcje)
        self.wszystkie.toggled.connect(self.pokaz_wiersze)
        self.pokaz_wiersze(False)
        self.przelicz()
        self._pierwsze_pokazanie = True
        self.setMinimumSize(360, 300)
        self.resize(760, 850)

    def showEvent(self, zdarzenie):
        super().showEvent(zdarzenie)
        if not self._pierwsze_pokazanie:
            return
        self._pierwsze_pokazanie = False
        ekran = self.parentWidget().screen().availableGeometry()
        self.setMinimumSize(min(360, ekran.width()-20), min(300, ekran.height()-20))
        self.resize(min(760, ekran.width() - 30),
                    min(850, ekran.height() - 50))
        self.move(ekran.center() - self.rect().center())
        self.raise_()
        self.activateWindow()

    def zbuduj(self, wymiary, opcje):
        zakladki = QtWidgets.QTabWidget()
        def strona(nazwa):
            panel = QtWidgets.QWidget()
            formularz = QtWidgets.QFormLayout(panel)
            przewijanie = QtWidgets.QScrollArea()
            przewijanie.setWidgetResizable(True)
            przewijanie.setWidget(panel)
            zakladki.addTab(przewijanie,nazwa)
            return formularz
        formularz = strona('Konstrukcja')
        druk = strona('Druk i materiały')
        czesci = strona('Ustawienia części')
        for k in OPCJE:
            if k.startswith(('Tryb','Kolor')) or k in {'Material'+n for n in CZESCI if n != 'Podeszwy'}:
                cel = czesci
            elif k.startswith('Material') or k in ('Priorytet','Grupowanie','OrientacjaDruku','PodgladNawisow'):
                cel = druk
            else:
                cel = formularz
            self.dodaj_wybor(cel,k,opcje.get(k,DOMYSLNE[k]))
        for k,v,opis,podpowiedz in PARAMETRY:
            cel = druk if k in ('Stol','StolDl','OdstepDruku','KatNawisu') else formularz
            self.dodaj_pole(cel,k,wymiary.get(k,v),opis,podpowiedz)
        formularz.addRow(self.gwint)
        przyciski = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        przyciski.accepted.connect(self.accept)
        przyciski.rejected.connect(self.reject)
        uklad = QtWidgets.QVBoxLayout(self)
        for element in (self.wszystkie, zakladki, self.wynik, przyciski):
            uklad.addWidget(element)

    def dodaj_wiersz(self, formularz, klucz, opis, pole, podpowiedz):
        etykieta = QtWidgets.QLabel(opis)
        etykieta.setToolTip(podpowiedz)
        pole.setToolTip(podpowiedz)
        formularz.addRow(etykieta, pole)
        self.wiersze[klucz] = (etykieta, pole)

    def dodaj_pole(self, formularz, klucz, wartosc, opis, podpowiedz):
        pole = QtWidgets.QDoubleSpinBox()
        sruba = klucz in ('SrubaGora', 'SrubaDol')
        pole.setDecimals(0 if sruba else 2)
        pole.setSingleStep(1 if sruba or ZAKRESY_POL[klucz][1] > 10 else .1)
        pole.setRange(*ZAKRESY_POL[klucz])
        pole.setSuffix('' if sruba else ' °' if klucz in ('Kat', 'KatStopki', 'KatNawisu') else ' mm')
        pole.setPrefix('M' if sruba else '')
        pole.setValue(wartosc)
        pole.valueChanged.connect(self.przelicz)
        self.pola[klucz] = pole
        self.dodaj_wiersz(formularz, klucz, opis, pole, podpowiedz)

    def dodaj_wybor(self, formularz, klucz, wartosc):
        pole = QtWidgets.QComboBox()
        pole.addItems(OPCJE[klucz])
        if klucz.startswith('Kolor'):
            for i,nazwa in enumerate(OPCJE[klucz]):
                probka = QtGui.QPixmap(20,20)
                probka.fill(QtGui.QColor.fromRgbF(*KOLORY[nazwa]))
                pole.setItemIcon(i,QtGui.QIcon(probka))
        pole.setCurrentText(wartosc)
        pole.currentTextChanged.connect(self.przelicz)
        self.wybory[klucz] = pole
        self.dodaj_wiersz(formularz, klucz, OPIS_OPCJI[klucz][0], pole, OPIS_OPCJI[klucz][1])

    def pokaz_wiersze(self, wszystkie):
        for klucz, wiersz in self.wiersze.items():
            for element in wiersz:
                element.setVisible(wszystkie or klucz in PODSTAWOWE or klucz.startswith(('Material','Kolor','Tryb')) or klucz in ('Priorytet','KatNawisu','OrientacjaDruku','PodgladNawisow'))

    def dane(self):
        """Poprawione wymiary, opcje i lista poprawek."""
        opcje = {k: pole.currentText() for k, pole in self.wybory.items()}
        q, uwagi = dopasuj({k: pole.value() for k, pole in self.pola.items()}, opcje)
        return q, opcje, uwagi

    def przelicz(self, *_):
        try:
            q, opcje, uwagi = self.dane()
            wiersze = opis_statywu(q, wylicz(q, opcje))+(['', 'Program dopasuje:']+uwagi if uwagi else [])
            if opcje.get('OrientacjaDruku') == 'Szukaj mniejszych nawisów':
                wiersze.append('Uwaga: zmiana orientacji może zmienić wytrzymałość w kierunku warstw.')
        except ValueError as blad:
            wiersze = [str(blad)]
        self.wynik.setText('\n'.join(wiersze))


def zapytaj(wymiary, opcje, gwint, tytul):
    """Zwraca (wymiary, opcje, gwint) albo None, gdy użytkownik zrezygnował."""
    okno = OknoStatywu(wymiary, opcje, gwint, tytul)
    if not (okno.exec() if hasattr(okno, 'exec') else okno.exec_()):
        return None
    q, o, _ = okno.dane()
    return q, o, okno.gwint.isChecked()


def ustaw(obj, dane):
    wymiary, opcje, gwint = dane
    obj.Proxy.onDocumentRestored(obj)
    for k, wartosc in {**wymiary, **opcje}.items():
        setattr(obj, k, wartosc)
    obj.GwintRzeczywisty = gwint


def wykonaj(doc, nazwa, dzialanie):
    """Przelicza dokument w jednej transakcji; przy błędzie cofa zmiany i pokazuje przyczynę."""
    doc.openTransaction(nazwa)
    try:
        obj = dzialanie()
        doc.recompute()
        if obj.Shape.isNull():
            raise RuntimeError(obj.Stan or 'Nie utworzono geometrii.')
        doc.commitTransaction()
    except Exception as blad:
        doc.abortTransaction()
        App.Console.PrintError(f'Statywy: {blad}\n')
        QtWidgets.QMessageBox.critical(Gui.getMainWindow(), 'Błąd generatora', str(blad))
        return None
    return obj


def nowy_statyw(doc, dane):
    obj = doc.addObject('Part::FeaturePython', 'MiniQFH')
    obj.Label = 'Mini QFH – statyw antenowy'
    Model(obj)
    obj.ViewObject.Proxy = 0
    ustaw(obj, dane)
    return obj


class Polecenie:
    def GetResources(self):
        return {'MenuText': 'Nowy statyw', 'ToolTip': 'Tworzy składany statyw do anteny z gwintem G 1/2'}

    def IsActive(self):
        return True

    def Activated(self):
        dane = zapytaj({k: v for k, v, *_ in PARAMETRY}, DOMYSLNE, True, 'nowy statyw')
        if not dane:
            return
        doc = App.ActiveDocument or App.newDocument('Statywy')
        obj = wykonaj(doc, 'Utwórz statyw Mini QFH', lambda: nowy_statyw(doc, dane))
        if not obj:
            return
        Gui.Selection.clearSelection()   # zaznaczenie zakrywa kolory części
        Gui.activeDocument().activeView().viewAxonometric()
        Gui.activeDocument().activeView().fitAll()


class PolecenieZmien:
    def GetResources(self):
        return {'MenuText': 'Zmień wymiary', 'ToolTip': 'Otwiera okno wymiarów zaznaczonego statywu'}

    def IsActive(self):
        return wybrany_statyw() is not None

    def Activated(self):
        obj = wybrany_statyw()
        wymiary, opcje, _ = odczytaj(obj)
        dane = zapytaj(wymiary, opcje, obj.GwintRzeczywisty, 'zmiana wymiarów')
        if dane:
            wykonaj(obj.Document, 'Zmień wymiary statywu', lambda: (ustaw(obj, dane), obj)[1])


class PolecenieZapisz3MF:
    def GetResources(self):
        return {'MenuText': 'Zapisz 3MF i osobne STL',
                'ToolTip': 'Zapisuje osobne obiekty na stołach 3MF oraz każdy detal jako STL'}

    def IsActive(self):
        return wybrany_statyw() is not None

    def Activated(self):
        folder = QtWidgets.QFileDialog.getExistingDirectory(Gui.getMainWindow(), 'Gdzie zapisać pliki do druku')
        if not folder:
            return
        try:
            pliki = zapisz_3mf(wybrany_statyw(), folder)
        except Exception as blad:
            App.Console.PrintError(f'Statywy: {blad}\n')
            QtWidgets.QMessageBox.critical(Gui.getMainWindow(), 'Nie zapisano plików', str(blad))
            return
        QtWidgets.QMessageBox.information(Gui.getMainWindow(), 'Zapisano pliki do druku', '\n'.join(pliki))


class PolecenieProdukcja:
    def GetResources(self):
        return {'MenuText': 'Utwórz osobny model do druku',
                'ToolTip': 'Osobny dokument z niezależnymi częściami na stołach, bez śrub'}

    def IsActive(self):
        return wybrany_statyw() is not None

    def Activated(self):
        from statywy import generuj
        from produkcja import stoly
        obj = wybrany_statyw()
        try:
            p, o, _ = odczytaj(obj)
            plan = stoly(p, o, generuj(p, o, obj.GwintRzeczywisty))
            doc = App.newDocument('StatywyProdukcja')
            for i, (nazwa, grupa) in enumerate(plan):
                g = doc.addObject('App::DocumentObjectGroup', 'Stol')
                g.Label = 'Stół '+nazwa
                for c in grupa:
                    detal = doc.addObject('Part::Feature', c.nazwa)
                    detal.Label = c.nazwa+' ('+c.material+')'
                    detal.addProperty('App::PropertyString','MaterialDruku','Druk')
                    detal.MaterialDruku = c.material
                    detal.Shape = c.bryla.copy()
                    pozycja = detal.Placement
                    pozycja.Base = pozycja.Base + App.Vector(i*(p['Stol']+15),0,0)
                    detal.Placement = pozycja
                    detal.ViewObject.ShapeColor = c.kolor
                    detal.addProperty('App::PropertyString','TrybDruku','Druk')
                    detal.TrybDruku = c.tryb
                    if c.ocena is not None:
                        detal.addProperty('App::PropertyArea','PoleNawisow','Druk')
                        detal.PoleNawisow = c.ocena.pole_nawisow
                        if o['PodgladNawisow'] == 'Czerwone nawisy':
                            # Kolejność ścian nie zmienia się przy translacji i obrocie.
                            ryzyko = set(c.ocena.sciany)
                            detal.ViewObject.DiffuseColor = [(1.,.12,.10) if j in ryzyko else c.kolor
                                                             for j in range(len(detal.Shape.Faces))]
                    g.addObject(detal)
            doc.recompute()
            Gui.activeDocument().activeView().viewTop()
            Gui.activeDocument().activeView().fitAll()
        except Exception as blad:
            QtWidgets.QMessageBox.critical(Gui.getMainWindow(),'Błąd przygotowania druku',str(blad))


POLECENIA = {'Statywy_MiniQFH': Polecenie, 'Statywy_Zmien': PolecenieZmien, 'Statywy_Zapisz3MF': PolecenieZapisz3MF, 'Statywy_Produkcja': PolecenieProdukcja}


def zarejestruj():
    for nazwa, klasa in POLECENIA.items():
        Gui.addCommand(nazwa, klasa())
    return list(POLECENIA)
