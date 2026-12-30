# SPDX-License-Identifier: MIT
"""Lekki podgląd rzeczywistych brył CAD, bez ingerencji w dokument FreeCAD."""
import math
from stw_jezyk import T
try:
    import numpy as np
except ImportError:
    np = None
try:
    from PySide import QtCore, QtGui, QtWidgets
except ImportError:
    try:
        from PySide6 import QtCore, QtGui, QtWidgets
    except ImportError:
        from PySide2 import QtCore, QtGui, QtWidgets


class Historia:
    """Migawki nastaw okna. Nie zapisuje zmian do dokumentu przed zatwierdzeniem."""
    def __init__(self, stan, limit=50):
        self.stany = [stan]
        self.indeks = 0
        self.limit = limit

    def zapisz(self, stan):
        if stan == self.stany[self.indeks]:
            return
        self.stany = (self.stany[:self.indeks+1]+[stan])[-self.limit:]
        self.indeks = len(self.stany)-1

    def krok(self, kierunek):
        nowy = self.indeks+kierunek
        if 0 <= nowy < len(self.stany):
            self.indeks = nowy
        return self.stany[self.indeks]


class Rysunek(QtWidgets.QWidget):
    """Trójkąty z teselacji BREP; obrót myszą, widok z przodu i izometryczny."""
    def __init__(self, rodzic=None):
        super().__init__(rodzic)
        self.setMinimumSize(250,220)
        self.trojkaty = []
        self.azymut, self.elewacja = -40., 28.
        self.punkt = None
        self.tekst = T('Oczekiwanie na geometrię…')
        self.obraz = None
        self.klucz_obrazu = None

    def ustaw(self, bryly):
        wynik=[]
        for bryla, kolor in bryly:
            punkty, trojkaty = bryla.tessellate(.35)
            pts = [(v.x,v.y,v.z) for v in punkty]
            for a,b,c in trojkaty:
                wynik.append((pts[a],pts[b],pts[c],kolor))
        self.trojkaty = wynik
        self.obraz = None
        self.tekst = T('Brak geometrii') if not wynik else ''
        self.update()

    def blad(self, tekst):
        self.tekst = tekst
        self.update()

    def widok(self, az, el):
        self.azymut,self.elewacja=az,el
        self.update()

    def mousePressEvent(self, e):
        self.punkt = e.pos()

    def mouseMoveEvent(self, e):
        if self.punkt is not None:
            d=e.pos()-self.punkt
            self.punkt=e.pos()
            self.widok(self.azymut+d.x()*.55,max(-89,min(89,self.elewacja+d.y()*.55)))

    def mouseReleaseEvent(self, e):
        self.punkt=None

    def paintEvent(self, e):
        p=QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.Antialiasing)
        p.fillRect(self.rect(), QtGui.QColor('#e8edf1'))
        if not self.trojkaty:
            p.setPen(QtGui.QColor('#344656'));p.drawText(self.rect(),QtCore.Qt.AlignCenter,self.tekst)
            return
        klucz=(self.width(),self.height(),self.azymut,self.elewacja)
        if np is not None:
            if self.obraz is None or self.klucz_obrazu!=klucz:
                self.obraz=self.raster()
                self.klucz_obrazu=klucz
            p.drawImage(self.rect(),self.obraz)
            if self.tekst:
                p.setPen(QtGui.QColor('#a72929'))
                p.drawText(self.rect().adjusted(8,8,-8,-8),QtCore.Qt.AlignTop|QtCore.Qt.TextWordWrap,self.tekst)
            return
        a,b=map(math.radians,(self.azymut,self.elewacja))
        ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
        def r(v):
            x,y,z=v
            return (-sa*x+ca*y, -sb*(ca*x+sa*y)+cb*z,cb*(ca*x+sa*y)+sb*z)
        ts=[(r(a),r(b),r(c),kolor) for a,b,c,kolor in self.trojkaty]
        xs=[v[0] for t in ts for v in t[:3]];ys=[v[1] for t in ts for v in t[:3]]
        sx,sy=(max(xs)+min(xs))/2,(max(ys)+min(ys))/2
        skala=min((self.width()-24)/max(1,max(xs)-min(xs)),(self.height()-24)/max(1,max(ys)-min(ys)))
        def punkt(v):
            return QtCore.QPointF(self.width()/2+(v[0]-sx)*skala,self.height()/2-(v[1]-sy)*skala)
        p.setPen(QtCore.Qt.NoPen)
        for a,b,c,kolor in sorted(ts,key=lambda t:sum(v[2] for v in t[:3])):
            u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)]
            n=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
            dl=math.sqrt(sum(x*x for x in n)) or 1
            swiatlo=.60+.40*abs((.25*n[0]+.45*n[1]+.86*n[2])/dl)
            p.setBrush(QtGui.QColor.fromRgbF(*(max(0,min(1,k*swiatlo)) for k in kolor[:3])))
            p.drawPolygon(QtGui.QPolygonF([punkt(a),punkt(b),punkt(c)]))
        if self.tekst:
            p.setPen(QtGui.QColor('#a72929'));p.drawText(self.rect().adjusted(8,8,-8,-8),QtCore.Qt.AlignTop|QtCore.Qt.TextWordWrap,self.tekst)


    def raster(self):
        """Bufor głębokości usuwa przenikanie dużych ścian w rzucie podglądu."""
        w,h=min(650,self.width()),min(650,self.height())
        # Zachować proporcje także gdy panel jest bardzo szeroki.
        wsp=min(1.,650/max(self.width(),self.height()))
        w,h=max(32,round(self.width()*wsp)),max(32,round(self.height()*wsp))
        a,b=map(math.radians,(self.azymut,self.elewacja))
        ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b)
        mat=np.array([[-sa,ca,0],[-sb*ca,-sb*sa,cb],[cb*ca,cb*sa,sb]])
        xyz=np.array([t[:3] for t in self.trojkaty],dtype=float)@mat.T
        kol=np.array([t[3][:3] for t in self.trojkaty])
        mn=xyz.min(axis=(0,1));mx=xyz.max(axis=(0,1))
        sk=min((w-18)/max(1,mx[0]-mn[0]),(h-18)/max(1,mx[1]-mn[1]))
        normal=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
        dl=np.maximum(1e-9,np.linalg.norm(normal,axis=1))
        swiatlo=.60+.40*np.abs(normal@np.array([.25,.45,.86])/dl)
        barwy=np.clip(kol*swiatlo[:,None]*255,0,255).astype(np.uint8)
        xyz[:,:,0]=(xyz[:,:,0]-(mx[0]+mn[0])/2)*sk+w/2
        xyz[:,:,1]=-(xyz[:,:,1]-(mx[1]+mn[1])/2)*sk+h/2
        obraz=np.empty((h,w,3),dtype=np.uint8);obraz[:]=[232,237,241]
        glebia=np.full((h,w),-np.inf)
        for t,kolor in zip(xyz,barwy):
            x0,y0,z0=t[0];x1,y1,z1=t[1];x2,y2,z2=t[2]
            den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
            if abs(den)<1e-9:continue
            lewy=max(0,int(math.floor(min(x0,x1,x2))))
            prawy=min(w,int(math.ceil(max(x0,x1,x2)))+1)
            gora=max(0,int(math.floor(min(y0,y1,y2))))
            dol=min(h,int(math.ceil(max(y0,y1,y2)))+1)
            if lewy>=prawy or gora>=dol:continue
            yy,xx=np.ogrid[gora:dol,lewy:prawy]
            u=((y1-y2)*(xx+.5-x2)+(x2-x1)*(yy+.5-y2))/den
            v=((y2-y0)*(xx+.5-x2)+(x0-x2)*(yy+.5-y2))/den
            q=1-u-v
            z=u*z0+v*z1+q*z2
            bufor=glebia[gora:dol,lewy:prawy]
            maska=(u>=-1e-6)&(v>=-1e-6)&(q>=-1e-6)&(z>bufor)
            bufor[maska]=z[maska]
            obraz[gora:dol,lewy:prawy][maska]=kolor
        return QtGui.QImage(obraz.tobytes(),w,h,3*w,QtGui.QImage.Format_RGB888).copy()
