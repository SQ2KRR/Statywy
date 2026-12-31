# SPDX-License-Identifier: MIT
"""Modele odniesienia do projektowania statywów, nie dokumentacja produkcyjna.
Z w górę, przód -Y. Wymiary zewnętrzne z dokumentacji, reszta z estymacji fotografii.
Bez zależności od GUI; nie usuwa dokumentów i nie włącza modeli do planu druku.
"""
import math
import FreeCAD as App
import Part

V = App.Vector
X, Y, Z = V(1,0,0), V(0,1,0), V(0,0,1)
KREM = (.94,.91,.82)
ZLOTO = (.88,.68,.27)
CHROM = (.80,.83,.86)
CIEMNY = (.10,.11,.13)
NIEBIESKI = (.035,.12,.43)
STAL = (.58,.61,.64)
SKOK = 25.4/27
SREDNICA = 15.875
MODELE = ('Soyuz 017 Tube', 'Soyuz 017 FET', 'Shure Super 55')


def walec(r,h,x=0,y=0,z=0,os=Z):
    return Part.makeCylinder(r,h,V(x,y,z),os)


def pierscien(r,ri,h,x=0,y=0,z=0,os=Z):
    p=V(x,y,z)
    return Part.makeCylinder(r,h,p,os).cut(Part.makeCylinder(ri,h+2,p-os,os))


def obrot(profil):
    p=[V(r,0,z) for r,z in profil]
    return Part.Face(Part.makePolygon(p+[p[0]])).revolve(V(),Z,360)


def obrot_gladki(punkty):
    """Gładka krzywa Béziera z płaskimi powierzchniami końcowymi."""
    krzywa=Part.BezierCurve()
    v=[V(r,0,z) for r,z in punkty]
    krzywa.setPoles(v)
    a,b=V(0,0,v[0].z),V(0,0,v[-1].z)
    wire=Part.Wire([Part.makeLine(a,v[0]),krzywa.toShape(),Part.makeLine(v[-1],b),Part.makeLine(b,a)])
    return Part.Face(wire).revolve(V(),Z,360)


def pret(a,b,r):
    a,b=V(*a),V(*b)
    d=b-a
    return Part.makeCylinder(r,d.Length,a,d)


def compound(czesci):
    return Part.Compound(czesci)


def molet(r,h,z,n,dokladny):
    s=walec(r,h,z=z)
    if not dokladny:
        return s
    rowki=[]
    for i in range(n):
        a=Part.makeBox(.85,.65,h+2,V(r-.35,-.325,z-1))
        a.rotate(V(),Z,360*i/n)
        rowki.append(a)
    return s.cut(compound(rowki)).removeSplitter()


def gniazdo(s,z,glebokosc,dokladny,luz=0.0):
    """Przybliżony profil 60° UNS. Luz 0 oznacza nominalną geometrię odniesienia."""
    rmax=SREDNICA/2+luz
    rmin=rmax-.541266*SKOK
    otwor=walec(rmin,glebokosc+.1,z=z-.1)
    wynik=s.cut(otwor)
    if dokladny:
        # Profil ma wspólną objętość z otworem, lecz nie przecina kolejnego zwoju.
        p=[V(rmin-.08,0,-.43*SKOK), V(rmax,0,-.13*SKOK),
           V(rmax,0,.13*SKOK), V(rmin-.08,0,.43*SKOK)]
        hel=Part.Wire(Part.makeLongHelix(SKOK,glebokosc+2*SKOK,rmin,0.).Edges)
        bruzda=hel.makePipeShell([Part.makePolygon(p+[p[0]])],True,True)
        bruzda.translate(V(0,0,z-SKOK))
        bruzda=bruzda.common(walec(rmax+.5,glebokosc+.02,z=z-.02))
        po=wynik.cut(bruzda)
        if not po.isValid() or wynik.Volume-po.Volume < 1:
            raise ValueError("Nie udało się wyciąć gwintu 5/8-27.")
        wynik=po
    wynik=wynik.cut(Part.makeCone(rmax+.25,rmin, .85,V(0,0,z)))
    if not wynik.isValid() or len(wynik.Solids)!=1:
        raise ValueError("Niepoprawne gniazdo statywowe.")
    return wynik.removeSplitter()


