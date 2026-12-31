# SPDX-License-Identifier: MIT
"""Polecenia i okno wymiarów statywu."""
import FreeCAD as App
import FreeCADGui as Gui
from stw_jezyk import T, Lista

try:
    from PySide import QtCore, QtWidgets, QtGui
except ImportError:
    try:
        from PySide6 import QtCore, QtWidgets, QtGui
    except ImportError:
        from PySide2 import QtCore, QtWidgets, QtGui

from statywy import Model, odczytaj, generuj, generuj_czesc, zlozenie
from stw_podglad import Historia, Rysunek
from stw_produkcja import stoly, wybierz_czesci, eksportuj_plan, nowy_folder_eksportu, kod_koloru
from stw_dokumenty_produkcji import utworz_dokumenty, plan_z_dokumentu, grupy_dokumentu
from statywy_wymiary import (DOMYSLNE, OPCJE, OPIS_OPCJI, PARAMETRY, WERSJA, ZAKRESY,
                             dopasuj, opis_statywu, wylicz, CZESCI, KOLORY, wzor_nogi, KONSTRUKCJE, kolor_czesci,
                             MOLETY, WARIANTY, OPIS_WARIANTOW)

PODSTAWOWE = {'Srednica', 'Dlugosc', 'Kat', 'Podzialka', 'Relief', 'DlugoscGora', 'DlugoscDol',
              'Wzor', 'Szerokosc', 'ProfilNogi', 'BudowaNogi', 'PrzebiegNogi', 'ZwezenieNogi', 'SciankaNogi', 'ZebroNogi', 'RozstawZeber', 'Widok', 'LuzGwintu', 'MoletPodstawy', 'MoletStopek', 'KsztaltStopki', 'TypStopki', 'StopkaGr', 'TPU', 'NakretkaGora', 'NakretkaDol', 'MotylekSzer', 'MotylekSzerDol', 'Bieznik', 'Wzmocnienie', 'StopkaSzer', 'StopkaDl', 'PioroSzer', 'PioroWys',
              'MaterialKonstrukcji', 'MaterialPokretel', 'MaterialPodeszew', 'Grupowanie', 'Stol', 'StolDl', 'OdstepDruku'}
ZAKRESY_POL = {**ZAKRESY, 'SrubaGora': (3, 4), 'SrubaDol': (3, 4), 'KatStopki': (-45, 75), 'Relief': (.2, 4),
               'Mufa': (20, 200), 'StopkaSzer': (6, 200), 'MotylekSzer': (10, 100), 'MotylekSzerDol': (10, 100)}
GWINT_PODPOWIEDZ = T('Wycina gwint G 1/2. Bez niego zostaje gładki otwór i podgląd liczy się szybciej.')

# Współdzielone wymiary są widoczne w każdej części, której dotyczą.
POLA_CZESCI = {
 'Podstawa': {'Wzmocnienie','Srednica','Plyta','Mufa','Gwint','LuzGwintu','Kompensacja','MoletPodstawy','Podzialka','Relief','Kat','Jezyk','Ucho','Grubosc','Luz','Szczelina','SrubaGora','DlugoscGora','LebGora','NakretkaGora','MotylekSzer','LuzNakretki','Podkladka'},
 'Nogi': {'Dlugosc','Szerokosc','ProfilNogi','BudowaNogi','PrzebiegNogi','ZwezenieNogi','SciankaNogi','ZebroNogi','RozstawZeber','Wzor','Podzialka','Relief','Ramka','Grubosc','Jezyk','JezykDol','Ucho','UchoDol','Srednica','Szczelina','Luz','Kat','SrubaGora','SrubaDol'},
 'Stopki': {'Wzmocnienie','MotylekSzerDol','MoletStopek','Podzialka','Relief','KsztaltStopki','TypStopki','StopkaSzer','StopkaDl','StopkaGr','TPU','PioroSzer','PioroWys','MotylekSzer','UchoDol','JezykDol','Grubosc','KatStopki','SrubaDol','DlugoscDol','LebDol','NakretkaDol','Luz','LuzNakretki'},
 'Podeszwy': {'Bieznik','BieznikPodzialka','BieznikGlebokosc','KsztaltStopki','TypStopki','StopkaSzer','StopkaDl','StopkaGr','TPU','PioroSzer','PioroWys'},
 'PokretlaGora': {'PokretloGr','PokretloZeby','PokretloRelief','NakretkaGora','LebGora','SrubaGora','DlugoscGora','MotylekSzer','LuzNakretki','Podkladka','Jezyk','Ucho'},
 'PokretlaDol': {'PokretloGr','PokretloZeby','PokretloRelief','NakretkaDol','LebDol','SrubaDol','DlugoscDol','MotylekSzerDol','LuzNakretki','Podkladka','JezykDol','UchoDol'},
}


