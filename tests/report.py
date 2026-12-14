"""
Turns tests/results.json (written by tests/evaluate.py) into a Markdown report:
docs/wyniki_ewaluacji.md — a summary table plus the details of every failed check.

Usage:
    python -m tests.report
"""

import json
import os
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS_PATH = os.path.join(ROOT, "tests", "results.json")
REPORT_PATH = os.path.join(ROOT, "docs", "wyniki_ewaluacji.md")


def _mark(ok: bool) -> str:
    return "✅" if ok else "❌"


def _pct(n: int, d: int) -> str:
    return f"{n}/{d} ({n / d * 100:.0f}%)" if d else "–"


def build_report(data: dict) -> str:
    queries, results = data["queries"], data["results"]
    ok_runs = [(q, r) for q, r in zip(queries, results) if r["status"] == "ok"]
    n, n_ok = len(results), len(ok_runs)

    def passed(check) -> int:
        return sum(1 for _, r in ok_runs if check(r["validation"]))

    budget = passed(lambda v: v["budget_ok"])
    hours = passed(lambda v: not v["hours_violations"])
    travel = passed(lambda v: not v["travel_violations"])
    known = passed(lambda v: not v["unknown_places"])
    all_ok = passed(lambda v: v["ok"])
    stops_total = sum(len(r["plan"]["stops"]) for _, r in ok_runs)
    stops_unknown = sum(len(r["validation"]["unknown_places"]) for _, r in ok_runs)
    stops_closed = sum(len(r["validation"]["hours_violations"]) for _, r in ok_runs)

    out = [
        "# Wyniki ewaluacji",
        "",
        f"Wygenerowano: {date.today().isoformat()} · miasto: Katowice · "
        f"zbiór testowy: {n} zapytań (`tests/queries.py`) · "
        "skrypt: `python -m tests.evaluate`, raport: `python -m tests.report`.",
        "",
        "## Podsumowanie",
        "",
        "| Metryka | Wynik |",
        "|---|---|",
        f"| Zapytania zakończone planem (bez błędu API/parsowania) | {_pct(n_ok, n)} |",
        f"| Plany spełniające **wszystkie** ograniczenia | {_pct(all_ok, n_ok)} |",
        f"| Budżet dotrzymany | {_pct(budget, n_ok)} |",
        f"| Wszystkie miejsca otwarte w godzinie wizyty (+ okno czasowe dnia) | {_pct(hours, n_ok)} |",
        f"| Czas przejazdu między punktami wystarczający | {_pct(travel, n_ok)} |",
        f"| Brak zmyślonych miejsc (wszystkie ID istnieją w bazie) | {_pct(known, n_ok)} |",
        f"| Punkty planu łącznie / zmyślone / zamknięte | {stops_total} / {stops_unknown} / {stops_closed} |",
        "",
        "## Wyniki dla każdego zapytania",
        "",
        "| ID | Scenariusz | Godziny | Budżet | Koszt planu | Punkty | Budżet | Otwarte | Dojazd | Znane miejsca | Wynik |",
        "|---|---|---|---:|---:|---:|:-:|:-:|:-:|:-:|:-:|",
    ]
    for q, r in zip(queries, results):
        hours_span = f"{q['start_time']}–{q['end_time']}"
        if r["status"] != "ok":
            out.append(f"| {q['id']} | {q['label']} | {hours_span} | {q['budget_pln']} PLN "
                       f"| – | – | – | – | – | – | ⚠️ błąd |")
            continue
        v = r["validation"]
        out.append(
            f"| {q['id']} | {q['label']} | {hours_span} | {q['budget_pln']} PLN "
            f"| {v['total_cost']:.0f} PLN | {len(r['plan']['stops'])} "
            f"| {_mark(v['budget_ok'])} | {_mark(not v['hours_violations'])} "
            f"| {_mark(not v['travel_violations'])} | {_mark(not v['unknown_places'])} "
            f"| {'**OK**' if v['ok'] else 'FAIL'} |"
        )

    failures = [(q, r) for q, r in zip(queries, results)
                if r["status"] != "ok" or not r["validation"]["ok"]]
    out += ["", "## Szczegóły wykrytych naruszeń", ""]
    if not failures:
        out.append("Brak — wszystkie plany przeszły walidację.")
    for q, r in failures:
        out.append(f"**{q['id']} — {q['label']}**")
        out.append("")
        if r["status"] != "ok":
            out.append(f"- błąd: {r['error'][:300]}")
        else:
            v = r["validation"]
            if not v["budget_ok"]:
                out.append(f"- budżet: plan kosztuje {v['total_cost']:.0f} PLN, limit {q['budget_pln']} PLN")
            out += [f"- godziny otwarcia / okno dnia: {x}" for x in v["hours_violations"]]
            out += [f"- dojazd: {x}" for x in v["travel_violations"]]
            out += [f"- miejsce spoza bazy: {x}" for x in v["unknown_places"]]
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def main():
    with open(RESULTS_PATH, encoding="utf-8") as f:
        data = json.load(f)
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(build_report(data))
    print(f"Report saved to {REPORT_PATH}")


if __name__ == "__main__":
    main()