def siatka(r,y,z,dokladny):
    """Dwie krzyżujące się warstwy drutu, w płaszczyźnie XZ. Bez drugiego obrotu."""
    if not dokladny:
        return walec(r,.35,0,y,z,Y)
    elementy=[]
    skok=1.5
    for kat,dy in ((45,-.18),(-45,.18)):
        a=math.radians(kat)
        for i in range(-int(r/skok),int(r/skok)+1):
            t=i*skok
            l=math.sqrt(max(0,(r-.1)**2-t*t)) if abs(t)<r-.1 else 0
            if l<.2:
                continue
            x0,z0=-t*math.sin(a),t*math.cos(a)
            elementy.append(pret((x0-l*math.cos(a),y+dy,z+z0-l*math.sin(a)),
                                 (x0+l*math.cos(a),y+dy,z+z0+l*math.sin(a)),.26))
    return compound(elementy)


def soyuz(dokladny=True,kosz=True,fet=False):
    """226 x 55 mm. Głowica Ø48 jest estymacją z fotografii, nie Ø membrany."""
    cz=[]
    def dodaj(n,s,k=ZLOTO): cz.append((n,s,k))
    # Korpus z przesunięciem złączy, bez sztucznych przerw między kopułami.
    dodaj('Dolna nakrętka moletowana',molet(15,6,0,44,dokladny).cut(walec(10.3,6.2,z=-.1)))
    dodaj('Dolna kopuła',obrot_gladki([(15,6),(22,7),(27.5,15),(27.5,26)]))
    dodaj('Korpus kremowy',pierscien(27.5,25,94,z=26),KREM)
    dodaj('Górna kopuła',obrot_gladki([(27.5,120),(27.5,135),(16,148),(8,148)]))
    dodaj('Nakrętka szyjki',molet(10.3,6,148,36,dokladny))
    dodaj('Szyjka głowicy',obrot_gladki([(8.8,154),(4.5,163),(2.0,176),(5,179.5)]))
    # Okrągła głowica, oś membrany Y; przód -Y.
    z=202
    s=obrot([(21.8,-11),(23,-11),(24,-9),(24,9),(23,11),(21.8,11)])
    s.rotate(V(),X,90); s.translate(V(0,0,z))
    dodaj('Rant głowicy',s)
    # Dwie siatki i membrany nominalne 34 mm. Głębokość wnętrza szacowana.
    for znak,nazwa in ((-1,'Przód'),(1,'Tył')):
        dodaj(nazwa+' – siatka',siatka(21.65,znak*10.4,z,dokladny))
        dodaj(nazwa+' – pierścień dociskowy',Part.makeTorus(21.7,.45,V(0,znak*10.5,z),Y))
        dodaj(nazwa+' – membrana 34 mm',walec(17,.08,0,znak*.9,z,Y),(.46,.34,.12))
    dodaj('Rdzeń kapsuły',walec(19,5,0,-2.5,z,Y),CIEMNY)
    # Emblemat: uproszczona grafika przestrzenna zaokrąglona zgodnie z cylindrem.
    def romb(w,h,ri,ro):
        zc=75; a=[V(0,-40,zc+h/2),V(w/2,-40,zc),V(0,-40,zc-h/2),V(-w/2,-40,zc)]
        pr=Part.Face(Part.makePolygon(a+[a[0]])).extrude(V(0,20,0))
        return pr.common(pierscien(ro,ri,h+2,z=zc-h/2-1))
    dodaj('Romb mosiężny',romb(25,28,27.3,28.2))
    dodaj('Niebieska emalia',romb(22,25,28.2,28.6),NIEBIESKI)
    # Stylizowane, zakrzywione litery: relief wycięty z płaszcza walcowego.
    litery=[]
    for cx in (-4.2,4.2):
        a=walec(2.5,12,cx,-34,75,Y).cut(walec(1.7,14,cx,-35,75,Y))
        litery.append(a)
    litery.extend([Part.makeBox(.8,8,15,V(-.4,-32,67.5)),
                   Part.makeBox(1.0,8,6,V(-8.8,-32,72)),
                   Part.makeBox(2.8,8,.8,V(-8.8,-32,77.2)),
                   Part.makeBox(2.8,8,.8,V(-8.8,-32,72)),
                   Part.makeBox(2.8,8,.8,V(7,-32,77.2)),
                   Part.makeBox(2.8,8,.8,V(7,-32,74.6)),
                   Part.makeBox(2.8,8,.8,V(7,-32,72))])
    relief=compound(litery).common(pierscien(28.95,28.59,29,z=60.5)).common(romb(22,25,28.58,29))
    dodaj('Stylizowany relief emblematu',relief)
    # Gniazdo kabla od spodu – liczba styków zgodna z wersją, układ szacunkowy.
    dodaj('Izolator złącza',walec(10,2,z=4),CIEMNY)
    n=3 if fet else 6
    styki=[]
    for i in range(n):
        a=2*math.pi*i/n
        styki.append(walec(.75,2,6*math.cos(a),6*math.sin(a),2))
    dodaj('Styki złącza',compound(styki),STAL)
    if kosz:
        # Zawieszenie w dwóch płaszczyznach: pierścienie zewnętrzne, wewnętrzne
        # obejmy i odcinki elastomeru. Nie imitujemy nośności oryginału.
        r=48; rwew=29; dol=19; gora=88; n=4
        for zc in (dol,gora):
            dodaj('Obręcz koszyka',pierscien(r+2.5,r-2.5,4,z=zc-2),KREM)
            dodaj('Obejma wewnętrzna',pierscien(rwew+2,rwew-1.6,4,z=zc-2),KREM)
            for i in range(n):
                a=2*math.pi*i/n+math.pi/4
                x,y=r*math.cos(a),r*math.sin(a)
                dodaj('Kołpak koszyka',Part.makeSphere(3,V(x,y,zc+(-2 if zc==dol else 2))),ZLOTO)
                for znak in (-1,1):
                    b=a+znak*math.pi/n
                    q=(rwew*math.cos(b),rwew*math.sin(b),zc)
                    dodaj('Taśma zawieszenia',pret((x,y,zc),q,1.35),CIEMNY)
        for i in range(n):
            a=2*math.pi*i/n+math.pi/4
            x,y=r*math.cos(a),r*math.sin(a)
            dodaj('Słupek koszyka',walec(2.1,gora-dol,x,y,dol),KREM)
        # Mocowanie po tylnej stronie; gwint wewnętrzny u dołu adaptera.
        dodaj('Łącznik koszyka',Part.makeBox(20,18,24,V(-10,43,64)),KREM)
        dodaj('Śruba przegubu koszyka',walec(7,4,10,57,76,X),ZLOTO)
        s=gniazdo(walec(12,21,z=43),43,12,dokladny)
        s.translate(V(0,59,0))
        dodaj('Adapter statywowy 5/8-27',s,KREM)
        # Lokalny początek na spodzie gwintu; możliwe ujemne Z korpusu.
        for _,s,_ in cz: s.translate(V(0,-59,-43))
    return cz


