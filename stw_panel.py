# SPDX-License-Identifier: MIT
"""Panel boczny Statywów według wspólnego standardu dodatków SQ2KRR.

Najpierw wybiera się, co projektujemy (galeria z obrazkami), potem wymiary, wygląd i kolory. Na dole są zawsze te same
trzy wyniki: projekt w dokumencie, rysunek złożeniowy i pliki do druku.
"""
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui

from statywy_wymiary import WERSJA
from stw_edytor import STYL_LIST
from stw_galeria import GALERIA, KARTY, SKROTY_GRUP, obrazek, pasuje
from stw_jezyk import T
from stw_panel_wspolny import OpisOpcji, PrzelacznikTrybu, oznacz_krok
from stw_podglad import QtCore, QtGui, QtWidgets
from stw_projekty import PREFERENCJE, nastawy_karty, rodzaj, rodzaj_obiektu
from stw_wyglad import Naglowek, glowny, pokaz_dok, ubierz

_panel = None
_obserwator = None


# ---------------------------------------------------------------- kontrolki

def przycisk(tekst, podpowiedz, akcja):
    p = QtWidgets.QPushButton(tekst)
    p.setToolTip(podpowiedz)
    p.clicked.connect(lambda *_: akcja())
    return p


def _opis_opcji(panel):
    """Pole „Co robi to ustawienie?” o trzech wierszach: pod nim muszą się jeszcze zmieścić podgląd, pola i przyciski."""
    opis = OpisOpcji(panel)
    opis.przewijanie.setFixedHeight(round(opis.fontMetrics().lineSpacing()*3.2))
    ekran = QtWidgets.QApplication.primaryScreen()
    if ekran is not None and ekran.availableGeometry().height() < 900:
        opis.rozwin(False)                     # na niskim ekranie startuje zwinięte; wyboru użytkownika to nie nadpisuje
    return opis


def style_panelu(k):
    """To, czego nie ma we wspólnym wyglądzie: nagłówki sekcji, karty galerii, drobne przyciski."""
    return STYL_LIST+f"""
QToolButton#NaglowekSekcji {{ background: {k['podniesienie']}; border: none; border-radius: 4px; font-weight: 600; text-align: left; padding: 3px 6px; }}
QToolButton#NaglowekSekcji:hover {{ background: {k['odcien']}; }}
QToolButton#KartaGalerii {{ background: {k['powierzchnia']}; border: 1px solid {k['linia']}; border-radius: 8px; padding: 4px; }}
QToolButton#KartaGalerii:hover {{ background: {k['odcien']}; border-color: {k['akcent']}; }}
QToolButton#MalyPrzycisk {{ background: transparent; border-color: {k['linia']}; padding: 1px 6px; min-height: 18px; }}
QToolButton#MalyPrzycisk:hover {{ border-color: {k['akcent']}; }}
QSplitter::handle {{ background: {k['linia']}; }}
"""


