# SPDX-License-Identifier: MIT
import FreeCAD as App
import FreeCADGui as Gui


# FreeCAD wykonuje InitGui.py w swoim kontekście, bez gwarancji __file__.
class StatywyWorkbench(Gui.Workbench):
    MenuText = 'Statywy'
    ToolTip = 'Składane statywy do anten z gwintem G 1/2'

    def Initialize(self):
        import statywy_gui
        polecenia = statywy_gui.zarejestruj()
        self.appendToolbar('Statywy', polecenia)
        self.appendMenu('Statywy', polecenia)

    def GetClassName(self):
        return 'Gui::PythonWorkbench'


Gui.addWorkbench(StatywyWorkbench())
from statywy_wymiary import WERSJA
App.Console.PrintMessage(f'Statywy {WERSJA}: zarejestrowano środowisko.\n')
