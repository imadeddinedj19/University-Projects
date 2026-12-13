"""Download men's individual World Cup ski jumping results from the FIS website.

Writes data/races.csv (one row per competition) and data/results.csv (one row per
jumper per competition). Run once; the notebook only reads the saved CSV files.
"""
import re
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE = "https://www.fis-ski.com/DB/general"
SEASONS = range(2017, 2028)  # FIS season code 2017 = season 2016/17
session = requests.Session()
session.headers["User-Agent"] = "Mozilla/5.0 (student project)"


def get(url, params):
    for attempt in range(4):
        try:
            r = session.get(url, params=params, timeout=30)
            r.raise_for_status()
            return BeautifulSoup(r.text, "lxml")
        except requests.RequestException:
            time.sleep(2 ** attempt)
    raise RuntimeError(f"failed: {url} {params}")


def event_ids(season):
    soup = get(f"{BASE}/calendar-results.html", {
        "eventselection": "results", "sectorcode": "JP", "seasoncode": season,
        "categorycode": "WC", "gendercode": "M", "seasonmonth": f"X-{season}",
        "saveselection": "-1", "seasonselection": ""})
    rows = soup.select("#calendardata > .table-row")
    return [(r["id"], r.select_one(".clip-xs").get_text(strip=True)) for r in rows]


def individual_races(event_id, season):
    soup = get(f"{BASE}/event-details.html",
               {"sectorcode": "JP", "eventid": event_id, "seasoncode": season})
    races = []
    for row in soup.select("#eventdetailscontent > .table-row"):
        link = row.find("a", href=re.compile("raceid="))
        if link is None:
            continue
        text = list(row.stripped_strings)
        i = next((k for k, t in enumerate(text) if "Hill" in t or "Team" in t), None)
        if i is None or i + 3 >= len(text):
            continue
        date = row.find(class_="timezone-date")
        races.append({
            "race_id": int(re.search(r"raceid=(\d+)", link["href"]).group(1)),
            "date": date["data-date"] if date else None,
            "event": text[i], "category": text[i + 2], "gender": text[i + 3],
            "cancelled": "Cancelled" in " ".join(text),
        })
    return [r for r in races if r["category"] == "WC" and r["gender"] == "M"
            and r["event"].startswith("Individual") and not r["cancelled"]]


def race_results(race_id):
    soup = get(f"{BASE}/results.html", {"sectorcode": "JP", "raceid": race_id})
    rows = []
    for r in soup.select("#events-info-results a.table-row"):
        cells = list(r.stripped_strings)
        if not cells[0].isdigit() or len(cells) < 10:  # start lists have no scores yet
            continue
        n = next(i for i, c in enumerate(cells) if re.fullmatch(r"[A-Z]{3}", c))  # nation column
        rows.append({"race_id": race_id, "rank": int(cells[0]), "fis_code": cells[n - 3],
                     "name": cells[n - 2], "nation": cells[n], "total_points": float(cells[-2]),
                     "jumps": sum("." in c for c in cells[n + 1:-2]) // 2})
    return rows


def season_data(season):
    races, results = [], []
    for event_id, place in event_ids(season):
        for race in individual_races(event_id, season):
            rows = race_results(race["race_id"])
            if rows:
                race.update(season=season, event_id=int(event_id), place=place)
                races.append(race)
                results.extend(rows)
    print(season, len(races), "races")
    return races, results


def main():
    with ThreadPoolExecutor(max_workers=6) as pool:
        data = list(pool.map(season_data, SEASONS))
    races = pd.DataFrame([r for season in data for r in season[0]])
    results = pd.DataFrame([r for season in data for r in season[1]])
    races = races.drop(columns=["category", "gender", "cancelled"])
    races.sort_values(["date", "race_id"]).to_csv("data/races.csv", index=False)
    results.to_csv("data/results.csv", index=False)


if __name__ == "__main__":
    main()
