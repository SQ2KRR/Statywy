# SPDX-License-Identifier: MIT
"""Okno elementów systemowych (podstawa, wysięgniki, uchwyt telefonu, kosz mikrofonu) i polecenia FreeCAD."""
import FreeCAD as App
import FreeCADGui as Gui

from stw_podglad import QtWidgets, QtCore, Rysunek, Historia
from stw_system import (RODZAJE, PARAMETRY_SYS, OPCJE_SYS, ETYKIETY_SYS, PODPOWIEDZI_SYS, DOMYSLNE_SYS, POLA_RODZAJU, POLA_WSPOLNE,
                    ModelSystemu, generuj_system, plan_systemu, odczytaj_system, ustaw_system, opis_systemu,
                    sprawdz_system, POLA_ZACISKU, POLA_WYS, MOCOWANIA_SYS)
from stw_dokumenty_produkcji import utworz_dokumenty
from statywy_wymiary import WERSJA
from stw_jezyk import T, Lista

# Wersja uproszczona pokazuje wybór i wymiary danego elementu; luz, materiały i pole druku są pod „Pokaż wszystkie”.
ZAAWANSOWANE = {'LuzGwintuSys', 'GwintSys', 'LuzSys', 'StolSys', 'StolDlSys', 'MaterialSys', 'MaterialPokretelSys'}
NAZWY_CZESCI = {'OkladzinaGorna': T('Okładzina górna TPU'), 'OkladzinaStopki': T('Okładzina stopki TPU'), 'Stopa': T('Stopa podstawy'), 'Glowica': T('Głowica podstawy'), 'Wysiegnik': 'Wysięgnik', 'Lapa': T('Łapa uchwytu'),
                'Plecy': T('Plecy uchwytu'), 'Szczeka': T('Szczęka ruchoma'), 'Korpus': T('Korpus uchwytu'), 'Pokrywa': T('Pokrywa uchwytu'), 'Kolo': T('Koło zębate'), 'SzczekaZebata': T('Szczęka z listwą'), 'Obrecz': T('Obręcz kosza'), 'Tuleja': T('Tuleja kosza'), 'Zacisk': T('Rama zacisku'), 'Kostka': T('Kostka zacisku'), 'Sruba': T('Śruba zacisku'),
                'Stopka': T('Stopka dociskowa'), 'PokretloZacisku': T('Pokrętło zacisku'),
                'Pokretlo': T('Pokrętło M5')}


