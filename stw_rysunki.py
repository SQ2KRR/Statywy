# SPDX-License-Identifier: MIT
"""Rysunki w oknie FreeCAD. Każde otwarcie korzysta z bieżących wymiarów edytora."""
from dataclasses import replace
from stw_podglad import QtWidgets as W, QtCore as C, QtGui as G
from stw_jezyk import T
import stw_montaz as m
from stw_system import V, opis_systemu
from stw_produkcja import Czesc


def arkusze(dane, rodzaj):
    dodatkowe = {}
    if rodzaj == 'system':
        p = m.s.sprawdz_system(dane)[0]
        cz, ok, _, _ = m.model(p)
        wszystkie = cz + ok
        opis = '\n\n'.join(opis_systemu(p))
        tel = [c for c in wszystkie if c.bryla is not None and m.grupa_telefonu(c,p)]
        zac = [c for c in wszystkie if c.bryla is not None and m.grupa_zacisku(c)]
        if tel:
            if m.s.przekladnia(p):
                dodatkowe[T('Bez pokrywy przekładni')] = m.widok(p,bez_pokrywy=True)[0]
            dodatkowe[T('Uchwyt telefonu – rozstrzelony')] = m.rozsun_telefon(tel,p)
        if zac:
            dodatkowe[T('Zacisk – rozstrzelony')] = m.rozsun_zacisk(zac)
        rozsuniete = m.widok(p,True)[0]
        nazwa = m.nazwa
    else:
        if rodzaj == 'uchwyt':
            import stw_uchwyty as u
            cz, _, metal, dl = u.generuj_uchwyt(dane,False)
            wszystkie = cz+[Czesc('Okucie '+str(i+1),'Metal',b,k) for i,(b,k) in enumerate(metal)]
            opis = u.opis(dane,dl)
        else:
            import statywy as st
            p,o,_ = dane
            detale = st.generuj(p,dict(o,Wzor='Gładki'),False)
            etykiety = ['Podstawa']+['Śruba górna','Noga','Nakrętka / pokrętło górne','Stopka','Podeszwa TPU','Śruba dolna','Nakrętka / pokrętło dolne']*3
            def ustaw(widok):
                return [Czesc(n,'',b,k) for n,(b,k) in zip(etykiety,st.zlozenie(p,detale,widok,o))]
            wszystkie = ustaw('Rozłożony')
            dodatkowe[T('Złożony')] = ustaw('Złożony')
            opis = T('Rysunek uproszczony bez gwintu i moletu.')
        nazwa = lambda c:c.nazwa.replace('_',' ')
        srodek = wszystkie[0].bryla.BoundBox.Center
        rozsuniete = [replace(c,bryla=c.bryla.translated((c.bryla.BoundBox.Center-srodek)*.65)) for c in wszystkie]
    grupy = {}
    for c in wszystkie:
        grupy.setdefault((nazwa(c),c.material),[]).append(c)
    numery = {k:i for i,k in enumerate(grupy,1)}
    spis = '\n'.join(f'{numery[k]}.  {len(g)} × {T(k[0])}  {k[1]}' for k,g in grupy.items())
    widoki = {T('Złożenie'):wszystkie,T('Widok rozstrzelony'):rozsuniete,**dodatkowe}
    return widoki,spis,opis,lambda c:numery[nazwa(c),c.material]


