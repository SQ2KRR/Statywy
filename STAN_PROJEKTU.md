# Stan 4.2 — 1.01.2027 · do prób

Nowych części nikt jeszcze nie wydrukował ani nie złożył: sprawdzono je tylko w programie.

## Jak to jest zbudowane

- Panel: `stw_panel.py` (galeria, przyciski), `stw_edytor.py` (wspólny edytor nastaw), `stw_podglad.py` i `stw_obraz.py` (podgląd rysowany z siatki brył, bez OpenGL). Każdy rodzaj projektu ma plik `*_gui.py` z listą sekcji i pól.
- Statyw składany: `statywy.py`, a jego wykończenia w `stw_kratownica.py`, `stw_bieznik.py`, `stw_profile_nog.py`, `stw_detale.py` i `stw_pokretla.py`. Statyw smukły: `stw_smukly.py`.
- Elementy na przegubach: `stw_system.py` składa części z `stw_przegub.py`, `stw_ramie.py`, `stw_zacisk.py`, `stw_telefon.py`, `stw_kosz.py` i `stw_przejsciowka.py`.
- Druk: `stw_produkcja.py` układa części na stołach, `stw_3mf.py` zapisuje plik. Rysunki: `stw_arkusze.py` i `stw_rzuty.py`.
- `stw_ustawianie.py` stawia nowy element na pasującym wolnym gwincie z dokumentu i w razie potrzeby dodaje przejściówkę.
- `stw_modele_mikrofonow.py` z modelami odniesienia Soyuz i Shure jest jak w 3.4; emblemat bierze ze wspólnego `stw_emblemat_soyuz.py`.
- Obudowa Soyuz do druku: geometria w `stw_soyuz_do_druku.py`, pola i rysunki w `stw_soyuz_gui.py`.
- `stw_dokumentacja.py` składa dokumentację z tych samych arkuszy, z których powstają rysunki.

## Co sprawdzono w 4.2

- Testy: 186 z 187 testów przechodzi w FreeCAD 26.3 z oknem na wirtualnym ekranie, na Linuksie. Pozostały mierzy czas podglądu: 2,1 s przy limicie 2 s, jak przed zmianą. W 1.1.3, w Windows i we Flatpaku wersji 4.2 nie uruchomiono.
- Gwint G 1/2 w obudowie Soyuz: bryła trzpienia przejściówki mieści się w gnieździe bez kolizji przy każdym z czterech ustawień luzu, a zwoje zachodzą na siebie. Obudowa staje w dokumencie na statywie z przejściówką.
- 48 odmian obudowy Soyuz (połączenie, mocowanie, luz): 672 części dają się przeciąć do widoku przekroju i mają zamknięte siatki do druku.

## Co sprawdzono w 4.1 (nieopublikowana)

- Testy po scaleniu: 183 ze 184 testów przechodzą w FreeCAD 26.3 z oknem na wirtualnym ekranie, na Linuksie. Pozostały mierzy czas podglądu: 2,2 s przy limicie 2 s, na tym samym komputerze tak samo przed scaleniem. W 1.1.3, w Windows i we Flatpaku wersji 4.1 nie uruchomiono.
- Zapis do druku: 390 plików 3MF i 1278 STL ze wszystkich projektów, przy trzech luzach gwintu, a dla przejściówek także przy luzie własnym od 0 do 0,6 mm. Krawędzie policzono z zapisanych plików i w żadnym nie ma otwartej.
- Obudowa Soyuz: trzy sposoby łączenia, skrajne kapsuły i płytki, brak kolizji między częściami. Nikt jej nie wydrukował.

## Co sprawdzono w rozbudowie przed scaleniem (4.0 z sąsiedniego wątku)

- Testy: pełna pula 168 testów przechodzi w FreeCAD 26.3 i 1.1.3 na Linuksie, bez okna. Obejmuje każdy bieżnik na każdej stopce, osiem statywów składanych i cztery smukłe w położeniu rozłożonym i złożonym, pełny ruch nogi, skrajne wymiary, zazębienie co 6°, zestawy na trzech rodzajach przegubów bez kolizji części, okuć, blatu i telefonu oraz komplet tłumaczeń.
- Śruby: z brył policzono, ile gwintu wystaje za nakrętkę i ile wchodzi w sprzęt. Śruba 1/4 cala wystaje nad tarczę około 5 mm, a 3/8 cala 9 mm, bo gniazda w aparatach bywają głębokie tylko na 5,5 i 10 mm. Statyw smukły z najmniejszą głowicą sprawdzono w każdym układzie śruby, zawiasu, pokrętła i mocowania sprzętu, przy trzech skrajnych zestawach wymiarów, rozłożony i złożony: 216 przypadków bez kolizji.
- Druk: każda część zestawów opiera się na stole płaską ścianą, a siatki są zamknięte. Poza krótkimi mostami bez podpór pozostają zwisy na piórze stopki i w drukowanych gwintach, takie same jak w 3.4.
- Pliki 3MF: 28 plików czterech projektów wczytała bez ostrzeżeń biblioteka lib3mf 2.5 w trybie ścisłym. Liczba obiektów i kolory się zgadzają.
- Modele mikrofonów: Soyuz z koszykiem i Shure stoją na przejściówce statywu i na końcu wysięgnika bez kolizji; przejściówka pod koszyk jest podwyższona o 40 mm.
- Stare projekty: dokument z 19 obiektami zapisany w 3.4 otwiera się i przelicza z tymi samymi wymiarami. Zmienia się kształt pokręteł i naroży uchwytu telefonu; zestaw z koszem pokazuje teraz także gumki.
- Okna: FreeCAD 26.3 na wirtualnym ekranie (Xvfb, OpenGL programowy). Otwarto wszystkie 26 kart, okno eksportu i okno rysunków, w wyglądzie jasnym i ciemnym, po polsku, angielsku i rosyjsku, w oknie 1900 × 1040 i 1366 × 768 oraz przy powiększeniu 150 %. Karta otwiera się w 2–13 s.

## Przeguby z zębami

