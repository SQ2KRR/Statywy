# SPDX-License-Identifier: MIT
"""Okno eksportu: podział części na pliki według kolorów, podgląd stołów i zapis 3MF."""
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui
import Part

from stw_dokumenty_produkcji import CZERWONY, grupy_dokumentu, plan_z_dokumentu, utworz_dokumenty
from stw_edytor import probka
from stw_jezyk import T
from stw_kolory import nazwa_koloru
from stw_podglad import QtCore, QtGui, QtWidgets, Rysunek
from stw_produkcja import eksportuj_plan, nowy_folder_eksportu, wybierz_czesci
from stw_projekty import PREFERENCJE, rodzaj, rodzaj_obiektu
from stw_wyglad import barwy, glowny, ubierz

# Wartość opcji „Grupowanie”: nazwa na ekranie i wyjaśnienie, co z niej wynika przy drukarce.
PODZIALY = {
    'Według materiału i koloru': (T('Osobny plik na każdy kolor'), T('Każdy plik to jeden filament. Drukujesz je po kolei, na dowolnej drukarce, i nie tracisz plastiku na zmiany koloru.')),
    'Według materiału': (T('Jeden plik ze wszystkimi kolorami'), T('Po jednym pliku na materiał. Bambu Studio i OrcaSlicer same przypiszą części do filamentów; drukarka musi mieć podajnik, na przykład AMS.')),
    'Według koloru': (T('Według koloru, bez podziału na materiały'), T('Jeden plik na kolor. Gdy różne materiały mają ten sam kolor, trafią razem, więc zmienisz im filament w slicerze.')),
    'Wspólny stół': (T('Wszystkie części razem'), T('Bez podziału: do obejrzenia całości albo do ułożenia po swojemu w slicerze.')),
}


def styl_okna(k):
    """We wspólnym wyglądzie zaznaczony przełącznik robił się kwadratem, a wiersz listy miał jaskrawy kolor systemowy."""
    return (f"QRadioButton::indicator:checked {{ width: 6px; height: 6px; border: 6px solid {k['akcent']}; border-radius: 9px; background: {k['powierzchnia']}; }}"
            f"QTreeWidget::item:selected, QTreeWidget::branch:selected {{ background: {k['odcien']}; color: {k['tekst']}; }}")


def z_klepsydra(dzialanie):
    QtWidgets.QApplication.setOverrideCursor(QtCore.Qt.WaitCursor)
    try:
        return dzialanie()
    finally:
        QtWidgets.QApplication.restoreOverrideCursor()


def odmiana_czesci(n):
    """„1 część”, „3 części”, „12 części”; w tłumaczeniach wystarczy jedna forma mnoga."""
    return T('1 część') if n == 1 else T('{0} części').format(n)


