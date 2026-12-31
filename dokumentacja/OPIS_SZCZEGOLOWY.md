> Szczegółowy opis. Aktualną wersję i pobieranie podaje [strona projektu](../README.md).

# Statywy 3.1 – opis szczegółowy

**Panel:** od wersji 3.0 cała praca odbywa się w panelu bocznym po prawej stronie. Otwiera się sam po wybraniu środowiska Statywy.

Dodatek do FreeCAD-a. Generuje składany statyw z gwintem G 1/2 (antena GNSS, mikrofon, uchwyt telefonu): nogi domykają się w walec, a części drukują się płasko. Od wersji 1.0 także obudowę mikrofonu na gotową wkładkę.

![Model CAD: uchwyt z przekładnią, zestaw w budowie wzmocnionej, bieżniki podeszew i pokrętła](../grafiki/podglad-1.7.webp)

[Wydania](https://github.com/SQ2KRR/Statywy/releases)

## Instalacja

1. Usuń stary katalog `Statywy` z katalogu `Mod` FreeCAD-a.
2. Rozpakuj tam nowy katalog `Statywy` i uruchom program ponownie.
3. Wybierz środowisko **Statywy**.

## Panel (3.0)

| Zrzut panelu z FreeCAD 1.1.3 uruchomionego bez ekranu | |
|---|---|
| ![Krok 1: galeria projektów z obrazkami](../grafiki/panel-galeria-3.0.webp) | ![Krok 2: wymiary z podglądem](../grafiki/panel-wymiary-3.0.webp) |

Obrazki w galerii to rendery modelu CAD z programu.

- **Nagłówek:** nazwa i wersja, **?** (włącza i wyłącza podpowiedzi w panelu), **Wygląd** (jasny albo ciemny), przycisk języka z flagą i **Menu** (druk, eksport wybranych części, nowy dokument).
- **Prosty / Zaawansowany:** prosty pokazuje najważniejsze wymiary, zaawansowany wszystkie. Wybór jest zapamiętany.
- **Szukanie:** wpisz część nazwy opcji, np. „bieżnik”, i naciśnij Enter. Panel otworzy jej zakładkę i obrysuje pole.
- **1. Co projektujesz:** galeria w czterech grupach: statyw (mini, heavy duty, mech, taktyczny), uchwyt telefonu (z przekładnią zębatą, ze śrubą, na statyw), mikrofon (obudowa studyjna, butelka, kosz z zaciskiem) i elementy systemowe (zacisk, wysięgnik, podstawa obrotowa, kosz). Kliknięcie obrazka zaczyna nowy projekt, a lista się zwija.
- **2. Wymiary i opcje:** podgląd na górze, pod nim wszystkie pola. Podgląd zmienia się razem z wymiarami.
- **Na dole:** stan projektu (● gotowe, ▲ ostrzeżenie, ■ błąd, ○ informacja), **Utwórz w dokumencie** (albo **Zapisz zmiany** dla edytowanego projektu) i **Do druku (3MF)**.
- **Edycja:** zaznacz projekt Statywów w drzewie, a otworzy się w panelu. Dawne polecenia „Zmień…” nie są już potrzebne.
- **Pasek i menu:** na pasku są dwie ikony, panel i druk. Menu **Statywy › Nowy** ma te same projekty co galeria, z obrazkami.
- **Kółko myszy** przewija panel i nie zmienia liczb w polach, dopóki pole nie ma kursora.

## Język interfejsu (3.0)

Przycisk z flagą w nagłówku panelu albo menu **Statywy › Język / Language** daje do wyboru: Auto (jak FreeCAD), polski, angielski i rosyjski. Wybór jest wspólny dla wszystkich dodatków SQ2KRR. Po zmianie program proponuje ponowne uruchomienie FreeCAD: dopiero wtedy cały interfejs, razem z menu i opisami właściwości, jest w nowym języku. FreeCAD przed zamknięciem zapyta o niezapisane pliki.

## Obsługa

- **Przygotuj osobne stoły i 3MF** – otwiera po jednym niezależnym dokumencie FreeCAD na każdy stół i okno wyboru plików. Tak samo działa wybranie „Do druku” w oknie nowego statywu lub zmiany wymiarów. Dokument produkcyjny jest migawką; po zmianie wymiarów utwórz go ponownie.
- **Eksportuj oddzielne 3MF (wybierz części)** – zaznacz całe stoły lub konkretne części. Każdy zaznaczony stół trafia do osobnego 3MF, każde zaznaczone ciało ma lokalną siatkę i własną translację w elemencie build. Opcjonalne STL i pojedyncze 3MF trafiają do podkatalogów STL i Osobne_3MF. Zestaw nie zawiera śrub ani metalowych nakrętek.
- **Nakrętka górna / dolna** – osobny wybór motylka tradycyjnego, dwuramiennego, trójramiennego, pięcioramiennego, moletowanego, żebrowanego lub metalowej nakrętki. Nadal działa automatyczny dobór długości śrub i gniazda nakrętki M3/M4.
- **Materiały** – domyślnie konstrukcja PETG, pokrętła PLA, podeszwy TPU. Możesz drukować na osobnych stołach lub na wspólnych; wybierz szerokość i długość stołu oraz odstęp. Program ustawia sprawdzone strony części na stole i obraca je o 90° w płaszczyźnie, kiedy to pomaga w rozmieszczeniu. Jeśli część nie mieści się nawet po obrocie, zgłasza błąd; nadmiar części trafia na następny stół.
- W Bambu Studio wczytaj 3MF jako geometrię. Materiały są zapisane w standardzie 3MF Core i nazwach obiektów; przypisz rzeczywiste profile filamentu w slicerze (nie jest to natywny projekt Bambu).

Wymiar, którego nie da się wykonać, program przesuwa na najbliższy poprawny i pisze, co zmienił i dlaczego. Kolizje zgłasza w polu **Stan**.

## Warianty statywu (1.0)

Na górze okna jest pole **Wariant statywu**. Wybór wpisuje gotowy zestaw wymiarów, a każde pole możesz potem zmienić.

| Wariant | Średnica | Śruby | Noga | Po złożeniu |
|---|---|---|---|---|
| Mini – do anteny | Ø50 | M3×25 | 40 mm, molet | Ø52 × 67 mm |
| Heavy duty – cały moletowany | Ø80 | M4×35 | 90 mm, zawias 14 mm, uszy 6 mm | Ø80 × 121 mm |
| Mech | Ø64 | M4×30 | 75 mm, pancerz | Ø65 × 103 mm |
| Taktyczny (1.1) | Ø64 | M4×30 | 80 mm, pancerz, stopki 74 × 58 mm | Ø123 × 108 mm |

**Pancerz mecha** to nowa powierzchnia nogi (zakładka Nogi, pole „Powierzchnia nogi”): trzy płaskie płyty zamiast łuku, linie podziału w jodełkę, grzbiet i nity. Mieści się w obrysie złożonego walca i drukuje się bez podpór. To wygląd, nie nowy mechanizm: zawiasy i składanie są takie same jak w pozostałych wariantach. Na nodze krótszej niż ok. 55 mm zostają same płyty.

„Heavy duty – cały moletowany” ma grubsze zawiasy, uszy, płytę i stopki, śruby M4 oraz molet na nogach, obrzeżu podstawy, krawędziach stopek i pokrętłach. Nośności nikt nie liczył ani nie mierzył.

### Edycja części (1.7)

Wybierz część z listy nad podglądem (pierwsza pozycja to „Cały statyw”); okno pokaże tylko pola, które jej dotyczą.

| Część | Co zmienisz |
|---|---|
| Pokrętła górne / dolne | rodzaj (motylek, 2, 3 lub 5 ramion, moletowane, żebrowane), średnica osobno dla górnych i dolnych, grubość dna, liczba i głębokość zębów |
| Uchwyty stopek | kształt (wycinek, prostokątna, taktyczna), szerokość, długość, grubość, szerokość i wysokość pióra, molet krawędzi |
| Podeszwy | bieżnik (dziesięć rodzajów, tabela niżej); podziałka i głębokość |
| Podstawa | średnica, płyta, gwint, molet obrzeża, wzmocnienie |

| Bieżnik | Gdzie | Jak wygląda |
|---|---|---|
| Gładki | gładki stół | pełna powierzchnia styku |
| Przyssawki (1.9) | szkło, lakierowany blat, płytki | płytkie czasze Ø ok. 4 mm z gładką krawędzią dookoła |
| Szczotka – kołki w okręgach (2.1) | stół, podłoga, lekko nierówne podłoże | kołki Ø 1,2 mm co 2,4 mm na współśrodkowych okręgach, jak w silikonowej myjce; twardsze niż silikon |
| Maksymalny chwyt – romby (1.9) | wszystko po trochu | ostre romby z krzyżujących się rowków V, podziałka 3 mm |
| Rowki poprzeczne, wypustki, jodełka | stół, podłoga, beton | drobny wzór do 1 mm |
| Kostka terenowa | trawa, ziemia | klocki 6 mm |
| Agresywny – głęboka jodełka (1.9) | trawa, mokra ziemia | szerokie rowki w jodełkę, cięte do 40 % gumy |
| Agresywny – klocki (1.9) | żwir, luźna ziemia | klocki 8 mm przesunięte w co drugim rzędzie, cięte do 40 % gumy |

Przyssawki działają tylko na gładkiej, czystej powierzchni i przy dociśnięciu; to nie jest przyssawka z dźwignią. Siły żadnego bieżnika nikt nie mierzył.

![Model CAD: bieżnik „Szczotka – kołki w okręgach”, wersja 2.1](../grafiki/bieznik-szczotka-2.1.webp)

![Model CAD: bieżniki dodane w 1.9 – romby, przyssawki, głęboka jodełka, klocki](../grafiki/bieznik-1.9.webp)

- Bieżnik jest zawsze wcięty w gumę, więc wysokość statywu się nie zmienia. Program nie tnie głębiej niż 40 % grubości podeszwy.
- Grubsze dno pokrętła zabiera długość śruby. Jeśli śruba jest za krótka, program zmniejsza grubość i pisze o tym w uwagach; śruby nie zmienia.
- „Konstrukcja wzmocniona” dodaje trójkątne wsporniki u nasady uszu podstawy od strony środka płyty. Ucho drukuje się warstwami w poprzek i to tam pęka najczęściej. Stopka-wycinek ma w tym miejscu ścianę łączącą uszy od wersji 0.9.

### Co naprawdę decyduje o wytrzymałości wydruku

Kształt części to połowa sprawy. Druga połowa to ustawienia druku, których dodatek nie kontroluje:

- 4–6 obrysów (ścianek) zamiast 2. Uszy i języki zawiasów mają wtedy pełny przekrój.
- Wypełnienie 40 % lub więcej, wzór gyroid albo sześcienny.
- PETG albo ASA zamiast PLA: PLA pęka krucho, PETG najpierw się ugina.
- Części ułożone tak, jak daje je eksport. Noga leży na płasko, więc warstwy biegną wzdłuż niej.
- Wyższa temperatura dyszy i słabszy nawiew poprawiają zgrzanie warstw.

Nośności żadnego wariantu nikt nie liczył ani nie mierzył.

### Molet i podgląd części (1.6)

- „Wzór powierzchni nóg”: rombowy, skośny, prążkowany, gładki albo pancerz mecha.
- „Molet na obrzeżu podstawy” i „Molet na krawędzi stopek”: pionowe rowki o podziałce i głębokości moletu nóg. Rowki są wcięte w część, więc złożony statyw dalej mieści się w swoim walcu, a części drukują się bez podpór.
- Lista części nad podglądem pokazuje wybraną część od razu. Jeśli część ma molet albo gwint, pojawia się najpierw gładka, a szczegóły dochodzą po kilku sekundach (noga heavy duty: około 12 s).

## Instalacja i aktualizacja

Przed wgraniem nowej wersji **usuń cały stary folder `Statywy`** z katalogu `Mod`, a dopiero potem skopiuj nowy. Od wersji 1.5 pliki dodatku mają przedrostek `stw_`; stare pliki o ogólnych nazwach (`podglad.py`, `produkcja.py`, `system.py`…) pozostawione w folderze mogłyby mylić się z plikami innych dodatków.

## Uchwyt telefonu z przekładnią i budowa elementów (1.7)

W oknie „Elementy systemowe”:

- **Mechanizm uchwytu → Przekładnia zębata i gumka.** Koło zębate o 12 zębach (moduł 1,25 mm) i dwie listwy sprawiają, że obie szczęki rozsuwają się jednakowo, a telefon zostaje na środku. Szczęki ściska gumka recepturka założona w rowki. Części: korpus, pokrywa, koło i dwie jednakowe szczęki z listwą; jedna śruba M5×16 (M5×20 w budowie wzmocnionej) jest osią koła i mocuje łapę. Wszystko drukuje się na płasko bez podpór.
- **Budowa.** Wzmocniona: pełny wysięgnik z grzbietem, płyta uchwytu 8 mm z żebrami na krawędziach, grubszy korpus i szczęki przekładni. Filigranowa: większe okna w wysięgniku, cieńsze płyty z okrągłymi oknami. Złącza są zawsze takie same, więc elementy różnej budowy pasują do siebie.
- **Kolory i plansze.** Trzy kolory (elementy, części ruchome, pokrętła) i „Grupowanie druku → Według koloru” dają osobną planszę i osobny plik 3MF na każdy kolor filamentu. W statywie to samo robi pole „Rozmieszczenie”.

## Zacisk stołowy (1.4)

Wysięgniki stoją teraz domyślnie na **zacisku stołowym**, który trzyma się krawędzi blatu jak imadło. Statyw (G 1/2 albo 1/4-20) zostaje jako wybór w polu „Mocowanie podstawy”.

- **Rama** w kształcie C drukuje się na boku, bez podpór. Obejmuje blat do wpisanej grubości (10–80 mm), głębokość 45–100 mm.
- **Podstawa obrotowa** staje na górnym ramieniu: śruba M6×20 od spodu ramienia i nakrętka M6 wsuwana z boku stopy.
- **Śruba dociskowa** do wyboru, przy tej samej ramie. Wymienia się tylko kostkę w dolnym ramieniu:

| Śruba | Co drukujesz | Co kupujesz |
|---|---|---|
| Drukowana trapezowa 16×4 | śrubę z główką, kostkę z gwintem, stopkę | nic |
| Drukowana M12×1,75 | śrubę z główką, kostkę z gwintem, stopkę | nic |
| Stalowa M8 | pokrętło na łeb, kostkę z gniazdem nakrętki, stopkę | śrubę M8 z łbem sześciokątnym i nakrętkę |
| Stalowa M6 | pokrętło na łeb, kostkę z gniazdem nakrętki, stopkę | śrubę M6 z łbem sześciokątnym i nakrętkę |

Gwint „trapezowy” ma skok 4 mm i zbocza 45° zamiast 15° z normy Tr, bo śruba drukuje się na stojąco i strome zbocze by wisiało. Pasuje tylko do kostki z tego dodatku, nie do gotowych nakrętek Tr16. M12 ma zwykły zarys metryczny 60°.

Luz drukowanego gwintu ustawia to samo pole „Luz gwintu” co dla G 1/2, powiększone o 0,1 mm. Długość stalowej śruby podaje opis w oknie (dla blatu 40 mm: M8×90).

Nie drukuję w całości śrub M6 i M8: zarys o skoku 1–1,25 mm jest z druku za słaby na docisk.

## Luz gwintu G 1/2 (1.3)

Każda część z gwintem G 1/2 (podstawa statywu, dno mikrofonu, stopa podstawy obrotowej, adapter starego uchwytu telefonu) ma pole **Luz gwintu**:

| Stopień | Luz promieniowy | Kiedy |
|---|---|---|
| Normalny | 0,20 mm | domyślnie; tak było we wszystkich wcześniejszych wersjach |
| Ciasny | 0,10 mm | gwint chodzi za luźno |
| Luźny | 0,30 mm | gwint wkręca się za ciężko |
| Własny | 0–0,60 mm | wartość z pola „Luz promieniowy gwintu” |

W statywie pole jest od razu na pierwszej zakładce; w mikrofonie i elementach systemowych po zaznaczeniu „Pokaż wszystkie wymiary”. Statyw zapisany wcześniej z własnym luzem innym niż 0,20 mm otwiera się ze stopniem „Własny” i tą samą wartością.

## Elementy systemowe (1.2)

Polecenie **Nowe elementy systemowe** buduje części, które łączą się jednym złączem i dają się przedłużać:

| Element | Wejście | Wyjście | Części |
|---|---|---|---|
| Podstawa obrotowa | gwint G 1/2 albo nakrętka 1/4-20 | 3 palce | stopa z czopem, głowica |
| Wysięgnik 30–220 mm | 2 palce | 3 palce | belka 15 × 15 mm |
| Uchwyt telefonu | 2 palce | – | łapa, plecy ze stałą szczęką, szczęka ruchoma |
| Kosz mikrofonu | 2 palce | – | obręcz, tuleja |

**Złącze**: palce 3 mm w rozstawie 3 mm, promień 7,5 mm, otwór 5 mm, śruba M5×25 z nakrętką i dwoma drukowanymi pokrętłami. To wymiary spotykane w popularnych uchwytach kamer sportowych. Każde złącze zgina się o 95° w obie strony.

- **Zestaw** (z uchwytem telefonu albo z koszem mikrofonu) daje wszystkie części od podstawy do końcówki z wybraną liczbą wysięgników (0–4) i pokazuje je złożone. Pojedynczy element drukujesz, gdy chcesz coś dołożyć.
- **Podstawa obrotowa**: głowica obraca się na czopie stopy i blokuje śrubą M5×20 z pokrętłem; nakrętkę wsuwa się od spodu głowicy.
- **Wysięgnik**: ścięte krawędzie i rombowe okna, druk na płasko.
- **Uchwyt telefonu**: dwie klinowe szczęki chwytają krawędzie telefonu o grubości 6–18 mm. Ruchoma szczęka jedzie po dwóch szynach i blokuje się śrubą M5×16 z pokrętłem pod płytą; zakres 12 mm w dół i 6 mm w górę od wpisanej szerokości. Ustawienie poziome albo pionowe zmienia się śrubą M5×10 pod telefonem.
- **Kosz mikrofonu**: mikrofon stoi w tulei zawieszonej na gumce okrągłej 2–2,5 mm przeplatanej przez nacięcia obręczy i tulei. Pasuje do obudów z tego dodatku (Ø46) i do każdej innej o podanej średnicy.
- Wszystkie części drukują się bez podpór w położeniu, w którym układa je polecenie **Elementy systemowe – osobne stoły i 3MF**.

Ładunek wysunięty w bok poza stopki przewróci statyw. Do długich ramion weź wariant z dużymi stopkami i sprawdź równowagę z atrapą.

Dawny uchwyt telefonu z wersji 0.8 zostaje bez zmian jako osobne polecenie.

## Stopka taktyczna (1.1)

Trzeci kształt stopki, **Taktyczna – duża**, nie musi mieścić się w złożonym walcu, więc może być dowolnie duża (do 150 mm długości). Ma kanciasty obrys ze ściętymi narożami, wcięcie z przodu dzielące czoło na dwa pazury, żebra od uszu do pazurów, ozdobne łby śrub i gumę z grubymi klockami bieżnika.

- Sam wybór kształtu podnosi wymiary co najmniej do średnicy statywu; resztę ustawiasz polami „Szerokość stopki” i „Długość stopki”.
- Stopka sięga 60% długości na zewnątrz od osi śruby, więc poszerza rozstaw podparcia.
- Po złożeniu odchyla się na zewnątrz i kładzie wzdłuż nogi, podeszwą od niej. Statyw nie jest wtedy walcem.
- Oś dolnego zawiasu leży wyżej niż w pozostałych stopkach, żeby płytka mijała pokrętła i plecy nogi.

## Obudowa mikrofonu (1.0, styl butelki 1.1)

Pole **Styl obudowy** wybiera kształt:

- **Studyjny – prosty**: rura z ażurowym koszem, opisana niżej.
- **Butelka z okrągłą głowicą** (1.1): obły korpus z dwóch skorup ze skosami 45°, szyjka i okrągła głowica z siatkami po obu stronach, w której wkładka patrzy w bok. Pięć części na wcisk: dwie skorupy łączy pierścień w środku, głowica wchodzi kołnierzem na kwadratowy czop szyjki, siatka przednia w wytoczenie głowicy. Przewód biegnie kanałem w szyjce. „Wysokość kosza” jest tu średnicą głowicy. Wszystko drukuje się bez podpór; nad gniazdem czopa jest mostek 10 mm.

To własne projekty w znanych konwencjach, nie kopie konkretnych mikrofonów.

Polecenie **Nowa obudowa mikrofonu** tworzy trzy części na gotową wkładkę (elektret 6 lub 9,7 mm, 14, 16, 25 mm albo własna średnica):

- **Korpus** – rura z dnem i otworem na przewód z tyłu. Mocowanie: gwint G 1/2 (do statywu przez metalowy nypel), nakrętka 1/4-20 albo płaskie dno.
- **Kosz** – ażurowa głowica ze szczelinami i otworami w czubku.
- **Uchwyt wkładki** – jest zarazem łącznikiem: siada na progu w korpusie, a kosz nasuwa się na niego. Bez gwintów i śrub. Domyślnie z TPU, żeby tłumił stuki od biurka.

Wkładka może patrzeć **w bok** (mikrofon stoi pionowo na statywie) albo **w górę**. Okno pokazuje najpierw sześć głównych pól; „Pokaż wszystkie wymiary” odsłania resztę. Widok „Przekrój” pokazuje wkładkę w środku.

Plastik nie ekranuje. Użyj przewodu ekranowanego, a przy przydźwięku wyklej korpus taśmą miedzianą połączoną z masą. Do kosza włóż krążek gąbki.

Druk bez podpór: korpus dnem na stole, kosz do góry dnem, uchwyt pierścieniem na stole.

## Stopki i dolny zawias (0.9)

- **Kształt stopki** – domyślny *Wycinek* daje stopkę tak szeroką jak noga. Trzy stopki po złożeniu ustawiają się w poprzek i zamykają koniec walca, tak jak nogi zamykają jego bok. *Prostokątna* to mała stopka z wersji 0.8, chowana podeszwą do środka.
- **Motylek na dole** – domyślnie oba zawiasy mają motylki i śruby M3×25. Oś dolnego zawiasu leży na tyle wysoko, że motylek obraca się nad płytką, a noga ma na niego wycięcie.
- **Uszy stopki** – 5 mm grubości, od zewnątrz związane ścianą w jedno jarzmo.
- **Pióro** – szerokość i wysokość ustawiasz sam (domyślnie 8 × 2,5 mm, podstawa 11 mm). Podeszwę wsuwasz od strony łba śruby do oporu.
- Półokrągła podeszwa działa tylko ze stopką prostokątną.
- Statyw zapisany w wersji 0.8 lub starszej po otwarciu zachowuje swoją prostokątną stopkę i dawne pióro. Nowy kształt wybierasz w oknie.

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
- Podstawa leży płytą na stole, nogi płaskimi plecami, stopki płytką (strop wpustu na pióro jest mostkiem o rozpiętości 11 mm).
- Podeszwa płaska leży bieżnikiem na stole. Półokrągła stoi na boku i potrzebuje brimu około 5 mm.
- Gwint idzie za ciężko: zwiększ „Luz promieniowy gwintu” o 0,05–0,1 mm.

## Złożenie

Na wymiary domyślne potrzeba:

| Miejsce | Śruby sześciokątne | Nakrętki | Podkładki |
|---|---|---|---|
| zawiasy górne | 3 × M3×25 | 3 × M3 zwykłe, wciśnięte w motylki | 3 × M3 |
| zawiasy dolne | 3 × M3×25 | 3 × M3 zwykłe, wciśnięte w motylki | 3 × M3 |

Łeb śruby wchodzi w gniazdo w uchu. Podeszwę wsuń z boku, od strony łba śruby, do oporu. Rozłożona noga opiera się o zderzak w podstawie, więc po zmianie rozstawu nóg wydrukuj nową podstawę.

## Zgodność

Dokumenty z wersji 0.1 i 0.2 zachowują dawny kształt. Dokument z wersji 0.3 po przeliczeniu dostaje poprawioną geometrię.

## Numer wersji

Numer ma postać X.Y lub X.Y.Z; Z oznacza poprawkę istniejącego wydania. X rośnie, gdy dochodzi coś dużego, zmienia się obsługa albo starsza wersja nie otworzy nowych plików. Y rośnie przy każdej innej zmianie.

## Licencja

MIT, pełny tekst w pliku `LICENSE`.
