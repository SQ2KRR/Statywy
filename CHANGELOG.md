# Historia zmian

## 4.0 — 1.01.2027 · do prób

Numer 4.0, bo dochodzi dokumentacja modelu i wspólny układ panelu. Części są takie same jak w 3.4.

- **Dokumentacja…** Nowy przycisk na dole panelu opisuje utworzony statyw, zestaw, mikrofon albo uchwyt: rysunek złożeniowy z numerami części, lista części drukowanych i kupnych, widok rozstrzelony, wnętrze w przekroju, wymiary i kolejność składania. Zapiszesz ją w PDF albo w jednym pliku HTML. Dotychczasowa instrukcja zestawu otwiera się z tego samego okna.
- **Przełącznik Prosty | Zaawansowany**, ponumerowane kroki i pasek **Co robi to ustawienie?** wyglądają i działają tak samo jak w pozostałych dodatkach.
- **Poprawka:** w galerii projektów czwarta karta grupy chowała się przy zwykłej szerokości panelu. Teraz karty stoją po trzy w rzędzie i widać wszystkie.
- **Poprawka:** po wybraniu projektu panel wymuszał okno FreeCAD wyższe niż ekran, ponad 1600 pikseli. Teraz środek panelu się przewija, a przyciski zostają na dole.
- **Główny przycisk** stoi pierwszy i ma całą szerokość panelu, a **Do druku (3MF)** i **Dokumentacja…** są pod nim.
- Nazwy śrub i okuć w zestawach zostają po polsku także w angielskim i rosyjskim oknie.
- Sprawdzono w FreeCAD 26.3 pod Linuksem, w oknie na wirtualnym ekranie. Nie sprawdzono w Windows, we Flatpaku ani w starszych wersjach FreeCAD. Niczego nie wydrukowano.

## 3.4 — 31.12.2026 · do prób

- Połączono modele odniesienia 3.3 i rysunki/okucia/wzmocnienia z archiwum lokalnego ze wspólnym wyglądem i dopiskami językowymi z GitHub.
- Zachowano historię obu gałęzi rozwoju.

## 3.3 — 31.12.2026 · do prób

- Modele odniesienia Soyuz 017 Tube/FET oraz Shure Super 55 w panelu i menu; opcjonalny koszyk, detal gwintu i pochylenie główki.
- Kolorowane bryły w niezależnym kontenerze, wstawianym do aktywnego złożenia. Istniejące generatory i plany druku bez zmian.
- Wymiary nominalne z dokumentacji, pozostałe szczegóły estymowane; nie są to modele produkcyjne.

## 3.2 — wcześniejsze równoległe zmiany z GitHub

- Po angielsku i rosyjsku obok polskiej nazwy jest dopisek, co dodatek robi: **Statywy (Tripods and Mounts)**. Widać go na liście środowisk, w menu i na stronie projektu. Po polsku nazwa jest bez zmian.
- Statywy i uchwyty są takie same jak w 3.1.


## 3.1 — wcześniejsze równoległe zmiany z GitHub

- Galeria projektów nie rozciąga już kart na wysokość. Statywy i uchwyty są takie same jak w 3.0.
- **Panel zawsze otwiera się na pełną wysokość okna po prawej**, na zakładce obok „Zadań”. Wcześniej pusty panel „Zadania” zabierał miejsce i dodatek kulił się w dolnym rogu.
- Wygląd jest wspólny dla wszystkich dodatków SQ2KRR: ten sam nagłówek z przyciskami „?”, „◐” (wygląd), flagą i „☰”, te same kolory pól, list i przycisków.
- Przycisk „◐” daje cztery ustawienia: Auto (jak FreeCAD), Jasny, Ciemny i Wysoki kontrast. Wybór działa od razu we wszystkich dodatkach. Auto rozpoznaje teraz ciemny motyw FreeCAD, więc znikły białe pola na ciemnym tle.
- Szerokość panelu jest zapamiętywana i wspólna. Panel odpięty lub przeniesiony zostaje tam, gdzie go położysz.


## 3.2 — 31.12.2026 · do prób (archiwum lokalne)

- Rysunki w oknie FreeCAD, widoki części, rzuty i wykaz. Eksport HTML pozostał osobną funkcją.
- Cztery przyciski profili nad podglądem zestawu i okno Wzmocnienia. Dwa żebra, molet M5 i osobne okładziny TPU chroniące blat.

## 3.1 — 31.12.2026 (do prób)

