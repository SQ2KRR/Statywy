# SPDX-License-Identifier: MIT
"""Okno rysunków złożeniowych. Każde otwarcie korzysta z bieżących wymiarów edytora."""
from stw_arkusze import ARKUSZE, zapisz_html
from stw_edytor import STYL_LIST, lista_wyboru
from stw_jezyk import T
from stw_podglad import QtCore as C, QtGui as G, QtWidgets as W
from stw_rzuty import KIERUNKI, NA_EKRAN, svg
from stw_wyglad import ubierz


def obraz_svg(tekst):
    """SVG jako obraz w rozdzielczości, która wystarcza do powiększania. QSvgRenderer nie ma w każdym FreeCAD."""
    bufor = C.QBuffer()
    bufor.setData(tekst.encode('utf-8'))
    bufor.open(C.QIODevice.ReadOnly)
    czytnik = G.QImageReader()
    czytnik.setDevice(bufor)
    czytnik.setFormat(b'svg')
    czytnik.setScaledSize(C.QSize(2750, 1900))
    obraz = czytnik.read()
    if obraz.isNull():
        raise RuntimeError(czytnik.errorString())
    return G.QPixmap.fromImage(obraz)


class OknoRysunkow(W.QDialog):
    def __init__(self, rodzic, dane, rodzaj):
        super().__init__(rodzic)
        self.setWindowTitle(T('Rysunek złożeniowy'))
        self.setWindowFlags(self.windowFlags() | C.Qt.WindowMaximizeButtonHint)
        self.pamiec = {}
        self.arkusze = ARKUSZE[rodzaj](dane)
        self.widok = W.QGraphicsView(W.QGraphicsScene(self))
        self.widok.setBackgroundBrush(G.QBrush(G.QColor('white')))
        self.widok.setDragMode(W.QGraphicsView.ScrollHandDrag)
        self.widok.setRenderHint(G.QPainter.SmoothPixmapTransform)
        self.widok.setToolTip(T('Przeciągnij myszą, żeby przesunąć powiększony rysunek.'))
        podzial = W.QSplitter(C.Qt.Horizontal)
        podzial.addWidget(self.widok)
        podzial.addWidget(self._karty())
        podzial.setSizes([850, 340])
        pion = W.QVBoxLayout(self)
        pion.addLayout(self._pasek())
        pion.addWidget(podzial, 1)
        ubierz(self, lambda _: STYL_LIST)
        ekran = G.QGuiApplication.primaryScreen().availableGeometry()
        self.resize(min(1360, int(ekran.width()*.92)), min(900, int(ekran.height()*.9)))
        self.move(ekran.center()-self.rect().center())
        C.QTimer.singleShot(0, self.rysuj)

    def _pasek(self):
        self.wybor, self.rzut = lista_wyboru([]), lista_wyboru([])
        for pole, klucze, dymek in ((self.wybor, self.arkusze.widoki, T('Całe urządzenie albo jeden podzespół, złożony lub rozsunięty.')),
                                    (self.rzut, KIERUNKI, T('Kierunek, z którego patrzysz na model.'))):
            for klucz in klucze:
                pole.addItem(T(klucz), klucz)
            pole.setToolTip(dymek)
            pole.currentIndexChanged.connect(self.rysuj)
        self.wybor.setMinimumContentsLength(12)
        self.odnosniki = W.QCheckBox(T('Numery części'))
        self.odnosniki.setToolTip(T('Numery odpowiadają pozycjom w wykazie części.'))
        self.odnosniki.setChecked(True)
        self.odnosniki.toggled.connect(self.rysuj)
        pasek = W.QHBoxLayout()
        pasek.addWidget(self.wybor, 1)
        for pole in (self.rzut, self.odnosniki):
            pasek.addWidget(pole)
        for tekst, dymek, akcja in (('−', T('Pomniejsz rysunek.'), lambda: self.widok.scale(.8, .8)), ('+', T('Powiększ rysunek.'), lambda: self.widok.scale(1.25, 1.25)),
                                    (T('Dopasuj'), T('Pokaż cały rysunek.'), self.dopasuj),
                                    (T('Zapisz HTML…'), T('Zapisuje rysunki, wykaz części i montaż w jednym pliku do przeglądarki; stamtąd można go wydrukować do PDF.'), self.zapisz)):
            guzik = W.QPushButton(tekst)
            guzik.setToolTip(dymek)
            guzik.clicked.connect(lambda _, f=akcja: f())
            pasek.addWidget(guzik)
        return pasek

    def _karty(self):
        karty = W.QTabWidget()
        for nazwa, tekst, dymek in ((T('Wykaz części'), self.arkusze.spis, T('Numer, liczba sztuk, nazwa i materiał. Pozycje „Kupne” trzeba dokupić.')),
                                    (T('Montaż'), '\n\n'.join(self.arkusze.kroki), T('Kolejność składania i potrzebne okucia.'))):
            pole = W.QPlainTextEdit(tekst)
            pole.setReadOnly(True)
            pole.setToolTip(dymek)
            karty.addTab(pole, nazwa)
        return karty

    def dopasuj(self):
        self.widok.fitInView(self.widok.sceneRect(), C.Qt.KeepAspectRatio)

    def zapisz(self):
        plik, _ = W.QFileDialog.getSaveFileName(self, T('Zapisz instrukcję montażu'), 'Montaz-Statywy.html', 'HTML (*.html)')
        if not plik:
            return
        try:
            zapisz_html(self.arkusze, plik)
        except (OSError, ValueError) as blad:
            W.QMessageBox.warning(self, T('Statywy'), str(blad))
            return
        G.QDesktopServices.openUrl(C.QUrl.fromLocalFile(plik))

    def resizeEvent(self, zdarzenie):
        super().resizeEvent(zdarzenie)
        self.dopasuj()

    def obraz(self, widok, rzut, z_numerami):
        """Ostatnie cztery rysunki zostają w pamięci, bo przełączanie widoków tam i z powrotem jest częste."""
        klucz = widok, rzut, z_numerami
        if klucz not in self.pamiec:
            elementy = [c for c in self.arkusze.widoki[widok] if c.bryla is not None]
            numery = [self.arkusze.numer(c) for c in elementy] if z_numerami else None
            if len(self.pamiec) >= 4:
                self.pamiec.pop(next(iter(self.pamiec)))
            self.pamiec[klucz] = obraz_svg(svg(elementy, 1100, 760, numery, KIERUNKI[rzut], NA_EKRAN))
        return self.pamiec[klucz]

    def rysuj(self, *_):
        scena = self.widok.scene()
        scena.clear()
        W.QApplication.setOverrideCursor(C.Qt.WaitCursor)
        try:
            obraz = self.obraz(self.wybor.currentData(), self.rzut.currentData(), self.odnosniki.isChecked())
            scena.addPixmap(obraz).setTransformationMode(C.Qt.SmoothTransformation)
        except Exception as blad:
            scena.addText(str(blad)).setDefaultTextColor(G.QColor('darkred'))
        finally:
            W.QApplication.restoreOverrideCursor()
        scena.setSceneRect(scena.itemsBoundingRect())
        self.dopasuj()


def pokaz_rysunki(rodzic, dane, rodzaj):
    try:
        okno = OknoRysunkow(rodzic, dane, rodzaj)
    except Exception as blad:                  # nastawy, z których nie da się zbudować bryły
        W.QMessageBox.warning(rodzic, T('Statywy'), str(blad))
        return
    okno.exec()
    okno.deleteLater()
