# SPDX-License-Identifier: MIT
"""Parametryczny uchwyt telefonu: niezależne części, mm, standardowe okucia.

Oś X – szerokość telefonu, Y – jego długość, Z – grubość.
Telefon i metalowe okucia są referencjami, nie częściami do druku.
"""
import math
from functools import lru_cache
import FreeCAD as App
import Part
from stw_geometria_stara import bryla
from statywy import narzedzia_gwintu, obrocony
from statywy_wymiary import MATERIALY, OPCJE, LUZY_GWINTU, OPIS_LUZU_GWINTU, luz_gwintu
from stw_produkcja import Czesc, stoly_czesci
from stw_jezyk import T

V=App.Vector
X,Y,Z=V(1,0,0),V(0,1,0),V(0,0,1)
ZACISKI=['Śruba M5','Sprężyny rozciągane','Sprężyna ściskana','Sprężyny drukowane']
MOCOWANIA=['G 1/2 – łącznik metalowy','1/4-20 – nakrętka metalowa','Płytka 2 × M5','Bez adaptera']
PARAMETRY_TELEFONU={
 'SzerokoscTel':(76.,55.,105.,T('Szerokość telefonu z etui')),
 'DlugoscTel':(155.,100.,190.,T('Długość telefonu z etui')),
 'GruboscTel':(11.,6.,22.,T('Grubość telefonu z etui')),
 'SkokTel':(12.,6.,18.,T('Zapas otwarcia suwaka')),
 'LuzTel':(.35,.15,.65,T('Luz prowadnicy na stronę')),
 'GumaTel':(1.5,1.,3.,T('Grubość nakładek TPU')),
 'SprezynaTel':(2.,1.4,3.,T('Grubość ramion sprężyny drukowanej')),
 'GwintTel':(.2,0.,.6,T('Luz promieniowy gwintu')),
 'StolTel':(220.,100.,500.,T('Szerokość stołu')),
 'StolDlTel':(220.,100.,500.,T('Długość stołu')),
}
OPCJE_TELEFONU={'ZaciskTel':ZACISKI,'MocowanieTel':MOCOWANIA,'LuzGwintuTel':list(LUZY_GWINTU),
                'MaterialTel':MATERIALY,'MaterialGumyTel':MATERIALY,'MaterialSprezynyTel':MATERIALY,
                'GrupowanieTel':OPCJE['Grupowanie']}
DOMYSLNE_TEL={**{k:v[0] for k,v in PARAMETRY_TELEFONU.items()},**{k:v[0] for k,v in OPCJE_TELEFONU.items()},
              'MaterialGumyTel':'TPU','MaterialSprezynyTel':'PA'}
# Podpowiedzi pokazywane po najechaniu na pole w oknie i we właściwościach obiektu.
PODPOWIEDZI_TEL={
 'SzerokoscTel':T('Zmierz telefon razem z etui w najszerszym miejscu.'),
 'DlugoscTel':T('Od długości zależą dolne podpory, na których telefon stoi.'),
 'GruboscTel':T('Grubość razem z etui. Szczęki są o 4 mm wyższe.'),
 'SkokTel':T('O ile suwak otwiera się ponad szerokość telefonu, żeby dało się go włożyć.'),
 'LuzTel':T('Szczelina między suwakiem a kanałem. Zwiększ, jeśli po wydruku suwak chodzi ciężko.'),
 'GumaTel':T('Grubość miękkich nakładek na obu szczękach.'),
 'SprezynaTel':T('Grubsze ramiona trzymają mocniej, ale łatwiej pękają. Dotyczy tylko sprężyn drukowanych.'),
 'GwintTel':T('Działa przy wyborze „Własny” w polu „Luz gwintu”. Dotyczy gwintu G 1/2 w adapterze.'),
 'LuzGwintuTel':OPIS_LUZU_GWINTU,
 'StolTel':T('Szerokość pola druku do rozmieszczenia części.'),
 'StolDlTel':T('Długość pola druku do rozmieszczenia części.'),
 'ZaciskTel':T('Śruba M5 trzyma najpewniej. Sprężyny pozwalają wkładać telefon jedną ręką, ale ich siłę trzeba dobrać w próbie.'),
 'MocowanieTel':T('G 1/2 łączy się ze statywem metalowym nyplem, 1/4-20 pasuje do statywów foto, płytka ma dwa otwory M5.'),
 'MaterialTel':T('Materiał korpusu, suwaka i adaptera.'),
 'MaterialGumyTel':T('Materiał nakładek na szczęki; domyślnie miękki TPU.'),
 'MaterialSprezynyTel':T('Materiał sprężyn drukowanych; PA znosi zginanie lepiej niż PLA.'),
 'GrupowanieTel':T('Jak rozdzielić części na stoły i pliki 3MF.'),
}
KOLOR=(.24,.50,.70); SUWAK=(.95,.52,.13); GUMA=(.18,.19,.20); SPREZYNA=(.36,.70,.41); STAL=(.65,.67,.69)

