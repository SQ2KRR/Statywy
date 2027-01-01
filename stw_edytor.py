# SPDX-License-Identifier: MIT
"""Wspólny edytor projektu w panelu: podgląd z wyborem widoku, a pod nim pola w zwijanych sekcjach.

Statyw, wysięgniki, mikrofon i uchwyt telefonu różnią się tylko opisem pól (`Nastawy`) i tym, co rysują. Dzięki temu
każdy projekt obsługuje się tak samo, a nowe pole wystarczy dopisać w jednym miejscu.
"""
from dataclasses import dataclass, field

import FreeCAD as App

from stw_jezyk import Lista, T
from stw_kolory import KOLORY, ZESTAWY, nazwa_koloru, pola_zestawu
from stw_podglad import Historia, QtCore, QtGui, QtWidgets, Rysunek

PREFERENCJE = 'User parameter:BaseApp/Preferences/Mod/Statywy'
WLASNE_KOLORY, WLASNE_WYMIARY = 'Własne kolory', 'Własne wymiary'
# Pola-skróty: jeden wybór wpisuje wartości do wielu zwykłych pól.
ZESTAW_KOLOROW, GOTOWE = 'ZestawKolorow', 'GotoweWymiary'
OPIS_KOLOROW = T('Wpisuje kolory wszystkich części naraz. Ten sam zestaw w statywie, wysięgniku i mikrofonie daje jeden komplet z tych samych rolek filamentu.')
KAMERY = ((T('Izometria'), -52, 24), (T('Przód'), -90, 0), (T('Bok'), 0, 0), (T('Góra'), -90, 89))


@dataclass(frozen=True)
class Nastawy:
    """Opis pól jednego rodzaju projektu; na jego podstawie powstaje cały formularz."""
    parametry: dict                                        # klucz: (domyślnie, najmniej, najwięcej, opis, podpowiedź)
    opcje: dict                                            # klucz: pozycje listy; para „Nie”, „Tak” staje się polem wyboru
    etykiety: dict
    podpowiedzi: dict
    sekcje: tuple                                          # ((nazwa, czy otwarta na początku, klucze), …)
    podstawowe: frozenset                                  # pola widoczne w trybie prostym
    kolory_rol: dict
    teksty: dict = field(default_factory=dict)             # klucz: (domyślnie, opis, podpowiedź)
    gotowe: dict = field(default_factory=dict)             # nazwa gotowych wymiarów: {klucz: wartość}
    opis_gotowych: tuple = ('', '')                        # etykieta i podpowiedź listy gotowych wymiarów
    liczby: dict = field(default_factory=dict)             # klucz: (przedrostek, przyrostek, miejsca po przecinku, krok), gdy inne niż mm
    automatyczne: frozenset = frozenset()                  # zero znaczy w nich „dobierz sam”


# ---------------------------------------------------------------- pola

@dataclass
class Pole:
    """Kontrolka z etykietą i dwiema funkcjami, dzięki którym reszta edytora nie pyta o jej rodzaj."""
    widzet: object
    czytaj: object
    wpisz: object
    sygnal: object
    opis: str
    etykieta: object = None

    def pokaz(self, widoczne):
        self.widzet.setVisible(widoczne)
        if self.etykieta is not None:
            self.etykieta.setVisible(widoczne)


def pole_liczby(k, n):
    _, dol, gora, opis, _ = n.parametry[k]
    przedrostek, przyrostek, miejsca, krok = n.liczby.get(k, ('', ' mm', 2, 1. if gora > 10 else .05))
    w = QtWidgets.QDoubleSpinBox()
    w.setDecimals(miejsca)
    w.setRange(dol, gora)
    w.setSingleStep(krok)
    w.setPrefix(przedrostek)
    w.setSuffix(przyrostek)
    w.setKeyboardTracking(False)
    if k in n.automatyczne:
        w.setSpecialValueText(T('Automatyczny'))
    return Pole(w, w.value, w.setValue, w.valueChanged, opis)


