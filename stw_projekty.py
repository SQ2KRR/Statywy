# SPDX-License-Identifier: MIT
"""Rodzaje projektów widziane jednakowo: panel, menu i eksport nie muszą wiedzieć, czym się różnią."""
from dataclasses import dataclass, field
from functools import lru_cache
from importlib import import_module

import FreeCAD as App

from stw_galeria import KARTY
from stw_kolory import ZESTAWY, pola_zestawu

PREFERENCJE = 'User parameter:BaseApp/Preferences/Mod/Statywy'
# Właściwość, po której poznajemy obiekt w dokumencie bez wczytywania modułów z geometrią.
CECHY = {'statyw': 'KsztaltStopki', 'smukly': 'ZawiasSmu', 'system': 'RodzajSys', 'mikrofon': 'StylMik', 'uchwyt': 'ZaciskTel', 'soyuz': 'NastawySoyuz'}


@dataclass(frozen=True)
class Rodzaj:
    przedrostek: str                           # początek nazw plików, obiektów i dokumentów ze stołami
    edytor: tuple                              # (moduł, klasa)
    domyslne: dict
    nowy: object                               # (dokument, nastawy) → obiekt
    odczytaj: object = None                    # obiekt → nastawy
    ustaw: object = None                       # (obiekt, nastawy)
    plan: object = None                        # nastawy → [(nazwa stołu, części)]; None: nie ma czego drukować
    kolory_rol: dict = field(default_factory=dict)
    grupowanie: str = ''                       # pole z podziałem części na pliki
    stol: tuple = ()                           # pola z szerokością i długością stołu
    plan_obiektu: object = None                # obiekt → plan z ręcznymi poprawkami w drzewie; None: plan z nastaw

    def nowy_edytor(self, nastawy, zaawansowany):
        modul, klasa = self.edytor
        return getattr(import_module(modul), klasa)(nastawy, zaawansowany)


@lru_cache(maxsize=None)
def rodzaj(klucz):
    """Moduły z geometrią wczytujemy dopiero przy potrzebie: środowisko startuje szybciej."""
    return {'statyw': _statyw, 'smukly': _smukly, 'system': _system, 'mikrofon': _mikrofon, 'uchwyt': _uchwyt, 'soyuz': _soyuz, 'model': _model}[klucz]()


def _z_modelu(przedrostek, model, ustaw):
    """Tworzenie obiektu, który sam przelicza swój kształt z właściwości."""
    def nowy(doc, nastawy):
        obj = doc.addObject('Part::FeaturePython', przedrostek)
        model(obj)
        if App.GuiUp:
            obj.ViewObject.Proxy = 0
            obj.ViewObject.DisplayMode = 'Shaded'      # setki krawędzi moletu i gwintu zlewały się w czarną plamę
        ustaw(obj, nastawy)
        return obj
    return nowy


def _statyw():
    import statywy as st
    from statywy_wymiary import DOMYSLNE, KOLORY_ROL, PARAMETRY
    domyslne = {**{k: v for k, v, *_ in PARAMETRY}, **DOMYSLNE, st.GWINT: 'Tak'}
    return Rodzaj('Statyw', ('statywy_gui', 'EdytorStatywu'), domyslne, _z_modelu('Statyw', st.Model, st.ustaw), st.nastawy, st.ustaw, st.plan_statywu,
                  KOLORY_ROL, 'Grupowanie', ('Stol', 'StolDl'))


def _smukly():
    import stw_smukly as s
    from stw_smukly_wymiary import DOMYSLNE_SMU, KOLORY_ROL_SMU
    return Rodzaj('StatywM6', ('stw_smukly_gui', 'EdytorSmuklego'), DOMYSLNE_SMU, _z_modelu('StatywM6', s.ModelSmukly, s.ustaw_smukly), s.odczytaj_smukly, s.ustaw_smukly,
                  s.plan_smukly, KOLORY_ROL_SMU, 'GrupowanieSmu', ('StolSmu', 'StolDlSmu'))


