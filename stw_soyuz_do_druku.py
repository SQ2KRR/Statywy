# SPDX-License-Identifier: MIT
"""Hobbystyczna obudowa mikrofonowa, nie dokumentacja fabryczna.
Wszystkie wymiary w mm, oś Z, przód -Y. Części kupne nie trafiają do 3MF.
"""
from dataclasses import dataclass, asdict, replace
from pathlib import Path
import math
import json
from functools import lru_cache
import FreeCAD as App
import Part
from stw_modele_mikrofonow import V, X, Y, Z, walec, pierscien, obrot_gladki, KREM, ZLOTO, NIEBIESKI, CIEMNY
from stw_kolory import KOLORY, tlo_tabliczki
from stw_emblemat_soyuz import emblemat
from stw_bryly import obrotowa
from stw_gwinty import gwint_zewnetrzny, wytnij_gwint
from statywy_wymiary import GWINT_DZ, LUZY_GWINTU, luz_gwintu
from stw_produkcja import Czesc, eksportuj_plan, nowy_folder_eksportu, stoly_czesci

POLACZENIA = ("Gwint", "Wkręty", "Klej")
MOCOWANIA = ("G 1/2 – gwint w spodzie", "Bez – otwór na przewód")
EMBLEMATY = ("Wpuszczany", "Nakładka", "Bez emblematu")
MATERIALY = ("PETG", "PLA", "ASA", "ABS", "TPU", "PA")
R = 27.5
Z_DOL = 26.
Z_GORA = 120.
DL_ZLACZA = 9.
SKOK_ZLACZA = 3.
RDZEN = 22.6
WIERZCH = 24.0
# Pierścień łączący tuleję z kopułą; o promieniu dna bruzdy pokrywałby się z nią i psuł bryłę.
R_STYKU = RDZEN-.4
PROMIEN_PRZELOTU = 20.5
Z_GLOWICY = 202.
# Części leżące w złożeniu w płaszczyźnie XZ drukują się na płasko po obrocie wokół X.
OBROT_DO_DRUKU = {"Przednia_ramka_siatki": 90, "Tylna_ramka_siatki": 90, "Adapter_kapsuly": 90,
                  "Docisk_kapsuly": 90, "Glowica": 90, "Sanki_PCB": -90}
TOL = 1e-4
# Spód z gwintem G 1/2. Wkręty stoją dalej od osi niż w spodzie z otworem, bo tam weszłyby w gwint; w tym miejscu kopuła ma 13 mm materiału.
R_SPODU, H_SPODU, H_GWINTU = 21.5, 8.5, 14.
R_TULEI = 13.5
R_WKRETOW = 17.

@dataclass(frozen=True)
class NastawySoyuz:
    mocowanie: str = MOCOWANIA[0]
    luz_gwintu: str = "Normalny – 0,20 mm"
    gwint_wlasny: float = .2
    polaczenie: str = "Gwint"
    luz: float = .30
    kapsula: float = 34.
    grubosc_kapsuly: float = 6.
    pcb_szer: float = 26.
    pcb_dl: float = 65.
    pcb_gr: float = 1.6
    pcb_otwory_x: float = 22.
    pcb_otwory_z: float = 61.
    przewod: float = 3.
    otwor_spodu: float = 12.
    logo: str = "Wpuszczany"
    material_korpus: str = "PETG"
    material_zloto: str = "PETG"
    material_logo: str = "PETG"
    material_uchwyty: str = "PETG"
    material_kapsula: str = "PETG"
    # Domyślne kolory odpowiadają zestawowi „Krem i złoto”.
    kolor_korpus: str = "Kremowy"
    kolor_zloto: str = "Złoty"
    kolor_tlo: str = "Granatowy"
    kolor_wnetrze: str = "Czarny"
    grupowanie: str = "Według materiału i koloru"
    stol_szer: float = 250.
    stol_dl: float = 250.

    def sprawdz(self):
        if self.polaczenie not in POLACZENIA or self.logo not in EMBLEMATY:
            raise ValueError("Nieznany wariant połączenia lub emblematu.")
        if self.mocowanie not in MOCOWANIA or self.luz_gwintu not in LUZY_GWINTU or not 0 <= self.gwint_wlasny <= .6:
            raise ValueError("Nieznane mocowanie albo luz gwintu poza zakresem 0–0,6 mm.")
        if not .15 <= self.luz <= .55: raise ValueError("Luz promieniowy 0,15–0,55 mm.")
        if not 6 <= self.kapsula <= 36 or not 2 <= self.grubosc_kapsuly <= 12:
            raise ValueError("Kapsuła Ø6–36, grubość 2–12 mm.")
        if not 12 <= self.pcb_szer <= 30 or not 25 <= self.pcb_dl <= 70 or not .8 <= self.pcb_gr <= 3:
            raise ValueError("Płytka 12–30 × 25–70 mm, grubość 0,8–3 mm.")
        if not 5 <= self.pcb_otwory_x <= self.pcb_szer-3 or not 8 <= self.pcb_otwory_z <= self.pcb_dl-3:
            raise ValueError("Rozstaw otworów PCB musi zostawić minimum 1,5 mm do jej krawędzi.")
        if not 1.5 <= self.przewod <= 3.5 or not 5 <= self.otwor_spodu <= 18:
            raise ValueError("Przewód Ø1,5–3,5, otwór spodu Ø5–18 mm.")
        if any(m not in MATERIALY for m in (self.material_korpus,self.material_zloto,self.material_logo,self.material_uchwyty,self.material_kapsula)):
            raise ValueError("Nieznany materiał.")