def zaokraglony_przekroj(w,d,r,z):
    a,b=w/2,d/2
    r=min(r,a*.99,b*.99)
    p=[(a-r,b),( -a+r,b),(-a,b-r),(-a,-b+r),(-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r)]
    centers=[(-a+r,b-r),(-a+r,-b+r),(a-r,-b+r),(a-r,b-r)]
    k=math.sqrt(.5)
    mid=[(centers[0][0]-r*k,centers[0][1]+r*k),(centers[1][0]-r*k,centers[1][1]-r*k),
         (centers[2][0]+r*k,centers[2][1]-r*k),(centers[3][0]+r*k,centers[3][1]+r*k)]
    v=lambda p: V(p[0],p[1],z)
    edges=[]
    for i in range(4):
        edges.append(Part.makeLine(v(p[2*i]),v(p[2*i+1])))
        edges.append(Part.Arc(v(p[2*i+1]),v(mid[i]),v(p[(2*i+2)%8])).toShape())
    return Part.Wire(edges)


def glowka(w,d,h,z):
    # Zaokrąglona prostokątna bryła, z pełnymi wymiarami na środkowych przekrojach.
    # Górne i dolne przejścia tworzą szereg profili bez bulw typowych dla elipsoidy.
    przekroje=[(0,.66),(.02,.76),(.05,.84),(.085,.91),(.12,.95),(.16,.98),(.20,.995),(.22,1)]
    dol=Part.makeLoft([zaokraglony_przekroj(w*f,d*f,min(w,d)*.22*f,z+h*t)
                      for t,f in przekroje],True,False)
    gora=dol.copy()
    gora.rotate(V(0,0,z+h/2),X,180)
    srodek=Part.Face(zaokraglony_przekroj(w,d,min(w,d)*.22,z+.22*h)).extrude(V(0,0,.56*h))
    wynik=dol.fuse(srodek).fuse(gora).removeSplitter()
    # Krzywe interpolowane mogą minimalnie przekroczyć skrajną płaszczyznę.
    return wynik.common(Part.makeBox(w,d,h,V(-w/2,-d/2,z))).removeSplitter()


