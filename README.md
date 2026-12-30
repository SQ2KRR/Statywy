<!-- Ten plik tworzy SQ2KRR/standard/zbuduj.py. Zmieniaj dane w SQ2KRR/standard/projekty/Statywy.json. -->
<p align="center"><img src="grafiki/naglowek.webp" width="100%" alt="Statywy"></p>

# Statywy 0.8.0

**Polski** · [English](README.en.md) · [Русский](README.ru.md)

**Składany statyw do anteny GNSS i uchwyty do telefonu, do druku 3D.**

Nogi statywu domykają się w walec, a części drukują się płasko. Mocowanie anteny ma gwint G 1/2. Statyw nosi nazwę Mini QFH.

| Wersja | Stan | Wymagania | Licencja |
|:---:|:---:|:---:|:---:|
| 0.8.0 | do prób | FreeCAD 1.0+ | [MIT](LICENSE) |

### [⬇ Pobierz wersję 0.8.0](https://github.com/SQ2KRR/Statywy/archive/refs/heads/main.zip)

<table>
<tr>
<td width="33%" align="center"><img src="grafiki/statyw_rozlozony.webp" alt="Statyw rozłożony, wersja 0.4"><br><sub>Statyw rozłożony, wersja 0.4</sub></td>
<td width="33%" align="center"><img src="grafiki/statyw_zlozony.webp" alt="Statyw złożony, wersja 0.4"><br><sub>Statyw złożony, wersja 0.4</sub></td>
<td width="33%" align="center"><img src="grafiki/statyw_czesci.webp" alt="Części, wersja 0.4"><br><sub>Części, wersja 0.4</sub></td>
</tr>
</table>

## Możliwości

- Podgląd na żywo oraz cofanie i ponawianie zmian
- Cztery przekroje nóg, regulowane zwężenie i cztery warianty budowy
- Uchwyt na telefon z czterema rodzajami zacisku
- Dobór materiałów i kolorów: PETG, PLA, TPU
- Osobne pliki 3MF dla każdego stołu i analiza nawisów

## Instalacja

1. Pobierz ZIP, rozpakuj go i zmień nazwę folderu `Statywy-main` na `Statywy`.
2. Usuń stary folder `Statywy` z katalogu `Mod` i wstaw tam nowy. Katalog danych pokaże `App.getUserAppDataDir()` w konsoli Pythona FreeCAD.
3. Uruchom FreeCAD ponownie i wybierz środowisko **Statywy**.

## Pierwsze kroki

1. Wybierz **Nowy statyw**. Zostaw wymiary domyślne, jeśli budujesz pierwszy egzemplarz.
2. Naciśnij **Przygotuj osobne stoły i 3MF** i wybierz grupy części. Autor wydrukował cały statyw z PLA.
3. Przygotuj śruby: 3 × M3×25 na górę i 3 × M3×20 na dół, a do nich nakrętki i podkładki M3.
4. Wciśnij nakrętki w motylki, skręć nogi z podstawą i wsuń podeszwy z boku, do oporu.

## Zanim użyjesz

- Autor wydrukował statyw 0.8 z PLA: gwint G 1/2 i śruby M3 pasują, a nogi składają się poprawnie. Nośności i trwałości nie sprawdzono.
- Uchwytu telefonu jeszcze nie wydrukowano. Najpierw wypróbuj go z atrapą telefonu nad miękkim podłożem. Nie używaj go na pojazdach ani nad ludźmi.
- Testy silnika wykonano w FreeCAD 1.0. Pełnego okna w FreeCAD 1.1 nie sprawdzono.

## Dokumentacja

- [Co sprawdzono](STAN_PROJEKTU.md)
- [Historia zmian](CHANGELOG.md)
- [Szczegółowy opis](dokumentacja/OPIS_SZCZEGOLOWY.md)
- [Zgłoś błąd](https://github.com/SQ2KRR/Statywy/issues)

## Licencja

Kod i dokumentacja projektu: [MIT](LICENSE). Biblioteki i materiały innych autorów zachowują własne licencje.

---

<p align="center"><a href="https://github.com/SQ2KRR">Wszystkie projekty</a> · <a href="https://github.com/SQ2KRR/SQ2KRR/blob/main/KONSTYTUCJA.md">Zasady projektów</a></p>