def poprawna(n, b):
    if b.isNull() or not b.isValid() or not b.Solids or b.Volume <= TOL:
        raise ValueError("Niepoprawna bryła: "+n)
    if not all(s.isClosed() for s in b.Solids):
        raise ValueError("Otwarta bryła: "+n)
    return b

def sklej(a, b):
    wynik=a.fuse(b).removeSplitter()
    if wynik.Volume < max(a.Volume,b.Volume)-TOL:
        raise ValueError("Połączenie brył utraciło materiał.")
    return wynik

def gwint(z, luz=0.):
    """Pręt z trapezowym zwojem FDM, nie gwint normowy. Luz poszerza go promieniowo i osiowo.

    Bruzdę wycinamy z pręta. Zwój doklejany do tulei dawał bryłę, której FreeCAD nie umiał już przeciąć: widok przekroju był pusty.
    """
    h=WIERZCH-RDZEN
    zarys=dict(d=2*(WIERZCH+luz),skok=SKOK_ZLACZA,h=h,wierzch=.86+luz,zbocze=math.degrees(math.atan(.65/(h+.18+luz))))
    return gwint_zewnetrzny(zarys,DL_ZLACZA).translated(V(0,0,z))

def profil_zlacza(n, z):
    """Zwraca część męską oraz narzędzie wewnętrzne, we wspólnej fazie kątowej."""
    if n.polaczenie=="Gwint":
        # Zbieżność na pierwszym i ostatnim milimetrze ułatwia rozpoczęcie wkręcania; schodzi tuż pod dno bruzdy, żeby krawędzie się nie pokryły.
        r=RDZEN-.1
        fazy=obrotowa([(0,z),(r,z),(WIERZCH+.1,z+1.1),(WIERZCH+.1,z+DL_ZLACZA-1.1),(r,z+DL_ZLACZA),(0,z+DL_ZLACZA)])
        meski=gwint(z).common(fazy).cut(walec(PROMIEN_PRZELOTU,DL_ZLACZA+2,z=z-1))
        zenski=gwint(z,n.luz)
    else:
        meski=pierscien(25-n.luz,PROMIEN_PRZELOTU,DL_ZLACZA,z=z)
        zenski=walec(25,DL_ZLACZA,z=z)
    return poprawna("tuleja",meski),poprawna("gniazdo",zenski)

def otwory_promieniowe(b, z, srednica, glebokosc, r=28.):
    for i in range(3):
        a=2*math.pi*i/3+math.pi/6
        kier=V(-math.cos(a),-math.sin(a),0)
        b=b.cut(Part.makeCylinder(srednica/2,glebokosc,V(-r*kier.x,-r*kier.y,z),kier))
    return b.removeSplitter()

