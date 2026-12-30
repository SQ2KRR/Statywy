# SPDX-License-Identifier: MIT
"""Okno elementów systemowych (podstawa, wysięgniki, uchwyt telefonu, kosz mikrofonu) i polecenia FreeCAD."""
import FreeCAD as App
import FreeCADGui as Gui

from stw_podglad import QtWidgets, QtCore, Rysunek, Historia
from stw_system import (RODZAJE, PARAMETRY_SYS, OPCJE_SYS, ETYKIETY_SYS, PODPOWIEDZI_SYS, DOMYSLNE_SYS, POLA_RODZAJU, POLA_WSPOLNE,
                    ModelSystemu, generuj_system, plan_systemu, odczytaj_system, ustaw_system, opis_systemu,
                    sprawdz_system)
from stw_dokumenty_produkcji import utworz_dokumenty
from statywy_wymiary import WERSJA

# Wersja uproszczona pokazuje wybór i wymiary danego elementu; luz, materiały i pole druku są pod „Pokaż wszystkie”.
ZAAWANSOWANE = {'LuzGwintuSys', 'GwintSys', 'LuzSys', 'StolSys', 'StolDlSys', 'MaterialSys', 'MaterialPokretelSys'}
NAZWY_CZESCI = {'Stopa': 'Stopa podstawy', 'Glowica': 'Głowica podstawy', 'Wysiegnik': 'Wysięgnik', 'Lapa': 'Łapa uchwytu',
                'Plecy': 'Plecy uchwytu', 'Szczeka': 'Szczęka ruchoma', 'Korpus': 'Korpus uchwytu', 'Pokrywa': 'Pokrywa uchwytu', 'Kolo': 'Koło zębate', 'SzczekaZebata': 'Szczęka z listwą', 'Obrecz': 'Obręcz kosza', 'Tuleja': 'Tuleja kosza', 'Zacisk': 'Rama zacisku', 'Kostka': 'Kostka zacisku', 'Sruba': 'Śruba zacisku',
                'Stopka': 'Stopka dociskowa', 'PokretloZacisku': 'Pokrętło zacisku',
                'Pokretlo': 'Pokrętło M5'}


