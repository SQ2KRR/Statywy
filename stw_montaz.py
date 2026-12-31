# SPDX-License-Identifier: MIT
"""Model montażowy, wykaz i rysunki z rzeczywistej geometrii. Okucia nie trafiają do STL/3MF."""
from dataclasses import replace
from html import escape
from pathlib import Path
import math
import FreeCAD as App
import Part
import stw_system as s
from stw_produkcja import Czesc

V = App.Vector

def sruba(d, dl, klucz, wysokosc):
    # Uproszczona bryła kupnej śruby, bez odwzorowania gwintu.
    return s.walec(d/2,dl).fuse(s.szesciokat(klucz,wysokosc,-wysokosc))

def nakretka(d, klucz, wysokosc):
    return s.szesciokat(klucz,wysokosc).cut(s.walec(d/2,wysokosc+2,z=-1))

def osadz(b, punkt, os):
    t = b.copy()
    t.Placement = App.Placement(V(),App.Rotation(V(0,0,1),os)).multiply(t.Placement)
    t.translate(punkt)
    return t

def dlugosc_m6(p):
    return max(20,5*math.ceil((s.wymiary_zacisku(p)['gora']+4)/5))

def model(p, dokladny=False):
    """Wykaz pozycji z bryłami montażowymi; elementy bez brył są materiałami pomocniczymi."""
    p,_ = s.sprawdz_system(p)
    czesci,dodatki,_ = s.generuj_system(p,dokladny)
    pok = [c for c in czesci if c.nazwa.startswith('Pokretlo_')]
    wynik = [c for c in czesci if not c.nazwa.startswith("Pokretlo_")]
    zakup = []
    def dodaj(nazwa,b=None,material='Kupne',kolor=s.STAL):
        zakup.append(Czesc(nazwa,material,b,kolor))
    def pokretlo(punkt,os):
        if pok:
            c=pok.pop(0)
            wynik.append(replace(c,bryla=osadz(c.bryla,punkt,os)))
    def zlacze(punkt):
        for znak in (-1,1):
            os=V(0,znak,0)
            tulejka=s.walec(5.,10.).cut(s.walec(2.65,12.,z=-1))
            dodaj('Tulejka M5 Ø10×10 mm',osadz(tulejka,punkt+os*7.5,os))
            pokretlo(punkt+os*17.5,os)
        dodaj('Śruba M5×45',osadz(sruba(5,45,8,3.5),punkt+V(0,-19.5,0),s.OS_Y))
        dodaj('Nakrętka M5',osadz(nakretka(5,8,4),punkt+V(0,19.5,0),s.OS_Y))
    rodzaj=p['RodzajSys']; zestaw=rodzaj in s.RODZAJE[:2]
    podstawa=zestaw or rodzaj==s.RODZAJE[2]
    telefon=zestaw and rodzaj==s.RODZAJE[0] or rodzaj==s.RODZAJE[4]
    zacisk=rodzaj==s.RODZAJE[6] or zestaw and p['MocowanieSys']==s.MOCOWANIA_SYS[2]
    punkt=V(0,0,s.wysokosc_osi_podstawy()) if podstawa else V()
    if zestaw:
        for i in range(int(p['LiczbaWys'])):
            zlacze(punkt)
            a=math.radians(s.KATY_PODGLADU[i])
            punkt+=V(math.sin(a),0,math.cos(a))*p['DlugoscWys']
        zlacze(punkt)
    elif rodzaj==s.RODZAJE[3]:
        zlacze(V())
        # Drugie złącze jest przyszłym połączeniem, a okucia z zestawu osobnego są na jednym końcu.
    elif rodzaj==s.RODZAJE[2]:
        zlacze(punkt)
    elif rodzaj in (s.RODZAJE[4],s.RODZAJE[5]):
        zlacze(V())
    if podstawa:
        zr=s.H_STOPY+s.H_CZOPA/2
        tulejka=s.walec(5.,7.).cut(s.walec(2.65,9.,z=-1))
        dodaj('Tulejka M5 Ø10×7 mm',osadz(tulejka,V(s.R_CZOPA+11.2,0,zr),s.OS_X))
        pokretlo(V(s.R_CZOPA+18.2,0,zr),s.OS_X)
        dodaj('Śruba M5×20 – blokada obrotu',osadz(sruba(5,20,8,3.5),V(s.R_CZOPA+20.2,0,zr),-s.OS_X))
        dodaj('Nakrętka M5 – blokada obrotu',osadz(nakretka(5,8,4),V(s.R_CZOPA+2.2,0,zr),s.OS_X))
        if p['MocowanieSys']==s.MOCOWANIA_SYS[2]:
            g=s.wymiary_zacisku(p)['gora']
            dodaj(f'Śruba M6×{dlugosc_m6(p)} – podstawa',sruba(6,dlugosc_m6(p),10,4).translated(V(0,0,-g+5)))
            dodaj('Nakrętka M6 – podstawa',nakretka(6,10,5).translated(V(0,0,4)))
        elif p['MocowanieSys']==s.MOCOWANIA_SYS[0]:
            dodaj('Metalowy nypel G 1/2')
        else:
            dodaj('Nakrętka 1/4-20')
    if telefon:
        kat=(90. if int(p['LiczbaWys']) else 45.) if zestaw else None
        def tel(b):
            b=s.ustaw_plecy(b,p)
            return s.ustaw(b,punkt,kat) if zestaw else b
        if s.przekladnia(p):
            w=s.wymiary_przekladni(p)
            dl=20 if p['BudowaSys']==s.BUDOWY_SYS[1] else 16
            dodaj(f'Śruba M5×{dl} – oś przekładni',tel(osadz(sruba(5,dl,8,3.5),V(0,0,w['zt']-3.9),-s.OS_Z)))
            dodaj('Nakrętka M5 – łapa',tel(nakretka(5,8,4).translated(V(0,0,-5))))
            # Gumka w rowkach szczęk: symbol rzeczywistego przebiegu, nie model jej odkształcenia.
            x=w['wa']/2+4+w['dod']+.4; y=s.SZER_PLECOW/2+.4
            z=(w['zr']+w['zt'])/2
            # Po bokach korpusu gumka przebiega na zewnątrz jego ścian,
            # następnie wraca do rowków szczęk. Nie przechodzi przez tworzywo.
            a=w['hl']+.7; b=w['wa']/2-w['m']/2+.5
            def obrys_gumki(of,dol,wys):
                X,Y=x-of,y-of
                pts=[(-X,-Y),(-b,-Y),(-a,-Y-1.2),(a,-Y-1.2),(b,-Y),(X,-Y),
                     (X,Y),(b,Y),(a,Y+1.2),(-a,Y+1.2),(-b,Y),(-X,Y)]
                return s.graniastoslup([V(u,v,dol) for u,v in pts],V(0,0,wys))
            g=obrys_gumki(0,z-.5,1.).cut(obrys_gumki(1.,z-1,2.))
            xp,yp=s.pin_przekladni(p)
            wkret=s.walec(1.5,8.).fuse(s.walec(3.,2.,z=-2))
            for znak in (-1,1):
                dodaj('Śruba M3×8 niska – ogranicznik szczęki',tel(osadz(wkret,V(znak*xp,znak*yp,w['zt']-2.2),-s.OS_Z)))
            dodaj('Gumka elastomerowa – docisk szczęk',tel(g),'Elastomer',(.1,.45,.65))
        else:
            w=s.wymiary_uchwytu(p);g=s.gr_plecow(p); x=w['xa']+w['wa']+11
            dl=20 if g>6 else 16
            dodaj(f'Śruba M5×{dl} – szczęka',tel(osadz(sruba(5,dl,8,3.5),V(x,0,g+6-3.6),-s.OS_Z)))
            if pok:
                c=pok.pop(0)
                wynik.append(replace(c,bryla=tel(osadz(c.bryla,V(x,0,0),-s.OS_Z))))
            dodaj('Nakrętka M5 – szczęka',tel(osadz(nakretka(5,8,4),V(x,0,-2),-s.OS_Z)))
            dodaj('Śruba M5×10 – łapa',tel(osadz(sruba(5,10,8,3.5),V(w['xl'],0,g-3.6),-s.OS_Z)))
            dodaj('Nakrętka M5 – łapa',tel(nakretka(5,8,4).translated(V(w['xl'],0,-5))))
        for _ in range(2): dodaj('Podkładka cierna TPU/filc do szczęki',None,'Elastomer')
    if zacisk:
        g=s.SRUBY_ZACISKU[p['SrubaZacisku']]
        if 'skok' not in g:
            w=s.wymiary_zacisku(p);koniec=w['zp']-s.WYS_STOPKI+s.CZOP_STOPKI-.2
            x=w['xs']-w['xm'];dl=s.dlugosc_sruby_stalowej(p)
            dodaj(f'Śruba stalowa M{g["d"]:g}×{dl}',sruba(g['d'],dl,g['klucz'],g['leb']).translated(V(x,0,koniec-dl)))
            dodaj(f'Nakrętka M{g["d"]:g}',nakretka(g['d'],g['klucz'],g['nakretka']).translated(V(x,0,w['okno']+.2+s.WYS_KOSTKI-g['nakretka'])))
        if not p.get('GumaBlatu'):
            for _ in range(2): dodaj('Podkładka ochronna blatu',None,'Filc/TPU')
    if rodzaj in (s.RODZAJE[1],s.RODZAJE[5]):
        dodaj('2 pętle gumy Ø2–2,5 mm oraz pianka',None,'Elastomer')
    # Niewykorzystany element w samodzielnym module ma pozostać częścią produkcyjną, lecz nie zakrywa modelu.
    return wynik, zakup, pok, dodatki