def sprawdz(p):
    p={**DOMYSLNE_TEL,**p}
    for k,(v,d,g,_) in PARAMETRY_TELEFONU.items():
        if not math.isfinite(p[k]) or not d<=p[k]<=g:
            raise ValueError(f'{k}: zakres {d:g}–{g:g} mm.')
    for k,v in OPCJE_TELEFONU.items():
        if p[k] not in v: raise ValueError(T('Nieznana opcja: ')+k)
    return p

def pudlo(x,y,z,a,b,c): return Part.makeBox(a,b,c,V(x,y,z))
def walec(r,h,x,y,z,os=Z): return Part.makeCylinder(r,h,V(x,y,z),os)
def szesciokat(r,h,x,y,z,os=Z):
    punkty=[V(r*math.cos(i*math.pi/3),r*math.sin(i*math.pi/3),0) for i in range(6)]
    s=Part.Face(Part.makePolygon(punkty+[punkty[0]])).extrude(V(0,0,h))
    s.rotate(V(), Z.cross(os) if os!=Z else X, math.degrees(Z.getAngle(os)))
    s.translate(V(x,y,z));return s

def ramie_sprezyste(xa,xb,y,z,t,znak):
    """Planarna sprężyna meandrowa, promienie połączeń; bez wyznaczenia siły."""
    # Otwory na śruby M3 w pogrubionych oczkach; wydruk płasko.
    d=(xb-xa)/4
    pts=[(xa,y),(xa+d,y),(xa+d,y+znak*10),(xa+2*d,y+znak*10),
         (xa+2*d,y+znak*3),(xa+3*d,y+znak*3),(xa+3*d,y+znak*10),(xb,y+znak*10),(xb,y)]
    h=4.
    elementy=[walec(t/2,h,x,y,z) for x,y in pts]
    for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
        dl=math.hypot(x2-x1,y2-y1)
        s=pudlo(0,-t/2,z,dl,t,h)
        s.rotate(V(),Z,math.degrees(math.atan2(y2-y1,x2-x1)));s.translate(V(x1,y1,0))
        elementy.append(s)
    for x in (xa,xb): elementy.append(walec(4.5,h,x,y,z))
    s=elementy[0].fuse(elementy[1:])
    for x in (xa,xb): s=s.cut(walec(1.7,h+2,x,y,z-1))
    return bryla(s,T('sprężyna drukowana'))

def adapter(p,dokladny):
    """Kątownik przykręcony z tyłu zacisku; podstawa prostopadła do telefonu."""
    typ=p['MocowanieTel']
    if typ==MOCOWANIA[3]: return None
    # Stopa niżej niż dolna krawędź telefonu: nic nie zwisa w obszar nóg statywu.
    y0=-p['DlugoscTel']/2-10
    s=pudlo(-19,y0,-20,38,22-y0,6)
    stopa=pudlo(-19,y0,-52,38,8,38)
    boss=walec(15,14,0,y0,-36,Y)
    s=s.fuse([stopa,boss])
    # Dwa kliny boczne pod kątownikiem.
    for x in (-19,14):
        pts=[V(x,y0+8,-50),V(x,y0+8,-20),V(x,y0+31,-20)]
        s=s.fuse(Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(5,0,0)))
    for y in (-17,17): s=s.cut(walec(2.2,8,0,y,-21))
    if typ==MOCOWANIA[0]:
        luz=luz_gwintu(p['LuzGwintuTel'],p['GwintTel'])
        if dokladny:
            for narz in narzedzia_gwintu({'Kompensacja':luz},0,14):
                narz.rotate(V(),X,-90);narz.translate(V(0,y0,-36))
                # Ograniczyć długie narzędzie do stopy, nie wycinać ramienia.
                s=s.cut(narz.common(walec(12,14,0,y0,-36,Y)))
        else:
            s=s.cut(walec(10.48+luz,14,0,y0,-36,Y))
    elif typ==MOCOWANIA[1]:
        s=s.cut(szesciokat(11.45/math.sqrt(3),5.8,0,y0,-36,Y))
        s=s.cut(walec(3.4,14,0,y0,-36,Y))
    else:
        for x in (-12,12): s=s.cut(walec(2.7,15,x,y0,-36,Y))
    return bryla(s,T('adapter telefonu'))