def wybrany_statyw():
    """Zaznaczony statyw albo jedyny w dokumencie."""
    def pasuje(obj):
        return hasattr(obj, 'Szczelina') and hasattr(obj, 'NakretkaGora')
    zaznaczone = [obj for obj in Gui.Selection.getSelection() if pasuje(obj)]
    if zaznaczone:
        return zaznaczone[0]
    if Gui.Selection.getSelection():
        return None
    wszystkie = [obj for obj in App.ActiveDocument.Objects if pasuje(obj)] if App.ActiveDocument else []
    return wszystkie[0] if len(wszystkie) == 1 else None


class OknoStatywu(QtWidgets.QDialog):
    """Najpierw najważniejsze wymiary, na życzenie wszystkie. Wynik i poprawki widać od razu na dole."""

    def __init__(self, wymiary, opcje, gwint, tytul):
        super().__init__(Gui.getMainWindow())
        self.setWindowTitle(T("Statywy {0} – {1}").format(WERSJA, tytul))
        self.pola, self.wybory, self.wiersze = {}, {}, {}
        self.wszystkie = QtWidgets.QCheckBox(T('Pokaż wszystkie wymiary'))
        self.wszystkie.setToolTip(T('Odsłania wymiary zawiasów, śrub, stopek i pasowań.'))
        self.gwint = QtWidgets.QCheckBox(T('Gwint G 1/2'))
        self.gwint.setToolTip(GWINT_PODPOWIEDZ)
        self.gwint.setChecked(gwint)
        self.wynik = QtWidgets.QPlainTextEdit()
        self.wynik.setReadOnly(True)
        self.wynik.setMinimumHeight(85)
        self.wynik.setMaximumHeight(140)
        self.historia = None
        self.odtwarzanie = False
        self.zbuduj(wymiary, opcje)
        self.historia = Historia(self.surowe_dane())
        self.gwint.toggled.connect(self.przelicz)
        self.wszystkie.toggled.connect(self.pokaz_wiersze)
        self.pokaz_wiersze(False)
        self.przelicz()
        self._pierwsze_pokazanie = True
        self.setMinimumSize(360, 300)
        self.resize(1120, 850)

    def done(self, wynik):
        self.czas.stop()
        super().done(wynik)

    def showEvent(self, zdarzenie):
        super().showEvent(zdarzenie)
        if not self._pierwsze_pokazanie:
            return
        self._pierwsze_pokazanie = False
        ekran = self.parentWidget().screen().availableGeometry()
        self.setMinimumSize(min(360, ekran.width()-20), min(300, ekran.height()-20))
        self.resize(min(1120, ekran.width() - 30),
                    min(850, ekran.height() - 50))
        self.move(ekran.center() - self.rect().center())
        self.raise_()
        self.activateWindow()

    def zbuduj(self, wymiary, opcje):
        zakladki = QtWidgets.QTabWidget()
        def strona(nazwa):
            panel = QtWidgets.QWidget()
            formularz = QtWidgets.QFormLayout(panel)
            formularz.setRowWrapPolicy(QtWidgets.QFormLayout.WrapLongRows)
            formularz.setFieldGrowthPolicy(QtWidgets.QFormLayout.AllNonFixedFieldsGrow)
            przewijanie = QtWidgets.QScrollArea()
            przewijanie.setWidgetResizable(True)
            przewijanie.setWidget(panel)
            zakladki.addTab(przewijanie,nazwa)
            return formularz
        formularz = strona(T('Konstrukcja'))
        # Wersja uproszczona: jeden wybór ustawia wszystkie wymiary, dalej można je poprawiać ręcznie.
        self.wariant = Lista()
        self.wariant.addItem(T('Własne wymiary'))
        self.wariant.addItems(list(WARIANTY))
        podpowiedz = T('Gotowy zestaw wymiarów. Wpisuje wartości w pola poniżej; każdą możesz potem zmienić.\n')+'\n'.join(f'{T(k)}: {v}' for k, v in OPIS_WARIANTOW.items())
        etykieta = QtWidgets.QLabel(T('Wariant statywu'))
        etykieta.setToolTip(podpowiedz); self.wariant.setToolTip(podpowiedz)
        formularz.addRow(etykieta, self.wariant)
        self.wariant.currentTextChanged.connect(self.ustaw_wariant)
        nogi = strona(T('Nogi'))
        druk = strona(T('Druk i materiały'))
        czesci = strona(T('Ustawienia części'))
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
        przyciski.button(QtWidgets.QDialogButtonBox.Ok).setText(T('Zatwierdź'))
        przyciski.button(QtWidgets.QDialogButtonBox.Cancel).setText(T('Anuluj'))
        przyciski.accepted.connect(self.accept)
        przyciski.rejected.connect(self.reject)
        self.zakladki = zakladki
        self.wybor_czesci = Lista()
        self.wybor_czesci.addItem(T('Cały statyw'), '')
        for k,(nazwa,_) in CZESCI.items():
            self.wybor_czesci.addItem(nazwa,k)
        self.wybor_czesci.setToolTip(T('Pokazuje cały statyw albo jedną część i tylko te wymiary, które jej dotyczą.'))
        self.wybor_czesci.currentIndexChanged.connect(self.zmien_czesc)
        self.cofnij = QtWidgets.QPushButton(T('Cofnij'))
        self.ponow = QtWidgets.QPushButton(T('Ponów'))
        self.cofnij.setToolTip(T('Wraca do poprzednich nastaw w tym oknie. Dokument zmienia się dopiero po zatwierdzeniu.'))
        self.ponow.setToolTip(T('Przywraca cofnięte nastawy.'))
        self.cofnij.clicked.connect(lambda: self.krok(-1))
        self.ponow.clicked.connect(lambda: self.krok(1))
        self.cofnij.setEnabled(False);self.ponow.setEnabled(False)
        self.rysunek = Rysunek()
        self.szczegolowy = QtWidgets.QCheckBox(T('Dokładny podgląd (gwint i molet)'))
        self.szczegolowy.setToolTip(T('Rysuje prawdziwy gwint i molet. Liczy się wyraźnie dłużej.'))
        self.szczegolowy.toggled.connect(self.odswiez)
        self.status_podgladu = QtWidgets.QLabel(T('Podgląd uproszczony: gładki otwór i powierzchnia.'))
        self.status_podgladu.setWordWrap(True)
        self.czas = QtCore.QTimer(self)
        self.czas.setSingleShot(True)
        self.czas.timeout.connect(self.rysuj)
        lewa = QtWidgets.QWidget()
        l = QtWidgets.QVBoxLayout(lewa)
        l.addWidget(self.wszystkie);l.addWidget(zakladki)
        prawa = QtWidgets.QWidget()
        r = QtWidgets.QVBoxLayout(prawa)
        from stw_rysunki import dodaj_przycisk
        dodaj_przycisk(self,r,'statyw')
        r.addWidget(self.wybor_czesci);r.addWidget(self.rysunek,1)
        przyc = QtWidgets.QHBoxLayout()
        for tekst, az,el in [(T('Izometria'),-40,28),(T('Przód'),-90,0),(T('Góra'),-90,89)]:
            b=QtWidgets.QPushButton(tekst);b.setToolTip(T('Ustawia podgląd: ')+tekst.lower()+'.');b.clicked.connect(lambda _,a=az,e=el:self.rysunek.widok(a,e));przyc.addWidget(b)
        r.addLayout(przyc);r.addWidget(self.szczegolowy);r.addWidget(self.status_podgladu)
        dzielnik=QtWidgets.QSplitter();dzielnik.addWidget(lewa);dzielnik.addWidget(prawa);dzielnik.setSizes([590,450])
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.addWidget(dzielnik,1);uklad.addWidget(self.wynik)
        historia=QtWidgets.QHBoxLayout();historia.addWidget(self.cofnij);historia.addWidget(self.ponow);historia.addStretch();historia.addWidget(przyciski);uklad.addLayout(historia)

    def ustaw_wariant(self, nazwa):
        if nazwa not in WARIANTY:
            return
        wymiary, opcje = WARIANTY[nazwa]
        self.odtwarzanie = True   # jedno przeliczenie na końcu zamiast po każdym polu
        try:
            for k, v in wymiary.items():
                self.pola[k].setValue(v)
            for k, v in opcje.items():
                self.wybory[k].setCurrentText(v)
        finally:
            self.odtwarzanie = False
        self.przelicz()

    def dodaj_wiersz(self, formularz, klucz, opis, pole, podpowiedz):
        etykieta = QtWidgets.QLabel(opis)
        etykieta.setWordWrap(True)
        etykieta.setToolTip(podpowiedz)
        pole.setToolTip(podpowiedz)
        formularz.addRow(etykieta, pole)
        self.wiersze[klucz] = (etykieta, pole)

    def dodaj_pole(self, formularz, klucz, wartosc, opis, podpowiedz):
        pole = QtWidgets.QDoubleSpinBox()
        sruba = klucz in ('SrubaGora', 'SrubaDol')
        pole.setKeyboardTracking(False)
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
        pole = Lista()
        pole.addItems(OPCJE[klucz])
        pole.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        pole.setMinimumContentsLength(12)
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
        czesc=self.wybor_czesci.currentData()
        for klucz, wiersz in self.wiersze.items():
            if czesc:
                widoczny=klucz in POLA_CZESCI[czesc] or klucz in ('Tryb'+czesc,'Kolor'+czesc,'Material'+czesc)
            else:
                widoczny=wszystkie or klucz in PODSTAWOWE or klucz.startswith(('Material','Kolor','Tryb')) or klucz in ('Priorytet','KatNawisu','OrientacjaDruku','PodgladNawisow')
            for element in wiersz:
                element.setVisible(widoczny)
        self.gwint.setVisible(not czesc or czesc=='Podstawa')

    def zmien_czesc(self, *_):
        self.pokaz_wiersze(self.wszystkie.isChecked())
        k=self.wybor_czesci.currentData()
        self.zakladki.setCurrentIndex(1 if k=='Nogi' else 0)
        # Wybór części rysuje się od razu, bez zwłoki przewidzianej dla wpisywania wymiarów.
        if hasattr(self,'czas'):
            self.czas.stop()
            self.rysuj()

    def surowe_dane(self):
        return ({k:p.value() for k,p in self.pola.items()},
                {k:p.currentText() for k,p in self.wybory.items()},self.gwint.isChecked())

    def krok(self, kierunek):
        p,o,g=self.historia.krok(kierunek)
        self.odtwarzanie=True
        try:
            for k,v in p.items(): self.pola[k].setValue(v)
            for k,v in o.items(): self.wybory[k].setCurrentText(v)
            self.gwint.setChecked(g)
        finally:
            self.odtwarzanie=False
        self.przelicz()

    def odswiez(self,*_):
        if hasattr(self,'czas'):
            self.status_podgladu.setText(T('Oczekiwanie na przeliczenie geometrii…'))
            self.czas.start(450)

    def rysuj(self):
        """Podgląd w dwóch krokach: najpierw szybka geometria, zaraz po niej szczegóły wybranej części.

        Wybrana z listy część buduje się sama, bez pozostałych, więc pokazuje się od razu.
        Molet i gwint dochodzą w drugim kroku tylko dla niej, bez czekania na cały statyw.
        """
        self.numer_rysunku = getattr(self, 'numer_rysunku', 0)+1
        try:
            p,o,_=self.dane()
            szczeg=self.szczegolowy.isChecked()
            podglad=dict(o)
            if not szczeg and podglad['Wzor'] in MOLETY: podglad['Wzor']='Gładki'
            gwint=self.gwint.isChecked() and szczeg
            k=self.wybor_czesci.currentData()
            if k:
                s=generuj_czesc(k,p,podglad,gwint)
                bryly=[(s,kolor_czesci(o,k))] if s is not None else []
            elif o['Widok']=='Do druku':
                from stw_produkcja import podglad as widok_stolow
                bryly=widok_stolow(stoly(p,podglad,generuj(p,podglad,gwint)),p)
            else:
                bryly=zlozenie(p,generuj(p,podglad,gwint),o['Widok'],o)
            self.rysunek.ustaw(bryly)
            self.status_podgladu.setText(T('Rzeczywista geometria CAD. Przeciągnij, aby obrócić.') if szczeg else T('Szybki podgląd CAD: bez gwintu i moletu. Przeciągnij, aby obrócić.'))
            # Drugi krok tylko wtedy, gdy wybrana część ma coś do dodania: molet nogi albo gwint podstawy.
            dodaje = (k=='Nogi' and o['Wzor'] in MOLETY) or (k=='Podstawa' and self.gwint.isChecked())
            if k and not szczeg and dodaje:
                self.status_podgladu.setText(T('Szybki podgląd; dokładam molet i gwint tej części…'))
                numer=self.numer_rysunku
                QtCore.QTimer.singleShot(60, lambda: self.dorysuj_szczegoly(numer))
        except Exception as blad:
            self.rysunek.blad(T('Nie udało się przeliczyć: ')+str(blad))
            self.status_podgladu.setText(T('Podgląd nieaktualny; popraw nastawy.'))

    def dorysuj_szczegoly(self, numer):
        """Drugi krok podglądu części; pomijany, jeśli w międzyczasie zmieniły się nastawy albo wybór."""
        if numer != getattr(self, 'numer_rysunku', 0) or not self.isVisible():
            return
        try:
            p,o,_=self.dane()
            k=self.wybor_czesci.currentData()
            if not k:
                return
            s=generuj_czesc(k,p,o,self.gwint.isChecked())
            if numer == self.numer_rysunku and s is not None:
                self.rysunek.ustaw([(s,kolor_czesci(o,k))])
                self.status_podgladu.setText(T('Rzeczywista geometria tej części: z moletem i gwintem. Przeciągnij, aby obrócić.'))
        except Exception as blad:
            self.status_podgladu.setText(T('Szybki podgląd; szczegółów nie udało się zbudować: ')+str(blad))

    def dane(self):
        """Poprawione wymiary, opcje i lista poprawek."""
        opcje = {k: pole.currentText() for k, pole in self.wybory.items()}
        q, uwagi = dopasuj({k: pole.value() for k, pole in self.pola.items()}, opcje)
        return q, opcje, uwagi

    def przelicz(self, *_):
        if self.odtwarzanie:
            return
        if self.historia is not None:
            self.historia.zapisz(self.surowe_dane())
            self.cofnij.setEnabled(self.historia.indeks>0)
            self.ponow.setEnabled(self.historia.indeks<len(self.historia.stany)-1)
        self.odswiez()
        try:
            q, opcje, uwagi = self.dane()
            wiersze = opis_statywu(q, wylicz(q, opcje))+(['', T('Program dopasuje:')]+uwagi if uwagi else [])
            if opcje['Wzor'] != wzor_nogi(opcje):
                wiersze.append(T('Molet jest dostępny dla prostego wycinka walca; nowe profile są gładkie.'))
            if opcje['BudowaNogi'] != KONSTRUKCJE[0]:
                wiersze.append(T('Wzmocnienie/odciążenie geometryczne, bez potwierdzonej nośności.'))
            if opcje.get('OrientacjaDruku') == 'Szukaj mniejszych nawisów':
                wiersze.append(T('Uwaga: zmiana orientacji może zmienić wytrzymałość w kierunku warstw.'))
        except ValueError as blad:
            wiersze = [str(blad)]
        self.wynik.setPlainText('\n'.join(wiersze))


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
            raise RuntimeError(obj.Stan or T('Nie utworzono geometrii.'))
        doc.commitTransaction()
    except Exception as blad:
        doc.abortTransaction()
        App.Console.PrintError(T("Statywy: {0}\n").format(blad))
        QtWidgets.QMessageBox.critical(Gui.getMainWindow(), T('Błąd generatora'), str(blad))
        return None
    return obj