class OknoSystemu(QtWidgets.QDialog):
    def __init__(self, p):
        super().__init__(Gui.getMainWindow())
        self.setWindowTitle(T("Statywy {0} – elementy systemowe").format(WERSJA))
        self.pola, self.wybory, self.odtwarzanie = {}, {}, False
        p, _ = sprawdz_system(p)
        formularz = QtWidgets.QFormLayout()
        formularz.setRowWrapPolicy(QtWidgets.QFormLayout.WrapLongRows)
        formularz.setFieldGrowthPolicy(QtWidgets.QFormLayout.AllNonFixedFieldsGrow)
        for k, opcje in OPCJE_SYS.items():
            pole = Lista()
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
            if k in ('SzerRamienia','WysRamienia','SzerZacisku','GrGoryZacisku','GrGrzbietuZacisku'):
                pole.setSpecialValueText(T('Automatyczny'))
            pole.setKeyboardTracking(False)
            pole.setValue(p[k])
            self.pola[k] = pole
            self.dodaj(formularz, k, opis, pole)
        self.formularz = formularz
        self.wszystkie = QtWidgets.QCheckBox(T('Pokaż wszystkie wymiary'))
        self.wszystkie.setToolTip(T('Odsłania luz złączy, materiały i pole druku.'))
        self.wszystkie.toggled.connect(self.pokaz_wiersze)
        self.historia = Historia(self.dane())
        self.cofnij, self.ponow = QtWidgets.QPushButton(T('Cofnij')), QtWidgets.QPushButton(T('Ponów'))
        self.cofnij.setToolTip(T('Wraca do poprzednich nastaw w tym oknie.'))
        self.ponow.setToolTip(T('Przywraca cofnięte nastawy.'))
        self.cofnij.clicked.connect(lambda: self.krok(-1))
        self.ponow.clicked.connect(lambda: self.krok(1))
        self.rysunek = Rysunek()
        self.rysunek.widok(-65, 18)
        self.widok = Lista()
        self.widok.setToolTip(T('Pokazuje całość albo jedną część.'))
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
        from stw_rysunki import dodaj_przycisk
        self.szybkie = QtWidgets.QWidget()
        pasek = QtWidgets.QHBoxLayout(self.szybkie)
        pasek.setContentsMargins(0,0,0,0)
        pasek.setSpacing(3)
        for i, tekst in enumerate(('Lekka','Warsztatowa','Terenowa','Mech + TPU')):
            guzik = QtWidgets.QPushButton(T(tekst))
            guzik.setMinimumWidth(0)
            guzik.setSizePolicy(QtWidgets.QSizePolicy.Ignored,QtWidgets.QSizePolicy.Fixed)
            guzik.setToolTip(T('Ustawia profil, przekroje, żebra, pokrętła i okładziny. Własne wymiary przekrojów wracają do automatycznych.'))
            guzik.clicked.connect(lambda _,n=i:self.profil(n))
            pasek.addWidget(guzik, (6,13,9,11)[i])
        r.addWidget(self.szybkie)
        rzad = QtWidgets.QHBoxLayout()
        self.przycisk_rysunku = dodaj_przycisk(self,rzad,'system')
        self.wzmocnij = QtWidgets.QPushButton(T('Wzmocnienia'))
        self.wzmocnij.setToolTip(T('Otwiera osobne okno z przekrojami, żebrami, TPU i pokrętłami.'))
        self.wzmocnij.clicked.connect(self.wzmocnienia)
        rzad.addWidget(self.wzmocnij)
        self.montaz = QtWidgets.QPushButton(T('Zapisz HTML…'))
        self.montaz.setToolTip(T('Rysunki montażowe i wykaz części…'))
        self.montaz.clicked.connect(self.zapisz_montaz)
        rzad.addWidget(self.montaz)
        r.addLayout(rzad)
        r.addWidget(self.widok)
        r.addWidget(self.rysunek, 1)
        opis = QtWidgets.QLabel(T('Obracaj myszą. Śruby kupne i gumka poglądowo; gwint uproszczony.'))
        opis.setWordWrap(True)
        r.addWidget(opis)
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
        self.zmien()

    def wzmocnienia(self):
        from stw_system import przekroj_ramienia,wymiary_zacisku,PROFILE_WYS,PROFILE_ZAC
        dane = self.dane()
        okno = QtWidgets.QDialog(self)
        okno.setWindowTitle(T('Wzmocnienia'))
        pion = QtWidgets.QVBoxLayout(okno)
        formularz = QtWidgets.QFormLayout()
        pion.addLayout(formularz)
        pola = {}
        for k in ('BudowaSys','ProfilWys','SzerRamienia','WysRamienia','ZebroBelki',
                  'ProfilZac','SzerZacisku','GrGoryZacisku','GrGrzbietuZacisku','ZebroRamy','GumaBlatu','ChwytSys'):
            zrodlo = self.wybory[k] if k in self.wybory else self.pola[k]
            if zrodlo.isHidden() and k not in ('ZebroRamy','ZebroBelki'):
                continue
            if k=='ZebroRamy' and 'ProfilZac' not in pola or k=='ZebroBelki' and 'ProfilWys' not in pola:
                continue
            if k in OPCJE_SYS:
                pole = Lista()
                pole.addItems(OPCJE_SYS[k])
                pole.setCurrentText(dane[k])
                etykieta = ETYKIETY_SYS[k]
            else:
                pole = QtWidgets.QDoubleSpinBox()
                pole.setRange(zrodlo.minimum(),zrodlo.maximum())
                pole.setSingleStep(.2 if k=='GumaBlatu' else 1.)
                pole.setSuffix(' mm')
                pole.setSpecialValueText(zrodlo.specialValueText())
                pole.setValue(dane[k])
                etykieta = PARAMETRY_SYS[k][3]
            pola[k] = pole
            self.dodaj(formularz,k,etykieta,pole)
        podsumowanie = QtWidgets.QLabel()
        podsumowanie.setWordWrap(True)
        pion.addWidget(podsumowanie)
        def odczytaj():
            return sprawdz_system({**dane,**{k:w.currentText() if k in OPCJE_SYS else w.value() for k,w in pola.items()}})
        def przelicz(*_):
            p, uwagi = odczytaj()
            tekst = []
            if 'ProfilWys' in pola:
                profil,b,h = przekroj_ramienia(p)
                pola['ZebroBelki'].setEnabled(profil in PROFILE_WYS[4:])
                tekst.append(f"{T('Wysięgnik')} · {T(profil)} · {b:g} × {h:g} mm")
            if 'ProfilZac' in pola:
                w = wymiary_zacisku(p)
                pola['ZebroRamy'].setEnabled(w['profil']==PROFILE_ZAC[3])
                tekst.append(f"{T('Zacisk stołowy')} · {T(w['profil'])} · {w['szer']:g} × {w['gora']:g} × {w['grzbiet']:g} mm")
            podsumowanie.setText('\n'.join(tekst+uwagi))
        for k,pole in pola.items():
            (pole.currentTextChanged if k in OPCJE_SYS else pole.valueChanged).connect(przelicz)
        przelicz()
        przyciski = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        przyciski.accepted.connect(okno.accept)
        przyciski.rejected.connect(okno.reject)
        pion.addWidget(przyciski)
        okno.resize(520,okno.sizeHint().height())
        if (okno.exec() if hasattr(okno,'exec') else okno.exec_()):
            wynik,_ = odczytaj()
            self.odtwarzanie = True
            try:
                for k in pola:
                    if k in self.wybory:
                        self.wybory[k].setCurrentText(wynik[k])
                    else:
                        self.pola[k].setValue(wynik[k])
            finally:
                self.odtwarzanie = False
            self.zmien()
        okno.deleteLater()

    def profil(self,i):
        # Cały zestaw zmian jest jednym krokiem historii.
        self.odtwarzanie = True
        try:
            for k,indeks in [('BudowaSys',(2,0,1,1)[i]),('ProfilWys',(3,1,4,5)[i]),
                             ('ProfilZac',(1,2,3,3)[i]),('ChwytSys',int(i==3))]:
                self.wybory[k].setCurrentIndex(indeks)
            for k in ('SzerRamienia','WysRamienia','SzerZacisku','GrGoryZacisku','GrGrzbietuZacisku'):
                self.pola[k].setValue(0)
            self.pola['ZebroRamy'].setValue(13 if i==3 else 9)
            self.pola['ZebroBelki'].setValue(7 if i==3 else 5)
            self.pola['GumaBlatu'].setValue(2 if i==3 else 0)
        finally:
            self.odtwarzanie = False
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
        self.widok.addItem(T('Całość'), 'CALOSC')
        self.widok.addItem(T('Widok rozstrzelony'), 'ROZSTRZELONY')
        if 'Korpus' in nazwy:
            self.widok.addItem(T('Bez pokrywy przekładni'), 'BEZ_POKRYWY')
        if 'Lapa' in nazwy:
            self.widok.addItem(T('Uchwyt telefonu – rozstrzelony'), 'TEL_ROZSTRZELONY')
        if 'Zacisk' in nazwy:
            self.widok.addItem(T('Zacisk – rozstrzelony'), 'ZAC_ROZSTRZELONY')
        for n in nazwy:
            rdzen, _, numer = n.partition('_')
            self.widok.addItem((T(NAZWY_CZESCI.get(rdzen, rdzen))+' '+numer).strip(), n)
        self.widok.setCurrentIndex(max(0, self.widok.findData(wybrany)))
        self.widok.blockSignals(False)

    def pokaz_wiersze(self, wszystkie):
        rodzaj = self.wybory['RodzajSys'].currentText()
        self.szybkie.setVisible(rodzaj in (RODZAJE[0],RODZAJE[1],RODZAJE[3],RODZAJE[6]))
        self.wzmocnij.setVisible(not self.szybkie.isHidden())
        potrzebne = set(POLA_RODZAJU[rodzaj])
        if rodzaj != RODZAJE[6]:
            potrzebne.add('ChwytSys')
        from stw_system import przekroj_ramienia,wymiary_zacisku,PROFILE_WYS,PROFILE_ZAC
        dane = self.dane()
        if przekroj_ramienia(dane)[0] not in PROFILE_WYS[4:]:
            potrzebne.discard('ZebroBelki')
        if wymiary_zacisku(dane)['profil'] != PROFILE_ZAC[3]:
            potrzebne.discard('ZebroRamy')
        if rodzaj in RODZAJE[:2] and self.wybory['MocowanieSys'].currentText()!=MOCOWANIA_SYS[2]:
            potrzebne -= POLA_ZACISKU
        if rodzaj in RODZAJE[:2] and self.pola['LiczbaWys'].value()==0:
            potrzebne -= POLA_WYS | {'DlugoscWys'}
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
            if k in ('CALOSC','ROZSTRZELONY','BEZ_POKRYWY','TEL_ROZSTRZELONY','ZAC_ROZSTRZELONY'):
                from stw_montaz import widok
                el, _ = widok(p, k in ('ROZSTRZELONY','TEL_ROZSTRZELONY','ZAC_ROZSTRZELONY'), k=='BEZ_POKRYWY', podzespol={'TEL_ROZSTRZELONY':'telefon','ZAC_ROZSTRZELONY':'zacisk'}.get(k))
                bryly = [(c.bryla,c.kolor) for c in el]
                if k=='CALOSC':
                    # Przy śrubie stalowej jest ona już częścią widoku montażowego.
                    bryly += [(b,kol) for b,kol in dodatki if kol != (.65,.67,.69)]
            else:
                bryly = [(c.bryla, c.kolor) for c in czesci if c.nazwa == k]
            self.rysunek.ustaw(bryly)
            self.info.setPlainText('\n'.join(opis_systemu(p)))
        except Exception as blad:
            self.rysunek.blad(str(blad))
            self.info.setPlainText(T('Błąd geometrii: ')+str(blad))

    def zapisz_montaz(self):
        from stw_montaz import dokumentacja
        plik, _ = QtWidgets.QFileDialog.getSaveFileName(self, T('Zapisz instrukcję montażu'), 'Montaz-Statywy.html', 'HTML (*.html)')
        if plik:
            try:
                dokumentacja(self.dane(), plik)
                QtWidgets.QMessageBox.information(self, T('Statywy'), T('Zapisano instrukcję. Otwórz plik HTML w przeglądarce; można go wydrukować do PDF.'))
            except Exception as blad:
                QtWidgets.QMessageBox.warning(self, T('Statywy'), str(blad))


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
    obj.Label = T(p['RodzajSys'])
    ModelSystemu(obj)
    obj.ViewObject.Proxy = 0
    ustaw_system(obj, p)
    return obj