- Pióro wchodzi między dwie nogi widełek. Przez sześciokątne okna nóg wsuwa się z obu stron wkładki z 20 zębami promieniowymi. Śruba ściska wkładki z piórem, a nie nogi widełek.
- Podziałka zębów to 18°, a sześciokąt ma 60°, więc przełożenie wkładki w oknie daje kąty co 6°. W podglądzie ramiona stają tylko w takich kątach.
- Obliczony z bryły najmniejszy wskaźnik przekroju na zginanie w płaszczyźnie ramienia: palce M5 193 mm³, M6 1142 mm³, M8 2091 mm³; na boki 114, 341 i 640 mm³. To porównanie samych przekrojów, nie nośność.
- Blokada obrotu podstawy i mocowanie uchwytu telefonu do ramienia nadal są na M5.

## Czego nie sprawdzono

- Żadnego wydruku z wersji od 3.1 do 4.0, pasowania wklejanych pierścieni i wstawek oraz śrub kupionych w sklepie.
- Nośności, pełzania plastiku pod dociskiem, drgań i pracy na zewnątrz.
- Plików 3MF w Bambu Studio i OrcaSlicer: czy slicer przypisze filamenty tak, jak zapisano.
- Zwykłego ekranu i FreeCAD z Flatpaka.
- Gwintu 5/8"-27 z prawdziwym mikrofonem.

## Co wydrukować najpierw

1. Jeden zawias statywu smukłego: nogę skróconą do 60 mm i głowicę. Zobacz, czy noga wchodzi między uszy i czy pięta trafia w zderzak.
2. Jedną wstawkę nogi i pierścień podstawy: czy wchodzą na wcisk.
3. Dwa wysięgniki długości 55 mm i dwie wkładki: czy zęby wchodzą do końca.
4. Przejściówkę 5/8": nakręć na nią uchwyt mikrofonu, zanim postawisz na niej mikrofon.

# Stan 3.4 — 31.12.2026 · do prób

Połączono lokalne wydanie 3.3 z aktualnym wspólnym wyglądem i dopiskami językowymi z GitHub, w tym z rysunkami, wzmocnieniami oraz okuciami z lokalnego 3.2. Geometria modeli odniesienia bez zmian.

W FreeCAD 1.0 sprawdzono 21 różnych testów: sześć modeli mikrofonów, dziewięć panelu i zgodności nazw modułów, dwa wzmocnień oraz cztery montażu. Próba importu panelu poza FreeCAD wymagała aliasu PySide → PySide2 w środowisku testowym (standardowy moduł używa PySide lub PySide6); po tym panel i testy działały. Utworzono też rzeczywiste widżety Qt poza ekranem i potwierdzono obecność przycisku modeli. Kontrola tłumaczeń bez braków. Nie sprawdzono pracy na rzeczywistym ekranie ani pełnego zestawu testów i dopasowania fizycznego.

# Stan 3.3 (archiwum lokalne) — 31.12.2026 · do prób

- Podstawa: prywatna kopia archiwum Statywy 3.2 z biblioteki. Repozytorium SQ2KRR/Statywy jest publiczne; bez publikacji.
- Modele odniesienia Soyuz 017 Tube/FET (226 × Ø55 mm, membrana Ø34) i Shure Super 55 (główka 55,6 × 77,8 × 100 mm) powstają jako osobne bryły w App::Part, z nominalnym gwintem 5/8-27. Wymiary z katalogu, pozostałe na podstawie proporcji i założeń. Nie gwarantuje dopasowania ani nośności.
- Dotychczasowy generator mikrofonu i plany druku pozostają niezależne. Dialog pozwala wstawić model do aktualnego dokumentu, wybrać koszyk, detal, pochylenie Shure i położenie XYZ.
- FreeCAD 1.0, bez okna: 6 nowych testów geometrii, gwintu, wymiarów, pochylenia i zapisu/otwarcia dokumentu przeszło; 9 istniejących testów panelu, języków oraz zgodności modułów przeszło. Próba Qt offscreen: utworzenie i anulowanie dialogu, symulowane zatwierdzenie z rzeczywistym zapisem brył do aktywnego dokumentu, rejestracja polecenia OK. Nie przeprowadzono pełnej regresji ani pracy na rzeczywistym ekranie FreeCAD 1.1/26.3.
- Źródła: tabela w dokumentacja/OPIS_SZCZEGOLOWY.md. Nie są to projekty produkcyjne, nie sprawdzano wydruku ani dopasowania do realnych egzemplarzy.

# Stan 3.2 — 31.12.2026 · do prób

W lokalnym FreeCAD 1.0 z Qt poza ekranem sprawdzono przyciski panelu, otwarcie rysunku, zmianę widoku i rzutów oraz okno wzmocnień. Główne okno w próbie zastępowało QMainWindow. Testy wybrane z test_montaz, test_panel, BudowaIKolory, test_dokument oraz test_wzmocnienia przeszły. Nie uruchomiono pełnej puli. Sprawdzono kontakt obu okładzin z blatem oraz ich obecność w planie druku. Bez testu obciążenia i bez pomiarów wydruku. Profil Mech nie zmienia przekroju palców ani śrub M5. Rysunki i okucia są poglądowe. Wersja lokalna, bez publikacji.

# Stan 3.1 — do prób (31.12.2026)

- Bazą jest archiwum wydania 3.0 z publicznego repozytorium SQ2KRR/Statywy; nie publikowano nowej wersji.
- Nowy moduł `stw_montaz.py` oddziela model złożenia, okucia kupne i wykaz od planu drukowania. Rysunki HTML wykorzystują TechDraw, w razie braku modułu wyświetlają wszystkie krawędzie. Dokumentacja szczegółowa jest po polsku.
- Zacisk warsztatowy automatycznie: szerokość 40, góra 16, grzbiet 16 mm. Mech: 56, 22, 24 mm i żebra, filigranowy: 34, 12, 12 mm. Ramię pełne 18×18 mm, Mech 24×26 mm, filigranowe 15×15 mm z oknami. Wymiar 0 = dobór profilu.
- Standard palców 15 mm i otwór M5 bez zmian. Nowe okucia M5×45 + tulejki Ø10×10 wymagają zakupu; starsze M5×25 nie wystarczą. Oś przekładni M5, ograniczniki M3×8, gumka i podkładki cierne.
- Testy w lokalnym FreeCAD 1.0: 12 testów zazębienia, geometrii i zgodności złączy; 4 nowe testy montażu i raportu; po ostatniej zmianie profili 7 testów (część powtórzona) przeszło, w tym test dokumentu FreeCAD i kolizji pełnego zestawu Mech ze stalową śrubą. Kontrola tłumaczeń bez braków. Nie uruchomiono całej historycznej puli 104 testów.
- Nie sprawdzono fizycznego złożenia, obciążeń, pełzania, drgań, pracy na pojeździe ani panelu na docelowym FreeCAD 26.3. Wzmocniona budowa nie jest deklaracją nośności. Próby prowadzić najpierw z niskim obciążeniem zastępczym nad miękkim podłożem. Nie używać nad ludźmi.
- Stopka dociskowa i kostka są wymienne, nie są zabezpieczone przed wysunięciem podczas odkręcania; ręcznie je przytrzymać. Gumka jest bryłą poglądową, jej długość i siłę dobrać do realnego egzemplarza. Wersja ze stalową śrubą M8 jest preferowanym punktem wyjścia dla prób wzmocnionej ramy.