def _system():
    import stw_system as s
    from stw_system_wymiary import DOMYSLNE_SYS, KOLORY_ROL_SYS
    return Rodzaj('System', ('stw_system_gui', 'EdytorSystemu'), DOMYSLNE_SYS, _z_modelu('System', s.ModelSystemu, s.ustaw_system), s.odczytaj_system, s.ustaw_system,
                  s.plan_systemu, KOLORY_ROL_SYS, 'GrupowanieSys', ('StolSys', 'StolDlSys'))


def _mikrofon():
    import stw_mikrofony as m
    from stw_mikrofony_wymiary import DOMYSLNE_MIK, KOLORY_ROL_MIK
    return Rodzaj('Mikrofon', ('stw_mikrofony_gui', 'EdytorMikrofonu'), DOMYSLNE_MIK, _z_modelu('Mikrofon', m.ModelMikrofonu, m.ustaw_mikrofon), m.odczytaj_mikrofon,
                  m.ustaw_mikrofon, m.plan_mikrofonu, KOLORY_ROL_MIK, 'GrupowanieMik', ('StolMik', 'StolDlMik'))


def _uchwyt():
    import stw_uchwyty as u
    return Rodzaj('Uchwyt', ('stw_uchwyty_gui', 'EdytorUchwytu'), u.DOMYSLNE_TEL, _z_modelu('Uchwyt', u.ModelUchwytu, u.ustaw_uchwyt), u.odczytaj_uchwyt, u.ustaw_uchwyt,
                  u.plan_uchwytu, u.KOLORY_ROL_TEL, 'GrupowanieTel', ('StolTel', 'StolDlTel'))


def _soyuz():
    import stw_soyuz_gui as g
    return Rodzaj('Soyuz', ('stw_soyuz_gui', 'EdytorSoyuz'), g.DOMYSLNE, g.nowy, g.odczytaj, g.ustaw, g.plan, g.KOLORY_ROL, 'grupowanie',
                  ('stol_szer', 'stol_dl'), g.plan_obiektu)


def _model():
    from stw_modele_mikrofonow import wstaw_model
    from stw_modele_mikrofonow_gui import DOMYSLNE, argumenty
    return Rodzaj('Model', ('stw_modele_mikrofonow_gui', 'EdytorModelu'), DOMYSLNE, lambda doc, nastawy: wstaw_model(doc, *argumenty(nastawy)))


# ---------------------------------------------------------------- nowy projekt

def rodzaj_obiektu(obj):
    return next((klucz for klucz, cecha in CECHY.items() if hasattr(obj, cecha)), None)


def nastawy_karty(karta):
    """Nastawy nowego projektu z galerii, w kolorach ostatnio wybranego zestawu."""
    _, klucz, zmiany, _, _ = KARTY[karta]
    r = rodzaj(klucz)
    if klucz == 'model':
        return {**r.domyslne, **zmiany}
    gotowe = {}
    if klucz == 'statyw':
        from statywy_wymiary import WARIANTY
        wymiary, opcje = WARIANTY[zmiany['wariant']]
        gotowe = {**wymiary, **opcje}
    if klucz == 'smukly':
        from stw_smukly_wymiary import ODMIANY_SMU
        gotowe = ODMIANY_SMU[zmiany['wariant']]
    # Dopóki użytkownik nie wybrał swoich kolorów, projekt wygląda jak na karcie.
    wybrany = App.ParamGet(PREFERENCJE).GetString('ZestawKolorow', '')
    zestaw = wybrany if wybrany in ZESTAWY else zmiany.get('zestaw', next(iter(ZESTAWY)))
    zmiany = {k: v for k, v in zmiany.items() if k not in ('wariant', 'zestaw')}
    return {**r.domyslne, **gotowe, **zmiany, **pola_zestawu(zestaw, r.kolory_rol)}