class OknoEksportu(QtWidgets.QDialog):
    """`plan_dla(podział)` zwraca stoły, więc zmiana podziału od razu układa części na nowo."""

    def __init__(self, rodzic, plan_dla, podzial, stol, zaznaczone=None, nawisy=False):
        super().__init__(rodzic)
        self.setWindowTitle(T('Pliki do druku'))
        self.plan_dla, self.stol, self.zaznaczone, self.nawisy = plan_dla, stol, zaznaczone, nawisy
        self.ustawienia = App.ParamGet(PREFERENCJE)
        self.plan, self.elementy, self.podzialy = [], {}, {}
        pion = QtWidgets.QVBoxLayout(self)
        if podzial:
            pion.addWidget(self._wybor_podzialu(podzial))
        srodek = QtWidgets.QSplitter(QtCore.Qt.Horizontal)
        srodek.addWidget(self._lista())
        srodek.addWidget(self._podglad())
        srodek.setSizes([430, 470])
        srodek.setChildrenCollapsible(False)
        pion.addWidget(srodek, 1)
        pion.addLayout(self._dodatki())
        pion.addWidget(self._przyciski())
        ubierz(self, styl_okna)
        self.resize(940, 700)
        self.uloz(podzial)

    # --- budowa ---

    def _wybor_podzialu(self, podzial):
        ramka = QtWidgets.QWidget()
        siatka = QtWidgets.QGridLayout(ramka)
        siatka.setContentsMargins(0, 0, 0, 0)
        for i, (klucz, (nazwa, opis)) in enumerate(PODZIALY.items()):
            guzik = QtWidgets.QRadioButton(nazwa)
            guzik.setToolTip(opis)
            guzik.setChecked(klucz == podzial)
            guzik.toggled.connect(lambda tak, k=klucz: self.uloz(k) if tak else None)
            self.podzialy[klucz] = guzik
            siatka.addWidget(guzik, i//2, i % 2)
        self.wyjasnienie = QtWidgets.QLabel()
        self.wyjasnienie.setWordWrap(True)
        self.wyjasnienie.setMinimumHeight(2*self.wyjasnienie.fontMetrics().lineSpacing())
        siatka.addWidget(self.wyjasnienie, 2, 0, 1, 2)
        return ramka

    def _lista(self):
        self.drzewo = QtWidgets.QTreeWidget()
        self.drzewo.setHeaderLabels([T('Plik i części'), T('Materiał'), T('Kolor')])
        self.drzewo.setIconSize(QtCore.QSize(54, 16))
        self.drzewo.setToolTip(T('Zaznaczone części trafią do plików. Kliknij plik, żeby zobaczyć jego stół.'))
        for i, tryb in enumerate(('Stretch', 'ResizeToContents', 'ResizeToContents')):
            self.drzewo.header().setSectionResizeMode(i, getattr(QtWidgets.QHeaderView, tryb))
        self.drzewo.header().setStretchLastSection(False)
        self.drzewo.itemChanged.connect(self._zmieniono)
        self.drzewo.currentItemChanged.connect(self._pokaz_stol)
        ramka = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(ramka)
        pion.setContentsMargins(0, 0, 0, 0)
        pion.addWidget(self.drzewo, 1)
        rzad = QtWidgets.QHBoxLayout()
        for tekst, dymek, tak in ((T('Zaznacz wszystko'), T('Zaznacza wszystkie części do eksportu.'), True), (T('Odznacz wszystko'), T('Czyści wybór.'), False)):
            guzik = QtWidgets.QPushButton(tekst)
            guzik.setToolTip(dymek)
            guzik.clicked.connect(lambda *_, t=tak: self.zaznacz(t))
            rzad.addWidget(guzik)
        pion.addLayout(rzad)
        return ramka

    def _podglad(self):
        ramka = QtWidgets.QWidget()
        pion = QtWidgets.QVBoxLayout(ramka)
        pion.setContentsMargins(0, 0, 0, 0)
        self.rysunek = Rysunek(self, -90., 74.)            # prawie z góry, bo z boku wysokie części wystają poza rysunek stołu
        self.opis_stolu = QtWidgets.QLabel()
        self.opis_stolu.setWordWrap(True)
        pion.addWidget(self.rysunek, 1)
        pion.addWidget(self.opis_stolu)
        return ramka

    def _dodatki(self):
        rzad = QtWidgets.QHBoxLayout()
        self.stl = self._pole(T('Także osobne STL'), T('Zapisuje też każdą część jako STL w podkatalogu STL.'), 'EksportStl', True)
        self.osobne = self._pole(T('Także 3MF na każdą część'), T('Przydatne, gdy każdą część chcesz ułożyć w slicerze samodzielnie. Pliki trafią do podkatalogu Osobne_3MF.'), 'EksportOsobne', False)
        self.dokumenty = self._pole(T('Otwórz stoły w FreeCAD'), T('Każdy stół otworzy się jako osobny dokument; można w nim przesunąć części i wyeksportować je jeszcze raz.'), 'EksportDokumenty', False)
        for pole in (self.stl, self.osobne, self.dokumenty):
            rzad.addWidget(pole)
        rzad.addStretch(1)
        return rzad

    def _pole(self, tekst, dymek, klucz, domyslnie):
        pole = QtWidgets.QCheckBox(tekst)
        pole.setToolTip(dymek)
        pole.setChecked(self.ustawienia.GetBool(klucz, domyslnie))
        pole.toggled.connect(lambda tak: self.ustawienia.SetBool(klucz, tak))
        return pole

    def _przyciski(self):
        ramka = QtWidgets.QWidget()
        rzad = QtWidgets.QHBoxLayout(ramka)
        rzad.setContentsMargins(0, 0, 0, 0)
        self.podsumowanie = QtWidgets.QLabel()
        self.podsumowanie.setWordWrap(True)
        anuluj = QtWidgets.QPushButton(T('Anuluj'))
        anuluj.setToolTip(T('Zamyka okno bez zapisywania plików.'))
        anuluj.clicked.connect(self.reject)
        self.zapisz = glowny(QtWidgets.QPushButton(T('Zapisz pliki 3MF…')))
        self.zapisz.setToolTip(T('Pyta o katalog i zapisuje w nim nowy folder z plikami.'))
        self.zapisz.setDefault(True)
        self.zapisz.clicked.connect(self.accept)
        rzad.addWidget(self.podsumowanie, 1)
        rzad.addWidget(anuluj)
        rzad.addWidget(self.zapisz)
        return ramka

    # --- treść ---

    def uloz(self, podzial):
        if podzial:
            self.wyjasnienie.setText(PODZIALY[podzial][1])
        self.plan = z_klepsydra(lambda: self.plan_dla(podzial))
        self.drzewo.blockSignals(True)
        self.drzewo.clear()
        self.elementy = {}
        for nazwa, grupa in self.plan:
            self._dodaj_plik(nazwa, grupa)
        self.drzewo.blockSignals(False)
        self.drzewo.setCurrentItem(self.drzewo.topLevelItem(0))
        self._zmieniono()

    def _dodaj_plik(self, nazwa, grupa):
        kolory = list(dict.fromkeys(c.kolor for c in grupa))
        filamenty = list(dict.fromkeys((c.material, c.kolor) for c in grupa))
        opis = opis_filamentu(*filamenty[0]) if len(filamenty) == 1 else T('Filamenty: {0}').format(len(filamenty))
        plik = QtWidgets.QTreeWidgetItem(self.drzewo, [f'{opis} · {odmiana_czesci(len(grupa))}', '', ''])
        plik.setIcon(0, probka(kolory, 54, 16))
        plik.setToolTip(0, nazwa)
        plik.setData(0, QtCore.Qt.UserRole, nazwa)
        plik.setFlags(plik.flags() | QtCore.Qt.ItemIsUserCheckable | QtCore.Qt.ItemIsAutoTristate)
        for c in grupa:
            czesc = QtWidgets.QTreeWidgetItem(plik, [c.nazwa.replace('_', ' '), c.material, T(nazwa_koloru(c.kolor))])
            czesc.setIcon(2, probka([c.kolor], 16, 16))
            czesc.setFlags(czesc.flags() | QtCore.Qt.ItemIsUserCheckable)
            wybrana = self.zaznaczone is None or (nazwa, c.nazwa) in self.zaznaczone
            czesc.setCheckState(0, QtCore.Qt.Checked if wybrana else QtCore.Qt.Unchecked)
            self.elementy[nazwa, c.nazwa] = czesc

    def wybrany_plan(self):
        return wybierz_czesci(self.plan, [k for k, e in self.elementy.items() if e.checkState(0) == QtCore.Qt.Checked])

    def zaznacz(self, tak):
        self.drzewo.blockSignals(True)
        for e in self.elementy.values():
            e.setCheckState(0, QtCore.Qt.Checked if tak else QtCore.Qt.Unchecked)
        self.drzewo.blockSignals(False)
        self._zmieniono()

    def _zmieniono(self, *_):
        plan = self.wybrany_plan()
        czesci = [c for _, grupa in plan for c in grupa]
        filamenty = len({(c.material, c.kolor) for c in czesci})
        self.podsumowanie.setText(T('Do zapisu – pliki 3MF: {0}, części: {1}, filamenty: {2}.').format(len(plan), len(czesci), filamenty))
        self.zapisz.setEnabled(bool(czesci))
        self._pokaz_stol()

    def _pokaz_stol(self, *_):
        """Stół zaznaczonego pliku z częściami, które są na nim wybrane."""
        element = self.drzewo.currentItem()
        if element is None:
            return
        nazwa = (element.parent() or element).data(0, QtCore.Qt.UserRole)
        grupa = dict(self.wybrany_plan()).get(nazwa, [])
        szer, dl = self.stol
        blat = QtGui.QColor(barwy()['linia'])
        plyta = Part.makeBox(szer, dl, 2, App.Vector(0, 0, -2.05))
        bryly = [b for c in grupa for b in (z_nawisami(c) if self.nawisy else [(c.bryla, c.kolor)])]
        z_klepsydra(lambda: self.rysunek.ustaw([(plyta, blat.getRgbF()[:3])]+bryly))
        self.opis_stolu.setText(T('Stół {0:g} × {1:g} mm: {2}.').format(szer, dl, nazwa))


def z_nawisami(c):
    """Część podzielona na ściany zwykłe i czerwone, pod którymi slicer pewnie wstawi podpory."""
    if c.ocena is None or not c.ocena.sciany:
        return [(c.bryla, c.kolor)]
    ryzykowne = set(c.ocena.sciany)
    czerwone, zwykle = ([s for i, s in enumerate(c.bryla.Faces) if (i in ryzykowne) == tak] for tak in (True, False))
    return [(Part.Compound(zwykle), c.kolor), (Part.Compound(czerwone), CZERWONY)]


def opis_filamentu(material, kolor):
    return f'{material} {T(nazwa_koloru(kolor)).lower()}'


# ---------------------------------------------------------------- wywołania

def wykonaj_eksport(plan_dla, podzial, stol, przedrostek, zaznaczone=None, nawisy=False):
    """Okno, wybór katalogu i zapis. Zwraca listę plików albo None, gdy użytkownik zrezygnował."""
    okno = OknoEksportu(Gui.getMainWindow(), plan_dla, podzial, stol, zaznaczone, nawisy)
    try:
        if not okno.exec():
            return None
        ustawienia = App.ParamGet(PREFERENCJE)
        folder = QtWidgets.QFileDialog.getExistingDirectory(okno, T('Wybierz katalog dla plików 3MF'), ustawienia.GetString('FolderEksportu', ''))
        if not folder:
            return None
        ustawienia.SetString('FolderEksportu', folder)
        plan, cel = okno.wybrany_plan(), nowy_folder_eksportu(folder, przedrostek)
        pliki = z_klepsydra(lambda: eksportuj_plan(plan, cel, okno.stl.isChecked(), okno.osobne.isChecked(), przedrostek))
        if okno.dokumenty.isChecked():
            otworz_stoly(plan, przedrostek, nawisy)
        pokaz_wynik(cel, pliki)
        return pliki
    finally:
        okno.deleteLater()


def otworz_stoly(plan, przedrostek, nawisy):
    for doc in utworz_dokumenty(plan, nawisy, przedrostek):
        widok = Gui.getDocument(doc.Name).activeView()
        widok.viewTop()
        widok.fitAll()


def pokaz_wynik(cel, pliki):
    glowne = [Path(f).name for f in pliki if Path(f).parent == cel and f.endswith('.3mf')]
    okno = QtWidgets.QMessageBox(Gui.getMainWindow())
    okno.setWindowTitle(T('Zapisano pliki do druku'))
    okno.setText(T('Zapisano plików 3MF: {0}, w folderze:\n{1}').format(len(glowne), cel))
    okno.setInformativeText('\n'.join(glowne))
    otworz = okno.addButton(T('Otwórz katalog'), QtWidgets.QMessageBox.ActionRole)
    okno.addButton(QtWidgets.QMessageBox.Ok)
    okno.exec()
    if okno.clickedButton() == otworz:
        QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(str(cel)))


