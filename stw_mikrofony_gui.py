# SPDX-License-Identifier: MIT
"""Okno generatora obudowy mikrofonu i polecenia FreeCAD."""
import FreeCAD as App
import FreeCADGui as Gui
import Part

from stw_podglad import QtWidgets, QtCore, Rysunek, Historia
from stw_mikrofony import (STYLE_MIK, PARAMETRY_MIK, OPCJE_MIK, ETYKIETY_MIK, PODPOWIEDZI_MIK, DOMYSLNE_MIK, WKLADKA,
                       ModelMikrofonu, generuj_mikrofon, plan_mikrofonu, odczytaj_mikrofon, ustaw_mikrofon,
                       opis_mikrofonu, sprawdz_mikrofon)
from stw_dokumenty_produkcji import utworz_dokumenty
from statywy_wymiary import WERSJA
from stw_jezyk import T, Lista

# Wersja uproszczona: te pola widać od razu, reszta po zaznaczeniu „Pokaż wszystkie wymiary”.
PODSTAWOWE_MIK = {'StylMik', 'RodzajWkladkiMik', 'UstawienieMik', 'MocowanieMik', 'SrednicaMik', 'DlugoscMik', 'KoszMik'}
WIDOKI = [(T('Cały mikrofon'), 'CALOSC'), (T('Przekrój'), 'PRZEKROJ')]
# Nazwy części w plikach nie mają ogonków; w oknie pokazujemy je po polsku.
NAZWY_CZESCI = {'Uchwyt_wkladki': T('Uchwyt wkładki'), 'Korpus_dolny': T('Korpus dolny'), 'Korpus_gorny': T('Korpus górny'),
                'Lacznik': T('Łącznik'), 'Glowica': T('Głowica'), 'Siatka': T('Siatka przednia')}


class OknoMikrofonu(QtWidgets.QDialog):
    def __init__(self, p):
        super().__init__(Gui.getMainWindow())
        self.setWindowTitle(T("Statywy {0} – obudowa mikrofonu").format(WERSJA))
        self.pola, self.wybory, self.odtwarzanie = {}, {}, False
        p, _ = sprawdz_mikrofon(p)
        formularz = QtWidgets.QFormLayout()
        formularz.setRowWrapPolicy(QtWidgets.QFormLayout.WrapLongRows)
        formularz.setFieldGrowthPolicy(QtWidgets.QFormLayout.AllNonFixedFieldsGrow)
        for k, opcje in OPCJE_MIK.items():
            pole = Lista()
            pole.addItems(opcje)
            pole.setCurrentText(p[k])
            pole.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
            pole.setMinimumContentsLength(12)
            self.wybory[k] = pole
            self.dodaj(formularz, k, ETYKIETY_MIK[k], pole)
        for k, (_, dol, gora, opis, _) in PARAMETRY_MIK.items():
            pole = QtWidgets.QDoubleSpinBox()
            pole.setRange(dol, gora)
            pole.setDecimals(2)
            pole.setSingleStep(1 if gora > 10 else .05)
            pole.setSuffix(' mm')
            pole.setKeyboardTracking(False)
            pole.setValue(p[k])
            self.pola[k] = pole
            self.dodaj(formularz, k, opis, pole)
        self.formularz = formularz
        self.wszystkie = QtWidgets.QCheckBox(T('Pokaż wszystkie wymiary'))
        self.wszystkie.setToolTip(T('Odsłania ścianki, luzy, szczeliny kosza, materiały i pole druku.'))
        self.wszystkie.toggled.connect(self.pokaz_wiersze)
        self.historia = Historia(self.dane())
        self.cofnij, self.ponow = QtWidgets.QPushButton(T('Cofnij')), QtWidgets.QPushButton(T('Ponów'))
        self.cofnij.setToolTip(T('Wraca do poprzednich nastaw w tym oknie.'))
        self.ponow.setToolTip(T('Przywraca cofnięte nastawy.'))
        self.cofnij.clicked.connect(lambda: self.krok(-1))
        self.ponow.clicked.connect(lambda: self.krok(1))
        self.rysunek = Rysunek()
        self.rysunek.widok(-60, 15)
        self.widok = Lista()
        self.widok.setToolTip(T('Pokazuje całość, przekrój z wkładką albo jedną część.'))
        self.czesci_w_widoku = None
        self.ustaw_widoki(['Korpus', 'Kosz', 'Uchwyt_wkladki'])
        self.widok.currentIndexChanged.connect(self.odswiez)
        self.info = QtWidgets.QPlainTextEdit()
        self.info.setReadOnly(True)
        self.info.setMinimumHeight(80)
        self.info.setMaximumHeight(150)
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
        r.addWidget(QtWidgets.QLabel(T('Obracaj myszą. Podgląd bez rzeczywistego gwintu.')))
        dzielnik = QtWidgets.QSplitter()
        dzielnik.addWidget(lewa)
        dzielnik.addWidget(prawa)
        dzielnik.setSizes([470, 480])
        przyciski = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        przyciski.button(QtWidgets.QDialogButtonBox.Ok).setText(T('Zatwierdź'))
        przyciski.button(QtWidgets.QDialogButtonBox.Cancel).setText(T('Anuluj'))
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
        self.pokaz_wiersze(False)
        self.zmien()

    def ustaw_widoki(self, nazwy):
        """Lista części zależy od stylu, więc odświeża się razem z nim i zachowuje wybór, jeśli nadal istnieje."""
        if nazwy == self.czesci_w_widoku:
            return
        self.czesci_w_widoku = nazwy
        wybrany = self.widok.currentData()
        self.widok.blockSignals(True)
        self.widok.clear()
        for nazwa, klucz in WIDOKI+[(NAZWY_CZESCI.get(n, n), n) for n in nazwy]:
            self.widok.addItem(nazwa, klucz)
        self.widok.setCurrentIndex(max(0, self.widok.findData(wybrany)))
        self.widok.blockSignals(False)

    def dodaj(self, formularz, klucz, opis, pole):
        etykieta = QtWidgets.QLabel(opis)
        etykieta.setWordWrap(True)
        etykieta.setToolTip(PODPOWIEDZI_MIK[klucz])
        pole.setToolTip(PODPOWIEDZI_MIK[klucz])
        formularz.addRow(etykieta, pole)

    def pokaz_wiersze(self, wszystkie):
        wlasna = self.wybory['RodzajWkladkiMik'].currentText() == 'Własna średnica'
        butelka = self.wybory['StylMik'].currentText() == STYLE_MIK[1]
        for k, pole in {**self.pola, **self.wybory}.items():
            # Średnica własnej wkładki ma sens tylko przy tym wyborze, za to wtedy jest potrzebna zawsze.
            widoczny = wlasna if k == 'WkladkaMik' else wszystkie or k in PODSTAWOWE_MIK
            # W butelce wkładka zawsze patrzy w bok, a kosz nie ma szczelin.
            widoczny = widoczny and not (butelka and k in ('UstawienieMik', 'SzczelinaMik'))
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
            czesci, wkladka, _ = generuj_mikrofon(p, False)
            self.ustaw_widoki([c.nazwa for c in czesci])
            k = self.widok.currentData()
            if k == 'CALOSC':
                bryly = [(c.bryla, c.kolor) for c in czesci]
            elif k == 'PRZEKROJ':
                noz = Part.makeBox(400, 400, 800, App.Vector(0, -200, -100))
                bryly = [(c.bryla.cut(noz), c.kolor) for c in czesci]+[(wkladka, WKLADKA)]
            else:
                bryly = [(c.bryla, c.kolor) for c in czesci if c.nazwa == k]
            self.rysunek.ustaw(bryly)
            self.info.setPlainText('\n'.join(opis_mikrofonu(p)))
        except Exception as blad:
            self.rysunek.blad(str(blad))
            self.info.setPlainText(T('Błąd geometrii: ')+str(blad))


