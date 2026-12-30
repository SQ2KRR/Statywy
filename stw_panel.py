# SPDX-License-Identifier: MIT
"""Panel boczny Statywów według wspólnego standardu dodatków SQ2KRR.

Najpierw wybiera się, co projektujemy (galeria z obrazkami), potem wymiary i opcje.
Edytory wymiarów to dotychczasowe okna, osadzone w panelu: dzięki temu żadna opcja
nie ginie, a podgląd na żywo działa tak jak wcześniej.
"""
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui

from stw_jezyk import T, przycisk_jezyka
from stw_podglad import QtCore, QtGui, QtWidgets
from statywy_wymiary import DOMYSLNE, PARAMETRY, WARIANTY, WERSJA

PREFERENCJE = 'User parameter:BaseApp/Preferences/Mod/Statywy'
GALERIA_KATALOG = Path(__file__).with_name('ikony') / 'galeria'
OBIEKTY = {'statyw': 'KsztaltStopki', 'system': 'RodzajSys', 'mikrofon': 'StylMik', 'uchwyt': 'ZaciskTel'}
# Rodzaj, zmiany względem nastaw domyślnych, nazwa i opis karty.
GALERIA = (
    ('Statyw', (
        ('statyw_mini', 'statyw', {'wariant': 'Mini – do anteny'}, 'Statyw mini', 'Lekki, składany statyw do anteny z gwintem G 1/2.'),
        ('statyw_heavy', 'statyw', {'wariant': 'Heavy duty – cały moletowany'}, 'Heavy duty', 'Ø80, śruby M4, wzmocnienia i molet na wszystkich częściach.'),
        ('statyw_mech', 'statyw', {'wariant': 'Mech'}, 'Mech', 'Nogi z pancerzem w stylu mecha.'),
        ('statyw_taktyczny', 'statyw', {'wariant': 'Taktyczny'}, 'Taktyczny', 'Duże stopki z grubym bieżnikiem.'))),
    ('Uchwyt telefonu', (
        ('tel_przekladnia', 'system', {'RodzajSys': 'Zestaw z uchwytem telefonu', 'MechanizmTelSys': 'Przekładnia zębata i gumka'},
         'Z przekładnią zębatą', 'Obie szczęki rozsuwają się równo dzięki kołu zębatemu i dwóm listwom. Na zacisku stołowym z wysięgnikami.'),
        ('tel_sruba', 'system', {'RodzajSys': 'Zestaw z uchwytem telefonu', 'MechanizmTelSys': 'Śruba w szczelinie'},
         'Ze śrubą', 'Jedna szczęka dosuwana i dokręcana pokrętłem. Na zacisku stołowym z wysięgnikami.'),
        ('tel_statyw', 'uchwyt', {}, 'Na statyw', 'Uchwyt z suwakiem i sprężynami albo śrubą, mocowany na statywie.'))),
    ('Mikrofon', (
        ('mik_studyjny', 'mikrofon', {'StylMik': 'Studyjny – prosty'}, 'Obudowa studyjna', 'Prosta rura z ażurowym koszem na gotową wkładkę.'),
        ('mik_butelka', 'mikrofon', {'StylMik': 'Butelka z okrągłą głowicą'}, 'Butelka', 'Obły korpus, szyjka i okrągła głowica z siatkami.'),
        ('mik_kosz', 'system', {'RodzajSys': 'Zestaw z koszem mikrofonu'}, 'Kosz z zaciskiem', 'Kosz na gotowy mikrofon na zacisku stołowym z wysięgnikami.'))),
    ('Elementy systemowe', (
        ('sys_zacisk', 'system', {'RodzajSys': 'Zacisk stołowy'}, 'Zacisk stołowy', 'Zacisk na blat ze śrubą drukowaną albo stalową.'),
        ('sys_wysiegnik', 'system', {'RodzajSys': 'Wysięgnik'}, 'Wysięgnik', 'Ramię ze złączami M5 na obu końcach.'),
        ('sys_podstawa', 'system', {'RodzajSys': 'Podstawa obrotowa'}, 'Podstawa obrotowa', 'Obrotowa podstawa na wspólnym złączu M5.'),
        ('sys_kosz', 'system', {'RodzajSys': 'Kosz mikrofonu'}, 'Kosz mikrofonu', 'Sam kosz na mikrofon, bez zacisku.'))),
)
KARTY = {karta[0]: karta for _, karty in GALERIA for karta in karty}
NAZWY_RODZAJOW = {'statyw': 'Statyw', 'system': 'Elementy systemowe', 'mikrofon': 'Obudowa mikrofonu', 'uchwyt': 'Uchwyt telefonu'}
_panel = None
_obserwator = None