@lru_cache(maxsize=8)
def _generuj(dane,dokladny):
    p=dict(dane)
    w,l,t,sk,luz,g=(p[k] for k in ('SzerokoscTel','DlugoscTel','GruboscTel','SkokTel','LuzTel','GumaTel'))
    lewy,prawy=-w/2-g,w/2+g
    x0=lewy-7; koniec=prawy-8; poczatek=max(x0+10,prawy-43)
    # Płaska podporowa powierzchnia z kanałem suwaka poniżej.
    korpus=pudlo(x0,-22,-14,koniec-x0,44,20)
    kanal=pudlo(x0+7,-13.5-luz,-11-luz,koniec-x0-6,27+2*luz,9+2*luz)
    korpus=korpus.cut(kanal)
    # Stała szczęka i przedni rant; wycięcie na telefon nie dociska wyświetlacza.
    korpus=korpus.fuse([pudlo(x0,-22,5,7,44,t+4),pudlo(lewy-.5,-22,6+t+.6,g+2.5,44,2.4)])
    # Dolne podpory zależą od długości telefonu. Środek pozostaje otwarty
    # (16 mm) dla przewodu; etui opiera się na dwóch ramionach.
    for x in (-20,8):
        dol=-l/2-3.4
        korpus=korpus.fuse([pudlo(x,dol,0,12,-21-dol,6),
                            pudlo(x,dol,5,12,3,1+t*.65)])
    suwak=pudlo(poczatek,-13.5,-11,prawy+1-poczatek,27,9)
    suwak=suwak.fuse([pudlo(prawy,-22,-11,7,44,t+20),pudlo(prawy-g-2,-22,6+t+.6,g+2.5,44,2.4)])
    # Ogranicznik skoku: śruba M3 w pilocie od spodu, wchodzi w podłużną
    # szczelinę suwaka. Zabezpiecza przed przypadkowym wysunięciem prowadnicy.
    pin=koniec-4; py=8.5; a=pin-sk-.2; b=pin+3.
    korpus=korpus.cut(walec(1.35,4,pin,py,-14))
    szczelina=pudlo(a,py-1.7,-12,b-a,3.4,11).fuse([walec(1.7,11,a,py,-12),walec(1.7,11,b,py,-12)])
    suwak=suwak.cut(szczelina)
    # Otwory montażowe w podporach bocznych, poza prowadnicą suwaka.
    for y in (-17,17):
        korpus=korpus.cut(walec(2.2,22,0,y,-15))
        korpus=korpus.cut(walec(4.2,3,0,y,3))
    zacisk=p['ZaciskTel']; elementy=[]
    dlugosc_sruby=math.ceil((prawy+7-x0+sk+8)/5)*5
    metal=[]
    if zacisk in (ZACISKI[0],ZACISKI[2]):
        # Przelot M5 i kieszeń na nakrętkę od lewej z pełnym oporem na dnie.
        korpus=korpus.cut(walec(2.7,koniec-x0+1,x0,-0.,-6.5,X))
        korpus=korpus.cut(szesciokat(8.35/math.sqrt(3),4.4,x0,0,-6.5,X))
        suwak=suwak.cut(walec(2.7,prawy+8-poczatek,poczatek,0,-6.5,X))
        if zacisk==ZACISKI[2]:
            # Sprężyna naciskowa zewnętrzna na pręcie; podkładka i dwie nakrętki.
            # Obwiednia referencyjna, nie model zwojów; prowadzenie przez pręt M5.
            xs=prawy+7
            metal.append((walec(6,sk+10,xs,0,-6.5,X).cut(walec(4,sk+10,xs,0,-6.5,X)),STAL))
            dlugosc_sruby+=25
        metal.append((walec(2.5,dlugosc_sruby,x0,0,-6.5,X),STAL))
    else:
        # Boczne ucha z otworami M3; brak kolizji z prowadnicą.
        xa,xb=koniec-16,prawy+4
        for znak in (-1,1):
            y=znak*28
            for kt,x in ((0,xa),(1,xb)):
                u=walec(4.5,4,x,y,-9).fuse(pudlo(x-4.5,min(y,znak*20),-9,9,8,4))
                u=u.cut(walec(1.7,6,x,y,-10))
                if kt==0: korpus=korpus.fuse(u)
                else: suwak=suwak.fuse(u)
            if zacisk==ZACISKI[3]:
                s=ramie_sprezyste(xa,xb,y,-5,p['SprezynaTel'],znak)
                elementy.append(Czesc('Sprezyna_'+str(znak+2),p['MaterialSprezynyTel'],s,SPREZYNA))
            else:
                metal.append((walec(3,(xb-xa)-8,xa+4,y,-3,X),STAL))
    elementy[:0]=[Czesc('Korpus',p['MaterialTel'],bryla(korpus,T('korpus telefonu')),KOLOR),
                  Czesc('Suwak',p['MaterialTel'],bryla(suwak,T('suwak telefonu')),SUWAK),
                  Czesc('Nakladka_lewa',p['MaterialGumyTel'],pudlo(lewy,-20,6,g,40,t-.2),GUMA),
                  Czesc('Nakladka_prawa',p['MaterialGumyTel'],pudlo(prawy-g,-20,6,g,40,t-.2),GUMA)]
    ad=adapter(p,dokladny)
    if ad is not None: elementy.append(Czesc('Adapter',p['MaterialTel'],ad,KOLOR))
    telefon=pudlo(-w/2,-l/2,6,w,l,t)
    return elementy,telefon,metal,dlugosc_sruby