# Stan 3.0

## Wersja 3.0 (30.12.2026)

- `stw_panel.py`: panel boczny (`QDockWidget`, prawa strona). Edytory wymiarów to dotychczasowe okna osadzone jako widżety: bez OK i Anuluj, podgląd nad formularzem. Enter i Esc nie zamykają osadzonego okna, kółko myszy nie zmienia pól bez fokusu.
- `stw_polecenia.py`: polecenia paska i menu; stare nazwy (`Statywy_MiniQFH`, `Statywy_Zmien` i inne) zostały dla makr i otwierają panel.
- Miniatury galerii (`ikony/galeria/*.png`) to rendery modelu CAD z programu, nie zrzuty z FreeCAD.
- `stw_jezyk.py` to nowa wersja `standard/jezyk_wzor.py`: przycisk z flagą, wspólne ustawienie `Mod/SQ2KRR/JezykInterfejsu`, ponowne uruchomienie FreeCAD jak w menedżerze dodatków.
- Testy: 104 przeszły w FreeCAD 1.1.3 i 26.3 (conda-forge, bez okna). Po połączeniu ze zmianami wersji 2.2 (tylko napisy) powtórzono 34 testy (`test_panel`, `test_produkcja`, `test_profile_nog`, `test_uchwyty`, `test_nazwy_modulow`, `test_historia`, `test_warianty`) w 1.1.3; skrypt `brakujace_tlumaczenia.py` nie zgłasza braków.
- Próba panelu w FreeCAD 1.1.3 z oknem, ale bez ekranu (Qt offscreen, bez OpenGL), dwa przebiegi: 14 kart galerii otwiera edytor bez przycisków OK i Anuluj; utworzono statyw heavy duty, zestaw z przekładnią, mikrofon-butelkę i uchwyt na statyw; zaznaczenie statywu w drzewie otwiera go do edycji, a zapis zmienia średnicę; szukanie „bieżnik” znajduje pole; kółko myszy nie zmienia pola bez kursora; Enter i Esc nie zamykają edytora; każda kontrolka panelu ma podpowiedź. W próbie widok 3D był atrapą, a komunikaty Qt przechwycone, bo bez ekranu FreeCAD blokuje się w obszarze powiadomień na ostrzeżeniu „raise()”. Tego zjawiska nie było na zwykłym ekranie, ale też go tam nie sprawdzano.
- Poprawione w trakcie prób: zegary podglądu starego edytora strzelały po przejściu na nowy projekt; teraz panel je zatrzymuje.
- Nie sprawdzono: panelu w FreeCAD 26.3 i na prawdziwym ekranie; ponownego uruchomienia FreeCAD po zmianie języka (w Flatpaku może wymagać ręcznego startu).
- Ze standardu panelu nie zrobiono: punktu 3 (tryb prosty nie opisuje zmian z zaawansowanego); szukanie przegląda tylko opcje bieżącego projektu.

# Stan 2.2

## Wersja 2.2 (30.12.2026)

- Tylko napisy; geometria bez zmian. 98 testów przeszło w FreeCAD 26.3.

## Wersja 2.1 (30.12.2026)

- `szczotka()` w `statywy.py`: kołki Ø max(1,2; ½ podziałki) mm, wysokość do dwóch średnic i do 40 % gumy; podziałka co najmniej 2,4 mm. Kołek zostaje tylko wtedy, gdy mieści się w obrysie z zapasem 0,4 mm.
- Podeszwa drukuje się spodem na stole, więc kołki rosną od stołu, a płyta nad nimi przerzuca mostki ok. 1,2 mm.
- Testy: 98 przeszło w FreeCAD 1.1.3 i 26.3 (conda-forge). Każdy plik testów ustawia `SQ2KRR_JEZYK=pl`; bez tego w środowisku z angielskim systemem 4 testy z 2.0 nie przechodziły, bo porównują polskie komunikaty.
- Nie sprawdzono: wydruku. Kołki z TPU 95A będą wyraźnie twardsze niż w myjce silikonowej. Przed całą podeszwą wydrukuj jedną próbną.

## Wersja 1.9 (30.12.2026)

- Nowe bieżniki w `bieznik()`: `romby_chwytu` (dwie wiązki rowków V cięte po kolei), `czasze_przyssawek` (czasze kuliste), głęboka jodełka i klocki z przesunięciem. Agresywne mają domyślną głębokość 40 % gumy.
- Sprawdzone testami: każdy z dziewięciu bieżników daje jedną poprawną bryłę na stopce-wycinku, prostokątnej i taktycznej; wysokość podeszwy się nie zmienia; agresywne zabierają więcej gumy niż kostka terenowa; przyssawki zostawiają 30–80 % gładkiego spodu.
- Zmierzone przy budowie podeszwy taktycznej (FreeCAD 1.1.3): romby 6,3 s i 600 MB pamięci, pozostałe nowe bieżniki do 1,2 s.
- 96 testów przeszło na FreeCAD 1.1.3 i 26.3 (conda-forge) na kodzie bieżników przed nadaniem numeru 1.9; po połączeniu z ikoną i `package.xml` z 1.8 powtórzono 25 testów (`test_edycja_czesci`, `test_eksport_grup`, `test_nazwy_modulow`) na 1.1.3.
- Wzory z dodatku Wzory Powierzchni nie są używane: autor zrezygnował z mostu między dodatkami, żeby Statywy działały bez instalowania czegokolwiek obok.
- Nie sprawdzono: żadnego wydruku z TPU; czy czasze faktycznie trzymają podciśnienie; przyczepności któregokolwiek bieżnika.