def shure(dokladny=True,kat=0):
    """Wymiary 55,6 × 77,8 mm, wysokość główki 100 mm, całość 188 mm."""
    if not -45<=kat<=80: raise ValueError('Kąt przegubu poza zakresem modelu.')
    cz=[]; ruch=[]
    def dodaj(n,s,k=CHROM,obrotowa=False):
        cz.append((n,s,k))
        if obrotowa: ruch.append(s)
    w,d,h,z=55.6,77.8,100,88
    z_piw=75
    shell=glowka(w,d,h,z).cut(glowka(w-4,d-4,h-4,z+2))
    # Szczeliny poziome od frontu i tyłu, oddzielone grzbietem środkowym.
    nar=[]
    for i in range(8):
        zs=z+18+i*9
        for x in (-26,2.1):
            for y in (-40,23):
                nar.append(Part.makeBox(23.9,17,5,V(x,y,zs)))
        # Otwory boczne – nie przechodzą przez przedni grzbiet.
        for x in (-30,22):
            nar.append(Part.makeBox(8,28,4.7,V(x,-14,zs)))
    # Charakterystyczne pionowe otwory na obu końcach żeber.
    for x in (-19,-11,-3,5,13):
        for y in (-40,23):
            for zz in (z-.1,z+88):
                nar.append(Part.makeBox(4.4,21,12.1,V(x,y,zz)))
    shell=shell.cut(compound(nar)).removeSplitter()
    dodaj('Chromowana klatka z żebrami',shell,CHROM,True)
    dodaj('Niebieska tkanina akustyczna',glowka(w-4.8,d-4.8,h-4.8,z+2.4),NIEBIESKI,True)
    dodaj('Okrągły emblemat',walec(5.2,.65,0,-38.5,z+53,-Y),CHROM,True)
    dodaj('Niebieski krążek emblematu',walec(4.0,.22,0,-39.15,z+53,-Y),NIEBIESKI,True)
    dodaj('Obwódka emblematu',Part.makeTorus(4.05,.26,V(0,-39.2,z+53),Y),CHROM,True)
    # Przegub z dwiema bocznymi podporami i osią X.
    lacznik=Part.makeLoft([zaokraglony_przekroj(22,20,3,z_piw-7),
                          zaokraglony_przekroj(32,32,5,z+2)],True,True)
    otw=walec(4,26,-13,0,z_piw,X)
    dodaj('Szyjka główki',lacznik.cut(otw),CHROM,True)
    # Stopka zwężana, rysunek producenta 42,1 mm głębokości, 23,8 mm szerokości przy dole.
    stopka=Part.makeLoft([zaokraglony_przekroj(23.8,42.1,3,0),
                         zaokraglony_przekroj(24,37,3,25),
                         zaokraglony_przekroj(24,26,3,65),
                         zaokraglony_przekroj(25,22,3,69)],True,True)
    stopka=gniazdo(stopka,0,12,dokladny)
    stopka=stopka.cut(walec(7.5,12,0,13,16,Y))
    dodaj('Stopka z gwintem 5/8-27',stopka)
    for x in (-17,12):
        ucho=walec(11,5,x,0,z_piw,X).fuse(Part.makeBox(5,18,11,V(x,-9,64)))
        dodaj('Ucho przegubu',ucho.cut(walec(4,7,x-1,0,z_piw,X)))
    dodaj('Oś przegubu',walec(3.9,34,-17,0,z_piw,X),STAL)
    for x in (-20,17):
        s=walec(7.5,3,x,0,z_piw,X).cut(Part.makeBox(4,1.6,13,V(x-.5,-.8,z_piw-6.5)))
        dodaj('Śruba przegubu',s)
    # Panel tabliczki na skośnym froncie, z realnym reliefem cyfr.
    p=Part.makeLoft([zaokraglony_przekroj(19,3,1,8),
                     zaokraglony_przekroj(19,3,1,55)],True,True)
    # Ustawienie panelu zgodnie z nachyleniem stopki.
    p.rotate(V(),X,-8); p.translate(V(0,-22.3,0))
    dodaj('Czarna tabliczka',p,CIEMNY)
    tab=Part.makeBox(15,.5,34,V(-7.5,-1.7,14))
    tab.rotate(V(),X,-8);tab.translate(V(0,-22.3,0))
    dodaj('Srebrne pole tabliczki',tab,CHROM)
    # Oddzielne niebieskie cyfry 55 z pięciu kresek każda.
    for x in (-7.5,.8):
        for xx,zz,ww,hh in ((0,0,6.7,1.3),(0,4.7,6.7,1.3),(0,9.4,6.7,1.3),
                              (0,5.5,1.4,4.5),(5.3,.7,1.4,4.5)):
            s=Part.makeBox(ww,.55,hh,V(x+xx,-2.05,27+zz))
            s.rotate(V(),X,-8);s.translate(V(0,-22.3,0))
            dodaj('Cyfra 5',s,NIEBIESKI)
    # XLR 3: wnęka na tylnej powierzchni – uproszczona, poza osią gwintu.
    # Dodajemy pierścień gniazda w tylnej dolnej części stopki.
    dodaj('Gniazdo XLR – kołnierz',pierscien(8.7,7.2,2,0,19,16,Y),CIEMNY)
    for x,zz in ((-3,13),(3,13),(0,19)):
        dodaj('Styk XLR',walec(.9,2,x,16.5,zz,Y),STAL)
    for s in ruch: s.rotate(V(0,0,z_piw),X,kat)
    return cz