class OknoSystemu(QtWidgets.QDialog):
    def __init__(self, p):
        super().__init__(Gui.getMainWindow())
        self.setWindowTitle(f'Statywy {WERSJA} – elementy systemowe')
        self.pola, self.wybory, self.odtwarzanie = {}, {}, False
        p, _ = sprawdz_system(p)
        formularz = QtWidgets.QFormLayout()
        formularz.setRowWrapPolicy(QtWidgets.QFormLayout.WrapLongRows)
        formularz.setFieldGrowthPolicy(QtWidgets.QFormLayout.AllNonFixedFieldsGrow)
        for k, opcje in OPCJE_SYS.items():
            pole = QtWidgets.QComboBox()
            pole.addItems(opcje)
            pole.setCurrentText(p[k])
            pole.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
            pole.setMinimumContentsLength(12)
            self.wybory[k] = pole
            self.dodaj(formularz, k, ETYKIETY_SYS[k], pole)
        for k, (_, dol, gora, opis, _) in PARAMETRY_SYS.items():
            pole = QtWidgets.QDoubleSpinBox()
            pole.setRange(dol, gora)
            calkowite = k == 'LiczbaWys'
            pole.setDecimals(0 if calkowite else 2)
            pole.setSingleStep(1 if gora > 10 or calkowite else .05)
            pole.setSuffix('' if calkowite else ' mm')
            pole.setKeyboardTracking(False)
            pole.setValue(p[k])
            self.pola[k] = pole
            self.dodaj(formularz, k, opis, pole)
        self.formularz = formularz
        self.wszystkie = QtWidgets.QCheckBox('Pokaż wszystkie wymiary')
        self.wszystkie.setToolTip('Odsłania luz złączy, materiały i pole druku.')
        self.wszystkie.toggled.connect(self.pokaz_wiersze)
        self.historia = Historia(self.dane())
        self.cofnij, self.ponow = QtWidgets.QPushButton('Cofnij'), QtWidgets.QPushButton('Ponów')
        self.cofnij.setToolTip('Wraca do poprzednich nastaw w tym oknie.')
        self.ponow.setToolTip('Przywraca cofnięte nastawy.')
        self.cofnij.clicked.connect(lambda: self.krok(-1))
        self.ponow.clicked.connect(lambda: self.krok(1))
        self.rysunek = Rysunek()
        self.rysunek.widok(-65, 18)
        self.widok = QtWidgets.QComboBox()
        self.widok.setToolTip('Pokazuje całość albo jedną część.')
        self.czesci_w_widoku = None
        self.widok.currentIndexChanged.connect(self.odswiez)
        self.info = QtWidgets.QPlainTextEdit()
        self.info.setReadOnly(True)
        self.info.setMinimumHeight(90)
        self.info.setMaximumHeight(160)
        self.czas = QtCore.QTimer(self)
        self.czas.setSingleShot(True)
        self.czas.timeout.connect(self.rysuj)
        for pole in self.pola.values():
            pole.valueChanged.connect(self.zmien)
        for pole in self.wybory.values():
            pole.currentTextChanged.connect(self.zmien)
        panel = QtWidgets.QWidget()
        panel.setLayout(formularz)
        przewijanie = QtWidgets.QScrollArea()
        przewijanie.setWidgetResizable(True)
        przewijanie.setWidget(panel)
        lewa = QtWidgets.QWidget()
        l = QtWidgets.QVBoxLayout(lewa)
        l.addWidget(self.wszystkie)
        l.addWidget(przewijanie)
        prawa = QtWidgets.QWidget()
        r = QtWidgets.QVBoxLayout(prawa)
        r.addWidget(self.widok)
        r.addWidget(self.rysunek, 1)
        r.addWidget(QtWidgets.QLabel('Obracaj myszą. Podgląd bez rzeczywistego gwintu; pokrętła i śruby pominięte.'))
        dzielnik = QtWidgets.QSplitter()
        dzielnik.addWidget(lewa)
        dzielnik.addWidget(prawa)
        dzielnik.setSizes([470, 480])
        przyciski = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        przyciski.button(QtWidgets.QDialogButtonBox.Ok).setText('Zatwierdź')
        przyciski.button(QtWidgets.QDialogButtonBox.Cancel).setText('Anuluj')
        przyciski.accepted.connect(self.accept)
        przyciski.rejected.connect(self.reject)
        dol = QtWidgets.QHBoxLayout()
        dol.addWidget(self.cofnij)
        dol.addWidget(self.ponow)
        dol.addStretch()
        dol.addWidget(przyciski)
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.addWidget(dzielnik, 1)
        uklad.addWidget(self.info)
        uklad.addLayout(dol)
        self.resize(1000, 720)
        self.zmien()

    def dodaj(self, formularz, klucz, opis, pole):
        etykieta = QtWidgets.QLabel(opis)
        etykieta.setWordWrap(True)
        etykieta.setToolTip(PODPOWIEDZI_SYS[klucz])
        pole.setToolTip(PODPOWIEDZI_SYS[klucz])
        formularz.addRow(etykieta, pole)

    def ustaw_widoki(self, nazwy):
        """Lista części zależy od wyboru, więc odświeża się razem z nim."""
        if nazwy == self.czesci_w_widoku:
            return
        self.czesci_w_widoku = nazwy
        wybrany = self.widok.currentData()
        self.widok.blockSignals(True)
        self.widok.clear()
        self.widok.addItem('Całość', 'CALOSC')
        for n in nazwy:
            rdzen, _, numer = n.partition('_')
            self.widok.addItem((NAZWY_CZESCI.get(rdzen, rdzen)+' '+numer).strip(), n)
        self.widok.setCurrentIndex(max(0, self.widok.findData(wybrany)))
        self.widok.blockSignals(False)

    def pokaz_wiersze(self, wszystkie):
        potrzebne = POLA_RODZAJU[self.wybory['RodzajSys'].currentText()]
        for k, pole in {**self.pola, **self.wybory}.items():
            widoczny = k == 'RodzajSys' or k in potrzebne or k in POLA_WSPOLNE or (wszystkie and k in ZAAWANSOWANE)
            pole.setVisible(widoczny)
            self.formularz.labelForField(pole).setVisible(widoczny)

    def showEvent(self, zdarzenie):
        super().showEvent(zdarzenie)
        ekran = self.parentWidget().screen().availableGeometry()
        self.resize(min(1000, ekran.width()-30), min(720, ekran.height()-50))
        self.move(ekran.center()-self.rect().center())

    def done(self, wynik):
        self.czas.stop()
        super().done(wynik)

    def dane(self):
        return {**{k: w.value() for k, w in self.pola.items()}, **{k: w.currentText() for k, w in self.wybory.items()}}

    def krok(self, kierunek):
        p = self.historia.krok(kierunek)
        self.odtwarzanie = True
        try:
            for k, w in self.pola.items():
                w.setValue(p[k])
            for k, w in self.wybory.items():
                w.setCurrentText(p[k])
        finally:
            self.odtwarzanie = False
        self.zmien()

    def zmien(self, *_):
        if self.odtwarzanie:
            return
        self.historia.zapisz(self.dane())
        self.cofnij.setEnabled(self.historia.indeks > 0)
        self.ponow.setEnabled(self.historia.indeks < len(self.historia.stany)-1)
        self.pokaz_wiersze(self.wszystkie.isChecked())
        self.odswiez()

    def odswiez(self, *_):
        self.czas.start(350)

    def rysuj(self):
        try:
            p = self.dane()
            czesci, dodatki, _ = generuj_system(p, False)
            # Pokrętła są jednakowe, więc na liście wystarczy jedno.
            self.ustaw_widoki([c.nazwa for c in czesci if not c.nazwa.startswith('Pokretlo') or c.nazwa == 'Pokretlo_1'])
            k = self.widok.currentData()
            if k == 'CALOSC':
                bryly = [(c.bryla, c.kolor) for c in czesci if not c.nazwa.startswith('Pokretlo')]+dodatki
            else:
                bryly = [(c.bryla, c.kolor) for c in czesci if c.nazwa == k]
            self.rysunek.ustaw(bryly)
            self.info.setPlainText('\n'.join(opis_systemu(p)))
        except Exception as blad:
            self.rysunek.blad(str(blad))
            self.info.setPlainText('Błąd geometrii: '+str(blad))


