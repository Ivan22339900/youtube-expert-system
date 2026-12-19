# Co obejrzeć na YouTube? – system ekspertowy (CLIPS)

System ekspertowy odtwarzający schemat blokowy **„So you want to watch YouTube”**
(Karen Kavett): przez dialog z użytkownikiem poleca kanały YouTube spośród trzech
działów – *vlogger*, *someone else* i *musician* (64 pytania, 71 możliwych rekomendacji).

## Autorzy


- Ivan Shkurdziuk — nr indeksu 159789
- Jan Grzyb — nr indeksu (do uzupełnienia)

## Wersje użytych narzędzi

 `python tools/print_versions.py`


| Składnik | Wersja |
|---|---|
| Python | 3.12.10 |
| clipspy (wiązanie do CLIPS) | 1.0.6 |
| System operacyjny | Windows 11 (10.0.26300) |

## Architektura – trzy komponenty

```
 GUI (tkinter)  <-->  Dialog / KnowledgeBase (Python)  <-->  baza wiedzy CLIPS
 app/gui.py            app/dialog.py, app/knowledge_base.py    knowledge/youtube.clp

 teksty dla użytkownika: resources/texts_pl.json, resources/texts_en.json
```

* **Baza wiedzy – `knowledge/youtube.clp`.** Cała wiedza dziedzinowa: które pytanie
  wynika z której odpowiedzi, jaka odpowiedź prowadzi do jakiej rekomendacji.
  135 reguł (`ask-*` – generują pytania, `recommend-*` – budują rozwiązania).
* **Mechanizm wnioskowania – CLIPS** (przez pakiet `clipspy`). Python niczego nie
  rozstrzyga: wysyła fakty `answer`, uruchamia `run`, odczytuje fakty `question`
  i `recommendation`.
* **GUI – `app/gui.py`.** Same widgety i obsługa zdarzeń. Nie zawiera żadnych pytań,
  odpowiedzi ani nazw kanałów.
* **Zasoby tekstowe – JSON.** Treści pytań, etykiety odpowiedzi, nazwy kanałów i napisy
  interfejsu w dwóch wersjach językowych (PL/EN), przełączanych w trakcie działania.
  Klucze w JSON to te same symbole, które występują w regułach CLIPS.

### Protokół GUI ↔ CLIPS

| Kierunek | Fakt | Znaczenie |
|---|---|---|
| GUI → CLIPS | `(answer (question <id>) (value <symbol>))` | odpowiedź użytkownika; przy wyborze wielokrotnym jeden fakt na każdą wybraną odpowiedź |
| CLIPS → GUI | `(question (id ..) (section ..) (choice single/multiple) (after ..) (via ..))` | prośba o zadanie pytania; `after`/`via` to odpowiedź-kontekst, z której pytanie wynika |
| CLIPS → GUI | `(recommendation (channel ..) (section ..))` | rozwiązanie końcowe |

Cofanie i „od nowa” działają przez ponowne wnioskowanie od stanu początkowego
(`reset` + ponowne wprowadzenie historii odpowiedzi), więc stan bazy wiedzy jest zawsze
spójny z odpowiedziami widocznymi w historii.

## Jak spełnione są wymagania projektu

| Wymaganie | Realizacja |
|---|---|
| Separacja wiedzy od interfejsu | Pytania, przejścia i rekomendacje tylko w `.clp`; GUI zna jedynie symbole i teksty z JSON |
| Zasoby poza kodem | Teksty w JSON (`resources/`), z wersjami PL/EN |
| Mało faktów sterujących | Jedyne fakty „techniczne” to `question` – prośba do interfejsu o wyświetlenie pytania. Brak fazowych flag, brak `salience` |
| Kontekst w regułach dialogu | Każda reguła `ask-*` ma w warunku odpowiedź, z której pytanie wynika, oraz `(not (answer ...))` na to pytanie; kolejność pytań wynika wyłącznie z uzyskanych odpowiedzi |
| Spójność reprezentacji danych | Odpowiedzi i pytania to czytelne symbole (`collab`, `whats-that`, `heck-yes`), nie liczby; ta sama postać w CLIPS, Pythonie i JSON (sprawdza to test) |
| Decyzje tylko w warunkach reguł | Akcje reguł to wyłącznie `assert`; brak `if`, pętli i `bind` (sprawdza to test) |
| Rozwiązania końcowe nie są statyczne | Brak `deffacts` z kanałami. Każda rekomendacja jest budowana przez regułę `recommend-*` w trakcie dialogu |
| Naturalna forma odpowiedzi | Przyciski radiowe (wybór jednokrotny) i pola wyboru (wielokrotny, np. „Co chcesz oglądać?”). Brak rozwijanych list |

Pytania wielokrotnego wyboru: `content-type`, `review-topic`, `watch-someone`,
`else-watch`, `would-rather-be`. Gdy użytkownik wybierze kilka dróg, system prowadzi do
końca jedną gałąź, potem następną i na koniec pokazuje rekomendacje pogrupowane w działy.

## Instalacja i uruchomienie

Wymagany Python 3.9+ z tkinter (w standardowej instalacji dla Windows jest).

```
python -m venv .venv
.venv\Scripts\activate            (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
python main.py                    # okno
python main.py --lang en          # interfejs po angielsku
python main.py --console          # ten sam dialog w trybie tekstowym
```

## Testy

```
python -m unittest discover -s tests -t . -v
```

Testy sprawdzają m.in.: brak konstrukcji sterujących w regułach, zgodność symboli z `.clp`
z plikami JSON (obie wersje językowe), że **każda** ścieżka dialogu kończy się rekomendacją,
że każdy z 71 wyników jest osiągalny, działanie wielu gałęzi naraz, cofania i walidacji.
Wnioskowanie jest testowane na wbudowanym minimalnym interpretrze, a dodatkowo na
prawdziwym CLIPS-ie, jeśli zainstalowano `clipspy`.

## Plik wykonywalny

Na Windowsie: `build_exe.bat` (PyInstaller) tworzy `dist\YouTubeExpert.exe`.

## Struktura

```
main.py                     punkt wejścia
knowledge/youtube.clp       baza wiedzy
resources/texts_*.json      teksty PL / EN
app/                        knowledge_base.py, dialog.py, gui.py, console.py, texts.py
tests/                      testy + mini_clips.py (interpreter na potrzeby testów)
tools/print_versions.py     wersje do README
```

## Uwagi

Schemat źródłowy pochodzi z ok. 2010 r. – część kanałów może już nie istnieć lub nie być
aktywna. Przycisk „Szukaj na YouTube” otwiera wyszukiwanie po nazwie kanału.