def wybrany_mikrofon():
    doc = App.ActiveDocument
    if doc is None:
        return None
    wybrane = [x for x in Gui.Selection.getSelection() if hasattr(x, 'RodzajWkladkiMik')]
    if wybrane:
        return wybrane[0]
    if Gui.Selection.getSelection():
        return None
    obiekty = [x for x in doc.Objects if hasattr(x, 'RodzajWkladkiMik')]
    return obiekty[0] if len(obiekty) == 1 else None


def zapytaj(p):
    okno = OknoMikrofonu(p)
    return okno.dane() if (okno.exec() if hasattr(okno, 'exec') else okno.exec_()) else None


def nowy_mikrofon(doc, p):
    obj = doc.addObject('Part::FeaturePython', T('Mikrofon'))
    obj.Label = T('Obudowa mikrofonu')
    ModelMikrofonu(obj)
    obj.ViewObject.Proxy = 0
    ustaw_mikrofon(obj, p)
    return obj


class PolecenieMikrofon:
    def GetResources(self):
        return {'MenuText': T('Nowa obudowa mikrofonu'),
                'ToolTip': T('Obudowa na gotową wkładkę w stylu studyjnym albo jako butelka z okrągłą głowicą; mocowanie G 1/2, 1/4-20 albo płaskie dno.')}

    def IsActive(self):
        return True

    def Activated(self):
        from statywy_gui import wykonaj
        p = zapytaj(DOMYSLNE_MIK)
        if p is None:
            return
        doc = App.newDocument(T('Mikrofon'))
        if wykonaj(doc, T('Utwórz obudowę mikrofonu'), lambda: nowy_mikrofon(doc, p)):
            Gui.activeDocument().activeView().viewAxonometric()
            Gui.activeDocument().activeView().fitAll()


class PolecenieZmienMikrofon:
    def GetResources(self):
        return {'MenuText': T('Zmień obudowę mikrofonu'), 'ToolTip': T('Otwiera okno wymiarów zaznaczonego mikrofonu.')}

    def IsActive(self):
        return wybrany_mikrofon() is not None

    def Activated(self):
        from statywy_gui import wykonaj
        obj = wybrany_mikrofon()
        p = zapytaj(odczytaj_mikrofon(obj))
        if p is not None:
            wykonaj(obj.Document, T('Zmień obudowę mikrofonu'), lambda: ustaw_mikrofon(obj, p) or obj)


class PolecenieDrukMikrofonu:
    def GetResources(self):
        return {'MenuText': T('Mikrofon – osobne stoły i 3MF'),
                'ToolTip': T('Układa części mikrofonu do druku i eksportuje je bez wkładki.')}

    def IsActive(self):
        return wybrany_mikrofon() is not None

    def Activated(self):
        from statywy_gui import wykonaj_eksport
        try:
            plan = plan_mikrofonu(odczytaj_mikrofon(wybrany_mikrofon()))
            for doc in utworz_dokumenty(plan, prefiks=T('Mikrofon')):
                App.setActiveDocument(doc.Name)
                Gui.activeDocument().activeView().viewTop()
                Gui.activeDocument().activeView().fitAll()
            wykonaj_eksport(plan, T('Mikrofon: niezależne części i grupy materiałów.'), prefiks=T('Mikrofon'))
        except Exception as blad:
            QtWidgets.QMessageBox.warning(Gui.getMainWindow(), 'Statywy', str(blad))