def spod_z_gwintem(n, obrys_kopuly):
    """Spód z gniazdem G 1/2. Kopuła stoi na jego kołnierzu, więc ciężar mikrofonu jej nie odrywa, a wkręty tylko trzymają całość razem."""
    spod=walec(R_SPODU,H_SPODU).cut(obrys_kopuly)
    spod=sklej(spod,walec(R_TULEI,H_GWINTU))
    spod=spod.makeChamfer(.8,[e for e in spod.Edges if e.BoundBox.ZMax<TOL])
    for x,y in _wkrety_spodu(R_WKRETOW):
        spod=spod.cut(walec(1.65,H_SPODU+2,x,y,-.1)).cut(walec(3.,3.5,x,y,-.1))
    spod=wytnij_gwint(spod,luz_gwintu(n.luz_gwintu,n.gwint_wlasny),0,H_GWINTU,walec(GWINT_DZ/2+2,H_GWINTU+.01))
    return poprawna("spód z gwintem",spod)

def _wystepy_sanek():
    """Dwa występy w dolnej tulei na wyjmowane sanki z elektroniką, poza środkowym przejściem kabla. Wkręty M3 w osi Z."""
    wynik=[]
    for x in (-12.,12.):
        lug=Part.makeBox(7,11,5,V(x-3.5,7,30)).common(walec(RDZEN-.5,5,z=30))
        wynik.append(lug.cut(walec(1.25,5.2,x,12,29.9)))
    return wynik

def _wkrety_spodu(r):
    return [(r*math.cos(2*math.pi*i/3),r*math.sin(2*math.pi*i/3)) for i in range(3)]

# Nazwa części: (pole z materiałem, pole z kolorem).
_OZDOBNA = ("material_zloto", "kolor_zloto")
WYGLAD = {
    "Korpus": ("material_korpus", "kolor_korpus"),
    "Logo_tlo": ("material_logo", "kolor_tlo"),
    "Adapter_kapsuly": ("material_kapsula", "kolor_wnetrze"),
    "Docisk_kapsuly": ("material_uchwyty", "kolor_wnetrze"),
    "Sanki_PCB": ("material_uchwyty", "kolor_wnetrze"),
}
# Pola, które nie zmieniają kształtu: nie mogą unieważniać zapamiętanej geometrii.
BEZ_WPLYWU_NA_KSZTALT = ("material_korpus", "material_zloto", "material_logo", "material_uchwyty", "material_kapsula",
                         "kolor_korpus", "kolor_zloto", "kolor_tlo", "kolor_wnetrze", "grupowanie", "stol_szer", "stol_dl")

def elementy(n=NastawySoyuz()):
    """Części drukowane w położeniu montażowym, w kolorach i materiałach z nastaw."""
    n.sprawdz()
    wzor=NastawySoyuz()
    ksztalt=replace(n,**{k:getattr(wzor,k) for k in BEZ_WPLYWU_NA_KSZTALT})
    # Litery muszą odcinać się od tła; w zestawach, gdzie oba mają jeden kolor, tło bierze kolor korpusu.
    n=replace(n,kolor_tlo=tlo_tabliczki(n.kolor_tlo,n.kolor_zloto,n.kolor_korpus))
    wynik=[]
    for c in _bryly(ksztalt):
        material,kolor=WYGLAD.get(c.nazwa,_OZDOBNA)
        wynik.append(replace(c,material=getattr(n,material),kolor=KOLORY[getattr(n,kolor)]))
    return tuple(wynik)