def nowy_statyw(doc, dane):
    obj = doc.addObject('Part::FeaturePython', 'MiniQFH')
    obj.Label = T('Mini QFH – statyw antenowy')
    Model(obj)
    obj.ViewObject.Proxy = 0
    ustaw(obj, dane)
    return obj


class Polecenie:
    def GetResources(self):
        return {'MenuText': T('Nowy statyw'), 'ToolTip': T('Tworzy składany statyw do anteny z gwintem G 1/2')}

    def IsActive(self):
        return True

    def Activated(self):
        dane = zapytaj({k: v for k, v, *_ in PARAMETRY}, DOMYSLNE, True, T('nowy statyw'))
        if not dane:
            return
        doc = App.ActiveDocument
        if doc is None or grupy_dokumentu(doc):
            doc = App.newDocument('Statywy')
        obj = wykonaj(doc, T('Utwórz statyw Mini QFH'), lambda: nowy_statyw(doc, dane))
        if not obj:
            return
        Gui.Selection.clearSelection()   # zaznaczenie zakrywa kolory części
        Gui.activeDocument().activeView().viewAxonometric()
        Gui.activeDocument().activeView().fitAll()
        if dane[1]['Widok'] == 'Do druku':
            przygotuj_stoly(obj)

class PolecenieZmien:
    def GetResources(self):
        return {'MenuText': T('Zmień wymiary'), 'ToolTip': T('Otwiera okno wymiarów zaznaczonego statywu')}

    def IsActive(self):
        return wybrany_statyw() is not None

    def Activated(self):
        obj = wybrany_statyw()
        wymiary, opcje, _ = odczytaj(obj)
        dane = zapytaj(wymiary, opcje, obj.GwintRzeczywisty, T('zmiana wymiarów'))
        if dane:
            wynik = wykonaj(obj.Document, T('Zmień wymiary statywu'), lambda: (ustaw(obj, dane), obj)[1])
            if wynik is not None and dane[1]['Widok'] == 'Do druku':
                przygotuj_stoly(obj)


