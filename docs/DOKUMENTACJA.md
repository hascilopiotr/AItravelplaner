# AI Travel Planner — dokumentacja projektu

Krótki opis architektury, metody ewaluacji i wyników. Instrukcja instalacji i
uruchomienia jest w [README](../README.md).

## 1. Cel

Aplikacja układa plan zwiedzania miasta na 1–11 dni. Użytkownik wybiera miasto, daty,
godziny, tempo, budżet i zainteresowania; model językowy (Claude) układa plan z
**prawdziwych miejsc** z OpenStreetMap, a niezależny **walidator w kodzie** sprawdza,
czy plan da się zrealizować: czy mieści się w budżecie, czy miejsca są otwarte i czy
starczy czasu na dojazd między punktami.

Główna teza projektu: samo LLM potrafi „ładnie” zaplanować dzień, ale nie gwarantuje
spełnienia twardych ograniczeń — dlatego każdy plan przechodzi deterministyczną
weryfikację, a wyniki tej weryfikacji są pokazywane użytkownikowi i mierzone w ewaluacji.

## 2. Architektura

```
             ┌──────────────┐   ┌──────────────┐   ┌──────────────┐
 nazwa miasta│ Photon       │   │ Overpass API │   │ Open-Meteo   │
 ───────────►│ (geokodowanie│──►│ (miejsca OSM)│   │ (pogoda)     │
             └──────────────┘   └──────┬───────┘   └──────┬───────┘
                                       ▼                  │
                               ┌───────────────┐          │
                               │ SQLite cache  │          │
                               │ data/places.db│          │
                               └──────┬────────┘          │
                                      ▼                   ▼
 preferencje ──► filtrowanie kandydatów ──► prompt ──► Claude (structured output, JSON)
 (UI / CLI)      planner/pipeline.py        planner/     planner/llm.py
                                            prompts.py         │
                                                               ▼
                                     naprawa place_id ──► walidator (validator/)
                                                               │
                                                               ▼
                                         Streamlit UI: mapa, oś czasu, zamiana punktu, PDF
```

### Warstwy

| Warstwa | Pliki | Odpowiedzialność |
|---|---|---|
| Dane | `data/cities.py`, `data/osm_fetcher.py`, `data/db.py`, `data/weather.py`, `data/photos.py` | Wyszukiwanie miasta (Photon, odporne na literówki), pobranie ~1–5 tys. miejsc z Overpass API (muzea, zabytki, parki, restauracje, kawiarnie, …), zapis w SQLite (cache per miasto), prognoza pogody z Open-Meteo, zdjęcia z Wikipedii. |
| Planowanie | `planner/pipeline.py`, `planner/prompts.py`, `planner/llm.py`, `planner/instructions/*.md` | Zawężenie bazy do kandydatów pasujących do zainteresowań (ranking po „bogactwie” danych: Wikipedia, godziny otwarcia, adres), oznaczenie każdego miejsca siatką obszarów 1,5 km, zbudowanie promptu, jedno wywołanie Claude dla całej podróży. |
| Walidacja | `validator/checker.py`, `validator/opening_hours.py` | Deterministyczne sprawdzenie planu (opis niżej). |
| Interfejs | `app.py`, `ui/*`, `main.py` | Aplikacja Streamlit (mapa z numerowanymi punktami, oś czasu dnia, zamiana punktu bez wywołania AI, eksport do PDF, link do trasy w Google Maps) oraz wersja terminalowa. |
| Testy | `tests/queries.py`, `tests/evaluate.py`, `tests/report.py` | Zbiór testowy 20 zapytań, uruchomienie ewaluacji, raport Markdown. |

### Kluczowe decyzje projektowe

- **Model pracuje tylko na dostarczonej liście miejsc.** Każde miejsce ma `place_id`
  z bazy; model musi je skopiować. Dzięki temu można wykryć „halucynacje” (miejsca
  spoza bazy). Gdy model przekręci ID, ale poda dokładną nazwę, `pipeline` naprawia ID.
- **Structured outputs.** Odpowiedź jest wymuszona schematem JSON
  (`TRIP_SCHEMA` w `planner/llm.py`), więc zawsze da się ją sparsować.
- **Reguły w prompcie = reguły w walidatorze.** Prompt podaje modelowi dokładnie te
  same wzory na czas przejazdu (pieszo < 1,5 km z prędkością 4,5 km/h, dalej
  komunikacja 20 km/h + 5 min oczekiwania), które potem sprawdza walidator.
- **Instrukcje planowania w Markdown** (`planner/instructions/`) — sposób planowania
  (struktura dnia, posiłki, pogoda, ostrożność wobec danych) można zmieniać bez
  zmiany kodu.
- **Pogoda wpływa na plan** — dni deszczowe/zimne dostają więcej punktów pod dachem.

