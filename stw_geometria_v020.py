# SPDX-License-Identifier: MIT
"""Generator bryłowy statywu. Jednostki: mm i stopnie."""
import math
import FreeCAD as App
import Part
from stw_geometria_stara import walec,pudlo,bryla,podstawa as stara_podstawa
from stw_zlacza import dobierz
from stw_jezyk import T
V=App.Vector
PARAMETRY=[('Srednica',50.,T('Średnica podstawy')),('Plyta',4.5,T('Grubość płyty')),('Mufa',30.,T('Średnica mufy')),('Gwint',15.,T('Głębokość gwintu')),('Kompensacja',.2,T('Luz promieniowy gwintu')),('Dlugosc',40.,T('Długość sztywnej nogi')),('Szerokosc',18.,T('Szerokość nogi')),('Grubosc',10.,T('Grubość nogi')),('Jezyk',12.,T('Język górny')),('Ucho',5.,T('Maksymalna grubość ucha górnego')),('Luz',.25,T('Luz boczny')),('Podzialka',2.5,T('Podziałka moletu')),('Relief',.6,T('Wysokość moletu')),('Ramka',1.5,T('Ramka moletu')),('Kat',65.,T('Kąt od pionu')),('StopkaSzer',22.,T('Szerokość stopki')),('StopkaDl',16.,T('Długość stopki')),('StopkaGr',4.,T('Grubość uchwytu stopki')),('TPU',3.,T('Grubość TPU')),('JezykDol',8.,T('Język dolny')),('UchoDol',4.,T('Maksymalna grubość ucha dolnego')),('SrubaGora',3.,T('Średnica śruby górnej M3/M4')),('DlugoscGora',30.,T('Długość śruby górnej')),('SrubaDol',3.,T('Średnica śruby dolnej M3/M4')),('DlugoscDol',25.,T('Długość śruby dolnej')),('Podkladka',.5,T('Grubość jednej podkładki')),('KatStopki',0.,T('Odchylenie stopki od poziomu')),('LuzNakretki',.15,T('Luz gniazda nakrętki')),('MotylekSzer',20.,T('Rozpiętość motylka'))]
OPCJE={'Wzor':['Rombowy','Skośny','Gładki'],'Widok':['Rozłożony','Złożony','Do druku'],'TypStopki':['Płaska','Półokrągła'],'LebGora':['Sześciokątny','Imbusowy','Kulisty'],'LebDol':['Sześciokątny','Imbusowy','Kulisty'],'NakretkaGora':['Motylek','Zwykła','Samohamowna'],'NakretkaDol':['Motylek','Zwykła','Samohamowna']}

def sprawdz(p,o=None):
    o=o or {k:v[0] for k,v in OPCJE.items()}
    for k,_,_ in PARAMETRY:
        if not math.isfinite(p[k]) or (p[k]<=0 and k not in ('KatStopki','Podkladka','Kompensacja')): raise ValueError(T('Nieprawidłowy parametr: ')+k)
    if not 15<=p['Kat']<=80 or abs(p['KatStopki'])>60: raise ValueError(T('Kąt poza zakresem.'))
    if p['Mufa']<25+2*p['Kompensacja'] or p['Mufa']>p['Srednica'] or p['Gwint']<p['Plyta']: raise ValueError(T('Nieprawidłowa mufa.'))
    if p['Dlugosc']<3*p['Grubosc'] or p['Jezyk']>p['Szerokosc'] or p['JezykDol']>p['Szerokosc'] or p['Grubosc']<max(p['SrubaGora'],p['SrubaDol'])+4: raise ValueError(T('Nieprawidłowe proporcje nogi.'))
    if p['Podzialka']<1 or p['Relief']>p['Podzialka']/2 or p['Ramka']*2>=p['Szerokosc']: raise ValueError(T('Nieprawidłowy molet.'))
    g=dobierz(p['SrubaGora'],p['DlugoscGora']-(2 if o['NakretkaGora']=='Motylek' else 0),p['Jezyk'],p['Ucho'],p['Luz'],p['Podkladka'],o['NakretkaGora']=='Samohamowna')
    d=dobierz(p['SrubaDol'],p['DlugoscDol']-(2 if o['NakretkaDol']=='Motylek' else 0),p['JezykDol'],p['UchoDol'],p['Luz'],p['Podkladka'],o['NakretkaDol']=='Samohamowna')
    if g['pakiet']>p['Srednica']*.65 or d['pakiet']>p['StopkaSzer']: raise ValueError(T('Zawias za szeroki względem podstawy lub stopki.'))
    if p['StopkaDl']<p['Grubosc']+2 or p['StopkaGr']<2 or p['TPU']<2: raise ValueError(T('Stopka za mała.'))
    return g,d