def wybrany_system():
    doc = App.ActiveDocument
    if doc is None:
        return None
    wybrane = [x for x in Gui.Selection.getSelection() if hasattr(x, 'RodzajSys')]
    if wybrane:
        return wybrane[0]
    if Gui.Selection.getSelection():
        return None
    obiekty = [x for x in doc.Objects if hasattr(x, 'RodzajSys')]
    return obiekty[0] if len(obiekty) == 1 else None


def zapytaj(p):
    okno = OknoSystemu(p)
    return okno.dane() if (okno.exec() if hasattr(okno, 'exec') else okno.exec_()) else None


def nowy_system(doc, p):
    obj = doc.addObject('Part::FeaturePython', 'ElementySystemowe')
    obj.Label = p['RodzajSys']
    ModelSystemu(obj)
    obj.ViewObject.Proxy = 0
    ustaw_system(obj, p)
    return obj


class PolecenieSystem:
    def GetResources(self):
        return {'MenuText': 'Nowe elementy systemowe',
                'ToolTip': 'Zacisk stołowy, podstawa obrotowa, wysięgniki, uchwyt telefonu i kosz mikrofonu ze wspólnym złączem na śrubę M5.'}

    def IsActive(self):
        return True

    def Activated(self):
        from statywy_gui import wykonaj
        p = zapytaj(DOMYSLNE_SYS)
        if p is None:
            return
        doc = App.newDocument('ElementySystemowe')
        if wykonaj(doc, 'Utwórz elementy systemowe', lambda: nowy_system(doc, p)):
            Gui.activeDocument().activeView().viewAxonometric()
            Gui.activeDocument().activeView().fitAll()


class PolecenieZmienSystem:
    def GetResources(self):
        return {'MenuText': 'Zmień elementy systemowe', 'ToolTip': 'Otwiera okno wymiarów zaznaczonych elementów systemowych.'}

    def IsActive(self):
        return wybrany_system() is not None

    def Activated(self):
        from statywy_gui import wykonaj
        obj = wybrany_system()
        p = zapytaj(odczytaj_system(obj))
        if p is not None:
            wykonaj(obj.Document, 'Zmień elementy systemowe', lambda: ustaw_system(obj, p) or obj)


class PolecenieDrukSystemu:
    def GetResources(self):
        return {'MenuText': 'Elementy systemowe – osobne stoły i 3MF',
                'ToolTip': 'Układa każdą część na płasko do druku bez podpór i eksportuje ją.'}

    def IsActive(self):
        return wybrany_system() is not None

    def Activated(self):
        from statywy_gui import wykonaj_eksport
        try:
            plan = plan_systemu(odczytaj_system(wybrany_system()))
            for doc in utworz_dokumenty(plan, prefiks='System'):
                App.setActiveDocument(doc.Name)
                Gui.activeDocument().activeView().viewTop()
                Gui.activeDocument().activeView().fitAll()
            wykonaj_eksport(plan, 'Elementy systemowe: niezależne części i grupy materiałów.', prefiks='System')
        except Exception as blad:
            QtWidgets.QMessageBox.warning(Gui.getMainWindow(), 'Statywy', str(blad))