- Złożenie elementów systemowych zawiera pokrętła, kupne śruby, nakrętki i tulejki. Druk nadal obejmuje tylko części drukowane.
- Wspólne przeguby M5: śruby M5×45 i dwie tulejki Ø10×10 z otworem Ø5,3; usunięto kolizje pokręteł z głowicą.
- Uchwyt z przekładnią ma dwa ograniczniki M3×8 oraz otwory podłużne listew; gumka przebiega na zewnątrz ścian korpusu.
- Ramię: pełne, rombowe, okrągłe lub Mech z pełnym rdzeniem i grzbietem. Wymiary korpusu regulowane niezależnie od standardowych złączy.
- Zacisk: trzy profile nośne, regulowane grubości szczęki i grzbietu, szerokość; wzmocniony ma zewnętrzne żebra.
- Podgląd rozstrzelony, osobne podzespoły, eksport instrukcji HTML z rzutami CAD, odnośnikami i wykazem.

## 3.0 — 30.12.2026

- Jeden panel boczny zamiast trzynastu przycisków z tekstem. Krok 1 „Co projektujesz” to galeria z obrazkami (statywy, uchwyty telefonu, mikrofony, elementy systemowe), krok 2 to wymiary i opcje z podglądem na żywo. Główny przycisk i „Do druku” są zawsze na dole.
- Uchwyt telefonu z przekładnią zębatą ma własną kartę w galerii i pozycję w menu.
- Zaznaczenie projektu w drzewie otwiera go w panelu do edycji. Dawne polecenia „Zmień…”, które były wyszarzone bez zaznaczenia, zniknęły z paska i menu.
- Pasek ma dwie ikony: panel i druk. Menu: Nowy (z obrazkami), Do druku, Eksport wybranych części, Język / Language.
- Przycisk języka z flagą w nagłówku panelu. Wybór jest wspólny dla wszystkich dodatków SQ2KRR, a program proponuje ponowne uruchomienie FreeCAD, żeby cały interfejs zmienił język naraz.
- Panel według wspólnego standardu: tryb prosty i zaawansowany, szukanie opcji, przycisk „?” wyłączający podpowiedzi, „Wygląd”, kółko myszy nie zmienia liczb.
- Uchwyt telefonu na statyw dostał tryb prosty.

## 2.2 — 30.12.2026

- Części uchwytu telefonu w podglądzie mają pełne nazwy z polskimi literami oraz po angielsku i rosyjsku.
- Dymek przy rozmiarach śrub jest przetłumaczony.

## 2.1 — 30.12.2026

- Nowy bieżnik „Szczotka – kołki w okręgach”, wzorowany na silikonowej myjce: kołki co najmniej 1,2 mm średnicy na współśrodkowych okręgach. Kołki przecięte brzegiem podeszwy są pomijane. Razem jest dziesięć bieżników.
- Testy ustawiają język polski, więc ich wynik nie zależy już od języka systemu.

## 2.0 — 30.12.2026

- Cały program po angielsku i rosyjsku. Język zmienisz w menu „Język / Language”; domyślnie jest taki jak we FreeCAD.
- Naprawione gwinty: przy niektórych długościach program po cichu oddawał gładki otwór G 1/2 albo gładką śrubę ścisku. Jeśli drukowałeś te części, wygeneruj je jeszcze raz i obejrzyj zwoje.
- Luz gwintu „Luźny – 0,30 mm” nie kończy się już błędem.
- Śruby ścisku: gwint zaczyna się stożkiem albo wprost z kołnierza, a siatka do druku jest zawsze zamknięta.
- Po cięciu gwintu program sprawdza, czy zwoje naprawdę powstały.

## 1.9 — 30.12.2026

- Cztery nowe bieżniki podeszwy: romby maksymalnego chwytu, przyssawki, agresywna głęboka jodełka i agresywne klocki. Razem jest ich dziewięć.
- 96 testów, w tym 2 nowe.

## 1.8 — 30.12.2026

- Dodatek można zainstalować i aktualizować z menedżera dodatków FreeCAD. Adres repozytorium podajesz raz w ustawieniach menedżera.
- Środowisko ma własną ikonę.

## 1.7 — 30.12.2026

- Pokrętła: osobna średnica górnych i dolnych, grubość dna, liczba i głębokość zębów albo żeber.
- Podeszwa: pięć bieżników (rowki, gładki, wypustki, jodełka, kostka terenowa) z własną podziałką i głębokością.
- „Konstrukcja wzmocniona”: wsporniki u nasady uszu podstawy oraz płyta i płytka stopki co najmniej 6 mm.
- Kształt stopki, wymiary stopki i pióra, bieżnik i średnice pokręteł są widoczne od razu, bez „Pokaż wszystkie wymiary”.
- Elementy systemowe: uchwyt telefonu z przekładnią zębatą (koło 12 zębów, dwie listwy, gumka), budowa zwykła, wzmocniona albo filigranowa dla wysięgników i uchwytów, kolory części i podział na plansze według koloru widoczny w oknie.
- 94 testy, w tym 16 nowych.