class GrupaKart(QtWidgets.QWidget):
    """Karty jednej grupy; liczba kolumn wynika z szerokości panelu, a obrazki rosną razem z nim."""
    NAJWEZSZA = 158

    def __init__(self, nazwa, karty, wybrano):
        super().__init__()
        self.guziki = {klucz: self._karta(klucz, wybrano) for klucz, *_ in karty}
        self.widoczne = set(self.guziki)
        self.tytul = QtWidgets.QLabel(f'<b>{T(nazwa)}</b>')
        self.siatka = QtWidgets.QGridLayout()
        self.siatka.setSpacing(8)
        self.pod_kartami = QtWidgets.QVBoxLayout()
        pion = QtWidgets.QVBoxLayout(self)
        pion.setContentsMargins(0, 2, 0, 6)
        pion.addWidget(self.tytul)
        pion.addLayout(self.siatka)
        pion.addLayout(self.pod_kartami)
        self.uklad = None

    def _karta(self, klucz, wybrano):
        _, _, _, nazwa, opis = KARTY[klucz]
        guzik = QtWidgets.QToolButton()
        guzik.setObjectName('KartaGalerii')
        guzik.setIcon(QtGui.QIcon(obrazek(klucz)))
        guzik.setText(T(nazwa))
        guzik.setToolTip(f'<p><b>{T(nazwa)}</b></p><p>{T(opis)}</p>')
        guzik.setToolButtonStyle(QtCore.Qt.ToolButtonTextUnderIcon)
        guzik.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Fixed)
        guzik.clicked.connect(lambda *_: wybrano(klucz))
        return guzik

    def filtruj(self, tekst):
        self.widoczne = {klucz for klucz in self.guziki if pasuje(klucz, tekst)}
        for klucz, guzik in self.guziki.items():
            guzik.setVisible(klucz in self.widoczne)
        self.setVisible(bool(self.widoczne))
        self._uloz()

    def resizeEvent(self, zdarzenie):
        super().resizeEvent(zdarzenie)
        self._uloz()

    def _uloz(self):
        kolumny = max(2, self.width()//self.NAJWEZSZA)
        uklad = kolumny, self.width(), frozenset(self.widoczne)
        if uklad == self.uklad:
            return
        self.uklad = uklad
        szer, widoczne = self.width()//kolumny-22, [guzik for klucz, guzik in self.guziki.items() if klucz in self.widoczne]
        for i, guzik in enumerate(widoczne):
            guzik.setIconSize(QtCore.QSize(szer, round(szer*.75)))
            self.siatka.addWidget(guzik, i//kolumny, i % kolumny)
        wys = widoczne[0].sizeHint().height() if widoczne else 0
        for i in range(self.siatka.rowCount()):
            # Wspólny wygląd nadaje przyciskom małą najmniejszą wysokość; bez tej linii układ ściskał karty do wąskich pasków.
            self.siatka.setRowMinimumHeight(i, wys if i*kolumny < len(widoczne) else 0)
        for i in range(self.siatka.columnCount()):
            self.siatka.setColumnStretch(i, int(i < kolumny))


# ---------------------------------------------------------------- panel

class PanelStatywow(QtWidgets.QDockWidget):
    def __init__(self, rodzic):
        super().__init__(T('Statywy'), rodzic)
        self.setObjectName('StatywyPanelBoczny')
        self.ustawienia = App.ParamGet(PREFERENCJE)
        self.rodzaj = self.edytor = self.obiekt = self.karta = None
        wnetrze = QtWidgets.QWidget()
        calosc = QtWidgets.QVBoxLayout(wnetrze)
        calosc.setContentsMargins(0, 0, 0, 0)
        calosc.setSpacing(0)
        calosc.addWidget(self._naglowek())
        self.uklad = QtWidgets.QVBoxLayout()
        self.uklad.setContentsMargins(10, 8, 10, 8)
        calosc.addLayout(self.uklad)
        for czesc in (self._tryb(), self._szukanie(), self._krok_pierwszy()):
            self.uklad.addWidget(czesc)
        self.uklad.addWidget(self._galeria(), 1)
        self.naglowek_kroku2 = QtWidgets.QPushButton()
        self.naglowek_kroku2.setFocusPolicy(QtCore.Qt.NoFocus)
        self.naglowek_kroku2.setToolTip(T('Wymiary i opcje wybranego projektu. Podgląd zmienia się razem z nimi.'))
        self.uklad.addWidget(self.naglowek_kroku2)
        self.miejsce_edytora = QtWidgets.QVBoxLayout()
        self.uklad.addLayout(self.miejsce_edytora, 1)
        self.uklad.addWidget(self._stopka())
        self.setWidget(wnetrze)
        self.setMinimumWidth(380)
        ubierz(wnetrze, style_panelu)
        self.ustaw_tryb(self.ustawienia.GetBool('Zaawansowany', False))

    # --- budowa ---

    def _naglowek(self):
        naglowek = Naglowek(T('Statywy'), T('Wersja {0} · do druku 3D').format(WERSJA), Path(__file__).with_name('ikony') / 'statywy.svg')
        naglowek.ustaw_menu(self._menu(naglowek.menu))
        naglowek.przelaczono_dymki.connect(
            lambda tak: self.komunikat(T('○ Podpowiedzi są włączone.') if tak else T('○ Podpowiedzi są wyłączone. Włączysz je przyciskiem „?”.')))
        return naglowek

    def _menu(self, rodzic):
        menu = QtWidgets.QMenu(rodzic)
        menu.setToolTipsVisible(True)
        for nazwa, podpowiedz, akcja in (
                (T('Pliki do druku (3MF)…'), T('Układa części na stołach, dzieli je według kolorów i zapisuje 3MF.'), self.do_druku),
                (T('Rysunek złożeniowy…'), T('Rzuty, wykaz części i kolejność montażu; stąd zapiszesz też instrukcję HTML.'), self.rysunek),
                (T('Nowy pusty dokument'), T('Następny projekt powstanie w nowym dokumencie.'), lambda: App.newDocument('Statywy'))):
            pozycja = menu.addAction(nazwa)
            pozycja.setToolTip(podpowiedz)
            pozycja.triggered.connect(lambda *_, a=akcja: a())
        return menu

    def _tryb(self):
        """Przełącznik wspólny dla dodatków SQ2KRR; opisy mówią, co oba tryby znaczą w Statywach."""
        self.tryb = PrzelacznikTrybu(False, T('Najważniejsze wymiary, wygląd i kolory. Pozostałe mają wartości z wybranego wariantu.'),
                                     T('Wszystkie wymiary, luzy, materiały i ustawienia druku. Zmiany z trybu prostego zostają.'))
        self.prosty, self.zaawansowany = self.tryb.prosty, self.tryb.zaawansowany
        self.tryb.toggled.connect(self.ustaw_tryb)
        return self.tryb

    def _szukanie(self):
        self.szukaj = QtWidgets.QLineEdit()
        self.szukaj.setPlaceholderText(T('Szukaj, np. mikrofon, bieżnik, luz…'))
        self.szukaj.setToolTip(T('W galerii zostawia pasujące projekty. Przy otwartym projekcie naciśnij Enter: panel otworzy sekcję z opcją i obrysuje jej pole.'))
        self.szukaj.setClearButtonEnabled(True)
        self.szukaj.returnPressed.connect(lambda: self.znajdz(self.szukaj.text()))
        self.szukaj.textChanged.connect(self._filtruj_galerie)
        return self.szukaj

    def _krok_pierwszy(self):
        self.naglowek_kroku1 = QtWidgets.QPushButton()
        self.naglowek_kroku1.setToolTip(T('Rodzaj i wygląd projektu. Po wyborze lista się zwija; kliknij, żeby ją rozwinąć.'))
        self.naglowek_kroku1.clicked.connect(lambda: self.pokaz_galerie(self.galeria.isHidden()))
        return self.naglowek_kroku1

    def _galeria(self):
        karty = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(karty)
        pion.setContentsMargins(0, 0, 6, 0)
        self.grupy = [GrupaKart(nazwa, pozycje, self.nowy_projekt) for nazwa, pozycje in GALERIA]
        for grupa in self.grupy:
            pion.addWidget(grupa)
        pion.addStretch(1)
        przewijanie = QtWidgets.QScrollArea()
        przewijanie.setWidgetResizable(True)
        przewijanie.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        przewijanie.setWidget(karty)
        self.pasek_galerii = przewijanie.verticalScrollBar()
        self.galeria = QtWidgets.QWidget()
        calosc = QtWidgets.QVBoxLayout(self.galeria)
        calosc.setContentsMargins(0, 0, 0, 0)
        calosc.addLayout(self._skroty_grup())
        calosc.addWidget(przewijanie, 1)
        return self.galeria

    def _skroty_grup(self):
        rzad = QtWidgets.QHBoxLayout()
        rzad.setSpacing(4)
        for skrot, grupa, (nazwa, _) in zip(SKROTY_GRUP, self.grupy, GALERIA):
            guzik = QtWidgets.QToolButton()
            guzik.setObjectName('MalyPrzycisk')
            guzik.setText(T(skrot))
            guzik.setToolTip(T('Przewija galerię do grupy: {0}.').format(T(nazwa)))
            guzik.clicked.connect(lambda *_, g=grupa: self._przejdz_do(g))
            rzad.addWidget(guzik)
        rzad.addStretch(1)
        return rzad

    def _przejdz_do(self, grupa):
        self.szukaj.clear()                                # szukanie mogło tę grupę ukryć
        self.galeria.layout().activate()
        self.pasek_galerii.setValue(grupa.y())

    def _stopka(self):
        ramka = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(ramka)
        pion.setContentsMargins(0, 4, 0, 0)
        self.stan = QtWidgets.QLabel()
        self.stan.setWordWrap(True)
        self.stan.setToolTip(T('Stan projektu: ● gotowe, ▲ ostrzeżenie, ■ błąd, ○ informacja.'))
        # Bez stałej wysokości dwuwierszowy komunikat ucinał się, gdy panel był niski.
        self.stan.setMinimumHeight(2*self.stan.fontMetrics().lineSpacing()+4)
        self.stan.setAlignment(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter)
        self.rysunki = przycisk(T('Rysunki'), T('Rzuty, wykaz części i kolejność montażu bieżącego projektu.'), self.rysunek)
        self.druk = przycisk(T('Druk 3MF'), T('Podział na kolory i materiały, rozmieszczenie na stołach i zapis plików.'), self.do_druku)
        self.dokumentacja = przycisk(T('Dokumentacja…'), T('Widoki, wnętrze w przekroju, wykaz części, montaż i wszystkie ustawienia projektu '
                                                           'w jednym dokumencie. Zapis do PDF albo HTML.'), self.pokaz_dokumentacje)
        self.glowny = glowny(przycisk(T('Utwórz w dokumencie'), T('Tworzy projekt w aktywnym dokumencie albo zapisuje zmiany edytowanego.'), self.zatwierdz))
        # Jak w pozostałych dodatkach: opis opcji, stan, główny przycisk na całą szerokość, spokojne pod nim.
        rzad = QtWidgets.QHBoxLayout()
        for guzik in (self.rysunki, self.druk, self.dokumentacja):
            rzad.addWidget(guzik)
        pion.addWidget(_opis_opcji(self))
        pion.addWidget(self.stan)
        pion.addWidget(self.glowny)
        pion.addLayout(rzad)
        return ramka

    # --- tryb i galeria ---

    @property
    def jest_zaawansowany(self):
        return self.zaawansowany.isChecked()

    def ustaw_tryb(self, zaawansowany):
        self.tryb.setChecked(zaawansowany)
        self.ustawienia.SetBool('Zaawansowany', zaawansowany)
        if self.edytor is not None:
            self.edytor.ustaw_tryb(zaawansowany)
        self.odswiez()

    def pokaz_galerie(self, widoczna):
        """Galeria i edytor pokazują się na zmianę, bo razem są wyższe niż ekran.

        Gdyby Qt choć przez chwilę policzyło je razem, rozepchnęłoby okno FreeCAD i już go nie zmniejszyło.
        Dlatego najpierw chowamy jedno, od razu przeliczamy układ i dopiero wtedy pokazujemy drugie.
        """
        edytor = [self.naglowek_kroku2, self.edytor] if self.edytor is not None else []
        chowane, pokazywane = (edytor, [self.galeria]) if widoczna or not edytor else ([self.galeria], edytor)
        for widzet in chowane:
            widzet.hide()
        self.widget().layout().activate()
        for widzet in pokazywane:
            widzet.show()
        self.odswiez()

    def _filtruj_galerie(self, tekst):
        if self.galeria.isHidden():
            return
        for grupa in self.grupy:
            grupa.filtruj(tekst.strip())

    # --- projekt ---

    def nowy_projekt(self, klucz):
        self.karta, self.obiekt = klucz, None
        self.zaladuj(KARTY[klucz][1], nastawy_karty(klucz))
        self.komunikat(T('● Nowy projekt: {0}. Ustaw wymiary i naciśnij „Utwórz w dokumencie”.').format(T(KARTY[klucz][3])))

    def edytuj(self, obj):
        klucz = rodzaj_obiektu(obj)
        if klucz is None or obj is self.obiekt:
            return
        self.karta, self.obiekt = None, obj
        self.zaladuj(klucz, rodzaj(klucz).odczytaj(obj))
        self.komunikat(T('● Edytujesz: {0}. Zmiany trafią do dokumentu po „Zapisz zmiany”.').format(obj.Label))

    def zaladuj(self, klucz, nastawy):
        self.szukaj.clear()
        self.pokaz_galerie(False)
        if self.edytor is not None:
            self.edytor.zatrzymaj()
            self.edytor.hide()
            self.edytor.setParent(None)
            self.edytor.deleteLater()
        self.rodzaj = klucz
        self.edytor = rodzaj(klucz).nowy_edytor(nastawy, self.jest_zaawansowany)
        self.miejsce_edytora.addWidget(self.edytor)
        self.pokaz_galerie(False)
        self.odswiez()

    def _porzuc_usuniety(self):
        """Po zamknięciu dokumentu panel nie może dalej trzymać jego obiektu: każde odwołanie kończyłoby się błędem."""
        try:
            self.obiekt is None or self.obiekt.Name
        except ReferenceError:
            self.obiekt = None

    def odswiez(self):
        self._porzuc_usuniety()
        prosty = not self.jest_zaawansowany
        wybrane = T(KARTY[self.karta][3]) if self.karta else (self.obiekt.Label if self.obiekt is not None else '')
        krok = T('Co projektujesz')
        # Nagłówki kroków rysuje wspólny moduł: numer w kółku w trybie prostym, strzałka przy kroku, który da się zwinąć.
        oznacz_krok(self.naglowek_kroku1, f'{krok}: {wybrane}' if wybrane else krok, 1 if prosty else 0, not self.galeria.isHidden())
        oznacz_krok(self.naglowek_kroku2, T('Wymiary, wygląd i kolory') if prosty else T('Wszystkie wymiary i opcje'), 2 if prosty else 0, zwijany=False)
        self.naglowek_kroku2.setVisible(self.edytor is not None and self.galeria.isHidden())
        self.glowny.setText(T('Zapisz zmiany') if self.obiekt is not None else T('Utwórz w dokumencie'))
        self.glowny.setEnabled(self.edytor is not None)
        for guzik in (self.druk, self.rysunki, self.dokumentacja):
            guzik.setEnabled(self.edytor is not None and rodzaj(self.rodzaj).plan is not None)
        if self.edytor is None:
            self.komunikat(T('○ Wybierz, co projektujesz. Zaznaczony w drzewie projekt Statywów otworzy się tu do edycji.'))

    def komunikat(self, tekst):
        self.stan.setText(tekst)

    def zatwierdz(self):
        self._porzuc_usuniety()
        r, dane = rodzaj(self.rodzaj), self.edytor.dane()
        if self.obiekt is not None:
            obj = self.obiekt
            if wykonaj(obj.Document, T('Zmień projekt Statywów'), lambda: (r.ustaw(obj, dane), obj)[1]):
                self.komunikat(T('● Zapisano zmiany: {0}.').format(obj.Label))
            return
        from stw_ustawianie import ustaw_w_dokumencie
        doc, nazwa, podpora = dokument_na_projekt(), T(KARTY[self.karta][3]), None

        def utworz():
            nonlocal podpora
            nowy = r.nowy(doc, dane)
            doc.recompute()                                # miejsce obok innych projektów zależy od gotowego kształtu
            podpora = ustaw_w_dokumencie(self.rodzaj, nowy)
            return nowy
        obj = wykonaj(doc, T('Utwórz projekt Statywów'), utworz)
        if obj is None:
            self.komunikat(T('■ Nie utworzono projektu. Przyczyna jest w oknie błędu i w konsoli raportów.'))
            return
        if r.odczytaj is not None:                         # model odniesienia nie ma czego edytować; panel czeka na następny
            obj.Label = nazwa
            self.obiekt, self.karta = obj, None
        Gui.Selection.clearSelection()                     # zaznaczenie zakrywa kolory części
        widok = Gui.activeDocument().activeView()
        widok.viewAxonometric()
        widok.fitAll()
        self.odswiez()
        self.komunikat(T('● Utworzono: {0}.').format(nazwa) if podpora is None else T('● Utworzono: {0}, ustawiony na: {1}.').format(nazwa, podpora.Label))

    # --- wyniki ---

    def do_druku(self):
        """Eksport bierze to, co widać w panelu, także zanim projekt trafi do dokumentu."""
        from stw_eksport_gui import eksport_dokumentu, eksport_projektu
        if self.edytor is not None and rodzaj(self.rodzaj).plan is not None:
            eksport_projektu(self.rodzaj, self.edytor.dane())
        elif not eksport_dokumentu(App.ActiveDocument):
            self.komunikat(T('▲ Najpierw wybierz projekt z galerii albo zaznacz go w drzewie.'))

    def rysunek(self):
        if self.edytor is None or rodzaj(self.rodzaj).plan is None:
            self.komunikat(T('▲ Najpierw wybierz projekt z galerii albo zaznacz go w drzewie.'))
            return
        from stw_rysunki import pokaz_rysunki
        pokaz_rysunki(self, self.edytor.dane(), self.rodzaj)

    def pokaz_dokumentacje(self):
        if self.edytor is None or rodzaj(self.rodzaj).plan is None:
            self.komunikat(T('▲ Najpierw wybierz projekt z galerii albo zaznacz go w drzewie.'))
            return
        import stw_dokumentacja
        import stw_dokumentacja_wspolna
        from stw_eksport_gui import z_klepsydra
        tytul = T(KARTY[self.karta][3]) if self.karta else self.obiekt.Label
        dane, zapisy = z_klepsydra(lambda: stw_dokumentacja.dokument(self.rodzaj, self.edytor, tytul))
        stw_dokumentacja_wspolna.pokaz(dane, self, zapisy)

    # --- szukanie ---

    def znajdz(self, tekst):
        tekst = tekst.strip().lower()
        if not tekst or self.edytor is None or self.edytor.isHidden():
            return
        trafienia = [(opis, k) for opis, k in self.edytor.wiersze() if tekst in opis.lower()]
        if not trafienia:
            self.komunikat(T('○ Nie ma opcji zawierającej „{0}”.').format(tekst))
            return
        opis, k = trafienia[0]
        if self.edytor.pola[k].widzet.isHidden():
            self.ustaw_tryb(True)
        self.edytor.wskaz(k)
        self.komunikat(T('○ Znaleziono: {0}.').format(opis) + (T(' Innych trafień: {0}.').format(len(trafienia) - 1) if len(trafienia) > 1 else ''))


# ---------------------------------------------------------------- dokument

def dokument_na_projekt():
    """Aktywny dokument, chyba że to stół do druku ze starszej wersji; wtedy nowy."""
    from stw_dokumenty_produkcji import grupy_dokumentu
    doc = App.ActiveDocument
    return App.newDocument('Statywy') if doc is None or grupy_dokumentu(doc) else doc


def wykonaj(doc, nazwa, dzialanie):
    """Przelicza dokument w jednej transakcji; przy błędzie cofa zmiany i pokazuje przyczynę."""
    doc.openTransaction(nazwa)
    try:
        obj = dzialanie()
        doc.recompute()
        if hasattr(obj, 'Stan') and obj.Shape.isNull():
            raise RuntimeError(obj.Stan or T('Nie utworzono geometrii.'))
        doc.commitTransaction()
    except Exception as blad:
        doc.abortTransaction()
        App.Console.PrintError(T("Statywy: {0}\n").format(blad))
        QtWidgets.QMessageBox.critical(Gui.getMainWindow(), T('Błąd generatora'), str(blad))
        return None
    return obj


class _Obserwator:
    """Zaznaczenie projektu w drzewie otwiera go w panelu."""

    def addSelection(self, dokument, obiekt, *_):
        doc = App.getDocument(dokument) if dokument in App.listDocuments() else None
        obj = doc.getObject(obiekt) if doc else None
        if obj is not None and _panel is not None and _panel.isVisible():
            QtCore.QTimer.singleShot(0, lambda: _panel.edytuj(obj))


def pokaz_panel(karta=None, edytuj=None):
    global _panel, _obserwator
    if _panel is None:
        _panel = PanelStatywow(Gui.getMainWindow())
        _obserwator = _Obserwator()
        Gui.Selection.addObserver(_obserwator)
    pokaz_dok(_panel)
    if karta:
        _panel.nowy_projekt(karta)
    if edytuj is not None:
        _panel.edytuj(edytuj)
    return _panel


def ukryj_panel():
    if _panel is not None:
        _panel.hide()
