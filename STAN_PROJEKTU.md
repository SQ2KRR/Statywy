# Stan 0.6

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
