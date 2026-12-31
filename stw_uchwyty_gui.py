# SPDX-License-Identifier: MIT
"""Okno generatora uchwytów telefonicznych i polecenia FreeCAD."""
import FreeCAD as App
import FreeCADGui as Gui
from stw_podglad import QtWidgets, QtCore, Rysunek, Historia
from stw_uchwyty import (PODPOWIEDZI_TEL, PARAMETRY_TELEFONU, OPCJE_TELEFONU, DOMYSLNE_TEL, ModelUchwytu,
                     generuj_uchwyt, plan_uchwytu, odczytaj_uchwyt, ustaw_uchwyt, opis, MOCOWANIA, sprawdz, polozenie_na_statywie)
from stw_dokumenty_produkcji import utworz_dokumenty
from statywy_wymiary import WERSJA
from stw_jezyk import T, Lista

PODSTAWOWE_TEL={'ZaciskTel','MocowanieTel','SzerokoscTel','DlugoscTel','GruboscTel'}
ETYKIETY={'ZaciskTel':T('Mechanizm zacisku'),'MocowanieTel':T('Mocowanie uchwytu'),'LuzGwintuTel':T('Luz gwintu'),
          'MaterialTel':T('Materiał korpusu'),'MaterialGumyTel':T('Materiał nakładek'),
          'MaterialSprezynyTel':T('Materiał sprężyny drukowanej'),'GrupowanieTel':T('Grupowanie druku')}