class OknoEksportu(QtWidgets.QDialog):
    """Jawny wybór stołów i pojedynczych detali. Nie tworzy wspólnej bryły."""
    def __init__(self, plan, opis, zaznaczone=None):
        super().__init__(Gui.getMainWindow())
        self.setWindowTitle(T("Statywy {0} – wybór plików do druku").format(WERSJA))
        self.plan = plan
        self.elementy = {}
        self.drzewo = QtWidgets.QTreeWidget()
        self.drzewo.setHeaderLabels([T('Stół / część'),T('Materiał'),T('Kolor')])
        self.drzewo.setAlternatingRowColors(True)
        self.drzewo.header().setSectionResizeMode(0,QtWidgets.QHeaderView.Stretch)
        self.drzewo.header().setSectionResizeMode(1,QtWidgets.QHeaderView.ResizeToContents)
        self.drzewo.header().setSectionResizeMode(2,QtWidgets.QHeaderView.ResizeToContents)
        self.stl = QtWidgets.QCheckBox(T('Dodatkowo osobne STL'))
        self.stl.setChecked(True)
        self.stl.setToolTip(T('Zapisuje też każdą część jako osobny STL w podkatalogu STL.'))
        self.pojedyncze_3mf = QtWidgets.QCheckBox(T('Dodatkowo jeden 3MF na każdą część (podkatalog Osobne_3MF)'))
        self.pojedyncze_3mf.setToolTip(T('Przydatne, gdy każdą część chcesz ułożyć w slicerze samodzielnie.'))
        self.podsumowanie = QtWidgets.QLabel()
        self.podsumowanie.setWordWrap(True)
        instrukcja = QtWidgets.QLabel(opis+T('\nZaznacz stoły lub konkretne części. Każdy zaznaczony stół zostanie osobnym plikiem 3MF.'))
        instrukcja.setWordWrap(True)
        uklad = QtWidgets.QVBoxLayout(self)
        uklad.addWidget(instrukcja)
        uklad.addWidget(self.drzewo)
        akcje = QtWidgets.QHBoxLayout()
        wszystkie = QtWidgets.QPushButton(T('Zaznacz wszystko'))
        zadna = QtWidgets.QPushButton(T('Odznacz wszystko'))
        wszystkie.setToolTip(T('Zaznacza wszystkie stoły i części do eksportu.'))
        zadna.setToolTip(T('Czyści wybór.'))
        wszystkie.clicked.connect(lambda: self.zaznacz(True))
        zadna.clicked.connect(lambda: self.zaznacz(False))
        akcje.addWidget(wszystkie); akcje.addWidget(zadna)
        uklad.addLayout(akcje)
        uklad.addWidget(self.stl)
        uklad.addWidget(self.pojedyncze_3mf)
        uklad.addWidget(self.podsumowanie)
        przyciski = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Save | QtWidgets.QDialogButtonBox.Cancel)
        self.zapisz = przyciski.button(QtWidgets.QDialogButtonBox.Save)
        self.zapisz.setText(T('Zapisz oddzielne pliki 3MF'))
        przyciski.accepted.connect(self.accept)
        przyciski.rejected.connect(self.reject)
        uklad.addWidget(przyciski)
        for nazwa, grupa in plan:
            g = QtWidgets.QTreeWidgetItem(self.drzewo,[T("{0} – {1} części").format(nazwa, len(grupa))])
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
        self.podsumowanie.setText(T("Do zapisu – pliki grupowe 3MF: {0}, części: {1}{2}.").format(len(plan), n, dopisek))
        self.zapisz.setEnabled(n>0)

