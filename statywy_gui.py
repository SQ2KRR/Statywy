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

from statywy import Model, odczytaj, generuj
from produkcja import stoly, wybierz_czesci, eksportuj_plan, nowy_folder_eksportu, kod_koloru
from dokumenty_produkcji import utworz_dokumenty, plan_z_dokumentu, grupy_dokumentu
from statywy_wymiary import (DOMYSLNE, OPCJE, OPIS_OPCJI, PARAMETRY, WERSJA, ZAKRESY,
                             dopasuj, opis_statywu, wylicz, CZESCI, KOLORY, wzor_nogi, KONSTRUKCJE)

PODSTAWOWE = {'Srednica', 'Dlugosc', 'Kat', 'Podzialka', 'Relief', 'DlugoscGora', 'DlugoscDol',
              'Wzor', 'Szerokosc', 'ProfilNogi', 'BudowaNogi', 'PrzebiegNogi', 'ZwezenieNogi', 'SciankaNogi', 'ZebroNogi', 'RozstawZeber', 'Widok', 'TypStopki', 'NakretkaGora', 'NakretkaDol', 'MotylekSzer',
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
        nogi = strona('Nogi')
        druk = strona('Druk i materiały')
        czesci = strona('Ustawienia części')
        for k in OPCJE:
            if k in ('ProfilNogi','BudowaNogi','PrzebiegNogi','Wzor'):
                cel = nogi
            elif k.startswith(('Tryb','Kolor')) or k in {'Material'+n for n in CZESCI if n != 'Podeszwy'}:
                cel = czesci
            elif k.startswith('Material') or k in ('Priorytet','Grupowanie','OrientacjaDruku','PodgladNawisow'):
                cel = druk
            else:
                cel = formularz
            self.dodaj_wybor(cel,k,opcje.get(k,DOMYSLNE[k]))
        for k,v,opis,podpowiedz in PARAMETRY:
            cel = nogi if k in ('Szerokosc','ZwezenieNogi','SciankaNogi','ZebroNogi','RozstawZeber','Podzialka','Relief','Ramka') else druk if k in ('Stol','StolDl','OdstepDruku','KatNawisu') else formularz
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
        pole.setSuffix(' %' if klucz == 'ZwezenieNogi' else '' if sruba else ' °' if klucz in ('Kat', 'KatStopki', 'KatNawisu') else ' mm')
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
            if opcje['Wzor'] != wzor_nogi(opcje):
                wiersze.append('Molet jest dostępny dla prostego wycinka walca; nowe profile są gładkie.')
            if opcje['BudowaNogi'] != KONSTRUKCJE[0]:
                wiersze.append('Wzmocnienie/odciążenie geometryczne, bez potwierdzonej nośności.')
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
        doc = App.ActiveDocument
        if doc is None or grupy_dokumentu(doc):
            doc = App.newDocument('Statywy')
        obj = wykonaj(doc, 'Utwórz statyw Mini QFH', lambda: nowy_statyw(doc, dane))
        if not obj:
            return
        Gui.Selection.clearSelection()   # zaznaczenie zakrywa kolory części
        Gui.activeDocument().activeView().viewAxonometric()
        Gui.activeDocument().activeView().fitAll()
        if dane[1]['Widok'] == 'Do druku':
            przygotuj_stoly(obj)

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
            wynik = wykonaj(obj.Document, 'Zmień wymiary statywu', lambda: (ustaw(obj, dane), obj)[1])
            if wynik is not None and dane[1]['Widok'] == 'Do druku':
                przygotuj_stoly(obj)


class OknoEksportu(QtWidgets.QDialog):
    """Jawny wybór stołów i pojedynczych detali. Nie tworzy wspólnej bryły."""
    def __init__(self, plan, opis, zaznaczone=None):
        super().__init__(Gui.getMainWindow())
        self.setWindowTitle(f'Statywy {WERSJA} – wybór plików do druku')
        self.plan = plan
        self.elementy = {}
        self.drzewo = QtWidgets.QTreeWidget()
        self.drzewo.setHeaderLabels(['Stół / część','Materiał','Kolor'])
        self.drzewo.setAlternatingRowColors(True)
        self.drzewo.header().setSectionResizeMode(0,QtWidgets.QHeaderView.Stretch)
        self.drzewo.header().setSectionResizeMode(1,QtWidgets.QHeaderView.ResizeToContents)
        self.drzewo.header().setSectionResizeMode(2,QtWidgets.QHeaderView.ResizeToContents)
        self.stl = QtWidgets.QCheckBox('Dodatkowo osobne STL')
        self.stl.setChecked(True)
        self.pojedyncze_3mf = QtWidgets.QCheckBox('Dodatkowo jeden 3MF na każdą część (podkatalog Osobne_3MF)')
        self.podsumowanie = QtWidgets.QLabel()
        self.podsumowanie.setWordWrap(True)
        instrukcja = QtWidgets.QLabel(opis+'\nZaznacz stoły lub konkretne części. Każdy zaznaczony stół zostanie osobnym plikiem 3MF.')
        instrukcja.setWordWrap(True)
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.addWidget(instrukcja)
        uklad.addWidget(self.drzewo)
        akcje = QtWidgets.QHBoxLayout()
        wszystkie = QtWidgets.QPushButton('Zaznacz wszystko')
        zadna = QtWidgets.QPushButton('Odznacz wszystko')
        wszystkie.clicked.connect(lambda: self.zaznacz(True))
        zadna.clicked.connect(lambda: self.zaznacz(False))
        akcje.addWidget(wszystkie); akcje.addWidget(zadna)
        uklad.addLayout(akcje)
        uklad.addWidget(self.stl)
        uklad.addWidget(self.pojedyncze_3mf)
        uklad.addWidget(self.podsumowanie)
        przyciski = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Save | QtWidgets.QDialogButtonBox.Cancel)
        self.zapisz = przyciski.button(QtWidgets.QDialogButtonBox.Save)
        self.zapisz.setText('Zapisz oddzielne pliki 3MF')
        przyciski.accepted.connect(self.accept)
        przyciski.rejected.connect(self.reject)
        uklad.addWidget(przyciski)
        for nazwa, grupa in plan:
            g = QtWidgets.QTreeWidgetItem(self.drzewo,[f'{nazwa} – {len(grupa)} części'])
            g.setFlags(g.flags() | QtCore.Qt.ItemIsUserCheckable | QtCore.Qt.ItemIsAutoTristate)
            for c in grupa:
                e = QtWidgets.QTreeWidgetItem(g,[c.nazwa,c.material,'#'+kod_koloru(c.kolor)])
                e.setFlags(e.flags() | QtCore.Qt.ItemIsUserCheckable)
                e.setCheckState(0,QtCore.Qt.Checked if zaznaczone is None or (nazwa,c.nazwa) in zaznaczone else QtCore.Qt.Unchecked)
                self.elementy[(nazwa,c.nazwa)] = e
                probka = QtGui.QPixmap(20,20)
                probka.fill(QtGui.QColor.fromRgbF(*c.kolor))
                e.setIcon(2,QtGui.QIcon(probka))
        self.drzewo.expandAll()
        self.drzewo.itemChanged.connect(self.odswiez)
        self.stl.toggled.connect(self.odswiez)
        self.pojedyncze_3mf.toggled.connect(self.odswiez)
        self.odswiez()
        self.resize(690,610)

    def wybrany_plan(self):
        return wybierz_czesci(self.plan,[k for k,e in self.elementy.items() if e.checkState(0)==QtCore.Qt.Checked])

    def zaznacz(self, tak):
        self.drzewo.blockSignals(True)
        for e in self.elementy.values():
            e.setCheckState(0,QtCore.Qt.Checked if tak else QtCore.Qt.Unchecked)
        self.drzewo.blockSignals(False)
        self.odswiez()

    def odswiez(self,*_):
        plan = self.wybrany_plan()
        n = sum(len(g) for _,g in plan)
        dopisek = f' + {n} STL' if self.stl.isChecked() else ''
        if self.pojedyncze_3mf.isChecked():
            dopisek += f' + {n} pojedynczych 3MF w podkatalogu'
        self.podsumowanie.setText(f'Do zapisu – pliki grupowe 3MF: {len(plan)}, części: {n}{dopisek}.')
        self.zapisz.setEnabled(n>0)

