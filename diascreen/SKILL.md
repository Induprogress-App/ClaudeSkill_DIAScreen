---
name: diascreen
description: Odczyt i edycja projektów HMI Delta DIAScreen (.dpa) bez GUI – nowy projekt z szablonu, lista ekranów i elementów, dodawanie ekranów i elementów (przyciski, teksty, wyświetlacze, pola wprowadzania…), zmiana parametrów, wyszukiwanie adresów i tekstów, słownik parametrów, tagi wewnętrzne i DIA (PLC), programy Lua. Używaj zawsze, gdy rozmowa dotyczy projektu DIAScreen, pliku .dpa, panelu HMI Delta (np. seria AX-8, DOP) albo elementów ekranów HMI.
---

# Projekty DIAScreen (.dpa)

Uruchamiaj: `python "<katalog skilla>/dpa_tool.py" POLECENIE ...` (gdy `python` nie działa: `py -3`).
**Wszystko rób poleceniami – nie czytaj plików ekranów ani plików skilla** (ekran ma tysiące linii; słownik
parametrów i rodzajów jest dostępny przez `types` i `params`).

## Polecenia
| Polecenie | Wynik |
|---|---|
| `files [FOLDER]` | pliki `.dpa` (data, rozmiar, czy jest folder po `decode` i czy ma zmiany) |
| `new NOWY.dpa [--name=N] [--template=T]` | nowy pusty projekt + folder `NOWY/`; szablony: `AX8_1024x768.dpa` (domyślny), `DOP-107EG_800x600.dpa`, `DOP-110IS_1024x600.dpa` |
| `decode PROJEKT.dpa` | folder `PROJEKT/` obok pliku (nadpisuje go!) |
| `info KAT` | panel (model z instalacji DIAScreen), rozdzielczość, łącza i adresy IP, języki, programy Lua |
| `lua-api [TEKST] [--full]` | funkcje Lua DIAScreen (bez argumentu: grupy; np. `lua-api mem.inter`, `lua-api screen.Open`) |
| `diff STARY NOWY [--out=ROZNICE.dpa] [--all]` | porównanie projektów (`.dpa` albo KAT): zmiany ustawień, Lua, ekranów; elementy `+` dodane, `~` zmienione (klucz: stara -> nowa), `-` usunięte. `--out` = kopia NOWEGO tylko z elementami `+`/`~` (tylko ekrany ze zmianami + ich ekrany bazowe) |
| `screens KAT` | ekrany: ID, nazwa, plik, liczba elementów, ekran bazowy |
| `list KAT EKRAN [--xy]` | linia na element: nr, rodzaj, adresy (R/W/Trg/Vis/Lock/Scr), teksty |
| `show KAT EKRAN EL [--all]` | parametry elementu bez wartości pustych, stany jako różnice |
| `find KAT TEKST` | gdzie występuje adres/tekst (wszystkie ekrany) |
| `pictures KAT` | obrazy projektu: offset, rozmiar, liczba użyć, bank/nazwa |
| `picture-export KAT OFFSET WYJ.png` | obraz do PNG (do edycji poza narzędziem) |
| `picture-add KAT PLIK.png` / `picture-replace KAT OFFSET PLIK.png` | dopisanie / wymiana obrazu (wymiana przepina wszystkie stany z tym offsetem) |
| `picture-set KAT EKRAN EL PLIK.png\|--offset=N [--state=N\|all] [--bank=B] [--name=N] [--fit] [--invisible]` | obraz w stanach elementu (dopisuje brakujące pola obrazu); `--invisible` = tło niewidoczne (`Style=3`) |
| `remove KAT EKRAN EL` / `lower KAT EKRAN EL [--front]` | usunięcie elementu / zmiana warstwy (na spód albo `--front` na wierzch) |
| `types` | rodzaje elementów `T/S`, parametry wymagane i typowe opcjonalne |
| `params [TEKST] [--type=RODZAJ] [--scope=ekran\|element\|stan\|akcja]` | słownik: klucz = domyślna \| wartości \| opis |
| `add KAT EKRAN RODZAJ klucz=wart …` | nowy element (np. `"Numeric Display" read=$10 x=20 y=60`) |
| `add KAT EKRAN ZR_EKRAN:EL klucz=wart … [--from=KAT2]` | kopia istniejącego elementu |
| `set KAT EKRAN EL klucz=wart … [--state=N\|all] [--lang=N] [--states=N]` | zmiana parametrów / liczby stanów |
| `set KAT EKRAN - klucz=wart …` | zmiana nagłówka ekranu (np. `name=`, `base=`, `BgColor=`) |
| `add-screen KAT ID NAZWA [--base=ID] [--sub\|--confirm] [--size=WxH] [--pos=X,Y] [--title=T] [--from=EKRAN]` | nowy ekran; okno (podekran / ekran potwierdzenia): rozmiar, pozycja (bez `--pos` – na środku), tytuł (`--title=` pusty = bez paska) |
| `tags KAT [FILTR]` | tagi wewnętrzne (nazwa, adres, typ, komentarz; format plus/legacy) + info o tagach DIA (łącze, liczba węzłów) + ostrzeżenie NETPLC |
| `tag-add KAT NAZWA ADRES [--word] [--comment=T] [--force] [--format=plus\|legacy]` / `tag-remove KAT NAZWA` | tag wewnętrzny (`$40.0` bit, `$50` słowo, `$M400.6`); odmawia duplikatu nazwy i adresu; `tag-remove` ostrzega o użyciach w ekranach/Lua |
| `tag-import KAT PLIK.csv [--skip-existing]` | CSV `;` `Nazwa;Adres;Typ;Komentarz` (Typ: bit/słowo/puste = z adresu); wszystko albo nic |
| `diatag-gen ST_DIR WYJ.xml --project=NAZWA [--device=PLC]` | XML Symbolconfiguration ze źródeł ST: `GVL_*.st` z adresem w komentarzu (`(* M0 *)`, `(* D20000 *)`, `(* T0 *)`), DUT/ENUM z `*.st`; zmienne bez adresu pomija |
| `diatag-set KAT PLIK.xml --link=NAZWA_LACZA [--project=N]` / `diatag-remove KAT` | wstawia/zastępuje blok `[DIATag]` (jedno łącze) / usuwa tagi DIA |
| `alarms KAT` | alarmy `[Alarm]`: `ReadAlarmVar`, lista: nr, słowo.bit (względem `ReadAlarmVar`), włączony, tekst |
| `alarm-import KAT PLIK.csv [--read=ZMIENNA_DIA] [--link=ŁĄCZE] [--warn-prefix=T] [--keep]` | CSV `;` `Słowo;Bit;Tekst;Kategoria` (alarm / ostrzezenie); zastępuje definicje, nr = słowo·16 + bit + 1, reszta 1..2048 = `AlarmEnable=0`; `--read=AlmWord0` ustawia `ReadAlarmVar` jako tag DIA (`DIA_TAG@{łącze z [DIATag]}1.Default_Tag_Table.AlmWord0`); wszystko albo nic |
| `alarm-set KAT [NR TEKST] [--enable=0\|1] [--read=ZMIENNA_DIA] [--link=…] [--hold=0\|1] [--ack=ZMIENNA_BIT]` / `alarm-clear KAT` | jeden alarm albo ustawienia sekcji; usunięcie wszystkich definicji |
| `encode KAT WYJSCIE.dpa` / `verify PROJEKT.dpa` | złożenie / test bajt w bajt |