### Walidator — co jest sprawdzane

Dla każdego dnia (`validator/checker.py`, `planner/pipeline.py::evaluate_trip`):

1. **Znane miejsca** — każde `place_id` musi istnieć w bazie miasta.
2. **Budżet** — suma kosztów wszystkich punktów ≤ budżet na osobę na całą podróż.
3. **Godziny otwarcia** — miejsce musi być otwarte w chwili przyjazdu (parser formatu
   OSM `opening_hours`, np. `Mo-Fr 09:00-18:00; Sa 10:00-14:00`); dodatkowo żaden punkt
   nie może zaczynać się przed startem ani kończyć po końcu dnia wybranym przez
   użytkownika.
4. **Dojazd** — odległość w linii prostej (wzór haversine) przeliczona na minuty musi
   zmieścić się w przerwie między punktami (tolerancja 15 min, bo odległość w linii
   prostej jest przybliżeniem).
5. Dla podróży wielodniowych także: brak powtórzeń miejsc między dniami i plan dla
   każdego dnia.

Naruszenia nie są ukrywane — interfejs oznacza dzień do sprawdzenia i wypisuje
konkretne problemy.

## 3. Metoda ewaluacji

- **Zbiór testowy:** 20 zapytań w `tests/queries.py` dla Katowic (1399 miejsc w bazie),
  dobranych tak, aby pokryć typowe i trudne przypadki: bardzo mały i zerowy budżet,
  budżet niemożliwy (1 PLN), krótkie okna czasowe (2–3 h), cały dzień 10:00–22:00,
  poniedziałek (zamknięte muzea), wieczór, rodzina z dziećmi, seniorzy, wycieczka
  szkolna, trasa kulinarna, architektura, fotografia.
- **Procedura:** każde zapytanie przechodzi pełny pipeline (kandydaci → Claude →
  walidator); `python -m tests.evaluate` zapisuje wyniki do `tests/results.json`,
  a `python -m tests.report` tworzy raport `docs/wyniki_ewaluacji.md`.
- **Metryki:** odsetek planów spełniających każde ograniczenie osobno
  (budżet, godziny otwarcia, dojazd, brak zmyślonych miejsc) oraz wszystkie naraz.
- **Model:** `claude-sonnet-4-6` (ustawiany w `config.py`).

## 4. Wyniki

Uruchomienie z 14.12.2026, Katowice, 20 zapytań. Pełna tabela (koszt, liczba punktów
i wynik każdej kontroli dla każdego zapytania) jest w
[wyniki_ewaluacji.md](wyniki_ewaluacji.md).

| Metryka | Wynik |
|---|---|
| Zapytania zakończone poprawnym planem (bez błędu API / JSON) | **20/20 (100%)** |
| Plany spełniające **wszystkie** ograniczenia | **19/20 (95%)** |
| Budżet dotrzymany | 19/20 (95%) |
| Miejsca otwarte w chwili wizyty | 19/20 (95%) |
| Wystarczający czas na dojazd | 20/20 (100%) |
| Brak zmyślonych miejsc | 20/20 (100%), 0 ze 118 punktów |

**Wnioski**

- Dzięki podawaniu modelowi listy miejsc z ID oraz structured outputs **nie pojawiła
  się ani jedna halucynacja** — wszystkie 118 punktów to prawdziwe miejsca z bazy.
- Przypadki skrajne model obsłużył poprawnie: budżet 0 PLN i „niemożliwy” 1 PLN dały
  plany złożone wyłącznie z darmowych punktów (koszt 0 PLN), a 2-godzinne okno
  dostało 2 punkty.
- Jedyny nieudany plan to **q11 (muzea w poniedziałek)** — scenariusz zaprojektowany
  jako pułapka. Plan przekroczył budżet o 5 PLN (105 / 100 PLN) i zawierał kawiarnię
  zamkniętą o 10:30. Oba problemy **wykrył walidator**, co potwierdza sens
  dodatkowej, deterministycznej weryfikacji: w aplikacji użytkownik zobaczy ostrzeżenie
  i może jednym kliknięciem zamienić punkt na otwarty.

## 5. Ograniczenia

- Ceny są szacunkami modelu (OSM nie zawiera cen biletów).
- Godziny otwarcia w OSM bywają niepełne; miejsca bez godzin są traktowane jako
  otwarte, a parser obsługuje najczęstsze formaty (nie wszystkie wyjątki, np. święta).
- Czas przejazdu liczony jest z odległości w linii prostej, nie z rzeczywistej trasy.
- OSM czasem zawiera tę samą atrakcję dwa razy pod różnymi nazwami.
- Wynik modelu jest niedeterministyczny — kolejne uruchomienia ewaluacji mogą się
  nieznacznie różnić.