## 1.6 — 30.12.2026

- Podgląd części od razu po wybraniu jej z listy: buduje się tylko ta część, a molet nogi i gwint podstawy dochodzą chwilę później w drugim kroku.
- Molet na całym statywie: rowki na obrzeżu podstawy i na krawędzi stopek-wycinków (dwie nowe opcje), oprócz moletu nóg i pokręteł.
- Nowy wzór nóg „Prążkowany”.
- Wariant „Super wytrzymały” nazywa się teraz „Heavy duty – cały moletowany” i włącza molet na wszystkich częściach oraz moletowane pokrętła.
- Zmiana wzoru nóg nie przelicza już podstawy, stopek ani pokręteł.
- 78 testów, w tym 8 nowych.

## 1.5 — 30.12.2026

- Poprawka: środowisko Statywy nie uruchamiało się, gdy inny dodatek (np. Surface Studio) miał własny plik `podglad.py`. Moduły dodatku mają teraz unikalne nazwy z przedrostkiem `stw_`.
- Testy uruchomione także na FreeCAD 26.3.

## 1.4 — 30.12.2026

- Zacisk stołowy jako nowy element systemu i domyślne mocowanie zestawów z wysięgnikami.
- Śruba dociskowa drukowana w całości (trapezowa 16×4 do druku albo M12×1,75) lub stalowa M6/M8 z drukowanym pokrętłem, kostką na nakrętkę i stopką. Rama jest wspólna, wymienia się kostkę.
- Stopa podstawy obrotowej z trzecim mocowaniem: śruba M6 na zacisk.
- 67 testów na FreeCAD 1.1.3, w tym 5 nowych.

## 1.3 — 29.12.2026

- Luz gwintu G 1/2 w trzech stopniach (ciasny 0,10, normalny 0,20, luźny 0,30 mm) albo jako wartość własna, we wszystkich częściach z tym gwintem.
- Poprawka: przy luzie dokładnie 0,30 mm podstawa statywu z prawdziwym gwintem nie dawała się zbudować.
- Dokumenty mikrofonu, elementów systemowych i uchwytu telefonu ze starszych wersji dostają brakujące właściwości przy otwarciu.
- 62 testy na FreeCAD 1.1.3, w tym 5 nowych.

## 1.2 — 29.12.2026

- Nowy moduł „Elementy systemowe” ze wspólnym złączem grzebieniowym na śrubę M5: podstawa obrotowa, wysięgniki 30–220 mm, uchwyt telefonu z klinowymi szczękami, kosz antywibracyjny mikrofonu.
- Zestawy od podstawy do końcówki z 0–4 wysięgnikami, pokazane w położeniu złożonym.
- Własne okno z podglądem, listą części i historią; eksport 3MF i STL z każdą częścią ułożoną do druku bez podpór.
- 57 testów na FreeCAD 1.1.3, w tym 11 nowych.

## 1.1 — 29.12.2026

- Stopka „Taktyczna – duża”: dowolnie duża, kanciasta, z pazurami, żebrami i grubym bieżnikiem; składa się na zewnątrz nóg.
- Wariant „Taktyczny”: pancerz mecha, stopki 74 × 58 mm, kolory czarny, oliwkowy i pomarańczowy. Nowy kolor „Oliwkowy”.
- Mikrofon: styl „Butelka z okrągłą głowicą” z pięciu części na wcisk.
- 46 testów na FreeCAD 1.1.3, w tym 8 nowych.

## 1.0 — 29.12.2026

- Warianty statywu wybierane jednym polem: Mini, Super wytrzymały (Ø80, M4×35, zawias 14 mm) i Mech (Ø64, M4×30).
- Nowa powierzchnia nogi „Mech – pancerz”: płaskie płyty, linie podziału, grzbiet i nity w obrysie złożonego walca.
- Nowy moduł: obudowa mikrofonu na gotową wkładkę. Korpus, kosz i uchwyt-łącznik na wcisk; wkładka z boku albo z góry; mocowanie G 1/2, 1/4-20 lub płaskie dno; własne okno z podglądem, przekrojem i historią; eksport 3MF i STL.
- 38 testów na FreeCAD 1.1.3, w tym 10 nowych.

## 0.9 — 29.12.2026

Poprawki po pierwszym wydruku.