# ---------------------------------------------------------------- rodzaje projektów

def _modul(rodzaj):
    """Moduły okien importujemy dopiero przy potrzebie: środowisko startuje szybciej."""
    import statywy_gui, stw_mikrofony_gui, stw_system_gui, stw_uchwyty_gui
    return {'statyw': statywy_gui, 'system': stw_system_gui, 'mikrofon': stw_mikrofony_gui, 'uchwyt': stw_uchwyty_gui}[rodzaj]


def nastawy_karty(klucz):
    """Nastawy nowego projektu z karty galerii."""
    _, rodzaj, zmiany, _, _ = KARTY[klucz]
    if rodzaj == 'statyw':
        wymiary, opcje = WARIANTY[zmiany['wariant']]
        return ({**{k: v for k, v, *_ in PARAMETRY}, **wymiary}, {**DOMYSLNE, **opcje}, True)
    if rodzaj == 'system':
        from stw_system import DOMYSLNE_SYS
        return {**DOMYSLNE_SYS, **zmiany}
    if rodzaj == 'mikrofon':
        from stw_mikrofony import DOMYSLNE_MIK
        return {**DOMYSLNE_MIK, **zmiany}
    from stw_uchwyty import DOMYSLNE_TEL
    return dict(DOMYSLNE_TEL)


def nastawy_obiektu(rodzaj, obj):
    if rodzaj == 'statyw':
        from statywy import odczytaj
        wymiary, opcje, _ = odczytaj(obj)
        return wymiary, opcje, bool(obj.GwintRzeczywisty)
    from stw_mikrofony import odczytaj_mikrofon
    from stw_system import odczytaj_system
    from stw_uchwyty import odczytaj_uchwyt
    return {'system': odczytaj_system, 'mikrofon': odczytaj_mikrofon, 'uchwyt': odczytaj_uchwyt}[rodzaj](obj)


def nowy_edytor(rodzaj, nastawy):
    m = _modul(rodzaj)
    if rodzaj == 'statyw':
        return m.OknoStatywu(*nastawy, T('panel'))
    return getattr(m, {'system': 'OknoSystemu', 'mikrofon': 'OknoMikrofonu', 'uchwyt': 'OknoUchwytu'}[rodzaj])(nastawy)


def dane_edytora(rodzaj, edytor):
    if rodzaj == 'statyw':
        q, o, _ = edytor.dane()
        return q, o, edytor.gwint.isChecked()
    return edytor.dane()


def utworz_obiekt(rodzaj, doc, dane):
    nazwa = {'statyw': 'nowy_statyw', 'system': 'nowy_system', 'mikrofon': 'nowy_mikrofon', 'uchwyt': 'nowy_uchwyt'}[rodzaj]
    return getattr(_modul(rodzaj), nazwa)(doc, dane)


def zapisz_obiekt(rodzaj, obj, dane):
    if rodzaj == 'statyw':
        _modul('statyw').ustaw(obj, dane)
        return obj
    from stw_mikrofony import ustaw_mikrofon
    from stw_system import ustaw_system
    from stw_uchwyty import ustaw_uchwyt
    {'system': ustaw_system, 'mikrofon': ustaw_mikrofon, 'uchwyt': ustaw_uchwyt}[rodzaj](obj, dane)
    return obj


