# SPDX-License-Identifier: MIT
"""Deterministyczna geometria BREP. Wszystkie długości w milimetrach."""
import math
import FreeCAD as App
import Part
from stw_jezyk import T
V = App.Vector
PARAMETRY = [
 ('Srednica',50.,T('Średnica podstawy')),('Plyta',4.5,T('Grubość podstawy')),
 ('Mufa',30.,T('Średnica mufy')),('Gwint',15.,T('Długość gwintu G 1/2')),
 ('Kompensacja',0.2,T('Promieniowy luz gwintu')),('Dlugosc',40.,T('Długość nogi ze stopką')),
 ('Szerokosc',18.,T('Szerokość nogi')),('Grubosc',10.,T('Grubość nogi')),
 ('Jezyk',12.,T('Szerokość języka')),('Ucho',5.,T('Grubość ucha')),('Luz',0.25,T('Luz boczny')),
 ('Otwor',3.2,T('Otwór osi')),('Stopka',6.,T('Długość stopki')),('SciankaTPU',1.5,T('Ścianka stopki')),
 ('Podzialka',2.5,T('Podziałka moletu')),('Relief',0.6,T('Wysokość moletu')),('Ramka',1.5,T('Gładka ramka')),
 ('Kat',65.,T('Kąt od pionu'))]

def sprawdz(p):
    if any(not math.isfinite(p[k]) or p[k]<=0 for k,_,_ in PARAMETRY):
        raise ValueError(T('Wymiary muszą być dodatnie i skończone.'))
    if not 15 <= p['Kat'] <= 80 or p['Jezyk'] > p['Szerokosc'] or p['Grubosc'] < p['Otwor']+3:
        raise ValueError(T('Nieprawidłowe proporcje zawiasu lub kąt.'))
    if p['Mufa'] < 20.955+2*p['Kompensacja']+4 or p['Mufa'] > p['Srednica']:
        raise ValueError(T('Mufa ma zbyt cienką ściankę lub wystaje poza podstawę.'))
    if p['Dlugosc'] < p['Grubosc']*1.5+p['Stopka']+2*p['Ramka'] or p['Stopka'] <= p['SciankaTPU']+1:
        raise ValueError(T('Za krótka noga lub stopka.'))
    if min(p['Szerokosc'],p['Grubosc']) <= 2*p['SciankaTPU']+2 or p['Szerokosc'] <= 2*p['Ramka']:
        raise ValueError(T('Brak miejsca na stopkę lub molet.'))
    if p['Podzialka'] < 0.8 or p['Relief'] > p['Podzialka']/2:
        raise ValueError(T('Nieprawidłowa podziałka lub wysokość moletu.'))
    if p['Jezyk']+2*p['Luz']+2*p['Ucho'] > p['Srednica']*0.65:
        raise ValueError(T('Zawiasy są za szerokie względem podstawy.'))

def walec(r,h,x=0,y=0,z=0,kierunek=V(0,0,1)):
    return Part.makeCylinder(r,h,V(x,y,z),kierunek)

def pudlo(x,y,z,a,b,c):
    return Part.makeBox(a,b,c,V(x,y,z))

def bryla(s,nazwa):
    s=s.removeSplitter()
    if s.isNull() or not s.isValid() or len(s.Solids)!=1:
        raise ValueError(T('Niepoprawna bryła: ')+nazwa)
    return s

def podstawa(p,gwint):
    r=p['Srednica']/2; t=p['Plyta']; g=p['Gwint']; h=max(t,g)
    s=walec(r,t).fuse(walec(p['Mufa']/2,h))
    # Oś styczna do okręgu, pod płytą. Ucha zachodzą na płytę.
    a=p['Grubosc']/2; x=r-a; z=-a-1; pol=p['Jezyk']/2+p['Luz']
    for kat in (0,120,240):
        for y in (-pol-p['Ucho'],pol):
            u=pudlo(x-a,y,z,a*2,p['Ucho'],t-z).fuse(walec(a,p['Ucho'],x,y,z,V(0,1,0)))
            u=u.cut(walec(p['Otwor']/2,p['Ucho']+2,x,y-1,z,V(0,1,0)))
            u.rotate(V(),V(0,0,1),kat); s=s.fuse(u)
    # Profil podstawowy Whitwortha: przybliżony profil trapezowy, nie certyfikowany gwint.
    skok=25.4/14; rmax=20.955/2+p['Kompensacja']; rmin=rmax-0.640327*skok
    s=s.cut(walec(rmin,h+2,z=-1))
    if gwint:
        hel=Part.makeHelix(skok,h+2*skok,rmin)
        hel.translate(V(0,0,-skok))
        punkty=[V(rmin-0.15,0,-skok-skok*.36),V(rmax,0,-skok-skok*.09),V(rmax,0,-skok+skok*.09),V(rmin-0.15,0,-skok+skok*.36)]
        profil=Part.makePolygon(punkty+[punkty[0]])
        frez=Part.Wire(hel.Edges).makePipeShell([Part.Wire(profil.Edges)],True,True)
        s=s.cut(frez)
    else:
        s=s.cut(walec(rmax,h+2,z=-1))
    return bryla(s,'podstawa')