## Gwinty w wersji 2.0

`Part.makeHelix` w FreeCAD 26.3 daje dla niektórych długości narzędzie, które wygląda poprawnie, ale przy wycinaniu nic nie zabiera. Skutek: gładki otwór zamiast gwintu (np. G 1/2 o głębokości 18 mm) i gładkie długie śruby ścisków. Tu był też stary błąd luzu 0,30 mm. Od 2.0 zwoje liczy `helisa()` na `Part.makeLongHelix` z kątem 0, a program po cięciu sprawdza ubytek objętości i zgłasza błąd, gdy zwojów brak. Pilnuje tego `tests/test_luz_gwintu.py`.

Zwykłe `BoundBox` zawyża bryły z gwintem o prawie 1 mm. Do układania na stole służy `obwiednia()`.

## Wersja 1.7 (30.12.2026)

- Statyw: `MotylekSzerDol`, `PokretloGr`, `PokretloZeby`, `PokretloRelief`, `BieznikPodzialka`, `BieznikGlebokosc` oraz opcje `Bieznik` i `Wzmocnienie`. Dokument sprzed 1.7 dostaje dolne pokrętła o średnicy górnych.
- `bieznik()` w `statywy.py` tnie wzór w zasięgu obrysu podeszwy. `zawias_podstawy()` dokłada wsporniki uszu po stronie środka płyty.
- Elementy systemowe: `wymiary_przekladni`, `zarys_kola` (ewolwenta, kąt 20°, luz 0,12 mm na bok), `szczeka_zebata`, `korpus_przekladni`, `pokrywa_przekladni`. Ząb listwy skrócony do 0,8 modułu, bo koło o 12 zębach ma podcięte stopy.
- Sprawdzone testami: zazębienie bez przenikania w 19 położeniach od −3 do +6 mm przesuwu szczęki; części uchwytu poprawne i bez kolizji dla telefonów 55×6, 76×11 i 110×18 mm w trzech budowach; każdy bieżnik na każdej z trzech stopek; wzmocniona podstawa bez kolizji w czterech wariantach; pokrętła grubsze i z własną liczbą zębów bez kolizji przy złożonych i rozłożonych nogach.
- Sprawdzone w oknie (FreeCAD 1.1.3, Qt offscreen): wszystkie pola mają podpowiedzi, lista części pokazuje nowe pola, statyw i zestaw z przekładnią tworzą się w dokumencie.
- Nie zrobiono: wzorów z Surface Studio (brak kodu tamtego dodatku); nowych stylów mikrofonu; zmian w starym uchwycie telefonu ze sprężynami; wsporników uszu w stopce prostokątnej i taktycznej; blokady przekładni innej niż gumka.
- Nie sprawdzono: żadnego wydruku; siły chwytu uchwytu z gumką; pracy przekładni po wydruku (luz 0,12 mm może wymagać zmiany); okien na FreeCAD 26.3.

## Wersja 1.6 (30.12.2026)

- Części budują się osobno (`_czesc` w `statywy.py`, pamięć podręczna na każdą część); `generuj_czesc` daje jedną pozycję z listy okna. Klucz pamięci pomija nastawy, które części nie dotyczą.
- Okno: `zmien_czesc` rysuje bez zwłoki 450 ms; `dorysuj_szczegoly` dokłada molet i gwint wybranej części. Drugi krok liczy się w wątku okna, więc na czas liczenia okno nie reaguje.
- Zmierzone w oknie na FreeCAD 1.1.3 (Qt offscreen), wariant heavy duty: pierwszy obraz części po 0,0–1,0 s; drugi krok podstawy 4,2 s, nogi 12,2 s.
- `rowki_obrzeza`: rowki V wcięte w walcową krawędź; na podstawie pominięte przy uszach zawiasów. Na stopkach tylko dla kształtu „Wycinek”.
- Sprawdzone testami: heavy duty kompletny, bez kolizji w położeniu złożonym i rozłożonym; rowki dają jedną poprawną bryłę w obu wariantach, także z prawdziwym gwintem; obrys części się nie powiększa.
- Nie zrobiono: wzorów z Surface Studio (kod tamtego dodatku nie był dostępny przy tej pracy); moletu na stopce klasycznej i taktycznej; wyboru pojedynczych ścian do moletowania.
- Nie sprawdzono: żadnego wydruku; okien na FreeCAD 26.3 (bez grafiki nie otwierają się w środowisku testowym).

## Wersja 1.5 (30.12.2026)

- Zgłoszony błąd: „cannot import name 'Historia' from 'podglad' (…/Mod/SurfaceStudio/…/podglad.py)”. Python wczytywał `podglad.py` z Surface Studio, bo oba dodatki miały moduł o tej samej nazwie na wspólnej ścieżce.
- Poprawka: 14 modułów dostało przedrostek `stw_` (`stw_podglad`, `stw_produkcja`, `stw_system`, `stw_mikrofony`…). Bez zmian zostały `statywy.py`, `statywy_gui.py`, `statywy_wymiary.py`.
- `uchwyty.py` i `mikrofony.py` zostały jako dwulinijkowe moduły zgodności, bo dokumenty zapisane przed 1.5 szukają pod tymi nazwami swoich modeli. Elementy systemowe zapisane w 1.2–1.4 (moduł `system`) trzeba utworzyć od nowa; tej nazwy nie zostawiłem, bo jest zbyt ogólna.
- Błąd odtworzony: obcy `podglad.py` bez klasy `Historia` postawiony na ścieżce przed Statywami. W 1.5 środowisko rejestruje 13 poleceń, cztery okna liczą podgląd, dokument ze statywem, elementami systemowymi i mikrofonem zapisuje się i otwiera (FreeCAD 1.1.3, Qt offscreen). Test `test_nazwy_modulow.py` pilnuje nazw.
- FreeCAD 26.3.0 (conda-forge): testy uruchomione w `freecadcmd`. Okien w 26.3 nie udało się otworzyć bez ekranu (brak kontekstu OpenGL w środowisku testowym), więc interfejs w 26.3 jest sprawdzony tylko pośrednio.
- Uwaga dla Surface Studio: stare Statywy (do 1.4) mogły tak samo psuć Surface Studio. Po usunięciu starego folderu Statywy problem znika z obu stron.

# Stan 1.4

## Wersja 1.4 (30.12.2026)