def rodzaj_obiektu(obj):
    return next((r for r, cecha in OBIEKTY.items() if hasattr(obj, cecha)), None)


POLECENIA_DRUKU = {'statyw': 'Statywy_Produkcja', 'system': 'Statywy_DrukSystemu', 'mikrofon': 'Statywy_DrukMikrofonu', 'uchwyt': 'Statywy_DrukUchwytu'}


# ---------------------------------------------------------------- osadzanie edytora

class _FiltrEdytora(QtCore.QObject):
    """Kółko myszy przewija panel zamiast zmieniać liczby, a Enter i Esc nie zamykają osadzonego okna."""

    def eventFilter(self, obiekt, zdarzenie):
        typ = zdarzenie.type()
        if typ == QtCore.QEvent.Wheel and isinstance(obiekt, (QtWidgets.QAbstractSpinBox, QtWidgets.QComboBox)) and not obiekt.hasFocus():
            zdarzenie.ignore()
            return True
        if typ == QtCore.QEvent.KeyPress and isinstance(obiekt, QtWidgets.QDialog) and \
                zdarzenie.key() in (QtCore.Qt.Key_Return, QtCore.Qt.Key_Enter, QtCore.Qt.Key_Escape):
            return True
        return False


def osadz(edytor, filtr):
    """Okno dialogowe staje się zwykłym widżetem: podgląd na górze, formularz pod nim, bez OK i Anuluj."""
    edytor.setWindowFlags(QtCore.Qt.Widget)
    edytor._pierwsze_pokazanie = False
    edytor.setMinimumSize(0, 0)
    edytor.installEventFilter(filtr)
    for przyciski in edytor.findChildren(QtWidgets.QDialogButtonBox):
        przyciski.hide()
    dzielnik = edytor.findChild(QtWidgets.QSplitter)
    if dzielnik is not None and dzielnik.count() == 2:
        dzielnik.setOrientation(QtCore.Qt.Vertical)
        dzielnik.insertWidget(0, dzielnik.widget(1))
        dzielnik.setSizes([320, 520])
    for pole in edytor.findChildren(QtWidgets.QAbstractSpinBox) + edytor.findChildren(QtWidgets.QComboBox):
        pole.setFocusPolicy(QtCore.Qt.StrongFocus)
        pole.installEventFilter(filtr)
    edytor.wszystkie.hide()
    return edytor


def wiersze_edytora(edytor):
    """[(opis, pole)] ze wszystkich formularzy edytora; z tego powstaje spis do szukania."""
    wynik = []
    for formularz in edytor.findChildren(QtWidgets.QFormLayout):
        for i in range(formularz.rowCount()):
            etykieta = formularz.itemAt(i, QtWidgets.QFormLayout.LabelRole)
            pole = formularz.itemAt(i, QtWidgets.QFormLayout.FieldRole)
            if etykieta and pole and isinstance(etykieta.widget(), QtWidgets.QLabel) and pole.widget():
                wynik.append((etykieta.widget().text(), pole.widget()))
    return wynik


# ---------------------------------------------------------------- kontrolki panelu

def przycisk(tekst, podpowiedz, akcja=None):
    p = QtWidgets.QPushButton(tekst)
    p.setToolTip(podpowiedz)
    if akcja:
        p.clicked.connect(lambda *_: akcja())
    return p