def zaokragl(s,r):
    try:
        t=s.makeFillet(r,[e for e in s.Edges if abs(e.Vertexes[-1].Point.z-e.Vertexes[0].Point.z)>1e-5]); return t if t.isValid() else s
    except Exception: return s

def otwor(s,x,z,j,m): return s.cut(walec(m/2,j+2,x,-j/2-1,z,V(0,1,0)))

def noga(p,g,d,wzor):
    a=p['Grubosc']/2; w=p['Szerokosc']; l=p['Dlugosc']-2*a; j=g['jezyk']; k=d['jezyk']
    s=walec(a,j,0,-j/2,0,V(0,1,0)).fuse(pudlo(0,-j/2,-a,a*1.3,j,2*a))
    s=s.fuse(zaokragl(pudlo(a,-w/2,-a,l-2*a,w,2*a),min(1.5,a/3)))
    s=s.fuse(pudlo(l-a*1.3,-k/2,-a,a*1.3,k,2*a)).fuse(walec(a,k,l,-k/2,0,V(0,1,0)))
    s=otwor(otwor(s,0,0,j,g['otwor']),l,0,k,d['otwor'])
    # Wypukłe romby o stałej podziałce, bez przecinania ramki.
    krok=p['Podzialka']; r=krok*.44; x0=a+p['Ramka']; x1=l-a-p['Ramka']; y1=w/2-p['Ramka']
    if wzor!='Gładki':
        if (x1-x0)*2*y1/krok**2>1000: raise ValueError(T('Za dużo elementów moletu.'))
        for i in range(math.ceil((x0+r)/krok),math.floor((x1-r)/krok)+1):
            for j2 in range(math.ceil((-y1+r)/krok),math.floor((y1-r)/krok)+1):
                x=i*krok;y=j2*krok
                if wzor=='Rombowy':
                    pts=[V(x-r,y,a-.05),V(x,y-r,a-.05),V(x+r,y,a-.05),V(x,y+r,a-.05)]
                    b=Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,p['Relief']+.05))
                else:
                    b=pudlo(x-r,y-r,a-.05,r*1.4,r*.65,p['Relief']+.05); b.rotate(V(x,y,0),V(0,0,1),45)
                s=s.fuse(b)
    return bryla(s,'noga'),l

def stopka(p,d,typ):
    w=p['StopkaSzer']; l=p['StopkaDl']; t=p['StopkaGr']; a=p['Grubosc']/2; z=-a-1; pol=d['jezyk']/2+p['Luz']; u=d['ucho']
    s=zaokragl(pudlo(-l/2,-w/2,z-t,l,w,t),1.2)
    for y in (-pol-u,pol):
        b=pudlo(-a,y,z,2*a,u,-z).fuse(walec(a,u,0,y,0,V(0,1,0)))
        b=b.cut(walec(d['otwor']/2,u+2,0,y-1,0,V(0,1,0))); s=s.fuse(b)
    # Dwa kołki z poszerzeniem, TPU ma odpowiadające gniazda.
    sp=z-t; gum=p['TPU']; ko=[]
    for y in (-w/4,w/4):
        b=walec(1.4,gum*.65,0,y,sp-gum*.65).fuse(walec(1.8,gum*.25,0,y,sp-gum*.65)); ko.append(b); s=s.fuse(b)
    if typ=='Płaska':
        q=zaokragl(pudlo(-l/2,-w/2,sp-gum,l,w,gum),1.2)
    else:
        R=(l*l/4+gum*gum)/(2*gum); q=walec(R,w,0,-w/2,sp+R-gum,V(0,1,0)).common(pudlo(-l/2,-w/2,sp-gum,l,w,gum))
    for b in ko: q=q.cut(b)
    # Bieżnik nacinany od dołu; nie przecina gniazd kołków.
    for i in range(-int(l/4),int(l/4)+1):
        q=q.cut(pudlo(i*2-.3,-w/2-1,sp-gum-.1,.6,w+2,.65))
    return bryla(s,T('uchwyt stopki')),bryla(q,'TPU')