@lru_cache(maxsize=4)
def _bryly(n):
    wynik=[]
    def dodaj(nazwa,b,k,m):
        poprawna(nazwa,b)
        if len(b.Solids)!=1 and nazwa!="Logo_litery":
            raise ValueError("Część nie jest jedną bryłą: "+nazwa)
        wynik.append(Czesc(nazwa,m,b,k))
    z1,z2=Z_DOL,Z_GORA-DL_ZLACZA
    dolny,gn_d=profil_zlacza(n,z1)
    gorny,gn_g=profil_zlacza(n,z2)
    korpus=walec(R,Z_GORA-Z_DOL,z=Z_DOL)
    korpus=korpus.cut(walec(25,Z_GORA-Z_DOL-2*DL_ZLACZA,z=Z_DOL+DL_ZLACZA))
    korpus=korpus.cut(gn_d).cut(gn_g).removeSplitter()
    # Kopuły mają drożną komorę, zamiast pełnej bryły odniesienia.
    obrys_dolu=obrot_gladki([(15,6),(22,7),(27.5,15),(27.5,26)])
    dol=obrys_dolu.cut(Part.makeCone(10,20.5,20.2,V(0,0,5.9)))
    # Wspólna strefa 0,2 mm poprawia niezawodność połączenia tulei z kopułą.
    dol=sklej(dol,pierscien(R_STYKU,PROMIEN_PRZELOTU, .4,z=z1-.2))
    # Ścian zwoju nie scalamy (removeSplitter): po scaleniu FreeCAD nie umie tej bryły przeciąć.
    dol=dol.fuse([dolny,*_wystepy_sanek()])
    gora=obrot_gladki([(27.5,120),(27.5,135),(16,148),(8,148)])
    gora=gora.cut(Part.makeCone(20.5,4.2,28.2,V(0,0,119.9)))
    gora=sklej(gora,pierscien(R_STYKU,PROMIEN_PRZELOTU,.4,z=Z_GORA-.2))
    gora=gora.fuse(gorny)
    if n.polaczenie=="Wkręty":
        for z in (z1+DL_ZLACZA/2,z2+DL_ZLACZA/2):
            korpus=otwory_promieniowe(korpus,z,3.2,4.0)
        dol=otwory_promieniowe(dol,z1+DL_ZLACZA/2,2.5,4.0,25.)
        gora=otwory_promieniowe(gora,z2+DL_ZLACZA/2,2.5,4.0,25.)

    if n.mocowanie==MOCOWANIA[0]:
        spod=spod_z_gwintem(n,obrys_dolu)
        dol=dol.cut(walec(R_TULEI+n.luz,20,z=5))
        for x,y in _wkrety_spodu(R_WKRETOW):
            dol=dol.cut(walec(1.25,10.2,x,y,5.9))
    else:
        # Osobny spód, otwór na przewód / adapter złącza do wymiarowania.
        spod=pierscien(15,n.otwor_spodu/2,6,z=0)
        # Trzy osiowe wkręty w dolnym rancie, poza otworem. Gniazda w kopule.
        for x,y in _wkrety_spodu(12.3):
            spod=spod.cut(walec(1.6,6.2,x,y,-.1))
            dol=dol.cut(walec(1.25,4.6,x,y,5.9))

    # Oddzielna część z szyjką i głowicą. Połączenie z kopułą na wsuwany czop
    # i jeden wkręt M2 od tyłu (nie na powierzchni przedniej).
    szyjka=obrot_gladki([(8.8,154),(4.5,163),(2.0,176),(5,179.5)])
    szyjka=sklej(szyjka,walec(10.3,6.2,z=148))
    # Czop Ø7,8 z luzem do gniazda Ø8,4, przez otwór biegnie przewód.
    szyjka=sklej(szyjka,walec(3.9,5.2,z=143))
    # Rozdzielona głowica i szyjka: czop ustalający, przejście przewodu
    # i M2. Pozwala położyć głowicę na stole osią Y bez drukowania szyjki w powietrzu.
    szyjka=szyjka.common(Part.makeBox(30,30,34,V(-15,-15,142)))
    szyjka=sklej(szyjka,walec(3.0,4.5,z=175.8))
    szyjka=szyjka.cut(walec(n.przewod/2,40,z=142))
    gniazdo=walec(4.2,6.1,z=142)
    gora=gora.cut(gniazdo)
    gora=gora.cut(Part.makeCylinder(1.15,10.2,V(0,14,145),-Y))
    szyjka=szyjka.cut(Part.makeCylinder(.85,1.8,V(0,4.1,145),-Y))
    szyjka=szyjka.cut(Part.makeCylinder(.75,1.0,V(0,3.1,178.3),-Y))
    def walec_glowicy(r,h,y):
        return walec(r,h,0,y,Z_GLOWICY,Y)
    glowica=walec_glowicy(24,18.5,-9.5)
    glowica=sklej(glowica,walec(5.5,4.8,z=176))
    # Wnętrze wycinamy z pełnej bryły po dodaniu króćca; nie wykonujemy
    # drugiego cięcia po istniejącej powierzchni walca (niestabilna triangulacja).
    glowica=glowica.cut(walec_glowicy(21.5,17.0,-9.6))
    glowica=glowica.cut(walec_glowicy(19.5,1.8,7.3))
    glowica=glowica.cut(walec(3.0+n.luz,8,z=175.9))
    glowica=glowica.cut(Part.makeCylinder(1.05,3,V(0,5.6,178.3),-Y))
    # Przednia ramka z czopem i dwoma M2, żeby można było wyjąć kapsułę.
    # Tylna ramka jest wsuwana w mniejszy otwór przy oporze i klejona.
    przednia=pierscien(24,19.5,1.5,0,-11,Z_GLOWICY,Y)
    przednia=sklej(przednia,pierscien(21.5-n.luz,19.5,2.8,0,-9.7,Z_GLOWICY,Y))
    for znak in (-1,1):
        os=V(-znak,0,0)
        glowica=glowica.cut(Part.makeCylinder(1.05,4,V(znak*25,-7.75,Z_GLOWICY),os))
        przednia=przednia.cut(Part.makeCylinder(.75,2,V(znak*(21.6-n.luz),-7.75,Z_GLOWICY),os))
    tylna=pierscien(24,17.8,2,0,9,Z_GLOWICY,Y)
    tylna=sklej(tylna,pierscien(19.5-n.luz,17.8,1.1,0,8.1,Z_GLOWICY,Y))
    dodaj("Przednia_ramka_siatki",przednia,ZLOTO,n.material_zloto)
    dodaj("Tylna_ramka_siatki",tylna,ZLOTO,n.material_zloto)
    # Wymienny adapter kapsuły: kieszeń od frontu, tylny opór i osobny docisk.
    rk=n.kapsula/2
    przod=-5.3
    nosnik=pierscien(21.5-n.luz,rk-.75,12.7,0,przod,Z_GLOWICY,Y)
    nosnik=nosnik.cut(walec(rk+n.luz,n.grubosc_kapsuly+.1,0,przod-.1,Z_GLOWICY,Y))
    docisk=pierscien(21.5-n.luz,rk-.75,1.5,0,przod-1.5,Z_GLOWICY,Y)
    # Dwie śruby M2 obok kapsuły; zachowujemy pełny otwór akustyczny.
    for x in (-19.65,19.65):
        nosnik=nosnik.cut(walec(.85,5,x,przod-.1,Z_GLOWICY,Y))
        docisk=docisk.cut(walec(1.15,1.7,x,przod-1.6,Z_GLOWICY,Y))
    # Wycięcie od dołu umożliwia przeprowadzenie przewodów przez obrzeże adaptera.
    nosnik=nosnik.cut(Part.makeBox(n.przewod+1,15,4,V(-(n.przewod+1)/2,przod-.2,Z_GLOWICY-21.6)))
    dodaj("Adapter_kapsuly",nosnik,CIEMNY,n.material_kapsula)
    dodaj("Docisk_kapsuly",docisk,CIEMNY,n.material_uchwyty)

    # Wyjmowane sanki PCB, płytka pionowa w płaszczyźnie XZ. Dwie śruby
    # mocują stopę do występów dolnej tulei; cztery M2 mocują płytkę.
    w=n.pcb_szer+4; z0=38.; h=n.pcb_dl+4
    sanki=Part.makeBox(w,2,h,V(-w/2,6,z0))
    stopa=Part.makeBox(30,8,2,V(-15,5,35))
    # Trójkątny wspornik zastąpiony ciągłym grzbietem, nie luźną płytką.
    sanki=sklej(sanki,Part.makeBox(min(w,30),2,3.2,V(-min(w,30)/2,6,35)))
    sanki=sklej(sanki,stopa)
    for x in (-12,12):
        sanki=sanki.cut(walec(1.6,2.2,x,12,34.9))
    for x in (-n.pcb_otwory_x/2,n.pcb_otwory_x/2):
        for z in (z0+h/2-n.pcb_otwory_z/2,z0+h/2+n.pcb_otwory_z/2):
            boss=walec(2.6,3.2,x,3,z,Y)
            sanki=sklej(sanki,boss)
            sanki=sanki.cut(walec(.85,5.5,x,2.8,z,Y))
    # Dwa mostki z otworami na opaski kablowe. Przewód przebiega na tylnej
    # stronie sanek i nie zajmuje miejsca na elementy elektroniczne.
    for z in (z0+10,z0+h-9):
        ucho=Part.makeBox(8,4,6,V(-4,7.8,z))
        ucho=ucho.cut(Part.makeBox(8.2,2.5,2.5,V(-4.1,8.5,z+1.75)))
        sanki=sklej(sanki,ucho)
    dodaj("Sanki_PCB",sanki,CIEMNY,n.material_uchwyty)

    if n.logo!="Bez emblematu":
        ramka,tlo,tekst,kieszen=emblemat(tryb="wpuszczany" if n.logo=="Wpuszczany" else "nakladka",luz=n.luz)
        if kieszen is not None: korpus=korpus.cut(kieszen).removeSplitter()
        dodaj("Logo_ramka",ramka,ZLOTO,n.material_zloto)
        dodaj("Logo_tlo",tlo,NIEBIESKI,n.material_logo)
        dodaj("Logo_litery",tekst,ZLOTO,n.material_zloto)
    dodaj("Korpus",korpus,KREM,n.material_korpus)
    dodaj("Dolna_kopula",dol,ZLOTO,n.material_zloto)
    dodaj("Gorna_kopula",gora,ZLOTO,n.material_zloto)
    dodaj("Szyjka",szyjka,ZLOTO,n.material_zloto)
    dodaj("Glowica",glowica,ZLOTO,n.material_zloto)
    dodaj("Spod_z_gwintem" if n.mocowanie==MOCOWANIA[0] else "Spod_z_otworem",spod,ZLOTO,n.material_zloto)
    return tuple(wynik)