- Dolny zawias: motylek i śruba M3×25 jako wartości domyślne. Oś zawiasu podniesiona nad płytkę o promień motylka, noga ma na niego wycięcie.
- Nowa stopka w kształcie wycinka: szerokość nogi (42 mm przy Ø50), płytka 5 mm, guma 4 mm, uszy 5 mm związane ścianą. Po złożeniu trzy stopki zamykają koniec walca.
- Pióro podeszwy z własnymi wymiarami, domyślnie 8 × 2,5 mm zamiast 5 × 1,5 mm.
- Stopka prostokątna z 0.8 zostaje jako opcja; stare dokumenty zachowują ją bez zmian.
- Podpowiedzi przy wszystkich polach i przyciskach, także w oknie uchwytu telefonu i eksportu.
- 28 testów na FreeCAD 1.1.3, w tym 7 nowych dla stopek.

## 0.8.0 — 29.12.2026

- Podgląd BREP w oknie ustawień, obracanie, wybór części, szybki i dokładny rzut, filtrowanie nastaw oraz historia Cofnij/Ponów.
- Nowy parametryczny uchwyt telefonu: śruba M5, sprężyny rozciągane, ściskana i drukowane; dolne podpory, TPU, ogranicznik skoku.
- Adaptery G 1/2 (metalowy nypel), 1/4-20 (nakrętka), płytka M5 lub samodzielny uchwyt. Wspólne złożenie ze statywem i niezależny eksport produkcyjny.
- Testy geometrii, drożności i skoku prowadnicy, złożenia, dokumentu i eksportu. Sprężyny i nośność wymagają prób fizycznych.

## 0.7.0 — 29.12.2026

- Zakładka Nogi, cztery przekroje, przebieg prosty lub zwężany, cztery warianty budowy.
- Pełny szerszy trzon heavy duty, kieszenie od płaskich pleców oraz poprzeczne żebra w wariantach odciążonych; ustawienia grubości i rozstawu.
- Zachowane języki, śruby, obwiednia składania, poprzedni model klasyczny oraz grupowanie eksportu.
- FDM: dachy kieszeni zależne od kąta nawisu; diagnostyka ubytku objętości i ograniczeń.

## 0.6.1 — 29.12.2026

- Jeden dokument produkcyjny i jeden 3MF na niepusty stół; automatyczne otwieranie po wybraniu „Do druku”.
- Jawny wybór grup lub pojedynczych detali, licznik plików i opcjonalne niezależne 3MF per część.
- Każdy obiekt 3MF ma własny lokalny układ siatki i osobną translację build.
- Osobne numerowane katalogi eksportu, bez mieszania poprzednich grup.
- Testy FreeCAD 1.0: 13/13; trzy pliki domyślne zweryfikowane niezależnym lib3mf 2.5.0 w trybie ścisłym, bez ostrzeżeń.

## 0.6 — 29.12.2026

- Trzy odwracalne priorytety konstrukcji i niezależny wybór dla sześciu kategorii części.
- Miejscowa optymalizacja otworów, gniazd okrągłych, bieżnika i moletu pokręteł; ochrona nominalnego zapasu ścianki.
- Analiza nawisów z opcjonalnym czerwonym podglądem, raport CSV, opcjonalne wyszukiwanie orientacji.
- Osobne materiały i kolory, grupowanie według materiału, koloru, pary lub wspólnego stołu.
- Trzy zakładki ustawień. Geometria klasyczna nadal domyślna.
- 9 testów silnika FreeCAD 1.0; porównanie trybu klasycznego z wersją 0.5.1.

## 0.5.1 — 29.12.2026

- Oddzielny dokument produkcyjny i eksport 3MF Core z niezależnymi obiektami, osobne STL.
- Pakowanie w granicach stołu, odstępy, obrót w XY, wiele stołów, trzy konfigurowalne grupy materiałów.
- Niezależny wybór rodzaju pokręteł na górnym i dolnym zawiasie, w tym molet i żebrowanie.
- Większe okno ustawień z ograniczeniem do ekranu; podstawowe opcje druku widoczne bez rozwijania.
- Testy silnika FreeCAD 1.0, siatek, eksportu i pakowania.

## 0.5 — 29.12.2026

Okno ustawień otwiera się automatycznie przy pierwszym wejściu do środowiska; jest wycentrowane i dopasowane do dostępnego ekranu. Anuluj nie tworzy statywu.

## 0.4 — 28.12.2026

Pierwsze publiczne wydanie MIT. Zmiany techniczne w [STAN_PROJEKTU.md](STAN_PROJEKTU.md).