def motylek(p,d):
    r=d['klucz']/math.sqrt(3)+1.5; h=d['nak']+2; w=max(p['MotylekSzer'],2*r+4)
    s=walec(r,h).fuse(zaokragl(pudlo(-w/2,-2.5,0,w,5,h),1.2))
    rr=(d['klucz']+2*p['LuzNakretki'])/math.sqrt(3)
    pts=[V(rr*math.cos(i*math.pi/3),rr*math.sin(i*math.pi/3),h-d['nak']) for i in range(6)]
    s=s.cut(Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,d['nak']+1)))
    return bryla(s.cut(walec(d['otwor']/2,h+2,z=-1)),'motylek')

def generuj(p,o,gwint=True):
    g,d=sprawdz(p,o); pp=dict(p,Ucho=g['ucho'],Otwor=g['otwor']); b=stara_podstawa(pp,gwint); n,l=noga(p,g,d,o['Wzor']); f,t=stopka(p,d,o['TypStopki'])
    return b,n,f,t,l,g,d

class Model:
    def __init__(self,obj):
        obj.Proxy=self
        for k,v,opis in PARAMETRY:
            typ='App::PropertyAngle' if k in ('Kat','KatStopki') else 'App::PropertyLength'; obj.addProperty(typ,k,'Wymiary',opis); setattr(obj,k,v)
        for k,v in OPCJE.items(): obj.addProperty('App::PropertyEnumeration',k,'Ustawienia'); setattr(obj,k,v)
        obj.addProperty('App::PropertyBool','GwintRzeczywisty','Wymiary'); obj.GwintRzeczywisty=True
        obj.addProperty('App::PropertyString','Stan','Diagnostyka'); obj.setEditorMode('Stan',1)
    def execute(self,obj):
        if not hasattr(obj,"SrubaGora"):
            from stw_geometria_stara import Model as StaryModel
            return StaryModel.execute(self,obj)
        try:
            p={k:float(getattr(obj,k).Value) for k,_,_ in PARAMETRY}; o={k:str(getattr(obj,k)) for k in OPCJE}
            b,n,f,t,l,g,d=generuj(p,o,obj.GwintRzeczywisty); cz=[b]; kol=[(.9,.35,.08)]; wid=o['Widok']; kat=p['Kat'] if wid=='Rozłożony' else 0; rot=90-kat
            for i,az in enumerate((0,120,240)):
                for j,(s,c) in enumerate(((n,(.75,.79,.82)),(f,(.9,.35,.08)),(t,(.2,.2,.2)))):
                    s=s.copy()
                    if wid=='Do druku': s.translate(V(p['Srednica']/2+15+j*(p['Dlugosc']+10)-s.BoundBox.XMin,i*(max(p['Szerokosc'],p['StopkaSzer'])+10)-s.BoundBox.YMin,-s.BoundBox.ZMin))
                    else:
                        if j: s.rotate(V(),V(0,1,0),p['KatStopki'] if wid=='Rozłożony' else rot); s.translate(V(l*math.cos(math.radians(rot)),0,-l*math.sin(math.radians(rot))))
                        else: s.rotate(V(),V(0,1,0),rot)
                        s.translate(V(p['Srednica']/2-p['Grubosc']/2,0,-p['Grubosc']/2-1)); s.rotate(V(),V(0,0,1),az)
                    cz.append(s); kol.append(c)
            if wid=='Do druku':
                b.translate(V(0,0,-b.BoundBox.ZMin))
                for j,(z,k) in enumerate(((g,'NakretkaGora'),(d,'NakretkaDol'))):
                    if o[k]=='Motylek':
                        for i in range(3):
                            s=motylek(p,z); s.translate(V(-p['Srednica']/2-20-j*(p['MotylekSzer']+8),i*(p['MotylekSzer']+8),0)); cz.append(s); kol.append((.9,.35,.08))
            obj.Shape=Part.makeCompound(cz)
            if App.GuiUp: obj.ViewObject.DiffuseColor=[c for s,c in zip(cz,kol) for _ in s.Faces]
            obj.Stan=T("Uszy: góra {0:.2f} mm, dół {1:.2f} mm. Wystawanie gwintu: {2:.2f}/{3:.2f} mm. Kolizje wymagają sprawdzenia.").format(g["ucho"], d["ucho"], g["wystawanie"], d["wystawanie"])
        except Exception as e:
            obj.Stan=str(e); App.Console.PrintError(T('Statywy: ')+str(e)+'\n'); raise
    def dumps(self): return None
    def loads(self,state): pass
