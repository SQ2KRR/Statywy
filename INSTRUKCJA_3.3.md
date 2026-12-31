# Statywy 3.3 – modele mikrofonów

W panelu Statywy wybierz **Modele mikrofonów – Soyuz / Shure** albo pozycję o tej nazwie w menu Statywy.
Wybierz Soyuz 017 Tube, Soyuz 017 FET lub Shure Super 55. Dla Soyuz można wyłączyć koszyk.
Dla Shure ustaw pochylenie główki. Szczegółowy tryb dodaje fizyczną helisę gwintu oraz molet i siatkę Soyuz.
W prostym trybie gwint jest otworem z fazą, a siatka uproszczona.

Model wstawia się w aktywnym dokumencie jako jeden kontener App::Part z osobnymi bryłami.
Punkt zerowy: środek wejścia gwintu statywowego w Shure i w Soyuz z koszykiem;
w Soyuz bez koszyka – środek spodu korpusu. Przód to -Y, oś montażowa to Z.
Pola X, Y, Z przesuwają całe złożenie. Jeżeli wybrano jeden wierzchołek obiektu, dialog
proponuje jego współrzędne; sprawdź je przed zatwierdzeniem. Orientację można następnie zmienić
właściwością Placement całego kontenera. Powtórne wstawienie nie usuwa dokumentu.
Makro ModeleMikrofonow.FCMacro otwiera to samo okno po zainstalowaniu dodatku.

## Wymiary i źródła

- Soyuz 017 Tube/FET: 226 × Ø55 mm, membrana Ø34 mm, masa 0,950/0,930 kg bez koszyka.
  https://soyuzmicrophones.com/017-series
- Shure Super 55: obudowa główki 55,6 × 77,8 × 100 mm, długość nominalna 188 mm,
  gwint wewnętrzny 5/8-27, masa 0,656 kg. Rysunek w instrukcji producenta:
  https://pubs.shure.com/view/guide/Super-55/en-US.pdf
- Fotografie pomocnicze: https://www.thomannmusic.com/soyuz_017_tube.htm
  oraz https://www.bax-shop.es/microfonos-dinamicos/shure-super-55-microfono-vocal-deluxe-classic

Drobne wymiary, głębokości, promienie, układ styków, koszyk Soyuz, profile
gwintu i emblematy są przybliżeniami. Nie ma pomiaru egzemplarzy ani fabrycznych modeli CAD.
Model nie zawiera kompletnego wnętrza elektroakustycznego i nie służy do produkcji mikrofonu.
Masa jest informacją katalogową, nie obliczeniem z objętości. Koszyk nie jest zweryfikowany nośnościowo.
Nie jest automatycznie włączany do planów druku własnych projektów.
Połączenie z gwintem G 1/2 statywu wymaga odpowiedniej metalowej przejściówki.
Nie należy polegać na wydrukowanym gwincie w celu utrzymania kosztownego mikrofonu.

W Soyuz gwint adaptera 5/8-27 przyjęto jako założenie z kodu wejściowego;
producent nie podał szczegółowego rysunku mocowania w przytoczonym katalogu.
W przypadku Shure dokładny wymiar główki mierzy obwiednia geometryczna
(`optimalBoundingBox`), a nie obwiednia punktów kontrolnych krzywych B-spline.