def grupa_telefonu(c, p):
    n=c.nazwa
    return n.split('_')[0] in ('Lapa','Korpus','Pokrywa','Kolo','SzczekaZebata','Plecy','Szczeka') or any(
        k in n.lower() for k in ('przekładni','chwyt szczęk','docisk szczęk','ogranicznik szczęki','– łapa','– szczęka')) or (
        not s.przekladnia(p) and n==f"Pokretlo_{2*(int(p['LiczbaWys'])+1)+2 if p['RodzajSys']==s.RODZAJE[0] else 3}")

def grupa_zacisku(c):
    n=c.nazwa
    return n in ('Zacisk','Kostka','Sruba','Stopka','PokretloZacisku','OkladzinaGorna','OkladzinaStopki') or n.startswith('Śruba stalowa') or (
        n in ('Nakrętka M6','Nakrętka M8'))

def rozsun_telefon(elementy,p):
    """Rozsuwa pokrywę i okucia wzdłuż osi śruby, szczęki wzdłuż prowadnic."""
    rot=App.Rotation(s.OS_Y,(90 if int(p['LiczbaWys']) else 45)-90) if p['RodzajSys']==s.RODZAJE[0] else App.Rotation()
    normal=rot.multVec(V(1,0,0))
    szyna=rot.multVec(V(0,-1,0) if p['UstawienieTelSys']==s.USTAWIENIA_TEL[1] else V(0,0,1))
    out=[]
    for c in elementy:
        n=c.nazwa
        d=V()
        if n=='Lapa': d=-normal*22
        elif n=='Pokrywa': d=normal*38
        elif n=='Kolo': d=normal*16
        elif n=='SzczekaZebata_1': d=-szyna*33
        elif n=='SzczekaZebata_2': d=szyna*33
        elif n=='Szczeka': d=szyna*30+normal*12
        elif 'ogranicznik szczęki' in n: d=normal*56
        elif 'Śruba' in n: d=normal*65
        elif 'Nakrętka' in n or n.startswith('Pokretlo'): d=-normal*12
        elif 'Gumka' in n: d=normal*25
        out.append(replace(c,bryla=c.bryla.translated(d)))
    return out