class OknoRysunkow(W.QDialog):
    def __init__(self, rodzic, dane, rodzaj):
        super().__init__(rodzic)
        self.setWindowTitle(T('Rysunek złożeniowy'))
        self.setWindowFlags(self.windowFlags() | C.Qt.WindowMaximizeButtonHint)
        self.pamiec = {}
        self.widoki,spis,opis,self.numer = arkusze(dane,rodzaj)
        pion = W.QVBoxLayout(self)
        pasek = W.QHBoxLayout()
        pion.addLayout(pasek)
        self.wybor = W.QComboBox()
        self.wybor.addItems(list(self.widoki))
        self.wybor.setSizeAdjustPolicy(W.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.wybor.setMinimumContentsLength(12)
        self.rzut = W.QComboBox()
        self.rzut.addItems([T('Izometria'),T('Przód'),T('Bok'),T('Góra')])
        self.odnosniki = W.QCheckBox(T('Numery części'))
        self.odnosniki.setChecked(True)
        for pole in (self.wybor,self.rzut,self.odnosniki):
            pasek.addWidget(pole)
        scena = W.QGraphicsScene(self)
        self.widok = W.QGraphicsView(scena)
        self.widok.setBackgroundBrush(G.QBrush(G.QColor('white')))
        self.widok.setDragMode(W.QGraphicsView.ScrollHandDrag)
        self.widok.setRenderHint(G.QPainter.SmoothPixmapTransform)
        for tekst,akcja in [('−',lambda:self.widok.scale(.8,.8)),('+',lambda:self.widok.scale(1.25,1.25)),(T('Dopasuj'),self.dopasuj)]:
            guzik = W.QPushButton(tekst)
            guzik.setToolTip(T('Powiększenie rysunku'))
            guzik.clicked.connect(lambda _,f=akcja:f())
            pasek.addWidget(guzik)
        pasek.setStretch(0,1)
        podzial = W.QSplitter(C.Qt.Horizontal)
        podzial.addWidget(self.widok)
        karty = W.QTabWidget()
        for nazwa,tekst in [(T('Wykaz części'),spis),(T('Montaż'),opis)]:
            pole = W.QPlainTextEdit()
            pole.setReadOnly(True)
            pole.setPlainText(tekst)
            karty.addTab(pole,nazwa)
        podzial.addWidget(karty)
        podzial.setSizes([850,340])
        pion.addWidget(podzial,1)
        self.wybor.currentIndexChanged.connect(self.rysuj)
        self.rzut.currentIndexChanged.connect(self.rysuj)
        self.odnosniki.toggled.connect(self.rysuj)
        ekran = G.QGuiApplication.primaryScreen().availableGeometry()
        self.resize(min(1360,int(ekran.width()*.92)),min(900,int(ekran.height()*.9)))
        self.move(ekran.center()-self.rect().center())
        C.QTimer.singleShot(0,self.rysuj)

    def dopasuj(self):
        self.widok.fitInView(self.widok.sceneRect(),C.Qt.KeepAspectRatio)

    def resizeEvent(self,zdarzenie):
        super().resizeEvent(zdarzenie)
        if hasattr(self,'widok'):
            self.dopasuj()

    def rysuj(self,*_):
        klucz = self.wybor.currentText(),self.rzut.currentIndex(),self.odnosniki.isChecked()
        scena = self.widok.scene()
        scena.clear()
        W.QApplication.setOverrideCursor(C.Qt.WaitCursor)
        try:
            if klucz not in self.pamiec:
                cz = [c for c in self.widoki[klucz[0]] if c.bryla is not None]
                os = [V(1,-1,1),V(0,-1,0),V(1,0,0),V(0,0,1)][klucz[1]]
                numery = [self.numer(c) for c in cz] if klucz[2] else None
                svg = m.svg(cz,1100,760,numery,os)
                # Na ekranie o dużej gęstości cienkie linie i odnośniki wymagają mocniejszego kontrastu.
                svg = svg.replace('stroke-width="1.15"','stroke-width="1.8"').replace('stroke-width=".8"','stroke-width="1.35"').replace('font-size="12"','font-size="19"').replace('r="12"','r="15"')
                czytnik = G.QImageReader()
                bufor = C.QBuffer()
                bufor.setData(svg.encode('utf-8'))
                bufor.open(C.QIODevice.ReadOnly)
                czytnik.setDevice(bufor)
                czytnik.setFormat(b'svg')
                czytnik.setScaledSize(C.QSize(2750,1900))
                obraz = czytnik.read()
                if obraz.isNull():
                    raise RuntimeError(czytnik.errorString())
                if len(self.pamiec)>=4:
                    self.pamiec.pop(next(iter(self.pamiec)))
                self.pamiec[klucz] = G.QPixmap.fromImage(obraz)
            scena.addPixmap(self.pamiec[klucz]).setTransformationMode(C.Qt.SmoothTransformation)
        except Exception as blad:
            scena.addText(str(blad)).setDefaultTextColor(G.QColor('darkred'))
        finally:
            W.QApplication.restoreOverrideCursor()
        scena.setSceneRect(scena.itemsBoundingRect())
        self.dopasuj()


def dodaj_przycisk(edytor,uklad,rodzaj):
    guzik = W.QPushButton(T('Rysunek złożeniowy'))
    guzik.setToolTip(T('Otwiera rysunki bieżącego projektu w FreeCAD bez zapisu pliku.'))
    def otworz():
        try:
            okno = OknoRysunkow(edytor,edytor.dane(),rodzaj)
            try:
                okno.exec() if hasattr(okno,'exec') else okno.exec_()
            finally:
                okno.deleteLater()
        except Exception as blad:
            W.QMessageBox.warning(edytor,'Statywy',str(blad))
    guzik.clicked.connect(otworz)
    uklad.addWidget(guzik)
    return guzik
