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
- luz jaskółczego ogona w TPU (0,1 mm na stronę)
- wcisk nakrętki w motylku

## Nie ma

- zatrzasku w pozycji złożonej
- obliczeń wytrzymałości i stateczności z wysoką anteną na wietrze

## Odbiór publikacyjny 28.12.2026

Sprawdzono składnię modułów, dopasowanie wartości domyślnych bez FreeCAD oraz integralność obu ZIP. Nie potwierdzono wydruku, obciążalności ani stateczności konstrukcji.
