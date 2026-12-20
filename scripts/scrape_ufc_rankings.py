import os
import requests
from bs4 import BeautifulSoup
import pandas as pd
import pyreadr

URL = "https://www.ufc.com/rankings"
OUTPUT_PATH = os.path.join("data", "ufc_rankings.rds")
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    )
}


def fetch_official_ufc_rankings() -> pd.DataFrame:
    resp = requests.get(URL, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    rows = []
    for group in soup.select("div.view-grouping"):
        header = group.select_one("div.view-grouping-header")
        if not header:
            continue
        division = header.get_text(strip=True)

        # Champion / #1 P4P banner
        champ_block = group.select_one("div.rankings--athlete--champion")
        if champ_block:
            champ_name_el = champ_block.select_one("h5 a")
            if champ_name_el:
                rows.append({
                    "division": division,
                    "rank": 0,
                    "fighter_name": champ_name_el.get_text(strip=True),
                    "rank_change": "",
                    "profile_url": "https://www.ufc.com" + champ_name_el["href"],
                })

        # Contenders (#1 - #15)
        for tr in group.select("table tbody tr"):
            rank_el = tr.select_one("td.views-field-weight-class-rank")
            name_el = tr.select_one("td.views-field-title a")
            change_el = tr.select_one("td.views-field-weight-class-rank-change")

            if rank_el and name_el:
                rank_text = rank_el.get_text(strip=True)
                rows.append({
                    "division": division,
                    "rank": int(rank_text) if rank_text.isdigit() else None,
                    "fighter_name": name_el.get_text(strip=True),
                    "rank_change": change_el.get_text(strip=True) if change_el else "",
                    "profile_url": "https://www.ufc.com" + name_el["href"],
                })

    df = pd.DataFrame(rows)
    df["rank"] = pd.to_numeric(df["rank"], errors="coerce").astype("Int64")
    return df


if __name__ == "__main__":
    df = fetch_official_ufc_rankings()
    if df.empty:
        raise RuntimeError("Scraped rankings table is empty; aborting write.")

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    pyreadr.write_rds(OUTPUT_PATH, df)
    print(f"Saved {len(df)} rows to {OUTPUT_PATH}")