# Bez pierwszej reguły rozwinięta lista wygląda jak menu: tło bierze z motywu FreeCAD, a litery z panelu,
# i w ciemnym panelu przy jasnym FreeCAD nie da się jej przeczytać.
STYL_LIST = 'QComboBox { combobox-popup: 0; } QComboBox QAbstractItemView::item { min-height: 22px; padding: 0 4px; }\n'


def lista_wyboru(pozycje):
    w = Lista()
    w.addItems(pozycje)
    # Długie nazwy nie mogą rozpychać panelu; w rozwiniętej liście widać je w całości.
    w.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
    w.setMinimumContentsLength(8)
    w.view().setTextElideMode(QtCore.Qt.ElideNone)
    w.setItemDelegate(QtWidgets.QStyledItemDelegate(w))      # zwykły delegat listy pomija wysokość wiersza z arkusza stylów
    return w


def probka(kolory, szer=18, wys=18):
    """Ikona z paskami kolorów obok siebie."""
    obraz = QtGui.QPixmap(szer, wys)
    obraz.fill(QtCore.Qt.transparent)
    p = QtGui.QPainter(obraz)
    for i, kolor in enumerate(kolory):
        p.fillRect(round(i*szer/len(kolory)), 0, round(szer/len(kolory)), wys, QtGui.QColor.fromRgbF(*kolor[:3]))
    p.setPen(QtGui.QColor(128, 128, 128))
    p.drawRect(0, 0, szer-1, wys-1)
    p.end()
    ikona = QtGui.QIcon(obraz)
    # Bez tego Qt barwi próbkę w zaznaczonym wierszu kolorem podświetlenia i grafitowy wygląda na niebieski.
    ikona.addPixmap(obraz, QtGui.QIcon.Selected)
    return ikona


def pole_listy(k, n):
    pozycje = n.opcje[k]
    if pozycje == ['Nie', 'Tak']:
        w = QtWidgets.QCheckBox(n.etykiety[k])
        return Pole(w, lambda: 'Tak' if w.isChecked() else 'Nie', lambda v: w.setChecked(v == 'Tak'), w.toggled, n.etykiety[k])
    w = lista_wyboru(pozycje)
    if pozycje == list(KOLORY):
        for i, nazwa in enumerate(pozycje):
            w.setItemIcon(i, probka([KOLORY[nazwa]]))
    return Pole(w, w.currentText, w.setCurrentText, w.currentTextChanged, n.etykiety[k])


def pole_tekstu(k, n):
    w = QtWidgets.QLineEdit()
    w.setMaxLength(10)
    # Litery wycina się z plastiku, więc istnieją tylko wielkie; zamiana od razu pokazuje, co będzie na tabliczce.
    w.textEdited.connect(lambda tekst: (w.setText(tekst.upper()), w.setCursorPosition(len(tekst))))
    return Pole(w, w.text, w.setText, w.textChanged, n.teksty[k][1])


class Sekcja(QtWidgets.QWidget):
    """Zwijana grupa pól. Etykiety i pola dzielą szerokość w stałej proporcji, więc wszystkie sekcje mają równe kolumny."""
    stan = {}                                              # zwinięte i otwarte sekcje pamiętamy do zamknięcia programu

    def __init__(self, nazwa, otwarta):
        super().__init__()
        self.nazwa = nazwa
        self.naglowek = QtWidgets.QToolButton()
        self.naglowek.setObjectName('NaglowekSekcji')
        self.naglowek.setText(nazwa)
        self.naglowek.setToolTip(T('Kliknij, żeby zwinąć albo rozwinąć tę grupę.'))
        self.naglowek.setToolButtonStyle(QtCore.Qt.ToolButtonTextBesideIcon)
        self.naglowek.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        self.naglowek.clicked.connect(lambda: self.otworz(self.tresc.isHidden()))
        self.tresc = QtWidgets.QWidget()
        self.siatka = QtWidgets.QGridLayout(self.tresc)
        self.siatka.setContentsMargins(4, 4, 4, 8)
        self.siatka.setVerticalSpacing(5)
        self.siatka.setColumnStretch(0, 9)
        self.siatka.setColumnStretch(1, 11)
        pion = QtWidgets.QVBoxLayout(self)
        pion.setContentsMargins(0, 0, 0, 0)
        pion.setSpacing(0)
        pion.addWidget(self.naglowek)
        pion.addWidget(self.tresc)
        self.otworz(self.stan.get(nazwa, otwarta))

    def otworz(self, tak):
        self.stan[self.nazwa] = tak
        self.tresc.setVisible(tak)
        self.naglowek.setArrowType(QtCore.Qt.DownArrow if tak else QtCore.Qt.RightArrow)

    def dodaj(self, pole, podpowiedz):
        wiersz = self.siatka.rowCount()
        pole.widzet.setToolTip(podpowiedz)
        if isinstance(pole.widzet, QtWidgets.QCheckBox):
            self.siatka.addWidget(pole.widzet, wiersz, 0, 1, 2)
            return
        pole.widzet.setMinimumWidth(20)
        pole.widzet.setSizePolicy(QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Fixed)
        pole.etykieta = QtWidgets.QLabel(pole.opis)
        pole.etykieta.setWordWrap(True)
        pole.etykieta.setMinimumWidth(20)
        pole.etykieta.setToolTip(podpowiedz)
        self.siatka.addWidget(pole.etykieta, wiersz, 0)
        self.siatka.addWidget(pole.widzet, wiersz, 1)


