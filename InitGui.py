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
        from stw_jezyk import T, nazwa_z_dopiskiem
        self.__class__.MenuText = nazwa_z_dopiskiem(self.MenuText)
        self.__class__.ToolTip = T('Składane statywy, wysięgniki, uchwyty telefonu oraz obudowy i kosze mikrofonów')
        self.__class__.Icon = str(Path(statywy_wymiary.__file__).with_name('ikony') / 'statywy.svg')

    def Initialize(self):
        import stw_polecenia
        from stw_jezyk import dodaj_menu_jezyka
        stw_polecenia.zarejestruj(self)
        dodaj_menu_jezyka(self, self.MenuText)

    def Activated(self):
        # Panel boczny jest głównym miejscem pracy, tak jak w pozostałych dodatkach SQ2KRR.
        from stw_panel import pokaz_panel
        pokaz_panel()

    def Deactivated(self):
        from stw_panel import ukryj_panel
        ukryj_panel()

    def GetClassName(self):
        return 'Gui::PythonWorkbench'


Gui.addWorkbench(StatywyWorkbench())
from statywy_wymiary import WERSJA
App.Console.PrintMessage(T("Statywy {0}: zarejestrowano środowisko.\n").format(WERSJA))
