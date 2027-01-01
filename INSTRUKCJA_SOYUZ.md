# Obudowa mikrofonowa Soyuz — do prób

W panelu Statywów, w grupie **Mikrofony**, wybierz **Soyuz 017 – obudowa**. Ustaw mocowanie, kapsułę, płytkę i sposób łączenia, obejrzyj przekrój i widok rozstrzelony, potem naciśnij **Utwórz w dokumencie**. Model odniesienia „Soyuz 017” to osobna karta: służy do przymiarek na statywie, nie do druku.

## Montaż i zastosowanie

1. Wybierz łączenie kopuł: fizyczny gwint trapezowy FDM, 3 wkręty Ø3 w każdym
   obwodzie (otwór przelotowy Ø3,2 i pilot Ø2,5) albo wsuwany czop klejony.
   Luz jest promieniowy na stronę. Piloty wymagają dopasowania do realnych wkrętów.
   Gwint jest niestandardowy: skok 3 mm, długość 9 mm, średnica rdzenia 45,2 mm,
   średnica wierzchołków 48 mm. Nie jest zamiennikiem fabrycznej części.
2. Przedwzmacniacz: wymiary płytki 12–30 × 25–70 mm, grubość 0,8–3 mm.
   Cztery piloty M2 na regulowanym rozstawie, dwie śruby M3 mocują stopę sanek
   do dolnej kopuły. Na elementy PCB pozostaje przestrzeń w komorze;
   wysokość podzespołów trzeba zmierzyć osobno, obwiednia referencyjna pokazuje tylko laminat.
3. Kapsuła: średnica 6–36 mm, głębokość 2–12 mm. Adapter z kieszenią i oporem,
   docisk z dwoma M2; śruby nie mogą dotykać membrany. Dla małych wkładek i
   nietypowych wyprowadzeń sprawdź podparcie, tłumienie i położenie otworów.
   Adapter można wydrukować z PETG lub eksperymentalnie z TPU; przy TPU
   lepiej zastosować odpowiednie metalowe tulejki, nie gwintować miękkiego tworzywa.
4. Odkręć przednią ramkę siatki (2 M2 zamiast ciasnego zatrzasku).
   Tylna ramka jest wsuwana i klejona. Prawdziwą metalową siatkę zamontuj
   między ramką i obrzeżem od wewnątrz, dobierając jej grubość.
   Siatki, wkładka, płytka i śruby nie są drukowane.
5. Kanał przewodu prowadzi przez szyjkę i dolny rant głowicy. W sankach PCB
   są dwa mostki na opaski. Przewód wychodzi
   środkiem spodu. Spód mocują 3 osiowe M3, szyjkę i głowicę na oddzielnych czopach ustalają M2. Dobierz długość wkrętów tak, żeby nie dochodziły do kanału przewodu.
   Nie odwzorowano konkretnego gniazda XLR ani jego pinów.
6. Emblemat: nakładany lub wpuszczany, z ramką, granatowym tłem i złotymi literami.
   Kształt przybliżony z fotografii. Wpuszczana wersja ma kieszeń 1,2 mm.
   Można też zrezygnować z emblematu.

## Mocowanie na statywie

Spód ma gniazdo G 1/2 o długości 14 mm. Pasuje do przejściówki **Gwint G 1/2 – mikrofony i anteny** ze statywu albo wysięgnika; przewód Ø8 mm lub cieńszy przechodzi jej środkiem. Gdy w dokumencie stoi statyw, program sam ustawi na nim obudowę i doda przejściówkę.

1. Wsuń spód tuleją w dolną kopułę.
2. Przykręć go trzema wkrętami M3 × 12 od dołu. Łby o średnicy do 5,5 mm chowają się w spodzie.
3. Przełóż przewód przez przejściówkę i wkręć na nią mikrofon.

Gdy gwint idzie za ciężko albo za luźno, zmień **Luz gwintu** i wydrukuj jeszcze raz tylko spód. Zamiast gwintu możesz wybrać **Bez – otwór na przewód**: spód ma wtedy otwór Ø5–18 mm na kabel albo adapter złącza.

## Druk

Naciśnij **Druk 3MF**. Części dzielą się na stoły według materiału i koloru, a emblemat trafia do osobnego pliku jako jeden obiekt o trzech kolorach. Kolory czytają Bambu Studio i OrcaSlicer. Nie mieszaj w emblemacie tworzyw, których warstwy nie łączą się ze sobą. Kapsuła może wymagać dodatkowego elastycznego podparcia.

## Ograniczenia

To projekt do prób mechanicznych, nie gotowy mikrofon studyjny. Nazwa i znak Soyuz należą do ich właściciela;
projekt jest hobbystyczny i nie jest z nim związany. Wytrzymałości gwintu G 1/2 nie mierzono. Nie potwierdzono
akustyki, ekranowania, bezpieczeństwa elektrycznego, nośności, tolerancji wydruku
ani zgodności z częściami fabrycznymi. Nie projektowano obwodu lampowego ani wysokiego
napięcia. Niedrukowane metalowe siatki i odpowiednie ekranowanie są potrzebne.
Kopuły i głowica wymagają oceny podpór; przy gwincie zalecana próbka pasowania przed drukiem.
Nie używaj drukowanego koszyka do zawieszania kosztownego sprzętu nad osobami.

## Poprawki w drzewie

Każdej części możesz zmienić właściwości `MaterialDruku` i `KolorDruku`. Polecenie **Pliki do druku (3MF)** przy zaznaczonej obudowie bierze te wartości z dokumentu; przycisk w panelu bierze nastawy z panelu.
