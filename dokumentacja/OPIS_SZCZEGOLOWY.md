> Szczegółowy opis. Najnowszą wersję do pobrania i ten opis z obrazkami znajdziesz na [stronie projektu](https://github.com/SQ2KRR/Statywy).

# Statywy 4.0 – opis szczegółowy

Dodatek do FreeCAD, który projektuje statywy, wysięgniki, uchwyty telefonu i obudowy mikrofonów do druku 3D. Wszystkie obrazki poza zrzutami okien to modele CAD narysowane przez sam dodatek.

- [Panel](#panel)
- [Statyw składany w walec](#statyw-składany-w-walec)
- [Statyw smukły na śrubach M6 i M8](#statyw-smukły-na-śrubach-m6-i-m8)
- [Kolory i pliki do druku](#kolory-i-pliki-do-druku)
- [Wysięgniki, zacisk i przeguby](#wysięgniki-zacisk-i-przeguby)
- [Przejściówki do gwintów](#przejściówki-do-gwintów)
- [Uchwyty telefonu](#uchwyty-telefonu)
- [Mikrofony](#mikrofony)
- [Rysunek złożeniowy](#rysunek-złożeniowy)
- [Luz gwintu](#luz-gwintu)
- [Stare projekty](#stare-projekty)
- [Zanim coś obciążysz](#zanim-coś-obciążysz)

## Panel

Cała praca odbywa się w jednym panelu po prawej stronie. Otwiera się sam po wybraniu środowiska **Statywy**; zamknięty otworzysz ikoną **Panel Statywów**.

![Panel w FreeCAD 26.3: galeria, statyw Mech M6 i zestaw z uchwytem telefonu](../grafiki/panel-4.0.webp)

1. **Co projektujesz.** Galeria ma 26 projektów w pięciu grupach: statywy składane, statywy smukłe, mikrofony, uchwyty telefonu i pojedyncze elementy. Przyciski nad obrazkami przewijają do grupy, a pole szukania zostawia pasujące projekty. Te same projekty są w menu **Statywy › Nowy**.
2. **Wymiary, wygląd i kolory.** U góry jest podgląd: przeciągnij, żeby go obrócić, kółkiem przybliż, prawym przyciskiem przesuń; dwukrotne kliknięcie pokazuje znowu całość. Z listy nad nim wybierzesz widok całości albo jedną część. Całość rysuje się bez moletu i gwintów, żeby zmiany było widać od razu; zaznacz **Dokładnie**, żeby je zobaczyć. Pojedyncza część dostaje je sama po chwili.
3. **Utwórz w dokumencie** wstawia projekt do FreeCAD. Zaznaczony w drzewie projekt otwiera się w panelu do edycji, a przycisk nazywa się wtedy **Zapisz zmiany**.

- **Prosty / Zaawansowany:** prosty pokazuje najważniejsze wymiary, wygląd i kolory; zaawansowany wszystko. Przełączenie niczego nie zmienia w projekcie.
- **Szukanie** przy otwartym projekcie: wpisz część nazwy, np. „bieżnik”, i naciśnij Enter. Panel otworzy sekcję z tą opcją i obrysuje jej pole.
- **Nagłówek:** „?” włącza i wyłącza podpowiedzi, „◐” zmienia wygląd (jak FreeCAD, jasny, ciemny, wysoki kontrast), flaga zmienia język (polski, angielski, rosyjski), „☰” otwiera menu.
- Kółko myszy przewija panel i nie zmienia liczb, dopóki pole nie ma kursora.
- Wymiar, którego nie da się wykonać, program przesuwa na najbliższy poprawny i pisze, co zmienił.

## Statyw składany w walec

Trzy nogi domykają się w walec, a stopki zamykają jego koniec. U góry jest przelotowe gniazdo G 1/2, przez które przejdzie przewód anteny.

![Dwanaście statywów: osiem składanych i cztery smukłe](../grafiki/statywy-4.0.webp)

| Odmiana | Wysokość | Rozstaw stopek | Po złożeniu | Śruby | Czym się różni |
|---|---|---|---|---|---|
| Mini | 50 mm | Ø94 mm | Ø52 × 67 mm | 6 × M3×25 | molet, motylki |
| Standardowy Ø80 | 83 mm | Ø198 mm | Ø80 × 121 mm | 6 × M4×35 | gładkie panele, dwa kręgi na podstawie |
| Heavy duty | 83 mm | Ø198 mm | Ø80 × 121 mm | 6 × M4×35 | molet na wszystkich częściach |
| Mech | 76 mm | Ø155 mm | Ø65 × 103 mm | 6 × M4×30 | pancerz z płyt i nitów |
| Mech – kratownica | 83 mm | Ø198 mm | Ø80 × 121 mm | 6 × M4×35 | kieszenie kratownicy, szprychy na podstawie |
| Wojskowy | 73 mm | Ø139 mm | Ø67 × 96 mm | 6 × M4×30 | krótki, gruby molet, podeszwy z kolcami |
| Taktyczny | 80 mm | Ø163 mm | Ø123 × 108 mm | 6 × M4×30 | stopki 74 × 58 mm |
| Super heavy duty Ø80 | 94 mm | Ø224 mm | Ø155 × 140 mm | 6 × M4×35 | stopki 96 × 72 mm z kieszeniami |

Do każdej śruby potrzebujesz nakrętki i podkładki. Odmiana ustawia komplet wymiarów, a każde pole możesz potem zmienić osobno.

### Nogi

- **Powierzchnia:** molet rombowy, skośny albo prążkowany, gładka, pancerz mecha, gładki panel w ramce albo kratownica z trójkątnymi kieszeniami. Kieszenie są płytkie i nie przechodzą na wylot.
- **Przekrój:** klasyczny wycinek walca albo owalny, trójkątny i prostokątny z zaokrągleniami. Tylko klasyczny domyka walec; molet, płyty i wstawki działają też tylko na nim.
- **Przebieg:** prosty albo zwężany ku stopce.
- **Budowa:** pełna, heavy duty (pełny trzon poszerzony w granicach obwiedni), żebrowana albo lekka. Klasyczny wycinek już wypełnia obwiednię, więc heavy duty go nie zmienia.

### Podstawa i stopki

- **Wierzch podstawy:** gładki, kręgi albo szprychy.
- **Konstrukcja wzmocniona** dodaje wsporniki u nasady uszu podstawy. Ucho drukuje się warstwami w poprzek i tam pęka najczęściej.
- **Wycinek** to stopka tak szeroka jak noga; po złożeniu zamyka koniec walca. **Prostokątna** jest mała i chowa się do środka. **Taktyczna** może mieć do 150 mm długości; po złożeniu odchyla się na zewnątrz nóg.
- **Kieszenie w stopkach** odchudzają dużą stopkę taktyczną, a żebra dalej niosą ciężar.

### Podeszwy

Podeszwa z TPU wsuwa się z boku na pióro stopki, aż do oporu. Bieżnik jest wcięty w gumę najwyżej na 40 % jej grubości, więc wysokość statywu się nie zmienia.

![Jedenaście bieżników podeszwy](../grafiki/biezniki-4.0.webp)

| Bieżnik | Na co |
|---|---|
| Gładki | gładki stół |
| Przyssawki | szkło, lakierowany blat, płytki; działają tylko na czystej powierzchni i przy dociśnięciu |
| Szczotka – kołki w okręgach | stół, podłoga, lekko nierówne podłoże |
| Maksymalny chwyt – romby | wszystko po trochu |
| Rowki poprzeczne, wypustki, jodełka | stół, podłoga, beton |
| Kostka terenowa, kolce | trawa, ziemia |
| Agresywny – głęboka jodełka | trawa, mokra ziemia |
| Agresywny – klocki | żwir, luźna ziemia |

Siły żadnego bieżnika nikt nie mierzył.

### Zawiasy i pokrętła

Do wyboru jest motylek tradycyjny, pokrętło z dwoma, trzema albo pięcioma ramionami, moletowane, żebrowane oraz zwykła i samohamowna nakrętka, osobno dla górnych i dolnych zawiasów. Nakrętkę wciska się w pokrętło. Grubsze dno pokrętła zabiera długość śruby; gdy śruba jest za krótka, program zmniejsza grubość i pisze o tym.

## Statyw smukły na śrubach M6 i M8

Wyższy i węższy od składanego w walec. Głowica ma trzy zawiasy na grubych śrubach, a nogi składają się wzdłuż jej osi.

| Odmiana | Wysokość | Rozstaw stopek | Po złożeniu | Zawiasy | Stopki | Góra |
|---|---|---|---|---|---|---|
| Standardowy | 120 mm | Ø193 mm | Ø89 × 147 mm | 3 × M6×35, zderzak | gumowe końcówki | śruba 1/4"-20 × 3/4" |
| Mech | 143 mm | Ø203 mm | Ø97 × 168 mm | 3 × M6×40, zęby co 6° | obrotowe płyty, 3 × M5×30 | śruba 1/4"-20 × 3/4" |
| Taktyczny | 106 mm | Ø186 mm | Ø84 × 134 mm | 3 × M6×35, zderzak | gumowe końcówki z kolcami | śruba 1/4"-20 × 3/4" |
| Super heavy duty | 157 mm | Ø247 mm | Ø125 × 192 mm | 3 × M8×40, zderzak | obrotowe płyty, 3 × M5×35 | śruba 3/8"-16 × 1" |

- **Nogi:** pełne, z moletowanymi wkładkami po obu stronach, albo kratownica. Obie drukują się na boku, warstwami wzdłuż nogi.
- **Blokada zawiasu – zderzak:** rozłożona noga opiera się piętą o głowicę, zawsze pod tym samym kątem. Śrubę dokręcasz tylko tyle, żeby noga się nie chwiała.
- **Blokada zawiasu – zęby:** drukowane wkładki trzymają nogę w kącie, który wybierzesz. Żeby go zmienić, poluzuj zawias o trzy obroty, przestaw nogę i dokręć.
- **Dokręcanie:** pokrętło moletowane albo ramienne z wciśniętą nakrętką, albo nakrętka samohamowna z podkładką.
- **Stopki:** gumowa końcówka wciskana na nogę, taka sama z kolcami albo płyta na śrubie M5, która sama układa się do podłoża. Gumowy spód płyty trzyma się grzybkami przeciśniętymi przez otwory.
- **Mocowanie sprzętu:** gniazdo G 1/2 albo śruba 1/4 lub 3/8 cala. Śrubę włóż od spodu w kanał głowicy i mocno dokręć na niej tarczę z wciśniętą nakrętką, a potem nakręć sprzęt, aż oprze się o tarczę. Nad tarczę wystaje 5 albo 9 mm gwintu. Kup śrubę o podanej długości: dłuższa może wybić dno gniazda w aparacie.

## Kolory i pliki do druku

Każda część ma jeden kolor, więc żaden wydruk nie wymaga zmiany filamentu w trakcie. Kolor zależy od roli części:

| Rola | Przykłady |
|---|---|
| korpus | podstawa, głowica, stopki, rama zacisku, korpus mikrofonu |
| części ruchome | nogi, wysięgniki, szczęki, kosz i siatka mikrofonu |
| pokrętła i pierścienie | motylki, pokrętła, pierścień podstawy |
| wstawki | wkładki w nogach, wstawki ramion, tło tabliczki |
| guma | podeszwy, końcówki, nakładki szczęk |

**Zestaw kolorów** ustawia wszystkie role naraz; jest dziewięć zestawów, a każdy kolor zmienisz też osobno (21 kolorów). Wstawki i pierścienie wkleja się kroplą kleju w gotowe gniazda. Dopóki trzymają się na wcisk, można je wymienić.

Przycisk **Pliki do druku (3MF)** otwiera okno z listą plików i podglądem stołu:

![Okno plików do druku: części podzielone według kolorów](../grafiki/eksport-4.0.webp)

| Podział | Kiedy |
|---|---|
| Osobny plik na każdy kolor | dowolna drukarka; drukujesz pliki po kolei |
| Jeden plik ze wszystkimi kolorami | drukarka z podajnikiem, np. AMS; po jednym pliku na materiał |
| Według koloru, bez podziału na materiały | różne materiały w tym samym kolorze trafiają razem |
| Wszystkie części razem | do obejrzenia całości |

- W pliku 3MF każda część to osobny obiekt ze swoim kolorem i nazwą filamentu. Kolory zapisane są w standardowym rozszerzeniu 3MF, które czytają Bambu Studio (od 2.5) i OrcaSlicer, więc slicer powinien sam zaproponować filamenty. Kolejność kolorów jest we wszystkich plikach ta sama.
- Plik zawiera tylko geometrię i kolory, bez profilu drukarki i filamentu. Materiał sprawdź w slicerze.
- Odznaczone części nie trafią do plików. Możesz też zapisać osobny STL albo 3MF na każdą część i otworzyć stoły jako dokumenty FreeCAD.
- Gdy części nie mieszczą się na jednym stole, powstają kolejne pliki z tej samej grupy. Wymiary stołu ustawisz w sekcji „Druk i materiały”.

### Mniej podpór (statyw składany)

W trybie zaawansowanym pole **Priorytet konstrukcji** zmienia dachy otworów i kieszeni: klasyczna (bez zmian), ograniczone podpory albo bez podpór (cel). Każdą kategorię części można ustawić osobno. Program ocenia wtedy nawisy i potrafi zaznaczyć je na czerwono, a wyniki zapisuje do `Nawisy-4.0.csv`. Ocena jest uproszczona, dlatego sprawdź mosty i podpory w slicerze.

### Co decyduje o wytrzymałości wydruku

- 4–6 obrysów zamiast 2, wypełnienie 40 % lub więcej.
- PETG albo ASA zamiast PLA: PLA pęka krucho, PETG najpierw się ugina.
- Części ułożone tak, jak daje je eksport: nogi i ramiona leżą, więc warstwy biegną wzdłuż nich.
- Wyższa temperatura dyszy i słabszy nawiew poprawiają zgrzanie warstw.

## Wysięgniki, zacisk i przeguby

Elementy łączą się jednakowymi przegubami. Zestaw daje wszystkie części od podstawy do końcówki i pokazuje je złożone; pojedynczy element drukujesz, gdy chcesz coś dołożyć.

![Obudowy mikrofonów, zestawy na wysięgniku, uchwyty telefonu, zacisk i przejściówka](../grafiki/elementy-4.0.webp)

| Przeguby | Co trzyma kąt | Śruba na przegub | Szerokość |
|---|---|---|---|
| Lekkie – palce | tarcie palców | M5×45, nakrętka i dwie tulejki Ø10×10 mm z otworem Ø5,3 | 15 mm |
| Mocne – zęby | zęby wkładek | M6×45 i nakrętka | 26,5 mm |
| Bardzo mocne – zęby | zęby wkładek | M8×50 i nakrętka | 32,5 mm |

- **Składanie przegubu z zębami:** wsuń pióro między widełki, ustaw kąt i włóż z obu stron wkładki zębami do środka. Przełóż śrubę, załóż pokrętła i dokręć.
- **Zmiana kąta:** odkręć pokrętło o trzy obroty, przestaw ramię i dokręć. Zęby pasują co 18°; wkładka wyjęta i obrócona w oknie daje kąty co 6°. Nie obracaj ramienia na dociśniętych zębach.
- Elementy z różnymi przegubami nie pasują do siebie. Palce M5 mają wymiary spotykane w uchwytach kamer sportowych.

**Budowa zestawu** ustawia wszystko naraz: **Lekka** i **Warsztatowa** mają przeguby M5, **Terenowa** M6, a **Mech + TPU** M8, dwa żebra, molet i okładziny TPU na blat. Pojedyncze przekroje zmienisz w trybie zaawansowanym, w sekcji „Wzmocnienia i przekroje”; zero oznacza dobór automatyczny.

### Zacisk stołowy

Rama w kształcie C obejmuje blat do 80 mm i drukuje się na boku, bez podpór. Na grzbiecie jest tabliczka na znak albo nazwę, do dziesięciu znaków.

| Śruba | Co drukujesz | Co kupujesz |
|---|---|---|
| Drukowana trapezowa 16×4 | śrubę, kostkę z gwintem, stopkę | nic |
| Drukowana M12×1,75 | śrubę, kostkę z gwintem, stopkę | nic |
| Stalowa M8 albo M6 | pokrętło na łeb, kostkę z gniazdem nakrętki, stopkę | śrubę z łbem sześciokątnym i nakrętkę |

Gwint „trapezowy” ma zbocza 45°, bo śruba drukuje się na stojąco. Pasuje tylko do kostki z tego dodatku, nie do gotowych nakrętek Tr16. Długość stalowej śruby podaje opis projektu.

**Podstawa obrotowa** staje na zacisku (śruba M6 od spodu górnego ramienia), na statywie (metalowy nypel G 1/2) albo na statywie foto (nakrętka 1/4-20). Głowica obraca się na czopie i blokuje śrubą M5×20.

## Przejściówki do gwintów

| Na górze | Do czego |
|---|---|
| gwint G 1/2 | obudowy mikrofonów, uchwyty i anteny |
| gwint 5/8"-27 | uchwyty mikrofonów |
| śruba 3/8"-16 × 1/2" | sprzęt studyjny |
| śruba 1/4"-20 × 3/8" | sprzęt foto |

Na dole jest przegub wysięgnika albo gwint G 1/2 do statywu, z kolorowym pierścieniem oporowym. Gwinty są drukowane i przechodzi przez nie przewód, a śruby stalowe wsuwa się z boku w szczelinę. Pole **Podwyższenie** podnosi sprzęt nad statyw nawet o 120 mm.

Drukowany gwint zrób warstwą 0,12–0,16 mm. Pod ciężki albo drogi mikrofon weź przejściówkę metalową: wytrzymałości drukowanego gwintu nikt nie mierzył.

## Uchwyty telefonu

- **Z przekładnią zębatą:** koło o 12 zębach i dwie listwy rozsuwają obie szczęki jednakowo, a telefon zostaje na środku. Szczęki ściska gumka recepturka w rowkach; przekładnia tylko je synchronizuje. Kupujesz śrubę M5×16 (w budowie wzmocnionej M5×20) i dwa wkręty M3×8 z niskim łbem jako ograniczniki.
- **Ze śrubą:** jedna szczęka jedzie po szynach i blokuje się pokrętłem na śrubie M5×16 (w budowie wzmocnionej M5×20). Zakres to 12 mm w dół i 6 mm w górę od wpisanej szerokości.
- **Na statyw:** osobny uchwyt z suwakiem, dolnymi podporami i adapterem G 1/2, 1/4-20 albo płytką na dwie śruby M5. Zaciska go śruba M5 albo sprężyny: rozciągane, ściskana lub drukowane. Siły i trwałości sprężyn nikt nie liczył, więc dobierz je w próbie.

W kliny szczęk wkleja się drukowane nakładki z TPU. Telefon mierz razem z etui.

## Mikrofony

### Obudowy do druku

- **Obudowa studyjna:** rura z ażurowym koszem.
- **Butelka:** obły korpus z dwóch skorup, szyjka i okrągła głowica z siatkami.

To własne projekty w znanych konwencjach. Obie mieszczą gotową wkładkę 6, 9,7, 14, 16 albo 25 mm lub o własnej średnicy, a przewód wychodzi otworem nad dnem. Wkładka patrzy w bok albo, w obudowie studyjnej, także w górę. Widok **Przekrój** pokazuje ją w środku.

- Części łączą się na wcisk, bez śrub. Uchwyt wkładki jest z TPU, żeby tłumił stuki.
- Korpus, kosz, pierścień i uchwyt wkładki mają osobne kolory. Pierścień nałóż, zanim złączysz części.
- W dnie jest gwint G 1/2 na przejściówkę, gniazdo nakrętki 1/4-20 albo nic.
- Plastik nie ekranuje: użyj przewodu ekranowanego, a przy przydźwięku wyklej korpus taśmą miedzianą połączoną z masą. Do kosza włóż krążek gąbki.

**Kosz na gumkach** trzyma mikrofon o podanej średnicy w tulei zawieszonej na gumce okrągłej 2–2,5 mm. Może być pełną obręczą albo ażurową klatką.

### Modele Soyuz 017 i Shure Super 55

Służą do sprawdzenia, jak prawdziwy mikrofon stoi na statywie albo wysięgniku. Nie są projektami do druku i nie trafiają do plików 3MF.

- Wybierz kartę **Soyuz 017** albo **Shure Super 55** i naciśnij **Utwórz w dokumencie**. Mikrofon stanie na gwincie 5/8" przejściówki z dokumentu. Gdy jej brakuje, a jest statyw albo wysięgnik, program doda ją i ustawi mikrofon na niej. Możesz też najpierw zaznaczyć wierzchołek, w którym ma stanąć.
- Soyuz ma odmiany Tube i FET oraz koszyk antywibracyjny, który można wyłączyć. Z koszykiem waży około 1 kg i wisi 6 cm obok gwintu, więc ustaw go nad jedną z nóg, na statywie o rozstawie stopek co najmniej 150 mm.
- W Shure zmienisz pochylenie główki.

| Model | Wymiary z katalogu | Masa | Źródło |
|---|---|---|---|
| Soyuz 017 Tube / FET | 226 × Ø55 mm, membrana Ø34 mm | 0,950 / 0,930 kg bez koszyka | [Soyuz](https://soyuzmicrophones.com/017-series) |
| Shure Super 55 | główka 55,6 × 77,8 × 100 mm, całość 188 mm, gwint 5/8"-27 | 0,656 kg | [instrukcja Shure, PDF](https://pubs.shure.com/view/guide/Super-55/en-US.pdf) |

Drobne wymiary, promienie, koszyk i emblematy są przybliżone. Gwint 5/8"-27 w mocowaniu Soyuza to założenie, bo producent nie podaje go w katalogu. Nazwy i znaki należą do ich właścicieli; dodatek nie jest z nimi związany.

## Rysunek złożeniowy

Przycisk **Rysunek złożeniowy** działa dla każdego projektu do druku. Pokazuje złożenie, widok rozstrzelony i podzespoły w czterech rzutach. Numery odpowiadają wykazowi części: pozycje „Kupne” trzeba dokupić. Karta **Montaż** podaje kolejność składania, a **Zapisz HTML…** zapisuje wszystko do pliku, który z przeglądarki wydrukujesz do PDF.

![Okno rysunków: statyw Mech M6 rozsunięty na części](../grafiki/rysunek-4.0.webp)

## Luz gwintu

Każda część z gwintem G 1/2 ma pole **Luz gwintu**:

| Stopień | Luz promieniowy | Kiedy |
|---|---|---|
| Normalny | 0,20 mm | domyślnie; sprawdził się w dotychczasowych wydrukach |
| Ciasny | 0,10 mm | gwint chodzi za luźno |
| Luźny | 0,30 mm | gwint wkręca się za ciężko |
| Własny | 0–0,60 mm | wartość z pola „Luz promieniowy gwintu” |

Gwint drukowanej śruby zacisku ma ten sam luz powiększony o 0,1 mm.

## Stare projekty

- Projekt z wcześniejszej wersji otwiera się ze swoimi wymiarami. Nowe wykończenia, wstawki i kolory są w nim wyłączone, dopóki ich nie wybierzesz.
- Po przeliczeniu w 4.0 trochę inny kształt mają pokrętła (motylki, trójramienne i na śrubę zacisku) oraz naroża uchwytu telefonu. Otwory, gniazda nakrętek i rozstawy są te same.
- Elementy systemowe zapisane w wersjach 1.2–1.4 trzeba utworzyć od nowa.
- Przed wgraniem nowej wersji usuń cały stary folder `Statywy` z katalogu `Mod`.

## Zanim coś obciążysz

Nośności, trwałości, siły zacisku i drgań żadnego projektu nikt nie liczył ani nie mierzył. Zacznij od atrapy nad miękkim podłożem i od krótkiego ramienia. Ładunek wysunięty w bok poza stopki przewróci statyw. Nie używaj tych części na pojazdach ani nad ludźmi.