def noga(p,wzor):
    # Lokalnie X wzdłuż nogi, Y wzdłuż osi śruby, Z normalnie do moletu.
    a=p['Grubosc']/2; w=p['Szerokosc']; j=p['Jezyk']; l=p['Dlugosc']; t=p['SciankaTPU']; k=p['Stopka']; koniec=l-a
    s=walec(a,j,0,-j/2,0,V(0,1,0)).fuse(pudlo(0,-j/2,-a,a*1.5,j,2*a))
    s=s.fuse(pudlo(a*1.4,-w/2,-a,koniec-k-a*1.4,w,2*a))
    # Trzpień stopki z poszerzeniem zatrzaskowym.
    start=koniec-k; dl=k-t
    s=s.fuse(pudlo(start-.1,-w/2+t,-a+t,dl+.1,w-2*t,2*a-2*t))
    s=s.fuse(pudlo(start+dl*.55,-w/2+t-.35,-a+t-.35,dl*.3,w-2*t+.7,2*a-2*t+.7))
    s=s.cut(walec(p['Otwor']/2,j+2,0,-j/2-1,0,V(0,1,0)))
    x0=a*1.5+p['Ramka']; x1=start-p['Ramka']; y0=-w/2+p['Ramka']; y1=-y0
    if wzor!='Gładki' and x1>x0:
        pole=pudlo(x0,y0,a-.05,x1-x0,y1-y0,p['Relief']+.05)
        krok=p['Podzialka']; dlug=2*(x1-x0+y1-y0); cx=(x0+x1)/2; cy=0
        for znak in ([1,-1] if wzor=='Rombowy' else [1]):
            for i in range(-math.ceil(dlug/krok),math.ceil(dlug/krok)+1):
                b=pudlo(-dlug/2,i*krok-krok*.18,a-.05,dlug,krok*.36,p['Relief']+.05)
                b.rotate(V(),V(0,0,1),znak*45); b.translate(V(cx,cy,0)); b=b.common(pole)
                if b.Volume>1e-7: s=s.fuse(b)
    return bryla(s,'noga')

def stopka(p):
    a=p['Grubosc']/2; w=p['Szerokosc']; k=p['Stopka']; t=p['SciankaTPU']; x=p['Dlugosc']-a-k; luz=.15
    s=pudlo(x,-w/2,-a,k,w,2*a)
    s=s.cut(pudlo(x-.1,-w/2+t-luz,-a+t-luz,k-t+.1,w-2*t+2*luz,2*a-2*t+2*luz))
    return bryla(s,'stopka')

def generuj(p,wzor='Rombowy',gwint=True):
    sprawdz(p)
    return podstawa(p,gwint),noga(p,wzor),stopka(p)

class Model:
    def __init__(self,obj):
        obj.Proxy=self
        for k,v,opis in PARAMETRY:
            obj.addProperty('App::PropertyAngle' if k=='Kat' else 'App::PropertyLength',k,'Wymiary',opis); setattr(obj,k,v)
        obj.addProperty('App::PropertyEnumeration','Wzor','Wygląd'); obj.Wzor=['Rombowy','Skośny','Gładki']
        obj.addProperty('App::PropertyBool','GwintRzeczywisty','Wymiary'); obj.GwintRzeczywisty=True
        obj.addProperty('App::PropertyEnumeration','Widok','Widok'); obj.Widok=['Rozłożony','Złożony','Do druku']
        obj.addProperty('App::PropertyString','Stan','Diagnostyka'); obj.setEditorMode('Stan',1)
    def execute(self,obj):
        try:
            p={k:float(getattr(obj,k).Value) for k,_,_ in PARAMETRY}
            b,n,t=generuj(p,str(obj.Wzor),obj.GwintRzeczywisty)
            czesci=[b]; kolory=[(0.9,.35,.08)]
            if str(obj.Widok)=='Do druku':
                b.translate(V(0,0,-b.BoundBox.ZMin)); czesci=[b]
                for i in range(3):
                    for s,y in ((n.copy(),0),(t.copy(),p['Szerokosc']+5)):
                        s.translate(V(p['Srednica']/2+20-s.BoundBox.XMin,i*(2*p['Szerokosc']+12)+y-s.BoundBox.YMin,-s.BoundBox.ZMin)); czesci.append(s); kolory.append((.75,.79,.82) if y==0 else (.9,.35,.08))
            else:
                kat=p['Kat'] if str(obj.Widok)=='Rozłożony' else 0
                for az in (0,120,240):
                    for s,c in ((n.copy(),(.75,.79,.82)),(t.copy(),(.9,.35,.08))):
                        s.rotate(V(),V(0,1,0),90-kat); s.translate(V(p['Srednica']/2-p['Grubosc']/2,0,-p['Grubosc']/2-1)); s.rotate(V(),V(0,0,1),az); czesci.append(s); kolory.append(c)
            obj.Shape=Part.makeCompound(czesci)
            if App.GuiUp: obj.ViewObject.DiffuseColor=[c for s,c in zip(czesci,kolory) for _ in s.Faces]
            obj.Stan=T('Bryły poprawne; kolizje złożenia wymagają kontroli.')
        except Exception as e:
            obj.Stan=str(e); App.Console.PrintError(T('Statywy: ')+str(e)+'\n'); raise
    def dumps(self): return None
    def loads(self,state): pass