`EKRAN` = ID, nazwa albo plik; `EL` = `nPartsID` albo opis; `RODZAJ` = nazwa z `types` (spacje albo `_`)
lub `T/S`. Przeglądanie działa też na samym `.dpa`.
Skróty kluczy: `text` (tekst, wszystkie stany), `desc`, `read`, `write`, `visible`, `screen` (cel Goto Screen),
`x`, `y`, `w`, `h`; w nagłówku ekranu `name`, `base`. Inne klucze – nazwy z `params`.

## Zasady
1. **Projekt musi być zamknięty w DIAScreen**, zanim zapiszesz `.dpa`; zapisuj do **nowego pliku**
   (`encode KAT WYJSCIE.dpa`), oryginał nadpisuj tylko za zgodą. `decode` nadpisuje folder – najpierw `files`
   (pokaże „zmiany po decode”).
   Zanim nadpiszesz oryginał, sprawdź, czy użytkownik nie zapisał go w międzyczasie: `files` / `git status`, a przy zmianie
   `diff ORYGINAŁ.dpa NOWY.dpa`. Sama automatyczna synchronizacja tagów (DIAScreen przy otwarciu) zmienia tylko znacznik czasu
   i nazwy obrazów `PicBank…` – takie zmiany można nadpisać; inne – najpierw zacommituj wersję użytkownika i rozłóż ją od nowa.