- Zacisk (`rama_zacisku`, `kostka_zacisku`, `sruba_zacisku`, `stopka_dociskowa`, `pokretlo_zacisku` w `system.py`). Rama: górne ramię 12 mm, dolne 28 mm, grzbiet 14 mm, szerokość 34 mm, trójkątne wzmocnienia 8 mm w wewnętrznych narożach. Kostka 26 × 26 × 14 mm siedzi w oknie dolnego ramienia; 8 mm materiału pod nią przenosi docisk.
- Blat opiera się krawędzią o wzmocnienie naroża, 8 mm przed grzbietem, więc użyteczna głębokość to wpisana głębokość minus 8 mm.
- Gwinty drukowane: bruzda jako bryła śrubowa wycinana z pręta. Jądro geometrii zawodzi dla pojedynczych długości, dlatego każdy wynik jest sprawdzany (jedna poprawna bryła, objętość między rdzeniem a pełnym prętem), a budowa ponawiana z innym promieniem bruzdy, inną zakładką przy sklejaniu z główką albo gwintem krótszym o ułamek milimetra. Sprawdzone 33 grubości blatu od 10 do 80 mm dla obu gwintów: wszystkie się budują.
- Gwint M12 ma najwyżej 100 mm; przy blacie ponad 59 mm trzon przy główce jest gładki i opis podaje najcieńszy blat, który da się ścisnąć.
- W szybkim podglądzie okna gwint zastępuje gładki pręt, bo zbudowanie M12 trwa ok. 8 s. Dokument i eksport mają prawdziwy gwint.
- W położeniu złożonym śruba jest przesunięta o ułamek zwoju tak, żeby jej zarys trafił w gwint kostki; części się nie przenikają (test).
- Obwiednia brył z gwintem bywa zawyżona o parę milimetrów w osi; wysokość śruby w testach jest liczona z siatki.
- Testy FreeCAD 1.1.3: 67/67.
- Nie sprawdzono: żadnego wydruku z 1.4; siły docisku i odginania ramy; czy gwint trapezowy przy luzie 0,3 mm chodzi lekko; trwałości gwintu M12 z druku; trzymania stopy na jednej śrubie M6 bez kołka przeciw obrotowi.

# Stan 1.3

## Wersja 1.3 (29.12.2026)

- `LUZY_GWINTU` i `luz_gwintu()` w `statywy_wymiary.py` są wspólne dla wszystkich modułów. Domyślny stopień daje dokładnie dotychczasowe 0,20 mm, więc geometria domyślna się nie zmienia.
- W statywie stopień nadpisuje parametr „Kompensacja” w `dopasuj()` i nie trafia do listy poprawek. Pole „Luz promieniowy gwintu” działa tylko przy wyborze „Własny”.
- Znaleziony przy okazji błąd: przy luzie dokładnie 0,30 mm cięcie fazy gwintu w podstawie statywu dawało niepoprawną bryłę (zbieżność krawędzi w OpenCASCADE). `wytnij_gwint()` w takim przypadku przesuwa luz o 0,004 mm. Sprawdzony cały zakres 0–0,60 mm co 0,02 mm: 31 z 31 wartości buduje poprawną podstawę.
- Stare dokumenty: statyw z własnym luzem zachowuje go jako „Własny” (test). Modele mikrofonu, elementów systemowych i uchwytu telefonu mają `onDocumentRestored`, które dodaje brakujące właściwości; wcześniej mikrofon zapisany w 1.0 nie przeliczyłby się w 1.1 z powodu braku pola stylu.
- Testy FreeCAD 1.1.3: 62/62. Promień otworu zmierzony na bryle zgadza się z wybranym luzem do 0,02 mm we wszystkich pięciu częściach z gwintem.
- Nie sprawdzono: wydruku stopni ciasnego i luźnego z prawdziwym gwintem.

# Stan 1.2

## Wersja 1.2 (29.12.2026)

- Moduł `system.py` i `system_gui.py`. Układ każdego elementu: oś złącza wejściowego to oś Y w początku układu, element rośnie w stronę +X. Dzięki temu zestaw to łańcuch obrotów wokół Y i przesunięć.
- Złącze (`palce`): pięć warstw po 3 mm; trzy palce zajmują warstwy 0, 2, 4, dwa palce warstwy 1 i 3; luz 0,15 mm na stronę. Nasada leży 9 mm od osi przy promieniu palca 7,5 mm. Sprawdzone bez kolizji od −95° do +95° (test).
- Zestawy: 24 zestawienia rodzaj × mocowanie × ustawienie oraz zestawy z 0, 1 i 4 wysięgnikami po 30 i 220 mm dają poprawne pojedyncze bryły, które się nie przenikają, a sąsiednie elementy stykają się w złączu (test).
- Uchwyt telefonu: wierzchołki klinów dzieli szerokość plus grubość telefonu, bo krawędź opiera się pół grubości przed wierzchołkiem. Szczęka nie wchodzi w szyny ani nie wyjeżdża poza płytę w całym zakresie regulacji dla telefonów 55 × 6, 76 × 11 i 110 × 18 mm (test).
- Ograniczenie: uchwyt założony wprost na podstawę odchyla się tylko o ok. 50°, bo tarcza łapy opiera się o głowicę. Z wysięgnikiem zakres jest pełny.
- Kosz: oś kosza leży po stronie złącza przeciwnej do wysięgnika. Tuleja ma próg, na którym mikrofon stoi; nie ma zacisku, więc kosz działa z mikrofonem pionowo lub lekko pochylonym.
- Okno sprawdzone w pełnym FreeCAD 1.1.3 bez ekranu: wszystkie pola mają podpowiedzi, każdy rodzaj pokazuje tylko swoje pola, dokument zapisuje się i otwiera.
- Testy FreeCAD 1.1.3: 57/57.
- Nie sprawdzono: żadnego wydruku z 1.2; tarcia złączy pod obciążeniem i ugięcia ramion; czy luz 0,15 mm pasuje do prawdziwych akcesoriów kamer sportowych; siły chwytu szczęk bez okładzin; doboru gumki do kosza; stateczności statywu z wysuniętym ładunkiem.
- Nie ma jeszcze: uchwytu telefonu na zębatkach, przegubu obrotowego w osi ramienia, głowicy kulowej do aparatu, przyssawki, stylu retro mikrofonu, zacisku w tulei kosza.

# Stan 1.1

