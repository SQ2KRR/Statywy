# SPDX-License-Identifier: MIT
"""Wstawianie modeli odniesienia do aktywnego złożenia Statywów."""
from pathlib import Path
import FreeCAD as App
import FreeCADGui as Gui
from stw_jezyk import T
from stw_podglad import QtCore, QtGui, QtWidgets
from stw_modele_mikrofonow import MODELE, wstaw_model


def wybierz_model():
    okno=QtWidgets.QDialog(Gui.getMainWindow())
    okno.setWindowTitle(T('Modele mikrofonów'))
    uklad=QtWidgets.QFormLayout(okno)
    model=QtWidgets.QComboBox()
    model.addItems(MODELE)
    kosz=QtWidgets.QCheckBox(T('Z koszykiem antywibracyjnym'))
    kosz.setChecked(True)
    detal=QtWidgets.QCheckBox(T('Szczegółowy gwint i siatka'))
    detal.setChecked(True)
    kat=QtWidgets.QDoubleSpinBox()
    kat.setRange(-45,80); kat.setSuffix('°')
    podglad=QtWidgets.QLabel()
    podglad.setAlignment(QtCore.Qt.AlignCenter)
    podglad.setMinimumHeight(190)
    uklad.addRow(podglad)
    podglad.setToolTip(T("Podgląd przykładowy modelu; nie uwzględnia bieżących opcji."))
    uklad.addRow(T('Model'),model)
    uklad.addRow(kosz)
    uklad.addRow(detal)
    uklad.addRow(T('Pochylenie główki Shure'),kat)
    przesuniecie=[]
    for os in ('X','Y','Z'):
        pole=QtWidgets.QDoubleSpinBox()
        pole.setRange(-10000,10000);pole.setDecimals(2);pole.setSuffix(' mm')
        uklad.addRow(os,pole);przesuniecie.append(pole)
    if Gui.Selection.getSelectionEx():
        # Współrzędne są jawne w polach, użytkownik może je zmienić przed zatwierdzeniem.
        sel=Gui.Selection.getSelectionEx()[0]
        if len(sel.SubObjects)==1 and sel.SubObjects[0].ShapeType=='Vertex':
            for pole,w in zip(przesuniecie,(sel.SubObjects[0].Point.x,sel.SubObjects[0].Point.y,sel.SubObjects[0].Point.z)):
                pole.setValue(w)
    komunikat=QtWidgets.QLabel(T('Model odniesienia do statywu. Nie jest projektem mikrofonu do druku ani deklaracją nośności.'))
    komunikat.setWordWrap(True)
    uklad.addRow(komunikat)
    przyciski=QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
    przyciski.accepted.connect(okno.accept); przyciski.rejected.connect(okno.reject)
    uklad.addRow(przyciski)
    def odswiez(*_):
        shure=model.currentText()==MODELE[2]
        kosz.setEnabled(not shure);kat.setEnabled(shure)
        plik=Path(__file__).with_name('ikony')/'galeria'/('mik_shure.png' if shure else 'mik_soyuz.png')
        obraz=QtGui.QPixmap(str(plik))
        if not obraz.isNull():
            podglad.setPixmap(obraz.scaled(150,210,QtCore.Qt.KeepAspectRatio,QtCore.Qt.SmoothTransformation))
    model.currentIndexChanged.connect(odswiez)
    odswiez()
    if not okno.exec_():
        return None
    doc=App.ActiveDocument or App.newDocument('MikrofonOdniesienia')
    doc.openTransaction(T('Wstaw model mikrofonu'))
    try:
        grupa=wstaw_model(doc,model.currentText(),detal.isChecked(),kosz.isChecked(),kat.value())
        grupa.Placement=App.Placement(App.Vector(*(p.value() for p in przesuniecie)),App.Rotation())
        doc.recompute()
        doc.commitTransaction()
    except Exception as blad:
        doc.abortTransaction()
        App.Console.PrintError(str(blad)+'\n')
        QtWidgets.QMessageBox.critical(okno,T('Błąd generatora'),str(blad))
        return None
    widok=Gui.activeDocument().activeView()
    widok.viewAxonometric();widok.fitAll()
    return grupa