def wykonaj_eksport(plan, opis, zaznaczone=None, prefiks='Statyw'):
    if not plan:
        raise ValueError(T('Brak części do druku.'))
    okno = OknoEksportu(plan,opis,zaznaczone)
    if not (okno.exec() if hasattr(okno,'exec') else okno.exec_()):
        return
    folder = QtWidgets.QFileDialog.getExistingDirectory(Gui.getMainWindow(),T('Wybierz katalog dla plików 3MF'))
    if not folder:
        return
    wybrane = okno.wybrany_plan()
    cel = nowy_folder_eksportu(folder,prefiks)
    pliki = eksportuj_plan(wybrane,cel,okno.stl.isChecked(),okno.pojedyncze_3mf.isChecked(),prefiks)
    from pathlib import Path
    glowne = [Path(f).name for f in pliki if Path(f).parent==cel and f.endswith('.3mf')]
    informacja = QtWidgets.QMessageBox(Gui.getMainWindow())
    informacja.setWindowTitle(T('Zapisano oddzielne pliki 3MF'))
    informacja.setText(T("Zapisano {0} oddzielnych plików grupowych 3MF w:\n{1}").format(len(glowne), cel))
    informacja.setInformativeText('\n'.join(glowne))
    informacja.setDetailedText('\n'.join(pliki))
    otworz = informacja.addButton(T('Otwórz katalog'),QtWidgets.QMessageBox.ActionRole)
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
        wykonaj_eksport(plan,T('Grupowanie: ')+T(o['Grupowanie'])+T('. Każdy stół ma osobny dokument FreeCAD.'))
    except Exception as blad:
        App.Console.PrintError(T("Statywy: {0}\n").format(blad))
        QtWidgets.QMessageBox.critical(Gui.getMainWindow(),T('Błąd przygotowania druku'),str(blad))