def wykonaj_eksport(plan, opis, zaznaczone=None):
    if not plan:
        raise ValueError('Brak części do druku.')
    okno = OknoEksportu(plan,opis,zaznaczone)
    if not (okno.exec() if hasattr(okno,'exec') else okno.exec_()):
        return
    folder = QtWidgets.QFileDialog.getExistingDirectory(Gui.getMainWindow(),'Wybierz katalog dla plików 3MF')
    if not folder:
        return
    wybrane = okno.wybrany_plan()
    cel = nowy_folder_eksportu(folder)
    pliki = eksportuj_plan(wybrane,cel,okno.stl.isChecked(),okno.pojedyncze_3mf.isChecked())
    from pathlib import Path
    glowne = [Path(f).name for f in pliki if Path(f).parent==cel and f.endswith('.3mf')]
    informacja = QtWidgets.QMessageBox(Gui.getMainWindow())
    informacja.setWindowTitle('Zapisano oddzielne pliki 3MF')
    informacja.setText(f'Zapisano {len(glowne)} oddzielnych plików grupowych 3MF w:\n{cel}')
    informacja.setInformativeText('\n'.join(glowne))
    informacja.setDetailedText('\n'.join(pliki))
    otworz = informacja.addButton('Otwórz katalog',QtWidgets.QMessageBox.ActionRole)
    informacja.addButton(QtWidgets.QMessageBox.Ok)
    informacja.exec() if hasattr(informacja,'exec') else informacja.exec_()
    if informacja.clickedButton()==otworz:
        QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(str(cel)))