def rozsun_zacisk(elementy):
    out=[]
    for c in elementy:
        n=c.nazwa
        if n=='Kostka': d=V(0,65,0)  # kierunek wsuwania w okno
        elif n=='Stopka': d=V(0,0,10)
        elif n=='OkladzinaStopki': d=V(0,0,18)
        elif n=='OkladzinaGorna': d=V(0,-45,-5)
        elif n in ('Sruba','PokretloZacisku') or n.startswith('Śruba stalowa'): d=V(0,0,-36)
        elif n.startswith('Nakrętka'): d=V(0,65,25)
        else: d=V()
        out.append(replace(c,bryla=c.bryla.translated(d)))
    return out

def widok(p, rozstrzelony=False, bez_pokrywy=False, dokladny=False, podzespol=None):
    p,_=s.sprawdz_system(p)
    cz,ok,_,dodatki=model(p,dokladny)
    elementy=[c for c in cz+ok if c.bryla is not None]
    if bez_pokrywy or podzespol=='telefon':
        elementy=[c for c in elementy if grupa_telefonu(c,p)]
        if bez_pokrywy:
            elementy=[c for c in elementy if c.nazwa!='Pokrywa' and 'ogranicznik' not in c.nazwa and not c.nazwa.startswith('Śruba')]
        if rozstrzelony: elementy=rozsun_telefon(elementy,p)
    elif podzespol=='zacisk':
        elementy=[c for c in elementy if grupa_zacisku(c)]
        if rozstrzelony: elementy=rozsun_zacisk(elementy)
    elif rozstrzelony:
        # Zestaw poglądowy: szczegółowe rozstrzelenia części są osobnymi rysunkami.
        centrum=Part.Compound([c.bryla for c in cz]).BoundBox.Center
        def przesun(c):
            d=(c.bryla.BoundBox.Center-centrum)*.6
            if c.nazwa.startswith(('Pokretlo','Tulejka','Nakrętka','Śruba')):
                d+=V(0,12 if c.bryla.BoundBox.Center.y>=0 else -12,0)
            return replace(c,bryla=c.bryla.translated(d))
        elementy=[przesun(c) for c in elementy]
    return elementy,dodatki


