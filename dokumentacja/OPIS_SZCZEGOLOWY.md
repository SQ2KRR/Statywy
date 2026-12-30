> Szczegółowy opis przeniesiony ze strony głównej 30.12.2026. Aktualną wersję i pobieranie podaje [strona projektu](../README.md).

# Statywy 0.8.0 – Mini QFH

**Okno ustawień:** Okno ustawień otwiera się automatycznie przy pierwszym wejściu do środowiska; jest wycentrowane i dopasowane do dostępnego ekranu. Anuluj nie tworzy statywu.

Dodatek do FreeCAD-a. Generuje składany statyw do anteny GNSS z gwintem G 1/2: moletowane nogi domykają się w walec, a części drukują się płasko.

![Podgląd statywu](../Statywy_podglad-0.4.webp)

[Wydania](https://github.com/SQ2KRR/Statywy/releases)

## Instalacja

1. Usuń stary katalog `Statywy` z katalogu `Mod` FreeCAD-a.
2. Rozpakuj tam nowy katalog `Statywy` i uruchom program ponownie.
3. Wybierz środowisko **Statywy**.

## Obsługa

- **Nowy statyw** – okno z najważniejszymi wymiarami. „Pokaż wszystkie wymiary” odsłania resztę.
- **Zmień wymiary** – to samo okno dla istniejącego statywu. Wymiary można też zmieniać w panelu właściwości.
- **Przygotuj osobne stoły i 3MF** – otwiera po jednym niezależnym dokumencie FreeCAD na każdy stół i okno wyboru plików. Tak samo działa wybranie „Do druku” w oknie nowego statywu lub zmiany wymiarów. Dokument produkcyjny jest migawką; po zmianie wymiarów utwórz go ponownie.
- **Eksportuj oddzielne 3MF (wybierz części)** – zaznacz całe stoły lub konkretne części. Każdy zaznaczony stół trafia do osobnego 3MF, każde zaznaczone ciało ma lokalną siatkę i własną translację w elemencie build. Opcjonalne STL i pojedyncze 3MF trafiają do podkatalogów STL i Osobne_3MF. Zestaw nie zawiera śrub ani metalowych nakrętek.
- **Nakrętka górna / dolna** – osobny wybór motylka tradycyjnego, dwuramiennego, trójramiennego, pięcioramiennego, moletowanego, żebrowanego lub metalowej nakrętki. Nadal działa automatyczny dobór długości śrub i gniazda nakrętki M3/M4.
- **Materiały** – domyślnie konstrukcja PETG, pokrętła PLA, podeszwy TPU. Możesz drukować na osobnych stołach lub na wspólnych; wybierz szerokość i długość stołu oraz odstęp. Program ustawia sprawdzone strony części na stole i obraca je o 90° w płaszczyźnie, kiedy to pomaga w rozmieszczeniu. Jeśli część nie mieści się nawet po obrocie, zgłasza błąd; nadmiar części trafia na następny stół.
- W Bambu Studio wczytaj 3MF jako geometrię. Materiały są zapisane w standardzie 3MF Core i nazwach obiektów; przypisz rzeczywiste profile filamentu w slicerze (nie jest to natywny projekt Bambu).

Wymiar, którego nie da się wykonać, program przesuwa na najbliższy poprawny i pisze, co zmienił i dlaczego. Kolizje zgłasza w polu **Stan**.

## Podgląd na żywo i edycja (0.8.0)

- Okno statywu ma z prawej podgląd rzeczywistych brył FreeCAD (teselacja BREP, bufor głębokości z NumPy, awaryjnie prosty rzut Qt). Przeciągnij myszą, aby obrócić model. Przyciski Izometria, Przód i Góra zmieniają kierunek widzenia.
- Po zakończeniu zmiany wartości podgląd odświeża się po 450 ms. Domyślnie szybka geometria bez moletu i gwintu; zaznacz **Dokładny podgląd** aby zobaczyć również te szczegóły. Obliczenia CAD odbywają się w głównym wątku FreeCAD i złożone wzory mogą na chwilę zajmować interfejs.
- Z listy nad podglądem wybierz cały statyw lub kategorię części. Polecenie ogranicza formularz do nastaw związanych z wybraną kategorią i pokazuje jej bryłę. Wymiary pasowań nadal są współdzielone; trzy nogi pozostają identyczne (nie ma niezależnej geometrii każdej z trzech nóg).
- **Cofnij/Ponów**: do 50 migawek ustawień w otwartym oknie. Podgląd nie zmienia dokumentu, Anuluj pozostawia go bez zmian. Po zatwierdzeniu FreeCAD otrzymuje jedną transakcję.
- Formularze przewijają się na małych ekranach; podgląd i formularz mają ruchomy separator.

## Generator uchwytów telefonicznych (0.8.0)

Polecenia **Nowy uchwyt telefonu**, **Zmień uchwyt telefonu** oraz **Uchwyt telefonu – osobne stoły i 3MF**. Można tworzyć uchwyt samodzielnie lub wybrać istniejący statyw, mocowanie G 1/2 i potwierdzić wspólne złożenie. Uchwyt ma własne właściwości FreeCAD, podgląd z telefonem lub bez, wybór detalu, symulację kinematyczną otwarcia suwaka (bez deformacji sprężyn) i historię nastaw.

- Wymiary z etui: szerokość 55–105 mm, długość 100–190 mm, grubość 6–22 mm. Domyślnie 76 × 155 × 11 mm. Regulacja luzu prowadnicy, otwarcia 6–18 mm, grubości TPU i ramion sprężyn. Dwie dolne podpory portretowe pozostawiają 16 mm szczelinę na przewód.
- **Śruba M5:** suwak na prowadnicy, długa śruba / pręt M5 z nakrętką uwięzioną w korpusie. Dobierz długość rzeczywistego okucia z raportu, użyj podkładki i odpowiedniego łba/pokrętła.
- **Sprężyny rozciągane:** dwa ucha po bokach z otworami M3. Dobierz rzeczywiste metalowe sprężyny, hak i siłę na podstawie prób. Metalowe elementy służą wyłącznie jako obwiednie w podglądzie.
- **Sprężyna ściskana:** prowadnik z pręta M5; sprężyna zewnętrzna między suwakiem i podkładką z kontrnakrętkami. Dobierz średnicę, długość, skok i siłę odpowiednio do pręta i telefonu.
- **Sprężyny drukowane:** dwie oddzielne płaskie sprężyny meandrowe (domyślnie PA). Stan swobodny ma rozstaw oczek o 2 mm krótszy niż położenie nominalne; w złożeniu pokazano geometrię nominalną. To eksperymentalna geometria, bez obliczeń siły, odkształcenia, trwałości lub pełzania. Nie używaj bez prób.
- Wszystkie warianty mają mechaniczny ogranicznik: śruba M3×6 od spodu w otworze pilotowym wchodząca w podłużną szczelinę suwaka. Naciąć gwint, dopasować głębokość śruby i sprawdzić, czy suwak nie haczy. Nakładki TPU są osobnymi elementami do przyklejenia cienką taśmą.
- Mocowania: G 1/2 gwint żeński z metalowym nyplem dwustronnym (geometria gwintu jak statyw), 1/4-20 z kieszenią na metalową nakrętkę fotograficzną, płytka z dwoma otworami M5 lub bez adaptera. Adapter jest przykręcany dwoma M4 do pleców korpusu; użyć niskich łbów i odpowiednich nakrętek. W modelu wspólnym przyjęto 8 mm odstępu na nypel, dopasuj do rzeczywistej długości okucia. Statyw i uchwyt mają osobne dokumenty produkcyjne i eksporty.
- Oddzielny eksport 3MF grup materiałowych/kolorów i STL, z możliwością wyboru części. Domyślnie PETG dla korpusu, suwaka i adaptera, TPU dla nakładek, PA dla drukowanych sprężyn. Telefon i metalowe okucia nie są eksportowane. Wydruk wymaga doboru orientacji i ewentualnych podpór (szczególnie kanał suwaka i ranty); optymalizacja FDM statywu nie obejmuje jeszcze uchwytu.

**Uwaga:** nie potwierdzono nośności, siły zacisku, trwałości sprężyn, dopasowania rzeczywistych śrub/nakrętek i gwintów ani stabilności całego statywu z telefonem. Próbę przeprowadź z atrapą telefonu, nad miękkim podłożem, i stosuj dodatkowe zabezpieczenie telefonu przed upadkiem. Nie stosować na pojazdach lub nad ludźmi bez odrębnej walidacji.

## Profile i budowa nóg (0.7.0)

Zakładka **Nogi** zawiera niezależne ustawienia przekroju, przebiegu, budowy i wymiarów.

- **Wycinek walca (klasyczny)** zachowuje dotychczasowe składanie w walec i molet. Nowe przekroje: **okrągły/owalny** (obrys z łuków, z płaskim spodem), **trójkątny zaokrąglony** i **prostokątny zaokrąglony** mieszczą się w dotychczasowej obwiedni, lecz nie domykają pełnego walca.
- **Prosta / zwężana ku stopce**: szerokość ogranicza parametr „Największa szerokość nogi”; zwężenie jest określone procentowo. Przy zawiasach pozostaje geometryczny zapas i pełne języki z otworami na śruby. Molet działa wyłącznie na prostym wycinku walca; wybór wzoru jest zachowany po przełączeniu profilu.
- **Pełna**: pełny trzon. **Heavy duty**: pełny trzon poszerzony do 22% (tylko w granicach obwiedni i ustawionej szerokości). Klasyczny wycinek już wykorzystuje dostępną obwiednię, więc heavy duty nie zmienia jego geometrii.
- **Żebrowana – kompromis**: otwarte od płaskich pleców kieszenie i pełne poprzeczne żebra, z zachowaniem końców. **Lekka**: 75% nastawionej ścianki i grubości żeber (minimalnie 1,2 mm), większy rozstaw. Podawany ubytek jest objętością CAD, nie masą wydruku. Gdy nie ma miejsca na kieszenie, pole Stan to sygnalizuje.
- Tryb FDM dla nóg pozostaje niezależny. W trybach FDM kieszenie mają dodatkowy dach w przekroju wzdłużnym ze spadkiem odpowiadającym ustawionemu kątowi nawisu. Nadal trzeba sprawdzić mostki w slicerze; nie ma gwarancji druku bez podpór.
- Powłoka jest konstruowana geometrycznie, z nominalnym zapasem od przesuniętych obwiedni. Nie jest to dokładny pomiar minimalnej ścianki na krzywiznach. Warianty nie są obliczeniami MES, optymalizacją topologiczną ani potwierdzoną nośnością. Dobierz materiał, kierunek warstw i parametry druku oraz wykonaj próbę obciążeniową. Heavy duty nie zwiększa automatycznie wymiarów śrub ani podstawy.

## Oddzielne pliki 3MF (0.6.1)

1. Otwórz parametry statywu, zakładkę **Druk i materiały**, i wybierz **Według materiału**.
2. Przy domyślnych materiałach, standardowym stole i górnych pokrętłach powstaną trzy grupy: PETG (7 części), PLA (3), TPU (3).
3. Kliknij **Przygotuj osobne stoły i 3MF** lub **Eksportuj oddzielne 3MF (wybierz części)**. W oknie wyboru sprawdź liczbę plików i zaznacz grupy/detale.
4. Wskaż katalog. Każdy eksport otrzymuje nowy numerowany podkatalog, więc pliki innego grupowania nie są mieszane z poprzednimi.
5. Otwieraj grupowe pliki w slicerze pojedynczo, jako geometrię. Nie eksportuj zbiorczego podglądu poleceniem Plik → Eksportuj; nie jest to dokument produkcyjny. Jeśli slicer grupuje obiekty, użyj niezależnych 3MF z opcjonalnego podkatalogu lub eksportuj wybrane detale bezpośrednio z dodatku.
6. Z osobnego dokumentu stołu polecenie eksportu zapisuje tylko aktywny stół (można wybrać części). Aby zapisać wszystkie stoły, wróć do dokumentu parametrycznego.

Liczba plików zależy od grupowania i rozmiaru stołu: jeden plik na niepusty stół, więcej plików jeśli części nie mieszczą się na jednym stole danej grupy. Grupowe pliki nie zawierają nadrzędnego zestawu typu components. Są standardowymi 3MF Core, nie natywnymi projektami Bambu.

## Priorytet konstrukcji i kolory (0.6)

Okno podzielono na zakładki **Konstrukcja**, **Druk i materiały** oraz **Ustawienia części**.

- **Klasyczna** (domyślnie): zachowuje geometrię 0.5.1, bez dodatkowej analizy nawisów.
- **Ograniczone podpory**: miejscowe poprawki dachów otworów, w tym okrągłych gniazd łbów; niewielkie zmiany z zachowaniem nominalnego zapasu ścianki i pełnego otworu.
- **Bez podpór (cel)**: pełniejsze dachy samonośne, rowki V na płaskiej podeszwie oraz ograniczenie głębokości moletu pokrętła, jeżeli wymaga tego ustawiony kąt. Otwory i gniazda pozostają funkcjonalne, zewnętrzny obrys nogi bez zmian. Cel nie jest gwarancją wydruku bez podpór.
- W zakładce ustawień części można niezależnie nadpisać tryb globalny dla podstawy, nóg, uchwytów stopek, podeszew, pokręteł górnych i dolnych. Wybór trybu klasycznego jest odwracalny; nie zastępuje wymiarów użytkownika.
- **Orientacja FDM**: zalecana zachowuje znany kierunek warstw. Opcjonalne wyszukiwanie mniejszych nawisów porównuje położenia ortogonalne z warunkiem minimalnego pola styku, ale nie oblicza wytrzymałości warstwowej.
- **Kolor i materiał**: niezależny wybór dla sześciu kategorii, 14 kolorów, dziedziczenie dotychczasowych grup filamentów. Rozmieszczenie według materiału, koloru, ich pary albo na wspólnym stole. Pliki 3MF zapisują osobne właściwości dla każdej kombinacji materiału i koloru; STL mają kod koloru w nazwie.
- **Analiza nawisów**: w układzie produkcyjnym ocenia skierowane w dół powierzchnie powyżej stołu, według kąta od pionu. Opcja czerwonych nawisów zaznacza całe ściany zawierające ryzykowne trójkąty. Eksport tworzy raport CSV, o ile przynajmniej jedna część ma aktywny tryb FDM. Analiza nie rozpoznaje mostków, nie uwzględnia własności filamentu ani G-code; w szczególności kontroluj mostek nad wpustem stopki.

## Druk

- Sprawdź podgląd podpór po pocięciu, w szczególności mostki i gwint. Orientacje dobrano z myślą o ograniczeniu podpór.
- Podstawa leży płytą na stole, nogi płaskimi plecami, stopki płytką.
- Podeszwa płaska leży bieżnikiem na stole. Półokrągła stoi na boku i potrzebuje brimu około 5 mm.
- Gwint idzie za ciężko: zwiększ „Luz promieniowy gwintu” o 0,05–0,1 mm.

## Złożenie

Na wymiary domyślne potrzeba:

| Miejsce | Śruby sześciokątne | Nakrętki | Podkładki |
|---|---|---|---|
| zawiasy górne | 3 × M3×25 | 3 × M3 zwykłe, wciśnięte w motylki | 3 × M3 |
| zawiasy dolne | 3 × M3×20 | 3 × M3 samohamowne | 3 × M3 |

Łeb śruby wchodzi w gniazdo w uchu. Podeszwę wsuń z boku do oporu. Rozłożona noga opiera się o zderzak w podstawie, więc po zmianie rozstawu nóg wydrukuj nową podstawę.

## Zgodność

Dokumenty z wersji 0.1 i 0.2 zachowują dawny kształt. Dokument z wersji 0.3 po przeliczeniu dostaje poprawioną geometrię.

## Numer wersji

Numer ma postać X.Y lub X.Y.Z; Z oznacza poprawkę istniejącego wydania. X rośnie, gdy dochodzi coś dużego, zmienia się obsługa albo starsza wersja nie otworzy nowych plików. Y rośnie przy każdej innej zmianie.

## Licencja

MIT, pełny tekst w pliku `LICENSE`.