def nastawy_obiektu(grupa):
    """Nastawy zapisane w dokumencie; pola dodane w nowszej wersji dostają wartości domyślne."""
    # Obudowy sprzed 4.2 nie miały gwintu. Domyślny gwint zmieniłby komuś kształt części, które już wydrukował.
    return NastawySoyuz(**{"mocowanie":MOCOWANIA[1],**json.loads(grupa.NastawySoyuz)})

def wstaw_obudowe(doc,nazwa,n=NastawySoyuz(),czesci=None):
    grupa=doc.addObject("App::Part","ObudowaSoyuz")
    grupa.Label=nazwa+" – obudowa do prób"
    grupa.addProperty("App::PropertyString","NastawySoyuz","Projekt")
    wypelnij(grupa,n,czesci)
    return grupa

def wypelnij(grupa,n,czesci=None):
    """Tworzy albo przelicza części obudowy. Te same obiekty zostają, więc nazwy i odwołania użytkownika przeżywają edycję."""
    czesci=elementy(n) if czesci is None else czesci
    doc=grupa.Document
    grupa.NastawySoyuz=json.dumps(asdict(n),ensure_ascii=False)
    stare={ob.KodCzesci:ob for ob in grupa.Group if hasattr(ob,"KodCzesci")}
    for c in czesci:
        ob=stare.pop(c.nazwa,None)
        if ob is None:
            ob=nowa_czesc(doc,c.nazwa)
            grupa.addObject(ob)
        ob.Shape=c.bryla
        ob.MaterialDruku=c.material
        ob.KolorDruku=c.kolor
        if App.GuiUp:
            ob.ViewObject.ShapeColor=c.kolor
    for ob in stare.values():
        doc.removeObject(ob.Name)
    wstaw_kupne(grupa,n)
    doc.recompute()