2. `add RODZAJ` sam nadaje `nPartsID`, opis i łącza adresów (`…Link=1`); wzorzec bierze z elementu tego rodzaju
   w projekcie (bez jego adresów i tekstów), a gdy go brak – ze skilla. Brak wymaganych parametrów = błąd
   z listą (`--force` pomija). Wersje językowe dopasowuje do projektu.
3. Adresy: `$100` (słowo wewn.), `$100.3` (bit), zmienne sterownika w postaci używanej już w projekcie
   (sprawdź `find KAT @` albo `list`), np. `LACZE@Application.GVL.Zmienna` lub `{LACZE}0@Application.…`.
4. Multistate: `--states=N` (przy `add` i `set`) ustawia liczbę stanów, tekst stanu: `set … text="…" --state=N`.
   Typ danych `MemLen` musi pasować do adresu (0 = bit `$N.b`, 1 = Word `$N`) – `add` ustawia go sam dla
   adresów `$`; dla zmiennych sterownika sprawdź. Nowa linia w tekście: `\n` albo `\r\n` (znaki `\` + litera).
   Wygląd (sprawdzone): `Style=3` = Invisible (Multistate), `Style=32768` = przezroczysty Text,
   **obraz z przezroczystym tłem** (PNG z kanałem alfa, np. ikona/przycisk z grafiki): `Style=32771`
   (= 32768 + 3) – samo `Style=3` (`picture-set --invisible`) zostawia tło obrazu nieprzezroczyste;
   po `picture-set … --invisible` ustaw `set KAT EKRAN EL Style=32771`,
   `FgColor`/`FgFillColor` = kolor wypełnienia, `FgFillType` 1 = Solid / 6 = gradient, `FontColor`, `FontBold`,
   `Twinkles=1` = miganie, `FontAlign` = 1/2/4 (lewo/środek/prawo) + 16/32/64 (góra/środek/dół). Kolory COLORREF:
   R + G·256 + B·65536 (255 = czerwony, 65280 = zielony, 16711680 = niebieski).
   **Stan sygnalizuj JEDNYM elementem Multistate Indicator** z `ReadVar` = zmienna: stan 0/1 dla bitu (`MemLen=0`), stany 0..N-1 od wartości słowa (`MemLen=1`, np. tryb 0..4). Każdy stan ma własny obraz/kolor/tekst, ten sam prostokąt obrazu (weź mniejszy, np. rozmiar ikony). Nie nakładaj dwóch wskaźników (stała ikona + drugi z obrazem tylko w stanie 1) – obrazy mają różną wielkość i stan „pod spodem” prześwituje.
   **Podpis na kafelku, który w jakimś stanie ma jasne (białe) tło obrazu:** nie dawaj osobnego `Text` – wpisz tekst w sam Multistate (`set … text="…" FontAlign=66 --state=all`) i w stanie z jasnym tłem ustaw ciemny `FontColor` (`--state=N`), w pozostałych jasny. Inaczej biały podpis znika na białym tle.
   Jednostka obok pola wpisu: osobny `Text` `FontAlign=33`, `x` = prawa krawędź pola + 3 px, ta sama wysokość co kafelek.
5. Potwierdzenie przycisku: `ConFirmWindow` 1 = systemowe Yes/No, 2 = + ponowne logowanie, 3 = własny ekran:
   `add-screen KAT 65500 Nazwa --confirm`, na nim `Keypad Key` z `ASCIIValue0=13` (OK) / `27` (Anuluj),
   w przycisku `ConFirmWindow=3 ConfirmScreenID=65500 ConfirmScreenName=Nazwa`.
   Typ danych: `MemLen` 0 bit / 1 Word / 2 DWord / 6 QWord, `MemFmt` 1 = ze znakiem, 2 = bez znaku.
   Wygląd, dalsze ustalenia: prostokąt (`Rectangle`) ma `RoundRadius` (zaokrąglenie narożników, px) i `FillStyle`
   (0 = sama obwódka, 1 = wypełniony); pole wpisu (`Numeric Entry`) ma tło w `BgFillColor`/`BgFillStopColor0..4` –
   gdy jest zbliżone do `FontColor`, wartość jest niewidoczna, więc po zmianie kolorów sprawdź też te klucze;
   `BgColor` ekranu (`set KAT EKRAN - BgColor=`) jest rysowany pod elementami ekranów bazowych; element bez obwódki:
   kolor `BorderColor` = kolor wypełnienia albo `ShowBorder=0`.
6. Teksty ponad 256 znaków: `set text=` sam uzupełnia kopię `Base64TextLen`. Nazwy ekranów/teksty mogą mieć
   polskie znaki; zwykłe wartości (`klucz=` bez `@@u16`) – tylko ASCII.
7. Makra: pod `…MacroLen=` linie `@@m <nagłówek> <flagi> ["tekst", "op1", "op2", "op3", "op4"]`, jedna na
   polecenie (`show` pokazuje teksty, `find` przeszukuje). Zmieniając adres/wartość, popraw tekst **i** operand
   (np. `["$11 = 5", "$11", "5", "Var3", "Var4"]`); nagłówka i flag nie ruszaj, długość liczy `encode`.
   Nowe polecenie – skopiuj linię polecenia tego samego rodzaju. Kopia elementu (`add`) kopiuje też makro –
   popraw jego adresy. Ostatnia linia `@@m 00000067` musi zostać.
8. Po zmianach `encode`, potem **kompilacja** – tylko ona potwierdza poprawność. Możesz ją uruchomić sam:
   `powershell -ExecutionPolicy Bypass -File "<katalog skilla>/kompiluj.ps1" PROJEKT.dpa [WYNIK.txt]`
   (kompiluje kopię w osobnym oknie DIAScreen, okien użytkownika nie rusza; wypisuje komunikaty z ekranem
   i elementem, ostatnia linia `Compilation successful`/`failed`). Częste błędy „Element address input error”:
   bit powyżej 15 (`$N.16`), element z `PosVary=1` bez `ReadVar`, akcje Multiple Actions z `WriteVar=None`;
   „address is undefined” w trendzie: `LocalCurveAddrN` (bit włączenia krzywej); Alarm History Table wymaga
   alarmów (`[Alarm]`: `ReadAlarmVar` + `AlarmEnableNNN`); receptury rozszerzone – `ReadEnRecipeVar`;
   „Incorrect element position” – element wystaje poza ekran. W `params` „(?)” = znaczenie przypuszczalne;
   gdy użytkownik je potwierdzi, zaproponuj poprawkę słownika.
   **DIADesigner z otwartym projektem PLC:** DIAScreen przy otwarciu projektu pokazuje okno „Tag Automatic Synchronization”
   i czeka – `kompiluj.ps1` odpowiada w nim sam „No”. **`PictureCoordX/Y` poza prostokątem elementu** = DIAScreen zamyka się
   w trakcie kompilacji i nie zostawia wyniku (brak pliku, brak „Compilation …”) – sprawdź współrzędne obrazów zmienionych
   elementów (`show … | Picture`). Nie zamykaj procesów DIAScreen po nazwie – użytkownik może mieć otwarte własne okno.
9. Klawiatury własne: ekran z `IsKeypadScreen=1` (`set KAT EKRAN - IsKeypadScreen=1`), klawisze `add … "Keypad Key" ASCIIValue0=<kod>`
   (Enter 13, CLR 24, ESC 27, DEL 127); pole wartości i Min/Max (15/5, 15/6) oraz wzory gotowych klawiatur –
   `FORMAT_DPA.md` (biblioteki DIAScreen `Library\*.bin` = XOR 0xAA). Pole wpisu: `UseCustKeypad=1 KeypadScreenID=N` 🔶.
10. Obrazy: `pictures` pokazuje wpisy bloku `[Picture]` (offset = adres w bloku, którego używa `PictureOffset` elementów).
   Edycja ikony: `picture-export` → zmiana PNG → `picture-replace KAT OFFSET nowy.png` (przepina wszystkie użycia),
   nowa ikona na elemencie: `picture-set KAT EKRAN EL ikona.png --fit --state=all` (`--invisible`, gdy ma być bez tła).
   Offsety zmieniają się po zapisie projektu w DIAScreen – zawsze odczytaj je ponownie. Bank obrazów DIAScreen jest
   globalny (poza projektem); obrazy dopisane narzędziem trafiają prosto do projektu. Szczegóły i ostrzeżenie o CRLF
   w bloku: `FORMAT_DPA.md`. Przed zapisem projektu zamknij DIAScreen – zapis z otwartego okna nadpisze zmiany.
11. Tagi (szczegóły i ograniczenia: `FORMAT_DPA.md`, sekcja „Tagi”). Element używa tagu po nazwie: `read=NAZWA` (`MemLen` dobiera `add`
   wg typu tagu). Tag wewnętrzny: `tag-add KAT NAZWA $2000.0` (projekt 6.8+ → blok `[TagPlusNodes]`; starszy `[Tag]` binarny DIAScreen 1.9
   ignoruje). Tag sterownika: `diatag-gen` z `…\PLC\ST` → `diatag-set KAT plik.xml --link=Plc1`, adres elementu
   `DIA_TAG@{Plc1}1.Default_Tag_Table.<zmienna>[.pole]` (Lua: `link.ReadBit("DIA_TAG@{Plc1}1.Default_Tag_Table.InStart")`).
   Sprawdzone kompilacją: BOOL, pole struktury INT i tagi wewnętrzne – OK; nieznany tag = „Element address input error”.
   **Tylko jedno łącze DIA** na projekt (inne łącza w adresach DIA kończą się błędem). Po zmianie tagów zawsze `encode` + kompilacja.
   **Kilka łączy (sprawdzone kompilacją, DIAScreen 1.9):** tag wewnętrzny z `[TagPlusNodes]` może mieć `Addr` wskazujący PLC na **innym łączu**:
   `{Plc2}1@M0` (bit), `{Plc2}1@D1000` (słowo), `{Plc2}1@D1020` (DINT, `DataType=DINT`), bit słowa `{Plc2}1@D1000.3`.
   Nazwa łącza jest weryfikowana (`{Rpxx}…` = „Tag address error”); `{Plc2}D1000` i `D1000` bez łącza/stacji też są błędem. Element odwołuje się
   do tagu po nazwie (`read=Plc2_Zmienna`). Tak podpina się łącza poza blokiem DIA: `diatag-gen`/`diatag-set` tylko dla jednego łącza
   (np. Plc1), pozostałe PLC jako nazwane tagi `Lacze_Zmienna` z adresem z `directaddress` XML (`diatag-gen` dla ich źródeł ST) +
   `byteoffset/2` dla pól struktur. `tag-add`/`tag-import` przyjmują taki adres (typ `dint` w CSV = DINT; DINT, bit słowa `…@D1000.1` i bit słowa tagu wewnętrznego `$101.1` skompilowały się w projekcie testowym). Kompilacja nie sprawdza,
   czy adres istnieje w sterowniku ani czy łącze jest właściwe – tylko składnię i nazwę łącza.
   **Tagi ze struktur PLC (DIADesigner):** DIADesigner sam zapisuje plik symboli w `<projekt PLC>/DiaTag/<guid>.xml` – podaj go
   wprost: `diatag-set KAT <projekt PLC>/DiaTag/<guid>.xml --link=LACZE` (bez `diatag-gen`). Adres pola struktury:
   `DIA_TAG@{LACZE}1.<tabela>.<zmienna>.<pole>` (np. `DIA_TAG@{Plc}1.gTabela.Struktura.Pole`), bit słowa INT: `….<pole>.0`
   (działa jako `WriteVar` przycisku Maintained – sprawdzone kompilacją). Po każdej przebudowie zmiennych w PLC (zmiana tabel,
   przeniesienie do struktur) odśwież blok `[DIATag]` tym plikiem – stary blok daje setki „Element address input error”.
12. **NETPLC:** przy zmianie nazwy albo IP łącza (`CommNameN`, `PLCIPN`) zmień też tabelę `NETPLC` w `sram_data.db` projektu
   (kolumny `LINKName`, `IP` = adres jako liczba bez znaku, np. 192.168.1.20 = 3232235796; po jednym wierszu na łącze Ethernet).
   Niezgodna tabela = DIAScreen wisi przy kompilacji. `info` i `tags` wypisują „UWAGA NETPLC”, gdy się rozchodzą.
13. Masowe dodawanie elementów skryptem (wiele `add` + `picture-set` pod rząd): `add` bierze wzorzec z istniejącego elementu tego rodzaju, więc
   kopiuje też jego obrazy stanów i współrzędne obrazu – po `add` usuń z elementu pola `Picture*`/`PIB Name`, a `picture-set … --offset=N --fit` ustaw
   dla każdego stanu osobno (stany bez obrazu mają nie rysować nic przy `Style=32771` – zakładane, bez GUI nie sprawdzone wizualnie; kompilacja tego nie weryfikuje). Wstawiając element w środek listy licz długość elementu **po**
   ustawieniu obrazów (rośnie o ~7 linii na stan). Duży projekt (kilkaset elementów z obrazami stanów) kompiluje się ~10 min – `kompiluj.ps1` czeka do 30 min.
   **Kopia elementu z nowym położeniem** (`add KAT EKRAN ZR:EL x= y= w= h=`) **nie przesuwa obrazów stanów** – `PictureCoordX/Y`
   zostają ze źródła (obraz rysuje się w starym miejscu albo poza elementem). Po takiej kopii usuń pola obrazu (`PictureCoordX/Y`,
   `PictureWidth/Height`, `PictureOffset`, `PIB Name`, `Picture Name`) albo ustaw je `set … PictureCoordX= PictureCoordY= --state=all`.

## Restyling (`styl.py`)
`python styl.py all KAT --keep=OFF1,OFF2` = recolor (paleta granat/szary) -> round (RoundRadius) -> pictures (lampki, linie, przyciski) -> pills (zaokraglone przyciski + ikony Segoe zamiast napisow). Osobno: `recolor|round|pictures|pills KAT`, `render KAT EKRAN OUT.png` (podglad), `remove-screen KAT ID... [--force]` (odmawia, gdy ekran ma odwolania: GoTo/Base/SubScreenVar/Lua/T_ScreenType PLC).
Kompilacja w konkretnej wersji: `$env:DIASCREEN_DIR="...\DIAScreen 1.8"` przed `kompiluj.ps1` (domyslnie najnowsza). Gdy DIAScreen po komendzie kompilacji pyta "Disable Protection" (haslo), kompilacji nie da sie zrobic automatycznie - uzytkownik musi odblokowac z "Remember Me".

## Alarmy i poziomy dostępu
- Alarmy: `alarm-import` z CSV (`Słowo;Bit;Tekst;Kategoria`) + `--read=ZMIENNA_DIA`; elementy `Active Alarm List` / `Alarm History Table`
  dodaj zwykłym `add` (wzorzec ze skilla, kolory `RowColor`, `TitleBkgColor`, `ColWidth#`, `TitleTextLen#-000` ustawiaj `set`). DIAScreen czyta
  alarmy z **jednego** adresu (`ReadAlarmVar`, bity kolejnych słów); słowa innych sterowników nie wejdą na listę. Kategorii/grupy alarmu brak
  (klucz nieznany) – ostrzeżenia oznacza prefiks tekstu. Szczegóły: `FORMAT_DPA.md`, sekcja „Alarmy”.
- Poziom bezpieczeństwa elementu = klucz `Level` (0 = bez logowania, 1–9 = wymagany poziom konta; wzorzec: element `Level=5` + konta `LevelNum` 5/6).
  Konta są w `sram_data.db` (tabela `PASSWORD_AES`, hasła zaszyfrowane – nie edytuj); nowe konta zakładaj w Lua `account.Add(nazwa, hasło, poziom)`.
  `account.Logout` nie istnieje – „wylogowanie” = `account.Login` na konto poziomu 0.

## Lua
Programy są w `KAT/lua/<nazwa>.lua` (zwykły tekst) – to jedyne pliki, które czytasz i edytujesz bezpośrednio.
Naśladuj styl istniejącego programu. Składnię funkcji (`mem.*`, `screen.*`, `sys.*`, `recipe.*`…) sprawdzaj
`lua-api` – czyta dokumentację z zainstalowanego DIAScreen; nie zgaduj funkcji, których tam nie ma.
- Lua w panelu to starsza wersja: bez operatora `//` (używaj `math.floor(a / b)`).
- **Argument adresu w `link.*` musi być literałem tekstowym** (sprawdzone kompilacją 1.9: zmienna, pole tabeli, konkatenacja = „Element address input error”).
  Tag nazwany (`"Hmi_Start"`, `"DIA_TAG@{Plc1}1.Default_Tag_Table.Mode"`) działa; pętli po liście tagów nie da się zrobić – rozwiń kod albo użyj closure z literałem.
  Parametr wartości (`link.Write("Tag", zmienna)`) może być zmienną.
- Funkcje `recipe.GetCurEnRcpGIndex()` / `GetCurEnRcpNoIndex()` zwracają **dwie wartości** (`ret, idx`):
  pisz `local _, g = recipe.GetCurEnRcpGIndex()`.
- Zapis do receptury z Lua: `recipe.ChangeEnRcpGIndex(g)` i `ChangeEnRcpNoIndex(n)` wybierają grupę i wiersz,
  potem `SetEnRcpWord(idx, v)` i `SetEnRcpAscii(idx, tekst, dł)` (idx = słowo w wierszu 🔶). Na koniec przywróć poprzedni wybór.
- Krótkie przyciski Momentary czytaj w pętli co ≤100 ms i zeruj bit po obsłużeniu.
- Sprawdzenie połączenia z urządzeniem bez czytania tagów: `local s = tcp.Open(ip, port)` (gniazdo > 0 = połączono; -1/-101/-145 = błąd),
  `tcp.GetStatus(s)` (1 = otwarte), zawsze `tcp.Close(s)` – panel ma najwyżej 8 gniazd. Funkcji ping nie ma. Przy wyłączonym
  urządzeniu `tcp.Open` może blokować skrypt (czas nie sprawdzony) – sprawdzaj jedno urządzenie na wywołanie, stan zmieniaj po kilku
  nieudanych próbach z rzędu. Port urządzenia sprawdź (np. 502 dla Modbus TCP).

## Ustalenia praktyczne (zmiana wyglądu, obrazy, teksty)
- **Logowanie natywne (sprawdzone w symulacji 1.9):** zamiast pola hasła i `account.Login` w Lua – elementom (np. kafelkom kont) daj `Level=N`
  i w `project.txt` ustaw `LevelPrompt=1`; dotknięcie elementu bez uprawnień otwiera systemowe okno Login (konto + hasło). Poziom w Lua: `sys.GetInterParam("ACCOUNT_LEVEL")`.
- **Typ danych przy zmianie zmiennej:** po `set … read=` z bitu na słowo (np. INT trybu) ustaw `MemLen=1 MemFmt=1` – `set` nie zmienia go sam,
  zły typ = „Element address input error”.
- **Obraz w przycisku (rodzaje 1/x, np. Goto Screen, Set Constant):** DIAScreen rozciąga obraz na cały element i ignoruje `PictureCoord*`.
  Gdy ikona ma być mała, prostokąt elementu = prostokąt ikony (podpis osobno).
- **Multistate Button bez szarego 3D:** `Style=3` + `FgColor`/`BgColor` (wszystkie stany) = kolor kafelka; tekst/kolor per stan `--state=N`.
- **Wersja DIAScreen:** projekty zapisane w 1.9 nie otwierają się w 1.8 – kompilacja/symulacja przez `$env:DIASCREEN_DIR` lub `-DiaScreenExe` z 1.9.
- **Symulacja offline (sprawdzanie wyglądu):** kopia projektu z `Level=0` i `VisibleVar=Hmi_UserLevelGe*`→`None` (tylko kopia!), potem
  `Invoke-DiaScreenTest.ps1` (repo DIAScreen-CI-CD) – kompiluje, uruchamia emulator, klika i robi zrzuty ekranów; porównaj z mockupem.
  Stany aktywne (zmienne = 0) i logowanie hasłem offline nie są widoczne – sprawdzić na panelu.
- **Widoczność (sprawdzone w symulacji 1.9):** klucz działa jak „Invisible” – `VisibleCondition` = stan bitu `VisibleVar`, przy którym element jest **NIEWIDOCZNY**.
  `VisibleCondition=0` (False) = ukryty, gdy bit OFF → widoczny, gdy bit ON (np. `VisibleVar=Hmi_UserLevelGe2` = widoczny tylko dla Serwis+).
  `VisibleCondition=1` (True) = ukryty, gdy bit ON → widoczny, gdy OFF. Ukrywając kafelek ukryj też wszystkie elementy w jego prostokącie (ikony, podpisy, jednostki).
- **Kolejność kluczy:** nie wstawiaj kluczy w dowolne miejsce elementu ani stanu – zły układ = DIAScreen nie otwiera
  projektu. Zmieniaj istniejące klucze; brakujące pola obrazu dopisuj tuż po `UsePictureCoord=` (tak robi `picture-set`).
- **Puste teksty:** `@@u16 wTextLen0=""`; pusta wartość (`@@u16 KLUCZ=`) też oznacza pusty tekst.
- **PowerShell a argumenty z `{…}`:** wywołanie `python dpa_tool.py … "write=DIA_TAG@{LACZE}1.…"` z PowerShell potrafi się wysypać
  („Oczekiwano KLUCZ=WARTOSC: -encodedCommand”) – polecenia z adresami DIA uruchamiaj z bash (Git Bash) w pojedynczych cudzysłowach.
- **Miejsca po przecinku (Numeric Display/Entry):** `DotNum` = liczba cyfr po przecinku, `IntNum` = przed; `MinValue`/`MaxValue`
  w jednostkach wyświetlanych (np. `DotNum=1 MaxValue=800.0`). Skalowanie wartości to osobno `GainValue`/`OffsetValue` –
  przy `GainValue=1.0` i `DotNum=1` wartość 1800 w sterowniku ma się pokazać jako 180.0 🔶 (nie sprawdzone na panelu).
- **Nowa linia w tekście** przy edycji skryptem/regexem: zapisuj dosłownie `\r\n` (znaki `\` + litera) –
  prawdziwy znak CR/LF w linii psuje plik ekranu.
- **Napis pod rysunkiem:** `FontAlign=66` (dół, środek) + `\r\n` na końcu tekstu podnosi napis nad dolną krawędź;
  obraz w górnej części przycisku.
- **Obraz a element:** `set … x= y= w= h=` przesuwa też obraz w stanach (obraz na całym elemencie dostaje nowy
  prostokąt, mniejszy przesuwa się razem z elementem). Przy edycji plików ręcznie pilnuj `PictureCoordX/Y`,
  `PictureWidth/Height` – inaczej obraz zostaje w starym miejscu (także poza ekranem). Obraz większy niż element =
  ostrzeżenie kompilacji: rozmiar PNG ≤ rozmiar elementu.
- **Nazwy obrazów po zapisie w DIAScreen:** DIAScreen nadaje obrazom nowe nazwy (`PicBank01/…`) i zmienia offsety.
  Własnych grafik nie szukaj po nazwie – porównuj zawartość (np. skrót danych wpisu w bloku `[Picture]`).

## Ograniczenia
Sprawdzone na panelach AX-8 (`Version` 6.6.0–6.6.2). Inna wersja/panel: najpierw `verify`, potem otwarcie
w DIAScreen. Szczegóły formatu (tylko przy rozwoju narzędzia): `FORMAT_DPA.md`, `README.md`.

ALARMY: obsługiwane (`alarms`, `alarm-import`, `alarm-set`, `alarm-clear`; `ReadAlarmVar` jako tag DIA; sprawdzone kompilacją DIAScreen 1.9 na projekcie testowym: 41 definicji, Active Alarm List + Alarm History Table; jeden adres alarmów na projekt, kategorie tylko jako prefiks tekstu).