class OknoUchwytu(QtWidgets.QDialog):
    def __init__(self,p):
        super().__init__(Gui.getMainWindow())
        self.setWindowTitle('Statywy '+WERSJA+T(' – uchwyt telefonu'))
        self.pola={};self.wybory={};self.odtwarzanie=False
        p=sprawdz(p)
        l=QtWidgets.QFormLayout()
        l.setRowWrapPolicy(QtWidgets.QFormLayout.WrapLongRows)
        l.setFieldGrowthPolicy(QtWidgets.QFormLayout.AllNonFixedFieldsGrow)
        for k,opcje in OPCJE_TELEFONU.items():
            w=Lista();w.addItems(opcje);w.setCurrentText(p[k]);self.wybory[k]=w
            w.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon);w.setMinimumContentsLength(12)
            et=QtWidgets.QLabel(ETYKIETY[k]);et.setWordWrap(True);l.addRow(et,w)
            for x in (w,et): x.setToolTip(PODPOWIEDZI_TEL[k])
        for k,(_,dol,gora,tekst) in PARAMETRY_TELEFONU.items():
            w=QtWidgets.QDoubleSpinBox();w.setRange(dol,gora);w.setDecimals(2);w.setSuffix(' mm')
            w.setKeyboardTracking(False);w.setValue(p[k]);self.pola[k]=w
            et=QtWidgets.QLabel(tekst);et.setWordWrap(True);l.addRow(et,w)
            for x in (w,et): x.setToolTip(PODPOWIEDZI_TEL[k])
        self.historia=Historia(self.dane())
        self.cofnij=QtWidgets.QPushButton(T('Cofnij'));self.ponow=QtWidgets.QPushButton(T('Ponów'))
        self.cofnij.setToolTip(T('Wraca do poprzednich nastaw w tym oknie.'));self.ponow.setToolTip(T('Przywraca cofnięte nastawy.'))
        self.cofnij.clicked.connect(lambda:self.krok(-1));self.ponow.clicked.connect(lambda:self.krok(1))
        self.rysunek=Rysunek();self.rysunek.widok(-65,55)
        self.detale=Lista()
        self.detale.addItem(T('Złożenie z telefonem'),'CALOSC')
        self.detale.addItem(T('Złożenie bez telefonu'),'CZESCI')
        for k,opis in (('Korpus',T('Korpus')),('Suwak',T('Suwak')),
                       ('Nakladka_lewa',T('Nakładka lewa')),('Nakladka_prawa',T('Nakładka prawa')),
                       ('Sprezyna_1',T('Sprężyna 1')),('Sprezyna_3',T('Sprężyna 2')),('Adapter',T('Adapter'))):
            self.detale.addItem(opis,k)
        self.detale.setToolTip(T('Pokazuje całość albo jedną część i tylko te wymiary, które jej dotyczą.'))
        self.detale.currentIndexChanged.connect(self.wybrano_detal)
        self.otwarcie=QtWidgets.QSlider(QtCore.Qt.Horizontal);self.otwarcie.setRange(0,round(p['SkokTel']*10));self.otwarcie.valueChanged.connect(self.odswiez)
        self.otwarcie.setToolTip(T('Rozsuwa suwak w podglądzie. Nie zmienia części.'))
        self.tekst_otwarcia=QtWidgets.QLabel(T('Otwarcie podglądu: 0 mm'))
        self.info=QtWidgets.QPlainTextEdit();self.info.setReadOnly(True)
        self.info.setMinimumHeight(72);self.info.setMaximumHeight(135)
        self.timer=QtCore.QTimer(self);self.timer.setSingleShot(True);self.timer.timeout.connect(self.rysuj)
        for w in self.pola.values(): w.valueChanged.connect(self.zmien)
        for w in self.wybory.values(): w.currentTextChanged.connect(self.zmien)
        self.formularz=l
        # Tryb prosty: mechanizm, mocowanie i wymiary telefonu; luzy, materiały i stół mają wartości domyślne.
        self.wszystkie=QtWidgets.QCheckBox(T('Pokaż wszystkie wymiary'))
        self.wszystkie.setToolTip(T('Odsłania luzy, sprężyny, materiały i pole druku.'))
        self.wszystkie.toggled.connect(self.pokaz_wiersze)
        self.pokaz_wiersze(False)
        panel=QtWidgets.QWidget();panel.setLayout(l)
        scroll=QtWidgets.QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(panel)
        prawa=QtWidgets.QWidget();r=QtWidgets.QVBoxLayout(prawa)
        from stw_rysunki import dodaj_przycisk
        dodaj_przycisk(self,r,'uchwyt')
        r.addWidget(self.detale);r.addWidget(self.rysunek,1);r.addWidget(self.tekst_otwarcia);r.addWidget(self.otwarcie)
        r.addWidget(QtWidgets.QLabel(T('Obracaj myszą. Podgląd bez rzeczywistego gwintu.')))
        split=QtWidgets.QSplitter();split.addWidget(scroll);split.addWidget(prawa);split.setSizes([480,500])
        buttons=QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok|QtWidgets.QDialogButtonBox.Cancel)
        buttons.button(QtWidgets.QDialogButtonBox.Ok).setText(T('Zatwierdź'));buttons.button(QtWidgets.QDialogButtonBox.Cancel).setText(T('Anuluj'))
        buttons.accepted.connect(self.accept);buttons.rejected.connect(self.reject)
        b=QtWidgets.QHBoxLayout();b.addWidget(self.cofnij);b.addWidget(self.ponow);b.addStretch();b.addWidget(buttons)
        layout=QtWidgets.QVBoxLayout(self);layout.addWidget(split,1);layout.addWidget(self.info);layout.addLayout(b)
        self.resize(1040,720)
        self.zmien()

    def showEvent(self,e):
        super().showEvent(e)
        ekran=self.parentWidget().screen().availableGeometry()
        self.resize(min(1040,ekran.width()-30),min(720,ekran.height()-50))
        self.move(ekran.center()-self.rect().center())

    def done(self,r):
        self.timer.stop();super().done(r)

    def pokaz_wiersze(self,wszystkie):
        for k,w in {**self.pola,**self.wybory}.items():
            widoczny=wszystkie or k in PODSTAWOWE_TEL
            w.setVisible(widoczny)
            etykieta=self.formularz.labelForField(w)
            if etykieta is not None: etykieta.setVisible(widoczny)

    def dane(self):
        return {**{k:w.value() for k,w in self.pola.items()},**{k:w.currentText() for k,w in self.wybory.items()}}

    def krok(self,d):
        p=self.historia.krok(d);self.odtwarzanie=True
        try:
            for k,w in self.pola.items(): w.setValue(p[k])
            for k,w in self.wybory.items(): w.setCurrentText(p[k])
        finally: self.odtwarzanie=False
        self.zmien()

    def zmien(self,*_):
        if self.odtwarzanie:return
        self.historia.zapisz(self.dane())
        self.otwarcie.setMaximum(round(self.pola['SkokTel'].value()*10))
        self.cofnij.setEnabled(self.historia.indeks>0)
        self.ponow.setEnabled(self.historia.indeks<len(self.historia.stany)-1)
        self.odswiez()

    def wybrano_detal(self,*_):
        k=self.detale.currentData()
        pola={
            'Korpus':{'SzerokoscTel','DlugoscTel','GruboscTel','SkokTel','LuzTel','GumaTel','ZaciskTel','MaterialTel'},
            'Suwak':{'SzerokoscTel','GruboscTel','SkokTel','LuzTel','GumaTel','ZaciskTel','MaterialTel'},
            'Adapter':{'DlugoscTel','MocowanieTel','LuzGwintuTel','GwintTel','MaterialTel'},
            'Nakladka_lewa':{'GruboscTel','GumaTel','MaterialGumyTel'},
            'Nakladka_prawa':{'GruboscTel','GumaTel','MaterialGumyTel'},
            'Sprezyna_1':{'SprezynaTel','ZaciskTel','MaterialSprezynyTel'},
            'Sprezyna_3':{'SprezynaTel','ZaciskTel','MaterialSprezynyTel'},
        }
        for nazwa,w in {**self.pola,**self.wybory}.items():
            widoczny=k not in pola or nazwa in pola[k]
            w.setVisible(widoczny)
            self.formularz.labelForField(w).setVisible(widoczny)
        self.odswiez()

    def odswiez(self,*_):
        self.tekst_otwarcia.setText(T("Otwarcie podglądu: {0:g} mm").format(self.otwarcie.value()/10))
        self.timer.start(350)

    def rysuj(self):
        try:
            p=self.dane();cz,t,m,dl=generuj_uchwyt(p,False)
            k=self.detale.currentData()
            br=[]
            sk=self.otwarcie.value()/10 if k in ('CALOSC','CZESCI') else 0
            for c in cz:
                if k not in ('CALOSC','CZESCI') and c.nazwa!=k: continue
                s=c.bryla
                if sk and c.nazwa in ('Suwak','Nakladka_prawa'):
                    s=s.copy();s.translate(App.Vector(sk,0,0))
                # Sprężyny i okucia w podglądzie po otwarciu ukrywamy: nie
                # symulujemy deformacji ani naprężeń.
                if sk and c.nazwa.startswith('Sprezyna_'): continue
                br.append((s,c.kolor))
            if k=='CALOSC': br += [(t,(.16,.19,.23))]+(m if not sk else [])
            self.rysunek.ustaw(br);self.info.setPlainText(opis(p,dl)+T(' Sprężyny i nośność wymagają prób.')+(T(' Podgląd otwarcia: okucia i sprężyny ukryte.') if sk else ''))
        except Exception as e:
            self.rysunek.blad(str(e));self.info.setPlainText(T('Błąd geometrii: ')+str(e))

