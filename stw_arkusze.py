# SPDX-License-Identifier: MIT
"""Rysunki złożeniowe wszystkich projektów: widoki, wykaz części i instrukcja HTML. Okucia kupne nie trafiają do STL ani 3MF."""
from dataclasses import dataclass, replace
from html import escape
from pathlib import Path

import Part

import stw_montaz as m
from stw_bryly import V
from stw_jezyk import T, Tn, jezyk
from stw_kolory import STAL
from stw_produkcja import Czesc
from stw_ramie import OPIS_WSTAWEK
from stw_rzuty import svg


@dataclass
class Arkusze:
    """Rysunki jednego projektu: nazwane widoki z elementami, pozycje wykazu i kolejność montażu."""
    tytul: str
    widoki: dict
    pozycje: list
    kroki: list
    nazwa: object                              # element → nazwa po polsku; na ekran idzie przez `Tn`

    def __post_init__(self):
        self.grupy = {}
        for c in self.pozycje:
            self.grupy.setdefault((self.nazwa(c), c.material), []).append(c)
        self.numery = {klucz: i for i, klucz in enumerate(self.grupy, 1)}

    def numer(self, c):
        return self.numery[self.nazwa(c), c.material]

    @property
    def spis(self):
        return '\n'.join(f'{self.numery[klucz]}.  {len(lista)} × {Tn(klucz[0])}  {T(klucz[1])}' for klucz, lista in self.grupy.items())


# ---------------------------------------------------------------- projekty

def arkusze_systemu(dane):
    p = m.sprawdz_system(dane)[0]
    czesci, okucia, zapas, _ = m.model(p)
    elementy = [c for c in czesci+okucia if c.bryla is not None]
    widoki = {'Złożenie': elementy, 'Widok rozstrzelony': m.rozsun_calosc(elementy)}
    telefon = [c for c in elementy if c.grupa == m.TELEFON]
    if telefon:
        widoki['Uchwyt telefonu – rozstrzelony'] = m.rozsun_telefon(telefon, p)
        if m.t.przekladnia(p):
            widoki['Bez pokrywy przekładni'] = m.widok(p, bez_pokrywy=True)[0]
    zacisk = [c for c in elementy if c.grupa == m.ZACISK]
    if zacisk:
        widoki['Zacisk – rozstrzelony'] = m.rozsun_zacisk(zacisk)
    przegub = m.okucia_przegubu(elementy, p)
    if przegub:
        widoki['Okucia jednego przegubu'] = m.rozsun_przegub(przegub)
    return Arkusze(T(p['RodzajSys']), widoki, czesci+okucia+zapas, m.kroki_montazu(p), m.nazwa)


def rozsun_od_pierwszej(elementy):
    srodek = elementy[0].bryla.BoundBox.Center
    return [replace(c, bryla=c.bryla.translated((c.bryla.BoundBox.Center-srodek)*.65)) for c in elementy]


def arkusze_uchwytu(dane):
    import stw_uchwyty as u
    czesci, _, metal, dlugosc = u.generuj_uchwyt(dane, False)
    elementy = [c for c in czesci+metal if c.bryla is not None]
    kroki = [u.opis(dane, dlugosc)]+([OPIS_WSTAWEK] if dane['WstawkiTel'] == 'Tak' else [])
    return Arkusze(T('Uchwyt telefonu na statyw'), {'Złożenie': elementy, 'Widok rozstrzelony': rozsun_od_pierwszej(elementy)}, czesci+metal, kroki,
                   lambda c: u.NAZWY.get(c.nazwa, c.nazwa))


# Nazwa na rysunku: klucz, pod którym część ma swój kolor i materiał.
CZESCI_STATYWU = {'Podstawa': 'Podstawa', 'Pierścień podstawy': 'Pierscien', 'Noga': 'Nogi', 'Wstawka nogi': 'Wstawki', 'Stopka': 'Stopki', 'Podeszwa': 'Podeszwy',
                  'Pokrętło górne': 'PokretlaGora', 'Pokrętło dolne': 'PokretlaDol'}

MONTAZ_STATYWU = [
    T('Nogi wsuń między uszy podstawy. Łeb śruby wchodzi w gniazdo w uchu; po drugiej stronie załóż podkładkę i nakrętkę albo pokrętło z wciśniętą nakrętką.'),
    T('Tak samo przykręć stopki. Podeszwę wsuń z boku na pióro stopki, aż do oporu.')]