def bezpiecznie(dzialanie):
    """Błąd geometrii albo zapisu pokazujemy w oknie, zamiast zostawiać go w konsoli."""
    try:
        return dzialanie()
    except Exception as blad:
        App.Console.PrintError(T("Statywy: {0}\n").format(blad))
        QtWidgets.QMessageBox.critical(Gui.getMainWindow(), T('Nie zapisano plików'), str(blad))
        return None


def eksport_projektu(klucz, nastawy):
    r = rodzaj(klucz)
    stol = tuple(nastawy[k] for k in r.stol)
    nawisy = nastawy.get('PodgladNawisow') == 'Czerwone nawisy'
    return bezpiecznie(lambda: wykonaj_eksport(lambda podzial: r.plan({**nastawy, r.grupowanie: podzial}), nastawy[r.grupowanie], stol, r.przedrostek, nawisy=nawisy))


def eksport_dokumentu(doc):
    """Eksport bez panelu: z dokumentu ze stołem albo z zaznaczonego (lub jedynego) projektu. False: nie ma czego eksportować."""
    stoly = grupy_dokumentu(doc)
    if stoly:
        wybrane = Gui.Selection.getSelection()
        zaznaczone = {(nazwa, getattr(d, 'NazwaCzesciStatywy', d.Name)) for nazwa, g in stoly for d in g.Group if d in wybrane or g in wybrane}
        bezpiecznie(lambda: wykonaj_eksport(lambda _: plan_z_dokumentu(doc), None, rozmiar_stolu(stoly), 'Statyw', zaznaczone or None))
        return True
    wybrane = Gui.Selection.getSelection()
    # Zaznaczona bywa pojedyncza część złożenia; projektem jest wtedy grupa, w której leży.
    kandydaci = [next((r for r in [x, *x.InList] if rodzaj_obiektu(r)), None) for x in wybrane] if wybrane else (doc.Objects if doc else [])
    projekty = list(dict.fromkeys(x for x in kandydaci if x is not None and rodzaj_obiektu(x)))
    if len(projekty) != 1:
        return False
    klucz = rodzaj_obiektu(projekty[0])
    r, nastawy = rodzaj(klucz), rodzaj(klucz).odczytaj(projekty[0])
    if r.plan_obiektu is None:
        eksport_projektu(klucz, nastawy)
    else:
        stol = tuple(nastawy[k] for k in r.stol)
        bezpiecznie(lambda: wykonaj_eksport(lambda podzial: r.plan_obiektu(projekty[0], podzial), nastawy[r.grupowanie], stol, r.przedrostek))
    return True


def rozmiar_stolu(stoly):
    """Dokument ze stołem nie zna pola druku, więc podgląd pokazuje najmniejszy stół, który mieści wszystkie części."""
    granice = [d.Shape.BoundBox for _, g in stoly for d in g.Group if hasattr(d, 'Shape') and not d.Shape.isNull()]
    return tuple(max(220., 10*round(max(getattr(b, os) for b in granice)/10+1)) for os in ('XMax', 'YMax'))