## Wersja 1.1 (29.12.2026)

- Stopka taktyczna (`obrys_stopki`, `pancerz_stopki` w `statywy.py`): zasięg 40% długości do środka i 60% na zewnątrz od osi śruby. Położenie złożone to pochylenie −90°: płytka leży na zewnątrz nogi. Oś zawiasu podniesiona o 1,5 mm ponad minimum i co najmniej o promień górnego i dolnego pokrętła plus 1 mm.
- Kolizje sprawdzone dla sześciu konfiguracji na drodze składania (noga i stopka równocześnie, pięć położeń) i przy stopce odchylonej o −45°. Dodatki na płytce zostają 1,5 mm poniżej wierzchu złożonej nogi (test).
- Znane ograniczenie: przy wąskim rozstawie nóg (30°) duże stopki dociśnięte do nóg stykają się ze sobą. To granica ruchu, części są poprawne.
- Pióro w taktycznej biegnie prostym odcinkiem boku między ścięciami naroży; jego szerokość jest ograniczona do 56% długości stopki.
- Butelka (`butelka_dol`, `butelka_gora`, `lacznik`, `glowica`, `siatka_przednia` w `mikrofony.py`): 18 zestawień mocowanie × wkładka daje poprawne pojedyncze bryły bez przenikania. Skorupy stykają się na szwie, łącznik, czop i siatka mają odstęp rzędu luzu, kanał przewodu jest drożny (test). Głowica i siatka drukują się osią do góry.
- Okno mikrofonu: lista części w podglądzie zmienia się ze stylem; w butelce ukryte są „Ustawienie wkładki” i „Szerokość szczelin”. Sprawdzone w pełnym FreeCAD 1.1.3 bez ekranu, razem z wariantem Taktycznym w oknie statywu.
- Testy FreeCAD 1.1.3: 46/46.
- Nie sprawdzono: żadnego wydruku z 1.1; wcisku czopa w kołnierz i siatki w wytoczenie (luz 0,15 mm); czy przewód z wtyczką przejdzie kanałem Ø5,2 (wtyczkę trzeba lutować po przewleczeniu); brzmienia.
- Nie ma jeszcze: stylu retro z żebrowaną głowicą, kosza antywibracyjnego („pająka”), uchwytu telefonu na zębatkach, ramienia z przegubami, głowicy do aparatu, przyssawki.

# Stan 1.0

## Wersja 1.0 (29.12.2026)

- Warianty (`WARIANTY` w `statywy_wymiary.py`) to zestawy nastaw wpisywane w pola okna, nie nowa właściwość dokumentu. Każdy przechodzi dopasowanie bez żadnej korekty i nie ma kolizji na drodze składania co 10° (test).
- Pancerz (`pancerz()` w `statywy.py`): przekrój z trzech cięciw zamiast łuku, rowki 0,8 mm tylko w wierzchniej warstwie, grzbiet 1,2 mm i nity przycięte do walca. Noga traci ok. 10% objętości względem gładkiej. Działa tylko na prostym klasycznym wycinku, jak molet. Z kieszeniami (noga żebrowana) daje jedną poprawną bryłę (test).
- Mikrofon (`mikrofony.py`, `mikrofony_gui.py`): 36 zestawień ustawienie × mocowanie × wkładka dają poprawne pojedyncze bryły bez przenikania się i bez styku z wkładką. Łącznik siada na progu korpusu, kosz ma przy krawędzi ten sam otwór co korpus. Za dużą wkładkę program rozwiązuje powiększeniem średnicy i kosza, z komunikatem.
- Okna statywu (z wariantami) i mikrofonu otwarte w pełnym FreeCAD 1.1.3 bez ekranu: podgląd liczy się dla trzech wariantów, wszystkie pola mikrofonu mają podpowiedzi, dokument z mikrofonem zapisuje się i otwiera.
- Testy FreeCAD 1.1.3: 38/38.
- Nie sprawdzono: żadnego wydruku z 1.0; siły wcisku łącznika (zależy od materiału i luzu 0,15 mm); brzmienia i przydźwięku mikrofonu; nośności wariantu „Super wytrzymały” (od 1.6: „Heavy duty – cały moletowany”); gwintu G 1/2 w dnie mikrofonu z prawdziwym nyplem.
- Nie ma jeszcze: głowicy kulowej do aparatu, nowego uchwytu telefonu, przyssawki TPU, wysięgników, nogi mecha z kolanem.

# Stan 0.9

## Wersja 0.9 (29.12.2026)

Powód: pierwszy wydruk 0.8. Motylek nie mieścił się na dolnym zawiasie przy śrubach M3×25, a uchwyty stopek, pióro i guma były za drobne przy nodze 41 × 12,5 mm.

- Przyczyna z motylkiem: dół był liczony pod nakrętkę samohamowną. Motylek (promień 10,3 mm) trafiał w bark nogi 6 mm od osi i w płytkę 8 mm od osi. Wybranie motylka zwężało stopkę do 16,5 mm.
- Stopka „Wycinek”: obrys to wycinek 120° wokół osi statywu, przycięty do średnicy podstawy. Przy Ø50: 42 × 20 mm, płytka 5 mm, guma 4 mm. Zewnętrzna krawędź leży 5 mm za osią śruby, reszta sięga do środka statywu.
- Składanie: stopka zostaje w poprzek osi statywu i leży za końcami nóg. Statyw po złożeniu jest dłuższy: Ø52 × 67 mm zamiast Ø52 × 56 mm w 0.8.
- Oś dolnego zawiasu 11,3 mm nad płytką (było 8 mm), gdy na dole jest pokrętło. Uszy 5 mm, między nimi od zewnątrz ściana; zaczyna się 1,3 mm za torem skosu języka nogi.
- Pióro: parametry „Szerokość pióra” i „Wysokość pióra”. Nad wpustem zostaje co najmniej 1,5 mm płytki. Wpust otwarty od strony łba śruby, 2,5 mm oporu po stronie nakrętki.
- Półokrągła podeszwa nie działa z wycinkiem, bo nie dałaby się wydrukować na płasko; program zostawia płaską i pisze o tym w polu Stan.
- Zgodność: stopka prostokątna przy wymiarach z 0.8 ma tę samą objętość uchwytu, podeszwy i nogi co wydanie 0.8.0 (test). Dokument bez właściwości „KsztaltStopki” dostaje stopkę prostokątną i dawne wymiary pióra.
- Testy FreeCAD 1.1.3: 28/28. Nowe: kolizje na całej drodze składania co 8° i przy pochyleniu stopki od −45° do oparcia o nogę dla pięciu konfiguracji (M3, M4, Ø80, kąt 30°, samohamowna); sześć rodzajów pokręteł na dole przy M3 i M4; stopki w obrysie po złożeniu; pasowanie pióra i wpustu. Okna statywu i uchwytu otwarte w pełnym FreeCAD 1.1.3 bez ekranu (Qt offscreen): wszystkie pola mają podpowiedzi, podgląd przelicza oba kształty stopki.
- Nie sprawdzono: wydruku nowych stopek, tarcia pióra TPU we wpuście (luz 0,1 mm na stronę jak w 0.8), mostka nad wpustem 11 mm, wytrzymałości uszu. Kolizje liczone na gładkiej nodze i z pokrętłami jako krążkami.
- Znane ograniczenie: przy nodze 40 mm wycięcia na oba motylki zostawiają po stronie nakrętek 7 mm pełnej szerokości. Dłuższa noga wygląda i trzyma lepiej.
- Uchwyt telefonu: bez zmian w geometrii, dodane podpowiedzi. Bryły są kanciaste i ciężkie (korpus 62 cm³); do przeprojektowania w osobnym wydaniu.