def sruby_statywu(p):
    """{nazwa w modelu: nazwa z rozmiarem}, bo samo „Śruba górna” nie powie w sklepie, co kupić."""
    return {'Śruba górna': f"Śruba M{p['SrubaGora']:g}×{p['DlugoscGora']:g} – zawias górny", 'Śruba dolna': f"Śruba M{p['SrubaDol']:g}×{p['DlugoscDol']:g} – zawias dolny"}


def drobne_okucia_statywu(p, w):
    """Nakrętki schowane w pokrętłach i podkładki: na rysunku ich nie widać, a trzeba je kupić."""
    nazwy = []
    for z, gwint in ((w.g, p['SrubaGora']), (w.d, p['SrubaDol'])):
        nazwy += 3*([f'Nakrętka M{gwint:g} – w pokrętle'] if z['motylek'] else [])+3*[f'Podkładka M{gwint:g}']
    return [Czesc(nazwa, 'Kupne', None, STAL) for nazwa in nazwy]


def arkusze_statywu(dane):
    import statywy as st
    from statywy_wymiary import MOLETY, material_czesci, opis_statywu, wylicz
    p, o, _, _ = st.rozdziel(dane)
    w, sruby = wylicz(p, o), sruby_statywu(p)
    # Molet i gwint to tysiące krawędzi, które na rysunku zlewają się w plamę.
    detale = st.generuj(p, dict(o, Wzor='Gładki') if o['Wzor'] in MOLETY else o, False)

    def polozenie(widok):
        return [Czesc(nazwa, 'Kupne' if kolor == STAL else material_czesci(o, CZESCI_STATYWU[nazwa]), b, kolor) for nazwa, b, kolor in st.elementy_zlozenia(p, detale, widok, o)]
    rozlozony = polozenie('Rozłożony')
    widoki = {'Złożenie': rozlozony, 'Złożony': polozenie('Złożony'), 'Widok rozstrzelony': rozsun_od_pierwszej(rozlozony)}
    kroki = opis_statywu(p, w)+MONTAZ_STATYWU+([OPIS_WSTAWEK] if o['Detale'] == 'Tak' else [])+[T('Rysunek uproszczony bez gwintu i moletu.')]
    return Arkusze(T('Statyw'), widoki, rozlozony+drobne_okucia_statywu(p, w), kroki, lambda c: sruby.get(c.nazwa, c.nazwa))


def arkusze_smuklego(dane):
    import stw_smukly as sm
    p = sm.sprawdz_smukly(dane)[0]

    def polozenie(rozlozony):
        kupne = [Czesc(n, 'Kupne', b, STAL) for n, b in sm.okucia(p, rozlozony)]
        return sm.zloz(p, False, rozlozony)+kupne
    rozlozony = polozenie(True)
    widoki = {'Złożenie': rozlozony, 'Złożony': polozenie(False), 'Widok rozstrzelony': rozsun_od_pierwszej(rozlozony)}
    return Arkusze(T('Statyw smukły'), widoki, rozlozony, sm.opis_smukly(p), lambda c: sm.NAZWY.get(c.nazwa.rsplit('_', 1)[0], sm.NAZWY.get(c.nazwa, c.nazwa)))


def arkusze_mikrofonu(dane):
    import stw_mikrofony as mk
    czesci, wkladka, _ = mk.generuj_mikrofon(dane, False)
    elementy = czesci+[Czesc('Wkladka', 'Kupne', wkladka, mk.WKLADKA)]
    noz = Part.makeBox(400, 400, 800, V(0, -200, -100))
    przekroj = [replace(c, bryla=c.bryla.cut(noz)) for c in elementy if c.nazwa != 'Wkladka']+elementy[-1:]
    widoki = {'Złożenie': elementy, 'Widok rozstrzelony': rozsun_mikrofon(elementy, *mk.ROZLOZENIE[dane['StylMik']]), 'Przekrój': przekroj}
    return Arkusze(T('Obudowa mikrofonu'), widoki, elementy, mk.opis_mikrofonu(dane), lambda c: mk.NAZWY.get(c.nazwa, c.nazwa))