def wybrany_uchwyt():
    doc=App.ActiveDocument
    if doc is None: return None
    wybrane=[x for x in Gui.Selection.getSelection() if hasattr(x,'ZaciskTel')]
    if wybrane: return wybrane[0]
    # Wybranie statywu nie powinno przypadkiem eksportować uchwytu.
    if Gui.Selection.getSelection(): return None
    obiekty=[x for x in doc.Objects if hasattr(x,'ZaciskTel')]
    return obiekty[0] if len(obiekty)==1 else None

def zapytaj(p):
    okno=OknoUchwytu(p)
    return okno.dane() if (okno.exec() if hasattr(okno,'exec') else okno.exec_()) else None

def nowy_uchwyt(doc,p):
    obj=doc.addObject('Part::FeaturePython','UchwytTelefonu')
    obj.Label='Uchwyt telefonu'
    ModelUchwytu(obj);obj.ViewObject.Proxy=0
    ustaw_uchwyt(obj,p)
    return obj

class PolecenieUchwyt:
    def GetResources(self):
        return {'MenuText':T('Nowy uchwyt telefonu'),'ToolTip':T('Generator czterech mechanizmów zacisku i trzech mocowań.')}
    def IsActive(self):return True
    def Activated(self):
        from statywy_gui import wykonaj, wybrany_statyw
        statyw=wybrany_statyw()
        p=zapytaj(DOMYSLNE_TEL)
        if p is None:return
        # Samodzielny dokument zawsze dostępny; po wybraniu zgodnego statywu
        # użytkownik może świadomie uzyskać wspólny widok złożeniowy.
        razem=False
        if statyw is not None and p['MocowanieTel']==MOCOWANIA[0] and str(statyw.Widok)!='Do druku':
            razem=QtWidgets.QMessageBox.question(Gui.getMainWindow(),T('Mocowanie'),
                 T('Dodać uchwyt na wybranym statywie? Połączenie wymaga metalowego nypla G 1/2.'),
                 QtWidgets.QMessageBox.Yes|QtWidgets.QMessageBox.No)==QtWidgets.QMessageBox.Yes
        doc=statyw.Document if razem else App.newDocument('UchwytTelefonu')
        def utworz():
            obj=nowy_uchwyt(doc,p)
            if razem:
                obj.Placement=polozenie_na_statywie(statyw,p)
                obj.StatywReferencyjny=statyw
            return obj
        if wykonaj(doc,T('Utwórz uchwyt telefonu'),utworz):
            Gui.activeDocument().activeView().viewAxonometric();Gui.activeDocument().activeView().fitAll()

