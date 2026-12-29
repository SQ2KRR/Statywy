# Statywy 0.5 – Mini QFH

**Nowość 0.5:** Okno ustawień otwiera się automatycznie przy pierwszym wejściu do środowiska; jest wycentrowane i dopasowane do dostępnego ekranu. Anuluj nie tworzy statywu.

Dodatek do FreeCAD-a. Generuje składany statyw do anteny GNSS z gwintem G 1/2: moletowane nogi domykają się w walec, a części drukują się płasko.

![Podgląd statywu](Statywy_podglad-0.4.webp)

[Wydanie i pliki do druku](https://github.com/SQ2KRR/Statywy/releases/tag/v0.5)

## Instalacja

1. Usuń stary katalog `Statywy` z katalogu `Mod` FreeCAD-a.
2. Rozpakuj tam nowy katalog `Statywy` i uruchom program ponownie.
3. Wybierz środowisko **Statywy**.

## Obsługa

- **Nowy statyw** – okno z najważniejszymi wymiarami. „Pokaż wszystkie wymiary” odsłania resztę.
- **Zmień wymiary** – to samo okno dla istniejącego statywu. Wymiary można też zmieniać w panelu właściwości.
- **Zapisz 3MF do druku** – osobny plik na części sztywne i osobny na podeszwy z TPU.

Wymiar, którego nie da się wykonać, program przesuwa na najbliższy poprawny i pisze, co zmienił i dlaczego. Kolizje zgłasza w polu **Stan**.

## Druk

- Podpory wyłączone. Zwoje gwintu i krótkie mostki drukują się bez nich.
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

Numer ma postać X.Y. X rośnie, gdy dochodzi coś dużego, zmienia się obsługa albo starsza wersja nie otworzy nowych plików. Y rośnie przy każdej innej zmianie.

## Licencja

MIT, pełny tekst w pliku `LICENSE`.