def svg(elementy, szer=720, wys=440, numery=None, kierunek=None):
    """Rzut CAD z usunięciem niewidocznych krawędzi przez TechDraw.
    W starszym FreeCAD bez TechDraw awaryjnie pokazuje wszystkie krawędzie.
    """
    elementy=[c for c in elementy if c.bryla is not None]
    if not elementy:return ''
    kierunek=kierunek or V(1,-1,1)
    linie=[]; znaczniki=[]
    def krawedzie(b):
        for e in b.Edges:
            try: pts=e.discretize(Deflection=.25)
            except Exception: pts=[v.Point for v in e.Vertexes]
            if len(pts)>1: yield pts
    try:
        import TechDraw
        projekcja=TechDraw.project(Part.Compound([c.bryla for c in elementy]),kierunek)
        for t in projekcja[:2]:
            linie.extend([[(v.x,-v.y) for v in pts] for pts in krawedzie(t)])
        if numery:
            for c,nr in zip(elementy,numery):
                v=c.bryla.BoundBox.Center
                projekt=TechDraw.project(Part.makeLine(v,v+V(.01,.02,.03)),kierunek)[0]
                bb=projekt.BoundBox
                if projekt.Edges: znaczniki.append((bb.Center.x,-bb.Center.y,nr))
    except Exception:
        linie=[[(.866*(v.x-v.y),.5*(v.x+v.y)-v.z) for v in pts]
                for c in elementy for pts in krawedzie(c.bryla)]
        for c,nr in zip(elementy,numery or []):
            v=c.bryla.BoundBox.Center
            znaczniki.append((.866*(v.x-v.y),.5*(v.x+v.y)-v.z,nr))
    if not linie:return ''
    xs=[x for pts in linie for x,y in pts];ys=[y for pts in linie for x,y in pts]
    marg=60 if znaczniki else 10
    k=min((szer-2*marg)/max(1,max(xs)-min(xs)),(wys-20)/max(1,max(ys)-min(ys)))
    dx=(szer-(max(xs)-min(xs))*k)/2
    dy=(wys-(max(ys)-min(ys))*k)/2
    def punkt(x,y):return dx+(x-min(xs))*k,dy+(y-min(ys))*k
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {szer} {wys}">']
    for pts in linie:
        out.append(f'<polyline points="{" ".join(f"{u:.2f},{v:.2f}" for u,v in (punkt(x,y) for x,y in pts))}" fill="none" stroke="#243641" stroke-width="1.15" stroke-linejoin="round"/>')
    # Odnośniki numerowe w dwóch kolumnach, ułożone od góry do dołu.
    lewa=[];prawa=[]
    for x,y,nr in znaczniki:
        u,v=punkt(x,y)
        (lewa if u<szer/2 else prawa).append((u,v,nr))
    for strona,lista in ((1,lewa),(-1,prawa)):
        lista.sort(key=lambda t:t[1]);cx=20 if strona==1 else szer-20
        for i,(u,v,nr) in enumerate(lista):
            cy=24+(wys-48)*(i+.5)/max(1,len(lista))
            out.append(f'<path d="M {cx} {cy} L {u:.1f} {v:.1f}" fill="none" stroke="#53788c" stroke-width=".8"/><circle cx="{u:.1f}" cy="{v:.1f}" r="2" fill="#53788c"/><circle cx="{cx}" cy="{cy:.1f}" r="12" fill="white" stroke="#345567"/><text x="{cx}" y="{cy+4:.1f}" font-size="12" text-anchor="middle" fill="#143044">{nr}</text>')
    return ''.join(out)+'</svg>'