class _BezKolka(QtCore.QObject):
    """Kółko myszy przewija panel, zamiast zmieniać liczbę, nad którą akurat stoi kursor."""

    def eventFilter(self, obiekt, zdarzenie):
        if zdarzenie.type() != QtCore.QEvent.Wheel or obiekt.hasFocus():
            return False
        zdarzenie.ignore()
        return True


# ---------------------------------------------------------------- edytor

class Edytor(QtWidgets.QWidget):
    """Klasy pochodne podają `NASTAWY` i odpowiadają na pytania: jakie widoki, jakie bryły, jaki opis."""
    NASTAWY = None
    KAMERA = (-52., 24.)
    podzial = None                                         # proporcje podglądu i pól, wspólne dla wszystkich projektów

    def __init__(self, nastawy, zaawansowany=False):
        super().__init__()
        self.pola, self.skroty, self.sekcje, self.nazwy_widokow = {}, {}, [], None
        self.zaawansowany, self.wpisywanie, self.historia = zaawansowany, False, None
        self.filtr = _BezKolka(self)
        self.czas = QtCore.QTimer(self, singleShot=True, interval=350, timeout=self.rysuj)
        self.opis_wyniku = QtWidgets.QPlainTextEdit()
        self.opis_wyniku.setReadOnly(True)
        self.opis_wyniku.setMinimumHeight(60)
        self.opis_wyniku.setToolTip(T('Wymiary po dopasowaniu, potrzebne śruby, filamenty i uwagi montażowe.'))
        self.dzielnik = QtWidgets.QSplitter(QtCore.Qt.Vertical)
        self.dzielnik.setChildrenCollapsible(False)
        for czesc in (self._podglad(), self._formularz(), self.opis_wyniku):
            self.dzielnik.addWidget(czesc)
        self.dzielnik.setSizes(Edytor.podzial or [450, 380, 90])
        self.dzielnik.splitterMoved.connect(lambda *_: setattr(Edytor, 'podzial', self.dzielnik.sizes()))
        pion = QtWidgets.QVBoxLayout(self)
        pion.setContentsMargins(0, 0, 0, 0)
        pion.addWidget(self.dzielnik)
        self.wpisz(nastawy)
        self.historia = Historia(self.dane())
        self._zmieniono()

    # --- to nadpisują edytory ---

    def potrzebne(self, p):
        """Pola, które przy obecnym wyborze coś zmieniają."""
        return self.wszystkie

    def pola_widoku(self, widok):
        """Pola jednej części, gdy wybrano ją w liście widoków; None oznacza wszystkie."""
        return None

    def widoki(self, p):
        """[(nazwa na ekranie, klucz)]"""
        raise NotImplementedError

    def pierwszy_widok(self, p):
        """Klucz widoku po otwarciu projektu; None oznacza pierwszy z listy."""
        return None

    def bryly(self, widok, p, dokladnie):
        """[(bryła, kolor)] do podglądu"""
        raise NotImplementedError

    def opis(self, p):
        """Wiersze podsumowania."""
        raise NotImplementedError

    def czesci(self, p):
        """Części projektu, z których powstaje spis filamentów."""
        raise NotImplementedError

    def dorysowac(self, widok, p):
        """Czy po szybkim podglądzie od razu policzyć dokładny; opłaca się tylko dla pojedynczej części."""
        return False

    def pod_podgladem(self):
        return []

    # --- budowa ---

    def _podglad(self):
        ramka = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(ramka)
        pion.setContentsMargins(0, 0, 0, 0)
        pion.setSpacing(5)
        self.widok = lista_wyboru([])
        self.widok.setToolTip(T('Całość, widok rozsunięty albo jedna część.'))
        self.widok.currentIndexChanged.connect(self._wybrano_widok)
        self.dokladnie = QtWidgets.QCheckBox(T('Dokładnie'))
        self.dokladnie.setToolTip(T('Rysuje prawdziwe gwinty i molet. Liczy się wyraźnie dłużej.'))
        self.dokladnie.toggled.connect(lambda *_: self.czas.start())
        gora = QtWidgets.QHBoxLayout()
        gora.addWidget(self.widok, 1)
        gora.addWidget(self.dokladnie)
        self.rysunek = Rysunek(self, *self.KAMERA)
        pion.addLayout(gora)
        pion.addWidget(self.rysunek, 1)
        pion.addLayout(self._pasek_kamery())
        for widzet in self.pod_podgladem():
            pion.addWidget(widzet)
        return ramka

    def _pasek_kamery(self):
        rzad = QtWidgets.QHBoxLayout()
        rzad.setSpacing(4)
        for nazwa, azymut, elewacja in KAMERY:
            guzik = QtWidgets.QToolButton()
            guzik.setObjectName('MalyPrzycisk')
            guzik.setText(nazwa)
            guzik.setToolTip(T('Ustawia podgląd: ')+nazwa.lower()+'.')
            guzik.clicked.connect(lambda *_, a=azymut, e=elewacja: self.rysunek.widok(a, e))
            rzad.addWidget(guzik)
        rzad.addStretch(1)
        self.cofnij, self.ponow = QtWidgets.QToolButton(), QtWidgets.QToolButton()
        for guzik, znak, dymek, kierunek in ((self.cofnij, '↶', T('Cofnij: wraca do poprzednich nastaw. Dokument zmienia się dopiero po zapisaniu.'), -1),
                                             (self.ponow, '↷', T('Ponów: przywraca cofnięte nastawy.'), 1)):
            guzik.setObjectName('MalyPrzycisk')
            guzik.setText(znak)
            guzik.setToolTip(dymek)
            guzik.clicked.connect(lambda *_, k=kierunek: self.krok(k))
            rzad.addWidget(guzik)
        return rzad

    def _formularz(self):
        panel = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(panel)
        pion.setContentsMargins(0, 0, 6, 0)
        pion.setSpacing(2)
        for nazwa, otwarta, klucze in self.NASTAWY.sekcje:
            sekcja = Sekcja(nazwa, otwarta)
            for k in klucze:
                self._dodaj(sekcja, k)
            self.sekcje.append((sekcja, klucze))
            pion.addWidget(sekcja)
        pion.addStretch(1)
        przewijanie = QtWidgets.QScrollArea()
        przewijanie.setWidgetResizable(True)
        przewijanie.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        przewijanie.setMinimumHeight(120)
        przewijanie.setWidget(panel)
        self.przewijanie = przewijanie
        return przewijanie

    def _dodaj(self, sekcja, k):
        n = self.NASTAWY
        if k in (ZESTAW_KOLOROW, GOTOWE):
            self.skroty[k] = pole = self._skrot(k)
            sekcja.dodaj(pole, OPIS_KOLOROW if k == ZESTAW_KOLOROW else n.opis_gotowych[1])
            return
        rodzaj = pole_liczby if k in n.parametry else pole_tekstu if k in n.teksty else pole_listy
        self.pola[k] = pole = rodzaj(k, n)
        sekcja.dodaj(pole, n.podpowiedzi[k])
        pole.sygnal.connect(self._zmieniono)
        if isinstance(pole.widzet, (QtWidgets.QAbstractSpinBox, QtWidgets.QComboBox)):
            pole.widzet.setFocusPolicy(QtCore.Qt.StrongFocus)
            pole.widzet.installEventFilter(self.filtr)

    def _skrot(self, k):
        """Lista, której wybór wpisuje wartości do wielu pól; pierwsza pozycja oznacza nastawy własne."""
        n = self.NASTAWY
        if k == GOTOWE:
            lista, opis = lista_wyboru([WLASNE_WYMIARY, *n.gotowe]), n.opis_gotowych[0]
        else:
            lista, opis = lista_wyboru([WLASNE_KOLORY, *ZESTAWY]), T('Zestaw kolorów')
            lista.setIconSize(QtCore.QSize(54, 18))
            for i, nazwa in enumerate(ZESTAWY, 1):
                kolory = dict.fromkeys(pola_zestawu(nazwa, n.kolory_rol).values())
                lista.setItemIcon(i, probka([KOLORY[x] for x in kolory], 54))
        lista.installEventFilter(self.filtr)
        lista.setFocusPolicy(QtCore.Qt.StrongFocus)
        lista.activated.connect(lambda *_: self._wybrano_skrot(k, lista.currentText()))
        return Pole(lista, lista.currentText, lista.setCurrentText, lista.currentTextChanged, opis)

    # --- wartości ---

    def dane(self):
        return {k: pole.czytaj() for k, pole in self.pola.items()}

    def wpisz(self, zmiany):
        """Kilka pól naraz jako jeden krok historii."""
        self.wpisywanie = True
        try:
            for k, v in zmiany.items():
                self.pola[k].wpisz(v)
        finally:
            self.wpisywanie = False
        self._zmieniono()

    def krok(self, kierunek):
        self.wpisz(self.historia.krok(kierunek))

    def _zestawy(self, k):
        """{nazwa pozycji: {pole: wartość}} listy-skrótu."""
        n = self.NASTAWY
        return n.gotowe if k == GOTOWE else {nazwa: pola_zestawu(nazwa, n.kolory_rol) for nazwa in ZESTAWY}

    def _wybrano_skrot(self, k, nazwa):
        zmiany = self._zestawy(k).get(nazwa)
        if zmiany and k == ZESTAW_KOLOROW:
            # Następny projekt zacznie od tych samych rolek filamentu.
            App.ParamGet(PREFERENCJE).SetString('ZestawKolorow', nazwa)
        if zmiany:
            self.wpisz(zmiany)
        self.odswiez_pola()

    def _pokaz_skroty(self, p):
        """Lista gotowych nastaw pokazuje ich nazwę, dopóki pola się z nimi zgadzają."""
        for k, pole in self.skroty.items():
            zgodne = [nazwa for nazwa, zmiany in self._zestawy(k).items() if all(p[x] == v for x, v in zmiany.items())]
            if pole.czytaj() not in zgodne:
                pole.wpisz(zgodne[0] if zgodne else WLASNE_WYMIARY if k == GOTOWE else WLASNE_KOLORY)

    def _zmieniono(self, *_):
        if self.wpisywanie or self.historia is None:
            return
        p = self.dane()
        self.historia.zapisz(p)
        self.cofnij.setEnabled(self.historia.mozna(-1))
        self.ponow.setEnabled(self.historia.mozna(1))
        self._pokaz_skroty(p)
        self.odswiez_pola()
        self.czas.start()

    # --- widoczność pól ---

    def ustaw_tryb(self, zaawansowany):
        self.zaawansowany = zaawansowany
        self.odswiez_pola()

    @property
    def wszystkie(self):
        return {*self.pola, *self.skroty}

    def odswiez_pola(self):
        potrzebne, zakres = self.potrzebne(self.dane()), self.pola_widoku(self.widok.currentData())
        widoczne = {k for k in self.wszystkie if k in potrzebne and self._widoczne(k, zakres)}
        for k, pole in {**self.pola, **self.skroty}.items():
            pole.pokaz(k in widoczne)
        for sekcja, klucze in self.sekcje:
            sekcja.setVisible(any(k in widoczne for k in klucze))

    def _widoczne(self, k, zakres):
        if zakres is not None:
            return k in zakres
        kolory = {x for pola in self.NASTAWY.kolory_rol.values() for x in pola}
        if k in kolory and not self.zaawansowany:
            # W trybie prostym kolory wybiera się zestawem; pojedyncze pola są potrzebne dopiero przy własnych.
            return self.skroty[ZESTAW_KOLOROW].czytaj() == WLASNE_KOLORY
        return self.zaawansowany or k in self.NASTAWY.podstawowe or k in self.skroty

    def wiersze(self):
        """[(opis, klucz)] pól, które przy obecnym wyborze coś zmieniają; z tego korzysta szukanie."""
        potrzebne = self.potrzebne(self.dane())
        return [(pole.opis, k) for k, pole in self.pola.items() if k in potrzebne]

    def wskaz(self, k):
        """Otwiera sekcję z polem, przewija do niego i na chwilę je obrysowuje."""
        from stw_wyglad import barwy
        sekcja = next(s for s, klucze in self.sekcje if k in klucze)
        sekcja.otworz(True)
        pole = self.pola[k]
        pole.pokaz(True)
        sekcja.show()
        QtCore.QTimer.singleShot(60, pole.widzet, lambda: self.przewijanie.ensureWidgetVisible(pole.widzet))
        pole.widzet.setFocus()
        pole.widzet.setStyleSheet(f"border: 2px solid {barwy()['uwaga']};")
        QtCore.QTimer.singleShot(1800, pole.widzet, lambda: pole.widzet.setStyleSheet(''))

    # --- podgląd ---

    def _wybrano_widok(self, *_):
        self.odswiez_pola()
        self.czas.stop()
        self.rysuj()

    def _ustaw_widoki(self, p):
        """Lista części zależy od nastaw, więc odświeża się razem z nimi i zachowuje wybór, jeśli nadal istnieje."""
        widoki = self.widoki(p)
        if widoki == self.nazwy_widokow:
            return
        wybrany = self.pierwszy_widok(p) if self.nazwy_widokow is None else self.widok.currentData()
        self.nazwy_widokow = widoki
        self.widok.blockSignals(True)
        self.widok.clear()
        for nazwa, klucz in widoki:
            self.widok.addItem(nazwa, klucz)
        self.widok.setCurrentIndex(max(0, self.widok.findData(wybrany)))
        self.widok.blockSignals(False)

    def rysuj(self):
        p = self.dane()
        try:
            self._ustaw_widoki(p)
            widok = self.widok.currentData()
            self.rysunek.ustaw(self.bryly(widok, p, self.dokladnie.isChecked()))
            self.opis_wyniku.setPlainText('\n'.join(self.opis(p)+self._spis_filamentow(p)))
        except Exception as blad:                          # zły wymiar albo kształt, którego OpenCASCADE nie umie zbudować
            self.rysunek.blad(str(blad))
            self.opis_wyniku.setPlainText(T('Błąd geometrii: ')+str(blad))
            return
        if not self.dokladnie.isChecked() and self.dorysowac(widok, p):
            QtCore.QTimer.singleShot(60, self, lambda: self._dorysuj(widok, p))

    def _dorysuj(self, widok, p):
        """Drugi krok podglądu części; pomijany, jeśli w międzyczasie zmieniły się nastawy albo wybór."""
        if self.isVisible() and widok == self.widok.currentData() and p == self.dane():
            self.rysunek.ustaw(self.bryly(widok, p, True))

    def _spis_filamentow(self, p):
        filamenty = list(dict.fromkeys(f'{c.material} {T(nazwa_koloru(c.kolor)).lower()}' for c in self.czesci(p)))
        return [T('Filamenty ({0}): {1}.').format(len(filamenty), ', '.join(filamenty))] if filamenty else []

    def zatrzymaj(self):
        """Usunięcie widżetu czeka na pętlę zdarzeń, a do tego czasu jego zegary nadal liczyłyby podgląd."""
        for zegar in self.findChildren(QtCore.QTimer):
            zegar.stop()
