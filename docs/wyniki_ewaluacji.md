# Wyniki ewaluacji

Wygenerowano: 2026-12-14 · miasto: Katowice · zbiór testowy: 20 zapytań (`tests/queries.py`) · skrypt: `python -m tests.evaluate`, raport: `python -m tests.report`.

## Podsumowanie

| Metryka | Wynik |
|---|---|
| Zapytania zakończone planem (bez błędu API/parsowania) | 20/20 (100%) |
| Plany spełniające **wszystkie** ograniczenia | 19/20 (95%) |
| Budżet dotrzymany | 19/20 (95%) |
| Wszystkie miejsca otwarte w godzinie wizyty (+ okno czasowe dnia) | 19/20 (95%) |
| Czas przejazdu między punktami wystarczający | 20/20 (100%) |
| Brak zmyślonych miejsc (wszystkie ID istnieją w bazie) | 20/20 (100%) |
| Punkty planu łącznie / zmyślone / zamknięte | 118 / 0 / 1 |

## Wyniki dla każdego zapytania

| ID | Scenariusz | Godziny | Budżet | Koszt planu | Punkty | Budżet | Otwarte | Dojazd | Znane miejsca | Wynik |
|---|---|---|---:|---:|---:|:-:|:-:|:-:|:-:|:-:|
| q01 | Student, tight budget | 10:00–18:00 | 30 PLN | 25 PLN | 8 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q02 | Zero budget (free only) | 09:00–15:00 | 0 PLN | 0 PLN | 6 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q03 | Half day, culture | 13:00–17:00 | 100 PLN | 60 PLN | 3 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q04 | Early morning, 2h only | 08:00–10:00 | 50 PLN | 18 PLN | 2 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q05 | Full day, food lover | 10:00–22:00 | 200 PLN | 198 PLN | 6 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q06 | Full day, museum fan | 09:00–19:00 | 150 PLN | 110 PLN | 8 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q07 | Family with kids | 10:00–17:00 | 300 PLN | 145 PLN | 5 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q08 | Solo evening | 17:00–23:00 | 80 PLN | 75 PLN | 4 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q09 | Impossible budget (1 PLN) | 10:00–18:00 | 1 PLN | 0 PLN | 6 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q10 | Very long day, big budget | 08:00–23:00 | 500 PLN | 213 PLN | 9 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q11 | Monday museums (many closed) | 09:00–17:00 | 100 PLN | 105 PLN | 6 | ❌ | ❌ | ✅ | ✅ | FAIL |
| q12 | Tight schedule, far places | 10:00–13:00 | 100 PLN | 38 PLN | 5 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q13 | Rainy day, indoors only | 11:00–19:00 | 120 PLN | 100 PLN | 5 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q14 | Nature walk day | 09:00–16:00 | 40 PLN | 0 PLN | 6 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q15 | Business traveller, quick culture fix | 12:00–15:00 | 150 PLN | 70 PLN | 4 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q16 | Student group, educational | 09:00–15:00 | 25 PLN | 22 PLN | 6 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q17 | Senior couple, slow pace | 10:00–16:00 | 180 PLN | 104 PLN | 6 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q18 | Photography enthusiast | 07:00–12:00 | 60 PLN | 18 PLN | 9 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q19 | Food and drink tour | 12:00–22:00 | 250 PLN | 202 PLN | 5 | ✅ | ✅ | ✅ | ✅ | **OK** |
| q20 | Architecture tour | 10:00–17:00 | 20 PLN | 20 PLN | 9 | ✅ | ✅ | ✅ | ✅ | **OK** |

## Szczegóły wykrytych naruszeń

**q11 — Monday museums (many closed)**

- budżet: plan kosztuje 105 PLN, limit 100 PLN
- godziny otwarcia / okno dnia: BoboQ closed at 10:30