def generuj_uchwyt(p,dokladny=True):
    return _generuj(tuple(sprawdz(p).items()),bool(dokladny))

def plan_uchwytu(p,dokladny=True):
    p=sprawdz(p)
    # Korpus: płaskimi plecami, suwak: stroną ramienia; adapter na stopie;
    # nakładki TPU płasko, sprężyny płasko w płaszczyźnie meandra.
    from dataclasses import replace
    elementy=[]
    for c in generuj_uchwyt(p,dokladny)[0]:
        s=c.bryla
        if c.nazwa.startswith('Sprezyna_'):
            # Stan swobodny krótszy o 2 mm niż rozstaw oczek w złożeniu.
            prawy=p['SzerokoscTel']/2+p['GumaTel']; xa=prawy-24; xb=prawy+4
            znak=-1 if c.nazwa.endswith('_1') else 1
            s=ramie_sprezyste(xa,xb-2,znak*28,-5,p['SprezynaTel'],znak)
        if c.nazwa=='Adapter': s=obrocony(s,90,X)
        elif c.nazwa.startswith('Nakladka'): s=obrocony(s,90,Y)
        elementy.append(replace(c,bryla=s))
    return stoly_czesci({'Stol':p['StolTel'],'StolDl':p['StolDlTel'],'OdstepDruku':5.},
                        {'Grupowanie':p['GrupowanieTel']},elementy)