class PolecenieSystem:
    def GetResources(self):
        return {'MenuText': T('Nowe elementy systemowe'),
                'ToolTip': T('Zacisk stołowy, podstawa obrotowa, wysięgniki, uchwyt telefonu i kosz mikrofonu ze wspólnym złączem na śrubę M5.')}

    def IsActive(self):
        return True

    def Activated(self):
        from statywy_gui import wykonaj
        p = zapytaj(DOMYSLNE_SYS)
        if p is None:
            return
        doc = App.newDocument('ElementySystemowe')
        if wykonaj(doc, T('Utwórz elementy systemowe'), lambda: nowy_system(doc, p)):
            Gui.activeDocument().activeView().viewAxonometric()
            Gui.activeDocument().activeView().fitAll()


class PolecenieZmienSystem:
    def GetResources(self):
        return {'MenuText': T('Zmień elementy systemowe'), 'ToolTip': T('Otwiera okno wymiarów zaznaczonych elementów systemowych.')}

    def IsActive(self):
        return wybrany_system() is not None

    def Activated(self):
        from statywy_gui import wykonaj
        obj = wybrany_system()
        p = zapytaj(odczytaj_system(obj))
        if p is not None:
            wykonaj(obj.Document, T('Zmień elementy systemowe'), lambda: ustaw_system(obj, p) or obj)


class PolecenieDrukSystemu:
    def GetResources(self):
        return {'MenuText': T('Elementy systemowe – osobne stoły i 3MF'),
                'ToolTip': T('Układa każdą część na płasko do druku bez podpór i eksportuje ją.')}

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
            wykonaj_eksport(plan, T('Elementy systemowe: niezależne części i grupy materiałów.'), prefiks='System')
        except Exception as blad:
            QtWidgets.QMessageBox.warning(Gui.getMainWindow(), 'Statywy', str(blad))