class PolecenieZapisz3MF:
    def GetResources(self):
        return {'MenuText': T('Eksportuj oddzielne 3MF (wybierz części)'),
                'ToolTip': T('Każdy stół jako osobny 3MF. Zaznacz grupy lub pojedyncze części.')}

    def IsActive(self):
        return wybrany_statyw() is not None or bool(grupy_dokumentu(App.ActiveDocument))

    def Activated(self):
        try:
            obj = wybrany_statyw()
            if obj:
                p,o,_ = odczytaj(obj)
                plan = stoly(p,o,generuj(p,o,obj.GwintRzeczywisty))
                wykonaj_eksport(plan,T('Grupowanie: ')+T(o['Grupowanie']))
            else:
                plan = plan_z_dokumentu(App.ActiveDocument)
                zaznaczenie = Gui.Selection.getSelection()
                klucze = set()
                for nazwa,g in grupy_dokumentu(App.ActiveDocument):
                    for d in g.Group:
                        if d in zaznaczenie or g in zaznaczenie:
                            klucze.add((nazwa,getattr(d,'NazwaCzesciStatywy',d.Name)))
                wykonaj_eksport(plan,T('Eksport z aktywnego dokumentu produkcyjnego.'),klucze or None)
        except Exception as blad:
            App.Console.PrintError(T("Statywy: {0}\n").format(blad))
            QtWidgets.QMessageBox.critical(Gui.getMainWindow(),T('Nie zapisano plików'),str(blad))