def bryly_modelu(nazwa,dokladny=True,kosz=True,kat=0):
    if nazwa not in MODELE:
        raise ValueError('Nieznany model mikrofonu.')
    cz=shure(dokladny,kat) if nazwa==MODELE[2] else soyuz(dokladny,kosz,nazwa==MODELE[1])
    for n,s,_ in cz:
        if s.isNull() or not s.isValid() or not s.Solids or s.Volume<=0:
            raise ValueError('Niepoprawna geometria: '+n)
    return cz


def wstaw_model(doc,nazwa,dokladny=True,kosz=True,kat=0):
    """Wstawia osobne kolorowane bryły do aktywnego dokumentu w jednym App::Part."""
    cz=bryly_modelu(nazwa,dokladny,kosz,kat)
    grupa=doc.addObject('App::Part','MikrofonOdniesienia')
    grupa.Label=nazwa+(' – z koszykiem' if nazwa.startswith('Soyuz') and kosz else '')
    for k,typ,v in (('ModelOdniesienia','String',nazwa),('MasaMikrofonu','Float',.656 if nazwa==MODELE[2] else (.930 if nazwa==MODELE[1] else .950)),
                    ('GwintStatywowy','String','5/8-27 UNS (wewnętrzny)' if kosz or nazwa==MODELE[2] else 'Nie dotyczy – bez koszyka'),
                    ('Uwaga','String','Model odniesienia, nie projekt produkcyjny. Masa w kg, bez koszyka. Szczegóły estymowane.')):
        grupa.addProperty('App::Property'+typ,k,'Dane odniesienia');setattr(grupa,k,v);grupa.setEditorMode(k,1)
    for n,s,k in cz:
        obj=doc.addObject('Part::Feature','ElementMikrofonu')
        obj.Label=n; obj.Shape=s; grupa.addObject(obj)
        if App.GuiUp:
            obj.ViewObject.ShapeColor=k
            obj.ViewObject.LineColor=k
            obj.ViewObject.DisplayMode="Shaded"
    doc.recompute()
    return grupa