# Stan 0.8.0

## Wersja 0.8.0 (29.12.2026)

- Edytor statywu z rzeczywistym podglądem BREP, buforem głębokości NumPy (opcjonalny prosty rzut bez NumPy), wyborem części, obrotem, opóźnieniem 450 ms i historią 50 migawek. Szybki podgląd pomija gwint/molet, dokładny jest synchroniczny. Filtrowanie dotyczy kategorii; trzy identyczne części współdzielą wymiary. Historia jest lokalna dla okna, przed zatwierdzeniem dokument nie zmienia się.
- Generator uchwytów: korpus, ruchomy suwak, dwa TPU, dolne podpory, ogranicznik M3; cztery mechanizmy zacisku, cztery wybory mocowania (trzy adaptery i brak). Sprężyny drukowane mają odrębny model swobodny; brak obliczeń sprężystości. Gwint G 1/2 żeński współpracuje z metalowym nyplem; 1/4-20 z nakrętką; montaż M4 do korpusu. Wspólne złożenie i odrębne grupy produkcyjne.
- FreeCAD 1.0: 16/16 dotychczasowych testów; 3/3 testy uchwytu (16 zestawień mechanizmu i mocowania, 8 prób skrajnych wymiarów, pojedyncze poprawne bryły, zamknięte siatki, brak kolizji w sprawdzonych położeniach, skok maksymalny i szczelina ogranicznika, eksport 7 niezależnych detali do trzech 3MF i STL, zapis/odczyt FCStd, powiązanie ze statywem). 2/2 testy historii. Qt5 offscreen: podglądy, obrót/rysowanie, filtrowanie, cofanie/ponawianie, suwak otwarcia. Nie uruchomiono pełnego interfejsu FreeCAD 1.1.
- Nie wykonano prób druku ani montażu, importu w Bambu Studio, testów wytrzymałości, pracy sprężyn, siły zacisku, gwintów po druku i wyważenia statywu. Uchwyt nie ma jeszcze automatycznej optymalizacji nawisów; używać zabezpieczenia telefonu i próbować z atrapą. Zakres wymiarów dotyczy portretowego uchwytu na telefon z etui.

## Wersja 0.7.0 (29.12.2026)

- Dodano cztery przekroje, regulowane zwężenie i cztery warianty budowy; nowa zakładka Nogi, właściwości dokumentu oraz domyślny klasyczny model z zachowaniem zgodności. Nowe kształty pozostają w dotychczasowej obwiedni, nie gwarantują równego walca po złożeniu. Molet tylko w prostym klasycznym wycinku.
- Heavy duty poszerza nowe profile o maksymalnie 22% w dostępnej obwiedni. Dla klasycznego wycinka pełna i heavy duty są identyczne. Śruby i strefy zawiasów pozostają takie same. Dwa odciążone warianty tworzą otwarte kieszenie od płaskich pleców, żebra i pełne końce; FDM ogranicza wysokość kieszeni dachem. Nominalne ścianki i żebra, bez weryfikacji MES/minimalnej ścianki w każdym punkcie.
- Przy domyślnych wymiarach, gładkiej powierzchni oraz klasycznym trybie FDM: objętości jednej nogi [mm³] kolejno pełna / heavy duty / żebrowana / lekka: wycinek 8664/8664/6501/5623; owalna 5413/6118/4531/4095; trójkątna 4423/4880/3931/3643; prostokątna 6168/6890/5023/4481. W obu wariantach kieszeni uzyskano po dwie kieszenie. Nie jest to masa wydruku ani nośność.
- Testy FreeCAD 1.0: 13/13 wcześniejszych testów i 3/3 nowych (16 kombinacji przekrój × budowa; 8 dodatkowych prób nóg zwężanych 90 mm z M4 w dwóch trybach FDM, kontrola drożności śrub, pojedynczej bryły, zamkniętej siatki i kolizji w położeniach skrajnych; eksport trzech grup dla zwężonej nogi trójkątnej; właściwości dokumentu i powrót do klasyki). W rzeczywistym Qt5 offscreen sprawdzono zmianę profilu, wariantu i procentu.
- Nie wykonano próby obciążeniowej, obliczeń MES, rzeczywistego druku, importu w Bambu Studio ani pełnego GUI FreeCAD 1.1. Sprawdzone tylko położenia skrajne, nie cały tor ruchu. Geometryczna analiza nawisów nie rozpoznaje wszystkich mostków.

## Poprawka 0.6.1 (29.12.2026)