NAZWY={"OkladzinaGorna":"Okładzina górna TPU","OkladzinaStopki":"Okładzina stopki TPU",'Zacisk':'Rama zacisku','Kostka':'Kostka gwintowana / na nakrętkę','Sruba':'Śruba drukowana',
       'Stopka':'Stopka dociskowa','Stopa':'Stopa podstawy','Glowica':'Głowica obrotowa',
       'Wysiegnik':'Wysięgnik','Lapa':'Łapa uchwytu','Korpus':'Korpus uchwytu',
       'Pokrywa':'Pokrywa przekładni','Kolo':'Koło zębate','SzczekaZebata':'Szczęka z listwą zębatą',
       'Pokretlo':'Pokrętło M5','PokretloZacisku':'Pokrętło zacisku','Plecy':'Plecy uchwytu',
       'Szczeka':'Szczęka ruchoma','Obrecz':'Obręcz kosza','Tuleja':'Tuleja kosza'}

def nazwa(c):
    return NAZWY.get(c.nazwa.split('_')[0],c.nazwa)

def wykaz(p):
    cz,ok,zapas,_=model(p)
    grupy={}
    for c in cz+ok+zapas:
        klucz=(nazwa(c),c.material)
        grupy.setdefault(klucz,[]).append(c)
    return list(grupy.items())

