# SPDX-License-Identifier: MIT
import FreeCAD as App
import FreeCADGui as Gui
from stw_jezyk import T


# FreeCAD wykonuje InitGui.py w swoim kontekście, bez gwarancji __file__.
class StatywyWorkbench(Gui.Workbench):
    MenuText = 'Statywy'

    def __init__(self):
        from pathlib import Path
        import statywy_wymiary
        from stw_jezyk import T
        self.__class__.ToolTip = T('Składane statywy, wysięgniki, uchwyty telefonu oraz obudowy i kosze mikrofonów')
        self.__class__.Icon = str(Path(statywy_wymiary.__file__).with_name('ikony') / 'statywy.svg')

    def Initialize(self):
        import statywy_gui
        from stw_jezyk import dodaj_menu_jezyka
        polecenia = statywy_gui.zarejestruj()
        self.appendToolbar('Statywy', polecenia)
        self.appendMenu('Statywy', polecenia)
        dodaj_menu_jezyka(self, 'Statywy')

    def Activated(self):
        # Pierwsze wejście otwiera ustawienia; anulowanie niczego nie tworzy.
        if getattr(self, '_pokazano_start', False):
            return
        self._aktywne = True
        from statywy_gui import QtCore
        def otworz():
            if getattr(self, '_aktywne', False) and not getattr(self, '_pokazano_start', False):
                self._pokazano_start = True
                import FreeCADGui as Gui
                Gui.runCommand('Statywy_MiniQFH')
        QtCore.QTimer.singleShot(0, otworz)

    def Deactivated(self):
        self._aktywne = False

    def GetClassName(self):
        return 'Gui::PythonWorkbench'


Gui.addWorkbench(StatywyWorkbench())
from statywy_wymiary import WERSJA
App.Console.PrintMessage(T("Statywy {0}: zarejestrowano środowisko.\n").format(WERSJA))