def galeria(karty, wybrano):
    lista = QtWidgets.QListWidget()
    lista.setViewMode(QtWidgets.QListView.IconMode)
    lista.setIconSize(QtCore.QSize(112, 84))
    lista.setGridSize(QtCore.QSize(128, 122))
    lista.setResizeMode(QtWidgets.QListView.Adjust)
    lista.setMovement(QtWidgets.QListView.Static)
    lista.setWordWrap(True)
    lista.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
    lista.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
    for klucz, _, _, nazwa, opis in karty:
        element = QtWidgets.QListWidgetItem(QtGui.QIcon(str(GALERIA_KATALOG / f'{klucz}.png')), T(nazwa))
        element.setData(QtCore.Qt.UserRole, klucz)
        element.setToolTip(f'<p><b>{T(nazwa)}</b></p><p>{T(opis)}</p>')
        lista.addItem(element)
    lista.setToolTip(T('Kliknij obrazek, żeby zacząć nowy projekt tego rodzaju.'))
    lista.itemClicked.connect(lambda element: wybrano(element.data(QtCore.Qt.UserRole)))
    lista.setFixedHeight(126)
    return lista


class PanelStatywow(QtWidgets.QDockWidget):
    def __init__(self, rodzic):
        super().__init__(T('Statywy'), rodzic)
        self.setObjectName('StatywyPanelBoczny')
        self.ustawienia = App.ParamGet(PREFERENCJE)
        self.filtr = _FiltrEdytora(self)
        self.rodzaj = self.edytor = self.obiekt = self.karta = None
        self.galerie = []
        glowny = QtWidgets.QWidget()
        self.uklad = QtWidgets.QVBoxLayout(glowny)
        self.uklad.setContentsMargins(8, 6, 8, 6)
        for czesc in (self._naglowek(), self._tryb(), self._szukanie(), self._krok_pierwszy()):
            self.uklad.addWidget(czesc)
        self.naglowek_kroku2 = QtWidgets.QLabel()
        self.naglowek_kroku2.setObjectName('KrokPanelu')
        self.naglowek_kroku2.setToolTip(T('Wymiary i opcje wybranego projektu. Podgląd zmienia się razem z nimi.'))
        self.uklad.addWidget(self.naglowek_kroku2)
        self.miejsce_edytora = QtWidgets.QVBoxLayout()
        self.uklad.addLayout(self.miejsce_edytora, 1)
        self.uklad.addWidget(self._stopka())
        self.setWidget(glowny)
        self.setMinimumWidth(380)
        self._styl()
        QtWidgets.QApplication.instance().installEventFilter(self)
        self.ustaw_tryb(self.ustawienia.GetBool('Zaawansowany', False))
        self.odswiez()

    # --- budowa ---

    def _naglowek(self):
        znak = QtWidgets.QLabel()
        znak.setPixmap(QtGui.QIcon(str(Path(__file__).with_name('ikony') / 'statywy.svg')).pixmap(30, 30))
        tytul = QtWidgets.QLabel(f"<b>{T('Statywy')}</b><br><span>{T('Statywy i uchwyty do druku 3D · {0}').format(WERSJA)}</span>")
        self.dymki = przycisk('?', T('Włącza i wyłącza podpowiedzi po najechaniu myszą w tym panelu.'), self._zapamietaj_dymki)
        self.dymki.setCheckable(True)
        self.dymki.setChecked(self.ustawienia.GetBool('Dymki', True))
        wyglad = przycisk(T('Wygląd'), T('Przełącza panel między jasnym i ciemnym.'), self._zmien_wyglad)
        menu = przycisk(T('Menu'), T('Druk, eksport wybranych części i nowy dokument.'))
        menu.setMenu(self._menu(menu))
        rzad = QtWidgets.QWidget()
        uklad = QtWidgets.QHBoxLayout(rzad)
        uklad.setContentsMargins(0, 0, 0, 0)
        for w in (znak, tytul, self.dymki, wyglad, przycisk_jezyka(rzad), menu):
            uklad.addWidget(w)
        uklad.setStretch(1, 1)
        return rzad

    def _menu(self, rodzic):
        menu = QtWidgets.QMenu(rodzic)
        menu.setToolTipsVisible(True)
        for nazwa, podpowiedz, akcja in ((T('Do druku: osobne stoły i 3MF'), T('Układa części edytowanego projektu na stołach i zapisuje 3MF.'), self.do_druku),
                                         (T('Eksportuj wybrane części do 3MF…'), T('Wybór stołów albo pojedynczych części z zaznaczonego projektu.'),
                                          lambda: Gui.runCommand('Statywy_Zapisz3MF')),
                                         (T('Nowy pusty dokument'), T('Następny projekt powstanie w nowym dokumencie.'), lambda: App.newDocument('Statywy'))):
            pozycja = menu.addAction(nazwa)
            pozycja.setToolTip(podpowiedz)
            pozycja.triggered.connect(lambda *_, a=akcja: a())
        return menu

    def _tryb(self):
        ramka = QtWidgets.QWidget()
        uklad = QtWidgets.QHBoxLayout(ramka)
        uklad.setContentsMargins(0, 0, 0, 0)
        self.prosty = przycisk(T('Prosty'), T('Najważniejsze wymiary w ponumerowanych krokach. Pozostałe mają wartości z wybranego wariantu.'),
                               lambda: self.ustaw_tryb(False))
        self.zaawansowany = przycisk(T('Zaawansowany'), T('Wszystkie wymiary, luzy, materiały i ustawienia druku. Zmiany z trybu prostego zostają.'),
                                     lambda: self.ustaw_tryb(True))
        for p in (self.prosty, self.zaawansowany):
            p.setCheckable(True)
            uklad.addWidget(p)
        return ramka

    def _szukanie(self):
        self.szukaj = QtWidgets.QLineEdit()
        self.szukaj.setPlaceholderText(T('Szukaj opcji, np. bieżnik, luz, pokrętło…'))
        self.szukaj.setToolTip(T('Wpisz część nazwy opcji. Panel otworzy jej zakładkę i obrysuje pole.'))
        self.szukaj.setClearButtonEnabled(True)
        self.szukaj.returnPressed.connect(lambda: self.znajdz(self.szukaj.text()))
        return self.szukaj

    def _krok_pierwszy(self):
        ramka = QtWidgets.QWidget()
        uklad = QtWidgets.QVBoxLayout(ramka)
        uklad.setContentsMargins(0, 0, 0, 0)
        self.naglowek_kroku1 = QtWidgets.QToolButton()
        self.naglowek_kroku1.setObjectName('KrokPanelu')
        self.naglowek_kroku1.setToolButtonStyle(QtCore.Qt.ToolButtonTextBesideIcon)
        self.naglowek_kroku1.setArrowType(QtCore.Qt.DownArrow)
        self.naglowek_kroku1.setToolTip(T('Rodzaj i wygląd projektu. Po wyborze lista się zwija; kliknij, żeby ją rozwinąć.'))
        self.naglowek_kroku1.clicked.connect(lambda: self.pokaz_galerie(not self.tresc_galerii.isVisible()))
        uklad.addWidget(self.naglowek_kroku1)
        self.tresc_galerii = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(self.tresc_galerii)
        pion.setContentsMargins(0, 0, 0, 0)
        for grupa, karty in GALERIA:
            etykieta = QtWidgets.QLabel(f'<b>{T(grupa)}</b>')
            etykieta.setToolTip(T(grupa))
            pion.addWidget(etykieta)
            lista = galeria(karty, self.nowy_projekt)
            self.galerie.append(lista)
            pion.addWidget(lista)
        uklad.addWidget(self.tresc_galerii)
        return ramka

    def _stopka(self):
        ramka = QtWidgets.QWidget()
        uklad = QtWidgets.QVBoxLayout(ramka)
        uklad.setContentsMargins(0, 4, 0, 0)
        self.stan = QtWidgets.QLabel()
        self.stan.setWordWrap(True)
        self.stan.setToolTip(T('Stan projektu: ● gotowe, ▲ ostrzeżenie, ■ błąd, ○ informacja.'))
        self.glowny = przycisk(T('Utwórz w dokumencie'), T('Tworzy projekt w aktywnym dokumencie albo zapisuje zmiany edytowanego.'), self.zatwierdz)
        self.glowny.setObjectName('GlownyPrzycisk')
        self.druk = przycisk(T('Do druku (3MF)'), T('Otwiera osobny dokument dla każdego stołu i wybór plików 3MF.'), self.do_druku)
        rzad = QtWidgets.QHBoxLayout()
        rzad.addWidget(self.glowny, 2)
        rzad.addWidget(self.druk, 1)
        uklad.addWidget(self.stan)
        uklad.addLayout(rzad)
        return ramka

    # --- wygląd, podpowiedzi, tryb ---

    def _styl(self):
        ciemny = self.ustawienia.GetString('Motyw', '') == 'ciemny' or (
            self.ustawienia.GetString('Motyw', '') == '' and self.palette().color(QtGui.QPalette.Window).lightness() < 128)
        tlo, tekst, linia = ('#1B1E23', '#E9ECF0', '#30353D') if ciemny else ('#EEF0F3', '#16191E', '#D3D8DE')
        ok = '#52C46E' if ciemny else '#1B7A33'
        self.widget().setStyleSheet(
            f'QWidget {{ background: {tlo}; color: {tekst}; }} '
            f'QListWidget {{ border: 1px solid {linia}; }} '
            f'QListWidget::item:selected {{ background: {ok}; color: #fff; }} '
            f'QToolButton#KrokPanelu, QLabel#KrokPanelu {{ font-weight: bold; border: none; border-bottom: 1px solid {linia}; padding: 3px 0; }} '
            f'QPushButton#GlownyPrzycisk {{ background: {ok}; color: #fff; font-weight: bold; padding: 6px; }}')

    def _zmien_wyglad(self):
        ciemny = self.palette().color(QtGui.QPalette.Window).lightness() < 128
        teraz = self.ustawienia.GetString('Motyw', '') or ('ciemny' if ciemny else 'jasny')
        self.ustawienia.SetString('Motyw', 'jasny' if teraz == 'ciemny' else 'ciemny')
        self._styl()

    def _zapamietaj_dymki(self):
        self.ustawienia.SetBool('Dymki', self.dymki.isChecked())
        self.komunikat(T('○ Podpowiedzi są włączone.') if self.dymki.isChecked() else T('○ Podpowiedzi są wyłączone. Włączysz je przyciskiem „?”.'))

    def eventFilter(self, obiekt, zdarzenie):
        """Gasi dymki tylko w tym panelu; reszta FreeCAD zachowuje swoje."""
        return (zdarzenie.type() == QtCore.QEvent.ToolTip and not self.dymki.isChecked() and isinstance(obiekt, QtWidgets.QWidget)
                and obiekt is not self.dymki and self.isAncestorOf(obiekt))

    @property
    def jest_zaawansowany(self):
        return self.zaawansowany.isChecked()

    def ustaw_tryb(self, zaawansowany):
        self.prosty.setChecked(not zaawansowany)
        self.zaawansowany.setChecked(zaawansowany)
        self.ustawienia.SetBool('Zaawansowany', zaawansowany)
        if self.edytor is not None:
            self.edytor.wszystkie.setChecked(zaawansowany)
        self.odswiez()

    def pokaz_galerie(self, widoczna):
        self.tresc_galerii.setVisible(widoczna)
        self.naglowek_kroku1.setArrowType(QtCore.Qt.DownArrow if widoczna else QtCore.Qt.RightArrow)

    # --- projekt ---

    def nowy_projekt(self, klucz):
        _, rodzaj, _, nazwa, _ = KARTY[klucz]
        self.karta = klucz
        self.obiekt = None
        self.zaladuj(rodzaj, nastawy_karty(klucz))
        self.pokaz_galerie(False)
        self.komunikat(T('● Nowy projekt: {0}. Ustaw wymiary i naciśnij „Utwórz w dokumencie”.').format(T(nazwa)))

    def edytuj(self, obj):
        rodzaj = rodzaj_obiektu(obj)
        if rodzaj is None or obj is self.obiekt:
            return
        self.karta = None
        self.obiekt = obj
        self.zaladuj(rodzaj, nastawy_obiektu(rodzaj, obj))
        self.pokaz_galerie(False)
        self.komunikat(T('● Edytujesz: {0}. Zmiany trafią do dokumentu po „Zapisz zmiany”.').format(obj.Label))

    def zaladuj(self, rodzaj, nastawy):
        if self.edytor is not None:
            # Usunięcie widżetu czeka na pętlę zdarzeń, a do tego czasu jego zegary podglądu nadal by strzelały.
            # Przy szybkim klikaniu kart kilka podglądów liczyłoby się naraz i FreeCAD przestawał odpowiadać.
            for zegar in self.edytor.findChildren(QtCore.QTimer):
                zegar.stop()
            self.edytor.hide()
            self.edytor.blockSignals(True)
            self.edytor.setParent(None)
            self.edytor.deleteLater()
        self.rodzaj = rodzaj
        self.edytor = osadz(nowy_edytor(rodzaj, nastawy), self.filtr)
        self.edytor.wszystkie.setChecked(self.jest_zaawansowany)
        self.miejsce_edytora.addWidget(self.edytor)
        if self.karta and KARTY[self.karta][1] == 'statyw':
            self.edytor.wariant.setCurrentText(KARTY[self.karta][2]['wariant'])
        self.edytor.show()
        self.odswiez()

    def odswiez(self):
        krok = T('1. Co projektujesz') if not self.jest_zaawansowany else T('Co projektujesz')
        wybrane = T(KARTY[self.karta][3]) if self.karta else (self.obiekt.Label if self.obiekt is not None else '')
        self.naglowek_kroku1.setText(f'{krok}: {wybrane}' if wybrane else krok)
        self.naglowek_kroku2.setText(T('2. Wymiary i opcje') if not self.jest_zaawansowany else T('Wszystkie wymiary i opcje'))
        self.naglowek_kroku2.setVisible(self.edytor is not None)
        self.glowny.setEnabled(self.edytor is not None)
        self.glowny.setText(T('Zapisz zmiany') if self.obiekt is not None else T('Utwórz w dokumencie'))
        self.druk.setEnabled(self.obiekt is not None)
        if self.edytor is None:
            self.komunikat(T('○ Wybierz, co projektujesz. Zaznaczony w drzewie projekt Statywów otworzy się tu do edycji.'))

    def komunikat(self, tekst):
        self.stan.setText(tekst)

    def zatwierdz(self):
        from statywy_gui import wykonaj
        from stw_dokumenty_produkcji import grupy_dokumentu
        dane = dane_edytora(self.rodzaj, self.edytor)
        if self.obiekt is not None:
            obj = self.obiekt
            if wykonaj(obj.Document, T('Zmień projekt Statywów'), lambda: zapisz_obiekt(self.rodzaj, obj, dane)):
                self.komunikat(T('● Zapisano zmiany: {0}.').format(obj.Label))
            return
        doc = App.ActiveDocument
        if doc is None or grupy_dokumentu(doc):
            doc = App.newDocument('Statywy')
        obj = wykonaj(doc, T('Utwórz projekt Statywów'), lambda: utworz_obiekt(self.rodzaj, doc, dane))
        if obj is None:
            self.komunikat(T('■ Nie utworzono projektu. Przyczyna jest w oknie błędu i w konsoli raportów.'))
            return
        self.obiekt, self.karta = obj, None
        Gui.Selection.clearSelection()
        widok = Gui.activeDocument().activeView()
        widok.viewAxonometric()
        widok.fitAll()
        self.odswiez()
        self.komunikat(T('● Utworzono: {0}. Dalsze zmiany zapisuje „Zapisz zmiany”.').format(obj.Label))

    def do_druku(self):
        if self.obiekt is None:
            self.komunikat(T('▲ Najpierw utwórz projekt w dokumencie albo zaznacz go w drzewie.'))
            return
        Gui.Selection.clearSelection()
        Gui.Selection.addSelection(self.obiekt)
        Gui.runCommand(POLECENIA_DRUKU[self.rodzaj])

    # --- szukanie ---

    def znajdz(self, tekst):
        tekst = tekst.strip().lower()
        if not tekst or self.edytor is None:
            self.komunikat(T('○ Najpierw wybierz projekt; szukanie przegląda jego opcje.'))
            return
        trafienia = [(opis, pole) for opis, pole in wiersze_edytora(self.edytor) if tekst in opis.lower()]
        if not trafienia:
            self.komunikat(T('○ Nie ma opcji zawierającej „{0}”.').format(tekst))
            return
        opis, pole = trafienia[0]
        if pole.isHidden():
            self.ustaw_tryb(True)
        self._otworz_zakladke(pole)
        QtCore.QTimer.singleShot(60, lambda: self._wskaz(pole))
        self.komunikat(T('○ Znaleziono: {0}.').format(opis) + (T(' Innych trafień: {0}.').format(len(trafienia) - 1) if len(trafienia) > 1 else ''))

    @staticmethod
    def _otworz_zakladke(pole):
        rodzic = pole
        while rodzic is not None:
            nastepny = rodzic.parentWidget()
            if isinstance(nastepny, QtWidgets.QStackedWidget) and isinstance(nastepny.parentWidget(), QtWidgets.QTabWidget):
                nastepny.parentWidget().setCurrentWidget(rodzic)
            rodzic = nastepny

    @staticmethod
    def _wskaz(pole):
        przewijanie = pole.parentWidget()
        while przewijanie is not None and not isinstance(przewijanie, QtWidgets.QScrollArea):
            przewijanie = przewijanie.parentWidget()
        if przewijanie is not None:
            przewijanie.ensureWidgetVisible(pole)
        pole.setFocus()
        stary = pole.styleSheet()
        pole.setStyleSheet(stary + 'border: 2px solid #E65914;')
        QtCore.QTimer.singleShot(1800, lambda: pole.setStyleSheet(stary))