def dokumentacja(p, plik):
    """Samodzielny HTML offline z rzutami CAD, częściami i instrukcjami, do wydruku w przeglądarce."""
    p,_=s.sprawdz_system(p)
    cz,ok,zapas,_=model(p)
    el=cz+ok; esc=escape
    grupy=wykaz(p)
    pozycje={klucz:i for i,(klucz,_) in enumerate(grupy,1)}
    def nr(c): return pozycje[nazwa(c),c.material]
    def rysuj(cz,kier=None): return svg(cz,numery=[nr(c) for c in cz],kierunek=kier)
    wiersze=[]; karty=[]
    for i,((n,mat),lista) in enumerate(grupy,1):
        c=lista[0]
        wiersze.append(f'<tr><td>{i}</td><td>{esc(n)}</td><td>{esc(mat)}</td><td>{len(lista)}</td></tr>')
        if c.bryla is not None:
            karty.append(f'<article><b>{i}. {esc(n)} · {len(lista)} szt.</b>{svg([c],240,150)}</article>')
    instrukcje=s.opis_systemu(p)
    html='<!doctype html><html lang="pl"><meta charset="utf-8"><title>Statywy – montaż</title><style>body{font:15px system-ui;max-width:1000px;margin:24px auto;color:#15232b}svg{width:100%;height:auto;background:#fafafa}table{border-collapse:collapse;width:100%}td,th{padding:7px;border:1px solid #bbb;text-align:left}section{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}article{border:1px solid #bbb;padding:8px;break-inside:avoid}h2{break-after:avoid}@media print{body{margin:0}section{display:block}article{display:inline-block;width:29%}}</style>'
    html+=f'<h1>{esc(p["RodzajSys"])} – instrukcja montażu</h1><p>Rzuty poglądowe z modelu CAD. Śruby kupne i gumka uproszczone. Gwint dociskowy na rysunku uproszczony, w pliku druku rzeczywisty. Nośność nie została potwierdzona.</p><h2>Złożenie</h2>'+svg(el)
    html+='<h2>Zestaw rozstrzelony (poglądowy)</h2>'+svg(widok(p,True)[0])
    tel=[c for c in el if c.bryla is not None and grupa_telefonu(c,p)]
    if tel:
        html+='<h2>Uchwyt telefonu — rozłożenie wzdłuż osi montażu</h2>'+rysuj(rozsun_telefon(tel,p))
        if s.przekladnia(p):
            otwarty=widok(p,bez_pokrywy=True)[0]
            html+='<h2>Mechanizm telefonu bez pokrywy</h2>'+rysuj(otwarty)
            instrukcje.append('Najpierw włóż obie listwy do kanału, ustaw je symetrycznie, między nimi umieść koło zębate. Nałóż pokrywę i przykręć do łapy. Wkręć dwie śruby M3×8 o niskim łbie w otwory pokrywy, tak aby końce weszły w podłużne otwory listew. Załóż gumkę w rowki obu szczęk; to ona zaciska, koło jedynie synchronizuje. Sprawdź pełny ruch bez telefonu.')
    zac=[c for c in el if c.bryla is not None and grupa_zacisku(c)]
    if zac:
        html+='<h2>Zacisk stołowy — kostka i śruba dociskowa</h2>'+rysuj(rozsun_zacisk(zac))
        instrukcje.insert(0,'Wsuń kostkę w boczne okno ramy, wkręć śrubę od dołu i załóż stopkę. Podłóż ochronę blatu. Jeśli używasz podstawy, włóż śrubę M6 od spodu górnej szczęki, a nakrętkę w kieszeń podstawy. Stopka i kostka są wymienne; przy odkręcaniu mogą się wysunąć, więc przytrzymaj je ręką.')
    # Osobny rysunek jednego typowego połączenia, z osią i numerami okuć.
    sprz=[c for c in el if c.bryla is not None and c.nazwa in ('Tulejka M5 Ø10×10 mm','Śruba M5×45','Nakrętka M5','Pokretlo_1','Pokretlo_2')]
    if sprz:
        # Po pierwszym komplecie, pomijając identyczne okucia pozostałych przegubów.
        wybrane=[]
        lim={'Tulejka M5 Ø10×10 mm':2,'Śruba M5×45':1,'Nakrętka M5':1,'Pokretlo_1':1,'Pokretlo_2':1}
        for c in sprz:
            if lim[c.nazwa]:
                lim[c.nazwa]-=1;wybrane.append(c)
        pos=next(c.bryla.BoundBox.Center for c in wybrane if c.nazwa.startswith('Śruba M5'))
        det=[]
        for c in wybrane:
            y=c.bryla.BoundBox.Center.y
            if c.nazwa.startswith('Śruba'): od=-45
            elif c.nazwa.startswith('Nakrętka'):od=38
            elif c.nazwa.startswith('Pokretlo'):od=20 if y>pos.y else -20
            else:od=7 if y>pos.y else -7
            det.append(replace(c,bryla=c.bryla.translated(V(0,od,0))))
        html+='<h2>Okucia jednego przegubu — kolejność na osi M5</h2>'+rysuj(det)
        instrukcje.append('Wsuń dwa palce między trzy palce sąsiedniego członu, załóż po jednej tulejce Ø10×10 z obydwu stron, przełóż śrubę M5×45 i dokręć nakrętkę w pokrętle. Nie zaciskaj nadmiernie. Przed włożeniem telefonu sprawdź mocowanie pod obciążeniem zastępczym.')
    html+='<h2>Kolejność i zasada działania</h2><ol>'+''.join(f'<li>{esc(t)}</li>' for t in instrukcje)+'</ol>'
    html+='<h2>Wykaz części — numery zgodne z rysunkami</h2><table><tr><th>Nr</th><th>Nazwa</th><th>Materiał / typ</th><th>Szt.</th></tr>'+''.join(wiersze)+'</table><h2>Rysunki części</h2><section>'+''.join(karty)+'</section>'
    Path(plik).write_text(html,encoding='utf-8')