def przygotuj_stoly(obj):
    """Widok Do druku otwiera rzeczywiste, niezależne dokumenty stołów i proponuje eksport."""
    try:
        p,o,_ = odczytaj(obj)
        plan = stoly(p,o,generuj(p,o,obj.GwintRzeczywisty))
        dokumenty = utworz_dokumenty(plan,o['PodgladNawisow']=='Czerwone nawisy')
        for d in dokumenty:
            App.setActiveDocument(d.Name)
            widok = Gui.activeDocument().activeView()
            widok.viewTop()
            widok.fitAll()
        if dokumenty:
            App.setActiveDocument(dokumenty[0].Name)
        Gui.Selection.clearSelection()
        wykonaj_eksport(plan,'Grupowanie: '+o['Grupowanie']+'. Każdy stół ma osobny dokument FreeCAD.')
    except Exception as blad:
        App.Console.PrintError(f'Statywy: {blad}\n')
        QtWidgets.QMessageBox.critical(Gui.getMainWindow(),'Błąd przygotowania druku',str(blad))

class PolecenieZapisz3MF:
    def GetResources(self):
        return {'MenuText': 'Eksportuj oddzielne 3MF (wybierz części)',
                'ToolTip': 'Każdy stół jako osobny 3MF. Zaznacz grupy lub pojedyncze części.'}

    def IsActive(self):
        return wybrany_statyw() is not None or bool(grupy_dokumentu(App.ActiveDocument))

    def Activated(self):
        try:
            obj = wybrany_statyw()
            if obj:
                p,o,_ = odczytaj(obj)
                plan = stoly(p,o,generuj(p,o,obj.GwintRzeczywisty))
                wykonaj_eksport(plan,'Grupowanie: '+o['Grupowanie'])
            else:
                plan = plan_z_dokumentu(App.ActiveDocument)
                zaznaczenie = Gui.Selection.getSelection()
                klucze = set()
                for nazwa,g in grupy_dokumentu(App.ActiveDocument):
                    for d in g.Group:
                        if d in zaznaczenie or g in zaznaczenie:
                            klucze.add((nazwa,getattr(d,'NazwaCzesciStatywy',d.Name)))
                wykonaj_eksport(plan,'Eksport z aktywnego dokumentu produkcyjnego.',klucze or None)
        except Exception as blad:
            App.Console.PrintError(f'Statywy: {blad}\n')
            QtWidgets.QMessageBox.critical(Gui.getMainWindow(),'Nie zapisano plików',str(blad))

class PolecenieProdukcja:
    def GetResources(self):
        return {'MenuText': 'Przygotuj osobne stoły i 3MF',
                'ToolTip': 'Otwiera osobny dokument dla każdego stołu i wybór części do eksportu.'}

    def IsActive(self):
        return wybrany_statyw() is not None

    def Activated(self):
        przygotuj_stoly(wybrany_statyw())


POLECENIA = {'Statywy_MiniQFH': Polecenie, 'Statywy_Zmien': PolecenieZmien, 'Statywy_Zapisz3MF': PolecenieZapisz3MF, 'Statywy_Produkcja': PolecenieProdukcja}


def zarejestruj():
    for nazwa, klasa in POLECENIA.items():
        Gui.addCommand(nazwa, klasa())
    return list(POLECENIA)