class _Obserwator:
    """Zaznaczenie projektu w drzewie otwiera go w panelu; zastępuje dawne polecenia „Zmień…”."""

    def addSelection(self, dokument, obiekt, *_):
        doc = App.getDocument(dokument) if dokument in App.listDocuments() else None
        obj = doc.getObject(obiekt) if doc else None
        if obj is not None and _panel is not None and _panel.isVisible():
            QtCore.QTimer.singleShot(0, lambda: _panel.edytuj(obj))


def pokaz_panel(karta=None, edytuj=None):
    global _panel, _obserwator
    okno = Gui.getMainWindow()
    pierwszy = _panel is None
    if pierwszy:
        _panel = PanelStatywow(okno)
        _obserwator = _Obserwator()
        Gui.Selection.addObserver(_obserwator)
        okno.addDockWidget(QtCore.Qt.RightDockWidgetArea, _panel)
    _panel.show()
    _panel.raise_()
    if pierwszy:
        # Qt nadaje rozmiar dopiero po ułożeniu doków FreeCAD.
        QtCore.QTimer.singleShot(0, lambda: okno.resizeDocks([_panel], [max(460, round(okno.width()*.32))], QtCore.Qt.Horizontal))
    if karta:
        _panel.nowy_projekt(karta)
    if edytuj is not None:
        _panel.edytuj(edytuj)
    return _panel


def ukryj_panel():
    if _panel is not None:
        _panel.hide()
