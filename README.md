<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Statywy.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Statywy"></p>

# Statywy (Tripods and Mounts) 4.2

**Polski** · [English](README.en.md) · [Русский](README.ru.md)

**Statywy, uchwyty telefonu, wysięgniki i obudowy mikrofonów do druku 3D.**

26 projektów w jednym panelu: statywy składane w walec z gwintem G 1/2, statywy smukłe na śrubach M6 i M8, mikrofony, uchwyty telefonu, zacisk stołowy i wysięgniki. Każda część ma własny kolor, a pliki 3MF rozdzielają je na filamenty.

| Wersja | Stan | Wymagania | Licencja |
|:---:|:---:|:---:|:---:|
| 4.2 | do prób | FreeCAD 1.1+ | [MIT](LICENSE) |

### [⬇ Pobierz wersję 4.2](https://github.com/SQ2KRR/Statywy/raw/main/wydania/Statywy-4.2.zip)

<table>
<tr>
<td width="33%" align="center"><img src="grafiki/wydruk/odbiornik-antena-statyw.webp" alt="Wydrukowany statyw z anteną QFH i odbiornikiem RTK"><br><sub>Wydrukowany statyw z anteną QFH i odbiornikiem RTK</sub></td>
<td width="33%" align="center"><img src="grafiki/wydruk/nogi-statywu.webp" alt="Wydruk: nogi, motylki i gumowe podeszwy"><br><sub>Wydruk: nogi, motylki i gumowe podeszwy</sub></td>
<td width="33%" align="center"><img src="grafiki/uchwyt_przekladnia.webp" alt="Model CAD: uchwyt telefonu z przekładnią, wersja 1.7"><br><sub>Model CAD: uchwyt telefonu z przekładnią, wersja 1.7</sub></td>
</tr>
</table>

<p align="center"><img src="grafiki/statyw_arkusz_prezentacyjny.webp" width="100%" alt="Statyw do anteny — widoki konstrukcji na planszy Rysunku Technicznego"><br><sub>Statyw do anteny — widoki konstrukcji na planszy Rysunku Technicznego</sub></p>

## Możliwości

- Osiem odmian statywu składanego i cztery statywy smukłe; każdy wymiar można zmienić
- Przeguby z zębami na M6 i M8 oraz lekkie na M5: zacisk stołowy, wysięgniki, uchwyty telefonu, kosz mikrofonu
- Obudowa Soyuz 017 do druku z wymienną kapsułą i gwintem G 1/2, obudowa studyjna i modele odniesienia Soyuz 017 i Shure Super 55
- Dziewięć zestawów kolorów, podział na filamenty i stoły, pliki 3MF dla Bambu Studio i OrcaSlicer
- Rysunki złożeniowe, dokumentacja do PDF albo HTML, tryb prosty i zaawansowany, opis każdego ustawienia

## Instalacja

**Z menedżera dodatków FreeCAD.** Usuń z katalogu `Mod` kopię zainstalowaną ręcznie. W ustawieniach menedżera, w tabeli **Custom repositories**, dodaj adres `https://github.com/SQ2KRR/Statywy` i gałąź `main`. Potem znajdź dodatek na liście i zainstaluj go.

**Ręcznie z paczki:**

1. Pobierz `Statywy-4.2.zip` i rozpakuj go. W środku jest folder `Statywy`.
2. Usuń cały stary folder `Statywy` z katalogu `Mod` i wstaw tam nowy. Katalog danych pokaże `App.getUserAppDataDir()` w konsoli Pythona FreeCAD.
3. Uruchom FreeCAD ponownie i wybierz środowisko **Statywy**.

## Pierwsze kroki

1. Wybierz środowisko **Statywy**. Z prawej strony otworzy się panel; gdy go zamkniesz, otworzy go ikona **Panel Statywów**.
2. W kroku „1. Co projektujesz” kliknij obrazek, np. **Statyw mini** albo **Z przekładnią zębatą**. Na pierwszy egzemplarz zostaw wymiary bez zmian.
3. W kroku „2. Wymiary, wygląd i kolory” zmieniaj wymiary i patrz na podgląd. Przycisk **Zaawansowany** odsłania wszystkie opcje, a pole szukania znajduje każdą z nich.
4. Mikrofony leżą w grupie **Mikrofony**: modele odniesienia i obudowy do druku.
5. Naciśnij **Utwórz w dokumencie**, a potem **Druk 3MF** i wybierz grupy części.
6. Przygotuj śruby: wariant mini 6 × M3×25, heavy duty 6 × M4×35, a do nich nakrętki i podkładki. Wciśnij nakrętki w pokrętła, skręć nogi z podstawą i wsuń podeszwy z boku, do oporu.

## Zanim użyjesz

- Autor wydrukował statyw 0.8 z PLA: gwint G 1/2 pasuje i nogi składają się poprawnie, ale motylek nie mieścił się przy dolnym zawiasie, a stopki wyszły za małe. Poprawiono to w wersji 0.9. Mały statyw z poprawką też jest wydrukowany: motylki mieszczą się na dolnych zawiasach (zdjęcia w galerii wydruku). Pozostałe warianty, uchwyty, wysięgniki i obudowy mikrofonów sprawdzono tylko w programie.
- Nośności i trwałości żadnego wariantu nie liczono ani nie mierzono. Uchwyt telefonu, zacisk stołowy i wysięgniki wypróbuj najpierw z atrapą nad miękkim podłożem. Nie używaj ich na pojazdach ani nad ludźmi.
- Nowych części z wersji 4.x nikt jeszcze nie wydrukował ani nie złożył, także obudowy Soyuz: sprawdzono je tylko w programie.
- Nazwa i znak Soyuz należą do ich właściciela; projekt jest hobbystyczny i nie jest z nim związany.

## Dokumentacja

- [Obudowa Soyuz](INSTRUKCJA_SOYUZ.md)
- [Co sprawdzono](STAN_PROJEKTU.md)
- [Galeria wydruku](grafiki/wydruk/README.md)
- [Historia zmian](CHANGELOG.md)
- [Szczegółowy opis](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Zgłoś błąd](https://github.com/SQ2KRR/Statywy/issues)

## Licencja

Kod i dokumentacja projektu: [MIT](LICENSE). Biblioteki i materiały innych autorów zachowują własne licencje.

---

<p align="center"><a href="https://github.com/SQ2KRR">Wszystkie projekty</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Zasady projektów</a></p>