def opis(p,dlugosc):
    spr=p['ZaciskTel']
    okucia=(
      T("Śruba / pręt M5 ok. {0} mm, nakrętka M5 i podkładka.").format(dlugosc) if spr==ZACISKI[0] else
      T("Pręt M5 ok. {0} mm, sprężyna ściskana na pręcie (dobór siły i długości), podkładki i kontrnakrętki.").format(dlugosc) if spr==ZACISKI[2] else
      T('4 × M3 z podkładkami i 2 sprężyny rozciągane (dobór siły i skoku).') if spr==ZACISKI[1] else
      T('4 × M3 z podkładkami; drukowane sprężyny eksperymentalne (2 mm wstępnego rozciągnięcia) – próba zmęczeniowa wymagana.'))
    return okucia+T(' Ogranicznik suwaka: M3×6 (naciąć gwint w pilocie, dopasować głębokość). Nakładki TPU mocowane cienką taśmą. Adapter: 2 × M4 z niskim łbem i nakrętkami. G 1/2 wymaga metalowego nypla dwustronnego. Podpory dolne są dostosowane do długości telefonu; pozostawiono szczelinę na przewód. Zabezpiecz telefon dodatkową linką.')

class ModelUchwytu:
    def __init__(self,obj):
        obj.Proxy=self
        for k,(_,_,_,opis) in PARAMETRY_TELEFONU.items():
            obj.addProperty('App::PropertyLength',k,'Uchwyt telefonu',opis+'. '+PODPOWIEDZI_TEL[k]);setattr(obj,k,DOMYSLNE_TEL[k])
        for k,opcje in OPCJE_TELEFONU.items():
            obj.addProperty('App::PropertyEnumeration',k,'Uchwyt telefonu',PODPOWIEDZI_TEL[k]);setattr(obj,k,opcje);setattr(obj,k,DOMYSLNE_TEL[k])
        obj.addProperty('App::PropertyLink','StatywReferencyjny',T('Mocowanie'),T('Statyw, na którym uchwyt ma być pokazany. Działa z mocowaniem G 1/2.'))
        obj.addProperty('App::PropertyString','Stan','Diagnostyka',T('Lista okuć i uwagi montażowe'));obj.setEditorMode('Stan',1)
    def onDocumentRestored(self,obj):
        # Dokument sprzed 1.3 nie ma wyboru luzu gwintu; dostaje domyślny, czyli dotychczasowe 0,20 mm.
        for k,(_,_,_,opis) in PARAMETRY_TELEFONU.items():
            if not hasattr(obj,k):
                obj.addProperty('App::PropertyLength',k,'Uchwyt telefonu',opis+'. '+PODPOWIEDZI_TEL[k]);setattr(obj,k,DOMYSLNE_TEL[k])
        for k,opcje in OPCJE_TELEFONU.items():
            if not hasattr(obj,k):
                obj.addProperty('App::PropertyEnumeration',k,'Uchwyt telefonu',PODPOWIEDZI_TEL[k]);setattr(obj,k,opcje);setattr(obj,k,DOMYSLNE_TEL[k])
    def execute(self,obj):
        p=odczytaj_uchwyt(obj)
        cz,telefon,metal,dl=generuj_uchwyt(p,True)
        obj.Shape=Part.Compound([c.bryla for c in cz])
        if App.GuiUp:
            obj.ViewObject.DiffuseColor=[c.kolor for c in cz for _ in c.bryla.Faces]
        obj.Stan=opis(p,dl)
        statyw=getattr(obj,'StatywReferencyjny',None)
        if statyw is not None and p['MocowanieTel']==MOCOWANIA[0]:
            obj.Placement=polozenie_na_statywie(statyw,p)
            if str(statyw.Widok)=='Do druku': obj.Stan+=T(' Powróć do widoku złożenia statywu, aby ocenić mocowanie.')
    def dumps(self): return None
    def loads(self,state): pass

def odczytaj_uchwyt(obj):
    return {**{k:float(getattr(obj,k).Value) for k in PARAMETRY_TELEFONU},
            **{k:str(getattr(obj,k)) for k in OPCJE_TELEFONU}}

def ustaw_uchwyt(obj,p):
    for k,v in sprawdz(p).items(): setattr(obj,k,v)

def polozenie_na_statywie(statyw,p):
    """Referencyjne mocowanie na górnej płycie z 8 mm odstępem dla nypla."""
    rot=App.Rotation(V(1,0,0),90)
    pl=App.Placement(V(0,-36,statyw.Plyta.Value+p['DlugoscTel']/2+10+8),rot)
    return statyw.Placement.multiply(pl)