def nowa_czesc(doc,nazwa):
    ob=doc.addObject("Part::Feature","CzescObudowy")
    ob.Label=nazwa
    ob.addProperty("App::PropertyString","MaterialDruku","Druk 3D")
    ob.addProperty("App::PropertyColor","KolorDruku","Druk 3D")
    ob.addProperty("App::PropertyString","KodCzesci","Druk 3D")
    ob.KodCzesci=nazwa
    ob.setEditorMode("KodCzesci",1)
    return ob

def kupne(n):
    """Wkładka i płytka wyłącznie jako obwiednie do oceny miejsca; nie trafiają do druku."""
    return (("Kapsuła – obwiednia",walec(n.kapsula/2,n.grubosc_kapsuly,0,-5.3,Z_GLOWICY,Y)),
            ("Płytka PCB – obwiednia",Part.makeBox(n.pcb_szer,n.pcb_gr,n.pcb_dl,V(-n.pcb_szer/2,3-n.pcb_gr,40))))

def wstaw_kupne(grupa,n):
    doc=grupa.Document
    refs=next((x for x in grupa.Group if x.isDerivedFrom("App::DocumentObjectGroup")),None)
    if refs is None:
        refs=doc.addObject("App::DocumentObjectGroup","ElementyKupne")
        refs.Label="Elementy kupne – pogląd (nie do druku)"
        grupa.addObject(refs)
    for ob in list(refs.Group):
        doc.removeObject(ob.Name)
    for label,b in kupne(n):
        ob=doc.addObject("Part::Feature","ElementKupny")
        ob.Label=label; ob.Shape=b; refs.addObject(ob)
        if App.GuiUp: ob.ViewObject.Transparency=65; ob.ViewObject.ShapeColor=(.25,.55,.3)

