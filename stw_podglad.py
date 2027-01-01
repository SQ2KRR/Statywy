# SPDX-License-Identifier: MIT
"""Podgląd brył CAD w panelu i historia nastaw. Niczego nie zmienia w dokumencie FreeCAD."""
import math
from concurrent.futures import ThreadPoolExecutor

from stw_jezyk import T
try:
    from PySide import QtCore, QtGui, QtWidgets
except ImportError:
    try:
        from PySide6 import QtCore, QtGui, QtWidgets
    except ImportError:
        from PySide2 import QtCore, QtGui, QtWidgets


class Historia:
    """Migawki nastaw okna. Nie zapisuje zmian do dokumentu przed zatwierdzeniem."""

    def __init__(self, stan, limit=50):
        self.stany = [stan]
        self.indeks = 0
        self.limit = limit

    def zapisz(self, stan):
        if stan == self.stany[self.indeks]:
            return
        self.stany = (self.stany[:self.indeks+1]+[stan])[-self.limit:]
        self.indeks = len(self.stany)-1

    def krok(self, kierunek):
        if self.mozna(kierunek):
            self.indeks += kierunek
        return self.stany[self.indeks]

    def mozna(self, kierunek):
        return 0 <= self.indeks+kierunek < len(self.stany)


PIKSELE = {True: 4.5e5, False: 1.1e5}          # najwięcej pikseli obrazu w spoczynku (rysowanych czterokrotnie gęściej) i w ruchu
CALY = (1., 0., 0.)                            # powiększenie i przesunięcie w szerokościach obrazu


class Rysunek(QtWidgets.QWidget):
    """Obracany podgląd brył. W ruchu rysuje się szybko i mniej dokładnie, a po zatrzymaniu w pełnej jakości.

    Obraz liczy osobny wątek, bo numpy potrzebuje na niego do sekundy, a w tym czasie FreeCAD ma normalnie odpowiadać.
    Wątek dostaje gotowe tablice i nie dotyka Qt ani brył; wynik odbiera zegar, więc zamknięcie okna w trakcie niczemu nie szkodzi.
    """
    _pracownik = ThreadPoolExecutor(1, 'statywy-podglad')

    def __init__(self, rodzic=None, azymut=-52., elewacja=24.):
        super().__init__(rodzic)
        self.setMinimumSize(200, 150)
        self.setToolTip(T('Przeciągnij, żeby obrócić. Kółko przybliża, prawy przycisk przesuwa, dwukrotne kliknięcie wraca do całości.'))
        self.siatka = None
        self.tekst = T('Oczekiwanie na geometrię…')
        self.azymut, self.elewacja, self.kadr = azymut, elewacja, CALY
        self.punkt = self.obraz = self.zadanie = None
        self.nastepny = None                      # czy następny obraz ma być dokładny; None, gdy nic nie czeka
        self.odbior = QtCore.QTimer(self, interval=15, timeout=self._odbierz)
        self.spoczynek = QtCore.QTimer(self, singleShot=True, interval=140, timeout=lambda: self._zlec(True))
        from stw_wyglad import zmiana
        zmiana().zmieniono.connect(self.update)

    # --- dane i kamera ---

    def ustaw(self, bryly):
        from stw_obraz import siatka
        self.siatka = siatka(bryly)
        self.tekst = '' if self.siatka else T('Brak geometrii')
        if self.siatka is None:
            self.obraz = None
        self.odswiez()

    def blad(self, tekst):
        self.tekst = tekst
        self.update()

    def widok(self, azymut, elewacja):
        self.azymut, self.elewacja = azymut, elewacja
        self.odswiez()

    def odswiez(self):
        self._zlec(False)
        self.spoczynek.start()

    # --- rysowanie w tle ---

    def _rozmiar(self, dokladnie):
        skala = min(self.devicePixelRatioF(), math.sqrt(PIKSELE[dokladnie]/max(1, self.width()*self.height())))
        return max(32, round(self.width()*skala)), max(32, round(self.height()*skala))

    def _zlec(self, dokladnie):
        if self.siatka is None or not self.isVisible():
            return
        if self.zadanie is not None:
            self.nastepny = dokladnie             # poprzedni obraz jeszcze się liczy; nowy powstanie z ostatniego położenia
            return
        from stw_obraz import narysuj
        self.zadanie = self._pracownik.submit(narysuj, self.siatka, *self._rozmiar(dokladnie), self.azymut, self.elewacja,
                                              2 if dokladnie else 1, dokladnie, kadr=self.kadr)
        self.odbior.start()

    def _odbierz(self):
        if not self.zadanie.done():
            return
        self.odbior.stop()
        zadanie, self.zadanie = self.zadanie, None
        if zadanie.exception() is not None:
            self.blad(str(zadanie.exception()))
            return
        tablica = zadanie.result()
        h, w = tablica.shape[:2]
        self.obraz = QtGui.QImage(tablica.tobytes(), w, h, 4*w, QtGui.QImage.Format_RGBA8888).copy()
        self.update()
        nastepny, self.nastepny = self.nastepny, None
        if nastepny is not None:
            self._zlec(nastepny)

    def paintEvent(self, _):
        from stw_wyglad import barwy
        k, p = barwy(), QtGui.QPainter(self)
        tlo = QtGui.QLinearGradient(0, 0, 0, self.height())
        tlo.setColorAt(0, QtGui.QColor(k['podniesienie']))
        tlo.setColorAt(1, QtGui.QColor(k['powierzchnia']))
        p.fillRect(self.rect(), tlo)
        if self.obraz is not None:
            p.setRenderHint(QtGui.QPainter.SmoothPixmapTransform)
            p.drawImage(self.rect(), self.obraz)
        if self.tekst:
            p.setPen(QtGui.QColor(k['blad' if self.siatka else 'tekst_drugi']))
            p.drawText(self.rect().adjusted(10, 10, -10, -10), QtCore.Qt.AlignCenter | QtCore.Qt.TextWordWrap, self.tekst)
        p.end()

    def resizeEvent(self, zdarzenie):
        super().resizeEvent(zdarzenie)
        self.odswiez()

    def showEvent(self, zdarzenie):
        super().showEvent(zdarzenie)
        self.odswiez()

    # --- mysz ---

    def mousePressEvent(self, e):
        self.punkt = e.pos()

    def mouseReleaseEvent(self, e):
        self.punkt = None

    def mouseDoubleClickEvent(self, e):
        self.kadr = CALY
        self.odswiez()

    def mouseMoveEvent(self, e):
        if self.punkt is None:
            return
        d, self.punkt = e.pos()-self.punkt, e.pos()
        if e.buttons() & (QtCore.Qt.RightButton | QtCore.Qt.MiddleButton):
            z, x, y = self.kadr
            self.kadr = z, x+d.x()/self.width(), y+d.y()/self.width()
            self.odswiez()
            return
        self.widok(self.azymut-d.x()*.5, max(-89, min(89, self.elewacja+d.y()*.5)))

    def wheelEvent(self, e):
        z, x, y = self.kadr
        nowe = max(1., min(12., z*1.0015**e.angleDelta().y()))
        # Punkt pod kursorem zostaje na swoim miejscu.
        kx, ky = e.position().x()/self.width()-.5, (e.position().y()-self.height()/2)/self.width()
        self.kadr = CALY if nowe == 1. else (nowe, kx-(kx-x)*nowe/z, ky-(ky-y)*nowe/z)
        self.odswiez()
        e.accept()