def rozsun_mikrofon(elementy, stos, nosnik, od_przodu, odstep=8.):
    """Części jedna nad drugą w kolejności składania; te wkładane od przodu zostają na wysokości swojego nośnika."""
    czesci, przesuniecia, gora = {c.nazwa: c for c in elementy}, {}, None
    for nazwa in (n for n in stos if n in czesci):         # pierścień jest tylko w wykończonym mikrofonie
        b = czesci[nazwa].bryla.BoundBox
        przesuniecia[nazwa] = V(0, 0, 0 if gora is None else gora+odstep-b.ZMin)
        gora = b.ZMax+przesuniecia[nazwa].z
    for i, nazwa in enumerate(od_przodu, 1):
        przesuniecia[nazwa] = przesuniecia[nosnik]+V(0, -30*i, 0)
    return [replace(c, bryla=c.bryla.translated(przesuniecia[c.nazwa])) for c in elementy]


def arkusze_soyuz(dane):
    import stw_soyuz_gui as g
    n = g.nastawy(dane)
    czesci = list(g.elementy(n))
    wkladki = [Czesc(nazwa, 'Kupne', bryla, STAL) for (nazwa, bryla) in g.kupne(n)]
    elementy = czesci+wkladki
    noz = Part.makeBox(400, 400, 800, V(0, -200, -100))
    przekroj = [replace(c, bryla=c.bryla.cut(noz)) for c in czesci]+wkladki
    widoki = {'Złożenie': elementy, 'Widok rozstrzelony': g.rozsun(elementy), 'Przekrój': przekroj}
    return Arkusze(T('Obudowa Soyuz'), widoki, elementy, g.montaz(n), lambda c: g.NAZWY.get(c.nazwa, c.nazwa))


ARKUSZE = {'soyuz': arkusze_soyuz, 'smukly': arkusze_smuklego, 'system': arkusze_systemu, 'uchwyt': arkusze_uchwytu, 'statyw': arkusze_statywu, 'mikrofon': arkusze_mikrofonu}


# ---------------------------------------------------------------- instrukcja

STYL_HTML = ('body{font:15px system-ui;max-width:1000px;margin:24px auto;color:#15232b}svg{width:100%;height:auto;background:#fafafa}'
             'table{border-collapse:collapse;width:100%}td,th{padding:7px;border:1px solid #bbb;text-align:left}'
             'section{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}article{border:1px solid #bbb;padding:8px;break-inside:avoid}'
             'h2{break-after:avoid}@media print{body{margin:0}section{display:block}article{display:inline-block;width:29%}}')


def zapisz_html(a, plik):
    """Samodzielny plik HTML z rzutami, wykazem i kolejnością montażu; z przeglądarki drukuje się do PDF."""
    rysunki = ''.join(f'<h2>{escape(T(nazwa))}</h2>'+svg(elementy, numery=[a.numer(c) for c in elementy]) for nazwa, elementy in a.widoki.items())
    kroki = ''.join(f'<li>{escape(k)}</li>' for k in a.kroki)
    tytul = T('{0} – instrukcja montażu').format(a.tytul)
    zastrzezenie = T('Rzuty z modelu CAD. Kupne śruby i gumka są uproszczone, a gwint śruby zacisku widać tylko w pliku do druku. Nośności nikt nie mierzył.')
    Path(plik).write_text(
        f'<!doctype html><html lang="{jezyk()}"><meta charset="utf-8"><title>{escape(tytul)}</title><style>{STYL_HTML}</style>'
        f'<h1>{escape(tytul)}</h1><p>{escape(zastrzezenie)}</p>{rysunki}<h2>{escape(T("Montaż"))}</h2><ol>{kroki}</ol>{_tabela(a)}'
        f'<h2>{escape(T("Rysunki części"))}</h2><section>{_karty(a)}</section></html>', encoding='utf-8')


def _tabela(a):
    naglowki = ''.join(f'<th>{escape(x)}</th>' for x in (T('Nr'), T('Nazwa'), T('Materiał'), T('Sztuk')))
    wiersze = ''.join(f'<tr><td>{a.numery[klucz]}</td><td>{escape(Tn(klucz[0]))}</td><td>{escape(T(klucz[1]))}</td><td>{len(lista)}</td></tr>'
                      for klucz, lista in a.grupy.items())
    return f'<h2>{escape(T("Wykaz części"))}</h2><table><tr>{naglowki}</tr>{wiersze}</table>'


def _karty(a):
    """Osobny rysunek każdej pozycji, żeby dało się ją rozpoznać na stole."""
    return ''.join(f'<article><b>{a.numery[klucz]}. {escape(Tn(klucz[0]))} · {len(lista)}</b>{svg(lista[:1], 240, 150)}</article>'
                   for klucz, lista in a.grupy.items() if lista[0].bryla is not None)