def _kolor_z_listy(kolor):
    """FreeCAD zapisuje kolor z dokładnością do 1/255, więc wracamy do wartości z listy; inaczej plik dostałby kod zamiast nazwy."""
    return next((k for k in KOLORY.values() if all(abs(a-b)<.006 for a,b in zip(k,kolor))),tuple(kolor[:3]))

def czesci_z_dokumentu(grupa):
    """Eksport po otwarciu FCStd, uwzględnia bieżące kolory i materiały użytkownika."""
    wynik=[]
    for ob in grupa.Group:
        if not hasattr(ob,"KodCzesci"): continue
        if not ob.MaterialDruku.strip(): raise ValueError("Brak materiału części "+ob.Label)
        b=ob.Shape.copy()
        poprawna(ob.Label,b)
        wynik.append(Czesc(ob.KodCzesci,ob.MaterialDruku,b,_kolor_z_listy(ob.KolorDruku)))
    if not wynik: raise ValueError("Brak części drukowanych.")
    return wynik,nastawy_obiektu(grupa)

def stoly_druku(czesci,n):
    """Stoły z częściami obróconymi do druku. Emblemat idzie osobno, bo jego trzy kolory muszą zostać na swoich miejscach."""
    zwykle,logo=[],[]
    for c in czesci:
        b=c.bryla.copy()
        jest_logo=c.nazwa.startswith("Logo_")
        kat=-90 if jest_logo else OBROT_DO_DRUKU.get(c.nazwa,0)
        if kat: b.rotate(V(),X,kat)
        (logo if jest_logo else zwykle).append(replace(c,bryla=b))
    plan=stoly_czesci({"Stol":n.stol_szer,"StolDl":n.stol_dl,"OdstepDruku":5.},{"Grupowanie":n.grupowanie},zwykle)
    if logo:
        bb=Part.Compound([c.bryla for c in logo]).BoundBox
        przesuniecie=V(5-bb.XMin,5-bb.YMin,-bb.ZMin)
        plan.append(("Emblemat_wielokolorowy",[replace(c,bryla=c.bryla.translated(przesuniecie)) for c in logo]))
    return plan

def eksportuj(czesci,folder,n=NastawySoyuz()):
    """Komplet 3MF i nastawy w nowym katalogu, bez okien dialogowych."""
    cel=nowy_folder_eksportu(folder,"Soyuz")
    eksportuj_plan(stoly_druku(czesci,n),cel,osobne_stl=False,prefiks="Soyuz")
    (cel/"nastawy.json").write_text(json.dumps(asdict(n),indent=2,ensure_ascii=False),encoding="utf-8")
    return cel