class PolecenieZmienUchwyt:
    def GetResources(self):return {'MenuText':T('Zmień uchwyt telefonu'),'ToolTip':T('Edytuj parametry z podglądem i historią.')}
    def IsActive(self):return wybrany_uchwyt() is not None
    def Activated(self):
        from statywy_gui import wykonaj
        obj=wybrany_uchwyt()
        p=zapytaj(odczytaj_uchwyt(obj))
        if p is not None:
            def zmien():
                ustaw_uchwyt(obj,p)
                statyw=getattr(obj,'StatywReferencyjny',None)
                if statyw is not None:
                    if p['MocowanieTel']==MOCOWANIA[0]:
                        obj.Placement=polozenie_na_statywie(statyw,p)
                    else:
                        obj.StatywReferencyjny=None
                return obj
            wykonaj(obj.Document,T('Zmień uchwyt telefonu'),zmien)

class PolecenieDrukUchwytu:
    def GetResources(self):return {'MenuText':T('Uchwyt telefonu – osobne stoły i 3MF'),'ToolTip':T('Eksportuj niezależne części uchwytu, bez telefonu i okuć.')}
    def IsActive(self):return wybrany_uchwyt() is not None
    def Activated(self):
        from statywy_gui import wykonaj_eksport
        try:
            p=odczytaj_uchwyt(wybrany_uchwyt());plan=plan_uchwytu(p)
            docs=utworz_dokumenty(plan,prefiks=T('Uchwyt'))
            for doc in docs:
                App.setActiveDocument(doc.Name);Gui.activeDocument().activeView().viewTop();Gui.activeDocument().activeView().fitAll()
            wykonaj_eksport(plan,T('Uchwyt telefonu: niezależne części i grupy materiałów.'),prefiks=T('Uchwyt'))
        except Exception as e:
            QtWidgets.QMessageBox.critical(Gui.getMainWindow(),'Uchwyt telefonu',str(e))