class PolecenieProdukcja:
    def GetResources(self):
        return {'MenuText': T('Przygotuj osobne stoły i 3MF'),
                'ToolTip': T('Otwiera osobny dokument dla każdego stołu i wybór części do eksportu.')}

    def IsActive(self):
        return wybrany_statyw() is not None

    def Activated(self):
        przygotuj_stoly(wybrany_statyw())


POLECENIA = {'Statywy_MiniQFH': Polecenie, 'Statywy_Zmien': PolecenieZmien, 'Statywy_Zapisz3MF': PolecenieZapisz3MF, 'Statywy_Produkcja': PolecenieProdukcja}


def zarejestruj(pomin=()):
    """Polecenia druku i eksportu; `pomin` to nazwy, które od 3.0 obsługuje panel (stw_polecenia)."""
    from stw_uchwyty_gui import PolecenieUchwyt, PolecenieZmienUchwyt, PolecenieDrukUchwytu
    POLECENIA.update(Statywy_Uchwyt=PolecenieUchwyt, Statywy_ZmienUchwyt=PolecenieZmienUchwyt, Statywy_DrukUchwytu=PolecenieDrukUchwytu)
    from stw_mikrofony_gui import PolecenieMikrofon, PolecenieZmienMikrofon, PolecenieDrukMikrofonu
    POLECENIA.update(Statywy_Mikrofon=PolecenieMikrofon, Statywy_ZmienMikrofon=PolecenieZmienMikrofon, Statywy_DrukMikrofonu=PolecenieDrukMikrofonu)
    from stw_system_gui import PolecenieSystem, PolecenieZmienSystem, PolecenieDrukSystemu
    POLECENIA.update(Statywy_System=PolecenieSystem, Statywy_ZmienSystem=PolecenieZmienSystem, Statywy_DrukSystemu=PolecenieDrukSystemu)
    for nazwa, klasa in POLECENIA.items():
        if nazwa not in pomin:
            Gui.addCommand(nazwa, klasa())
    return list(POLECENIA)