- Eksport z okna wyboru stołów i części. Przy domyślnym grupowaniu według materiału: trzy pliki grupowe, 7+3+3 niezależnych obiektów.
- Dokument produkcyjny per stół, bez zbiorczej bryły. Widok parametryczny nadal może posiadać podgląd złożony (compound); nie jest przeznaczony do standardowego eksportu. Wybór „Do druku” w oknie dodatku automatycznie otwiera osobne dokumenty oraz wybór eksportu.
- 3MF: położenie każdego detalu jest odrębną transformacją build, lokalna siatka nie zawiera przesunięcia całego stołu. Opcjonalny osobny 3MF każdego detalu.
- Testy FreeCAD 1.0.0: 13/13, w tym trzy grupy i położenia 3MF, eksport częściowy, osobne dokumenty i różne grupowania. W Qt5 offscreen sprawdzono zmianę zaznaczeń całych grup oraz pojedynczych części i licznika. Domyślne 3MF z gwintem i moletem odczytał lib3mf 2.5.0 w trybie ścisłym: PETG 7, PLA 3, TPU 3 obiekty, 0 ostrzeżeń.
- Nie sprawdzono importu w rzeczywistym Bambu Studio ani pełnego GUI FreeCAD 1.1; standardowy eksport FreeCAD nadal może łączyć geometrię, dlatego używać polecenia dodatku. W tym wydaniu geometria nie została zmieniona.

## Wersja 0.6 (29.12.2026)

- Dodano trzy odwracalne tryby i nadpisania per część; domyślny nie uruchamia analizy. Geometria klasyczna dla dwóch zbadanych konfiguracji (gładka bez gwintu, rombowa z gwintem) miała identyczne objętości, pola powierzchni i liczbę ścian czterech głównych brył względem 0.5.1.
- W próbie z gładką nogą, M3, łbami imbusowymi, bez gwintu, progiem 45° i zalecanymi orientacjami powierzchnie geometrycznych nawisów [mm²]: podstawa 79,52 / 44,25 / 32,72; noga 13,92 / 9,37 / 0; uchwyt stopki 144,62 / 135,97 / 132,68; podeszwa płaska 100,01 / 100,01 / 0 (kolejno klasyczna / ograniczone podpory / bez podpór – cel). Klasyczny tryb w programie nie analizuje nawisów; wartości porównawcze uzyskano ręcznie w teście. To nie są wyniki slicera ani pomiar zużycia podpór.
- Duży pozostały nawis uchwytu stopki odpowiada głównie stropowi wpustu jaskółczego ogona. Nie usuwano go ani nie osłabiano mocowania. Może być mostkiem, wymaga próby w slicerze.
- Testy: 9/9 na silniku FreeCAD 1.0.0, w tym nowe testy odwracalności, kolorów, materiałów 3MF, raportu, oceny i orientacji, skrajnych kątów 30/60° przy M4. Okno sprawdzono w rzeczywistym Qt5 w trybie offscreen, poza FreeCAD.
- Nie sprawdzono fizycznego druku, importu w Bambu Studio, wytrzymałości ani pełnego GUI FreeCAD 1.1. Paleta 14 predefiniowanych kolorów; nie są to profile filamentów slicera.

## Poprawka 0.5.1 (29.12.2026)

- Produkcja stanowi osobny dokument i osobny moduł `produkcja.py`; 3MF zawiera bezpośrednio obiekty siatkowe i elementy build. Nie korzysta z eksportu zbiorczego Mesh.export.
- Testy `tests/test_produkcja.py`: pięć testów zakończonych pomyślnie na FreeCAD 1.0.0. Obejmują przeliczenie dokumentu i migrację ustawień, sześć wariantów pokręteł przy M3/M4 na obu zawiasach, domyślny gwint i molet, zamknięte siatki STL, niezależne obiekty 3MF, marginesy, odstępy i wiele stołów, odrzucenie za dużego detalu.
- Nie sprawdzono fizycznego druku, importu w Bambu Studio, interfejsu w FreeCAD 1.1 (okno sprawdzono w Qt 5 poza FreeCAD) ani nośności. Nazwy i materiały 3MF Core nie zastępują ustawień filamentów Bambu. Rozmieszczenie jest heurystyczne, nie gwarantuje najmniejszej liczby stołów.

## Poprawka 0.5 (29.12.2026)

Okno ustawień otwiera się automatycznie przy pierwszym wejściu do środowiska; jest wycentrowane i dopasowane do dostępnego ekranu. Anuluj nie tworzy statywu. Test układu doków wykonano w Qt poza FreeCAD; pełna weryfikacja FreeCAD 1.1 pozostaje do wykonania. Silnik geometryczny bez zmian.

## Zmiany względem 0.3.0

- Podstawa: mufa przeniesiona pod płytę, na stronę uszu. Górna strona jest płaska pod kołnierz anteny i pod druk.
- Gwint G 1/2: profil 55° według ISO 228-1 i fazy na obu końcach.
- Zawiasy: usunięte przenikanie nogi z podstawą i stopką, zderzak przy zadanym kącie, miejsce na obrót motylka, gniazda łbów.
- Nogi: płaskie plecy zamiast łuku, języki ze skosem 45°, otwory z daszkiem.
- Molet: gęsta siatka ściętych ostrosłupów w gładkiej ramce, liczona jednym scaleniem.
- Stopki: jaskółczy ogon zamiast kołków, które nie pozwalały położyć uchwytu płasko.
- Wymiary: automatyczne dopasowanie zamiast okien błędów.
- Układ do druku: rzędy w zadanej szerokości stołu zamiast jednego rzędu długości 506 mm.
- Wartości domyślne: mufa 28, uchwyt stopki 3, TPU 2,5, szerokość stopki 21, śruby M3×25 i M3×20, dolna nakrętka samohamowna.

## Pliki

- `statywy_wymiary.py` – parametry i dopasowanie, bez FreeCAD-a
- `statywy.py` – bryły, złożenie, układ do druku
- `statywy_gui.py` – polecenia i okno
- `zlacza.py` – śruby
- `geometria_stara.py`, `geometria_v020.py` – generatory dla dokumentów 0.1 i 0.2, bez zmian

## Do sprawdzenia w druku

- pasowanie gwintu z prawdziwą anteną
- luz pióra TPU we wpuście (0,1 mm na stronę), teraz przy piórze 8 × 2,5 mm
- wcisk nakrętki w motylku

## Nie ma

- zatrzasku w pozycji złożonej
- obliczeń wytrzymałości i stateczności z wysoką anteną na wietrze

## Odbiór publikacyjny 28.12.2026

Sprawdzono składnię modułów, dopasowanie wartości domyślnych bez FreeCAD oraz integralność obu ZIP. Nie potwierdzono wydruku, obciążalności ani stateczności konstrukcji.


# Wcześniejszy stan gałęzi GitHub (3.2)

# Stan 3.2

