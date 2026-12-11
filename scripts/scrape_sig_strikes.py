"""
Scrape significant-strike stats for every completed UFC fight from ufcstats.com.

Flow:  events list  ->  each event page  ->  each fight page  ->  one tidy DataFrame

Output: one row per fighter per round. Columns:
    event_id, event_name, event_date, event_location,
    fight_id, weight_class, method,
    round, fighter, opponent, corner, result,
    sig_str_landed, sig_str_att, head_landed, head_att, body_landed, body_att,
    leg_landed, leg_att, distance_landed, distance_att, clinch_landed, clinch_att,
    ground_landed, ground_att

Fight totals = df.groupby(["fight_id", "fighter"]).sum(numeric_only=True)
(If a fight has no per-round breakdown, its fight-total row is stored with round = NaN,
 so the groupby still gives correct totals without double counting.)
"""

import asyncio
import logging
import os
import random
import re
from urllib.parse import urljoin

import pandas as pd
from bs4 import BeautifulSoup
from playwright.async_api import Page, async_playwright

log = logging.getLogger("ufc_scraper")

BASE = "http://www.ufcstats.com"
DEFAULT_CSV = "./data/ufc_sig_strikes_by_round.csv"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
ROUND_RE = re.compile(r"Round\s*(\d+)", re.I)
OF_RE = re.compile(r"(\d+)\s*of\s*(\d+)")

# ufcstats column name -> output prefix ("Sig. str. %" is dropped: it's landed / att)
SIG_COLS = {
    "Sig. str": "sig_str",
    "Head": "head",
    "Body": "body",
    "Leg": "leg",
    "Distance": "distance",
    "Clinch": "clinch",
    "Ground": "ground",
}


def url_id(url: str) -> str:
    """http://www.ufcstats.com/fight-details/87d213d3fe0bfe05 -> 87d213d3fe0bfe05"""
    return url.rstrip("/").split("/")[-1]


def parse_of(text):
    """'39 of 77' -> (39, 77); anything else -> (None, None)"""
    m = OF_RE.search(text or "")
    return (int(m.group(1)), int(m.group(2))) if m else (None, None)


# --------------------------------------------------------------------------- #
# Browser / fetching
# --------------------------------------------------------------------------- #
async def add_page(context) -> Page:
    page = await context.new_page()
    # Skip heavy resources (scripts are kept so the JS browser check can pass)
    await page.route(
        "**/*",
        lambda route: route.abort()
        if route.request.resource_type in {"image", "stylesheet", "font", "media"}
        else route.continue_(),
    )
    return page


async def get_soup_pw(
    page: Page,
    url: str,
    wait_selector: str,
    timeout_ms: int = 30000,
    retries: int = 3,
) -> BeautifulSoup:
    """Load a page, wait for real content (past the JS browser check), retry on failure.

    Returns a soup of the RAW HTML the server sent, not page.content(): ufcstats' table
    markup is malformed and Chromium "repairs" it by moving cells out of the tables.
    html.parser keeps the original nesting."""
    last_exc = None
    for attempt in range(1, retries + 1):
        doc_responses = []

        def on_response(resp):
            if resp.request.resource_type == "document" and resp.frame == page.main_frame:
                doc_responses.append(resp)

        page.on("response", on_response)
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            # "attached" = present in the DOM; visibility doesn't matter (e.g. the events
            # table starts with an empty row, and per-round tables are collapsed)
            await page.wait_for_selector(wait_selector, state="attached", timeout=timeout_ms)

            # Last main-frame document = the real page (earlier ones are the browser check)
            for resp in reversed(doc_responses):
                try:
                    soup = BeautifulSoup(await resp.text(), "html.parser")
                except Exception:
                    continue
                if soup.select_one(wait_selector):
                    return soup
            return BeautifulSoup(await page.content(), "html.parser")  # fallback
        except Exception as exc:  # timeout, navigation error, etc.
            last_exc = exc
            await asyncio.sleep(2 * attempt)
        finally:
            page.remove_listener("response", on_response)
    raise last_exc


# --------------------------------------------------------------------------- #
# Step 1: events list
# --------------------------------------------------------------------------- #
async def get_events(page: Page) -> list[dict]:
    soup = await get_soup_pw(
        page, f"{BASE}/statistics/events/completed?page=all", "tr.b-statistics__table-row"
    )
    events, seen = [], set()
    today = pd.Timestamp.today().normalize()

    for row in soup.select("tr.b-statistics__table-row"):
        a = row.select_one("a.b-link")
        if not a or not a.get("href"):
            continue
        event_url = urljoin(page.url, a["href"].strip())  # hrefs can be relative
        event_id = url_id(event_url)
        if event_id in seen:
            continue
        seen.add(event_id)

        date_el = row.select_one("span.b-statistics__date")
        event_date = pd.to_datetime(date_el.get_text(strip=True), errors="coerce") if date_el else pd.NaT
        if pd.notna(event_date) and event_date > today:
            continue  # the list starts with the next upcoming event, which has no stats

        tds = row.select("td")
        events.append(
            {
                "event_id": event_id,
                "event_url": event_url,
                "event_name": a.get_text(strip=True),
                "event_date": event_date,
                "event_location": tds[1].get_text(strip=True) if len(tds) > 1 else None,
            }
        )
    return events


# --------------------------------------------------------------------------- #
# Step 2: fights on an event page
# --------------------------------------------------------------------------- #
FIGHT_LINK_RE = re.compile(r"(?:https?://[^'\"\s]+)?/fight-details/[0-9a-fA-F]+")


def _fight_link(row) -> str | None:
    """A fight row's link can be in data-link, in onclick="doNav('...')", or in an <a>."""
    for attr in ("data-link", "onclick"):
        m = FIGHT_LINK_RE.search(row.get(attr) or "")
        if m:
            return m.group(0)
    for a in row.select("a[href]"):
        m = FIGHT_LINK_RE.search(a["href"])
        if m:
            return m.group(0)
    return None


def _parse_fight_rows(soup: BeautifulSoup, base_url: str) -> list[dict]:
    fights, seen = [], set()
    for row in soup.select("tr"):
        link = _fight_link(row)
        if not link:
            continue  # header rows etc.
        fight_url = urljoin(base_url, link)  # links can be relative
        if url_id(fight_url) in seen:
            continue
        seen.add(url_id(fight_url))
        tds = row.select("td")

        def first_text(i):
            if len(tds) <= i:
                return None
            p = tds[i].select_one("p")
            return (p or tds[i]).get_text(strip=True) or None

        fights.append(
            {
                "fight_id": url_id(fight_url),
                "fight_url": fight_url,
                # event-page columns: W/L, Fighter, Kd, Str, Td, Sub, Weight class, Method, Round, Time
                "weight_class": first_text(6),
                "method": first_text(7),
            }
        )
    return fights


async def get_fights(page: Page, event: dict) -> list[dict]:
    soup = await get_soup_pw(page, event["event_url"], "tr.b-fight-details__table-row")
    fights = _parse_fight_rows(soup, page.url)
    if not fights:  # links not in the raw HTML (added by JS?) -> use the rendered page
        fights = _parse_fight_rows(BeautifulSoup(await page.content(), "html.parser"), page.url)
    return fights


# --------------------------------------------------------------------------- #
# Step 3: sig-strike tables on a fight page
# --------------------------------------------------------------------------- #
def _header_names(table) -> list[str]:
    """Column names from the first header row with real columns (per-round tables also
    have 'Round 1', 'Round 2', ... header rows that must not be treated as columns)."""
    for tr in table.find_all("tr"):
        ths = tr.find_all("th")
        if len(ths) >= 3:
            return [th.get_text(strip=True) for th in ths]
    return []


def _parse_paired_table(table) -> list[dict]:
    """Each data row holds both fighters: cell <p>[0] = red corner, <p>[1] = blue corner.
    For per-round tables the round number comes from the 'Round N' header rows."""
    headers = _header_names(table)
    records = []
    round_no = None

    for tr in table.find_all("tr"):
        tds = tr.find_all("td")
        if not tds:  # header row: column names or a "Round N" label
            m = ROUND_RE.search(tr.get_text(" ", strip=True))
            if m:
                round_no = int(m.group(1))
            continue

        red, blue = {"corner": "red", "round": round_no}, {"corner": "blue", "round": round_no}
        for col_name, td in zip(headers, tds):
            if not col_name:
                continue
            vals = [p.get_text(strip=True) for p in td.find_all("p")]
            red[col_name] = vals[0] if len(vals) >= 1 else None
            blue[col_name] = vals[1] if len(vals) >= 2 else None
        records.extend([red, blue])
    return records


def _find_sig_strike_tables(soup: BeautifulSoup):
    """Locate the Significant Strikes tables by their columns, not by CSS class/position."""
    totals, per_round = None, None
    for table in soup.find_all("table"):
        all_th = [th.get_text(strip=True).lower() for th in table.find_all("th")]
        if "head" not in all_th:  # only the sig-strike tables have Head/Body/Leg columns
            continue
        is_per_round = any(ROUND_RE.search(th.get_text(" ", strip=True)) for th in table.find_all("th"))
        if is_per_round and per_round is None:
            per_round = table
        elif not is_per_round and totals is None:
            totals = table
    return totals, per_round


async def scrape_fight(page: Page, event: dict, fight: dict) -> pd.DataFrame | None:
    soup = await get_soup_pw(page, fight["fight_url"], ".b-fight-details__person-name")

    names = [a.get_text(strip=True) for a in soup.select(".b-fight-details__person-name a")]
    statuses = [i.get_text(strip=True) for i in soup.select(".b-fight-details__person-status")]
    name_by_corner = dict(zip(("red", "blue"), names))
    result_by_corner = dict(zip(("red", "blue"), statuses))

    totals_tbl, rounds_tbl = _find_sig_strike_tables(soup)
    if totals_tbl is None and rounds_tbl is None:  # not in raw HTML -> try the rendered page
        totals_tbl, rounds_tbl = _find_sig_strike_tables(BeautifulSoup(await page.content(), "html.parser"))
    records = _parse_paired_table(rounds_tbl) if rounds_tbl is not None else []
    if not records and totals_tbl is not None:
        records = _parse_paired_table(totals_tbl)  # no per-round data: keep the totals (round = NaN)
        for r in records:
            r["round"] = None
    if not records:
        return None  # fight without stats

    rows = []
    for r in records:
        corner = r["corner"]
        other = "blue" if corner == "red" else "red"
        row = {
            "event_id": event["event_id"],
            "event_name": event["event_name"],
            "event_date": event["event_date"],
            "event_location": event["event_location"],
            "fight_id": fight["fight_id"],
            "weight_class": fight["weight_class"],
            "method": fight["method"],
            "round": r["round"],
            "fighter": r.get("Fighter") or name_by_corner.get(corner),
            "opponent": name_by_corner.get(other),
            "corner": corner,
            "result": result_by_corner.get(corner),
        }
        for src, prefix in SIG_COLS.items():
            row[f"{prefix}_landed"], row[f"{prefix}_att"] = parse_of(r.get(src))
        rows.append(row)

    df = pd.DataFrame(rows)
    int_cols = ["round"] + [f"{p}_{k}" for p in SIG_COLS.values() for k in ("landed", "att")]
    df[int_cols] = df[int_cols].astype("Int64")
    return df


# --------------------------------------------------------------------------- #
# Full crawl
# --------------------------------------------------------------------------- #
async def scrape_all_ufc_sig_strikes(
    output_csv: str = DEFAULT_CSV,
    limit_events: int | None = None,
    concurrency: int = 3,
    resume: bool = True,
    headless: bool = True,
) -> pd.DataFrame:
    """Crawl every completed event and return one DataFrame (one row per fighter per round).

    Results are appended to `output_csv` after each event. With resume=True, fights already
    in that file are skipped, so you can stop the crawl and restart it; failed fights are
    retried on the next run. Keep `concurrency` low (2-4) to be polite to the site."""
    os.makedirs(os.path.dirname(output_csv) or ".", exist_ok=True)
    done_ids: set[str] = set()
    if resume and os.path.exists(output_csv):
        done_ids = set(pd.read_csv(output_csv, usecols=["fight_id"])["fight_id"].astype(str))
        log.info(f"Resuming: {len(done_ids)} fights already in {output_csv}")
    elif os.path.exists(output_csv):
        os.remove(output_csv)

    failed = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        context = await browser.new_context(user_agent=USER_AGENT)
        try:
            pages = [await add_page(context) for _ in range(max(1, concurrency))]
            main = pages[0]

            events = await get_events(main)  # also passes the browser check for the context
            if limit_events:
                events = events[:limit_events]
            log.info(f"{len(events)} events")

            for e_idx, event in enumerate(events, start=1):
                tag = f"[{e_idx}/{len(events)}] {event['event_name']}"
                try:
                    fights = await get_fights(main, event)
                except Exception as exc:
                    log.warning(f"{tag}: failed to load event ({exc})")
                    failed.append({"url": event["event_url"], "error": str(exc)})
                    continue

                if not fights:
                    log.warning(f"{tag}: no fight links found on {event['event_url']}")
                    failed.append({"url": event["event_url"], "error": "no fight links found"})
                    continue
                todo = [f for f in fights if f["fight_id"] not in done_ids]
                if not todo:
                    log.info(f"{tag}: all {len(fights)} fights already saved")
                    continue

                queue: asyncio.Queue = asyncio.Queue()
                for f in todo:
                    queue.put_nowait(f)
                results: list[pd.DataFrame] = []

                async def worker(pg: Page):
                    while True:
                        try:
                            fight = queue.get_nowait()
                        except asyncio.QueueEmpty:
                            return
                        try:
                            df = await scrape_fight(pg, event, fight)
                            if df is not None:
                                results.append(df)
                        except Exception as exc:
                            log.warning(f"  failed {fight['fight_url']}: {exc}")
                            failed.append({"url": fight["fight_url"], "error": str(exc)})
                        await asyncio.sleep(random.uniform(0.5, 1.2))

                await asyncio.gather(*(worker(pg) for pg in pages))

                if results:
                    event_df = pd.concat(results, ignore_index=True)
                    event_df.to_csv(
                        output_csv, mode="a", index=False, header=not os.path.exists(output_csv)
                    )
                    done_ids.update(event_df["fight_id"].astype(str))
                log.info(f"{tag}: {len(results)}/{len(todo)} fights scraped")
        finally:
            await browser.close()

    if failed:
        fail_csv = output_csv.replace(".csv", "_failed.csv")
        pd.DataFrame(failed).to_csv(fail_csv, index=False)
        log.warning(f"{len(failed)} pages failed (see {fail_csv}); re-run to retry them.")

    return load_sig_strikes(output_csv)


async def dump_html(url: str, wait_selector: str = "body", prefix: str = "page", headless: bool = True):
    """Debug helper: save a page's raw server HTML and Chromium's rendered DOM to files."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        context = await browser.new_context(user_agent=USER_AGENT)
        try:
            page = await add_page(context)
            raw = await get_soup_pw(page, url, wait_selector)
            with open(f"{prefix}_raw.html", "w", encoding="utf-8") as f:
                f.write(str(raw))
            with open(f"{prefix}_rendered.html", "w", encoding="utf-8") as f:
                f.write(await page.content())
            log.info(f"Saved {prefix}_raw.html and {prefix}_rendered.html")
        finally:
            await browser.close()


def load_sig_strikes(path: str = DEFAULT_CSV) -> pd.DataFrame:
    """Load the saved CSV with proper dtypes."""
    if not os.path.exists(path):
        return pd.DataFrame()
    df = pd.read_csv(path, dtype={"event_id": str, "fight_id": str}, parse_dates=["event_date"])
    int_cols = ["round"] + [f"{p}_{k}" for p in SIG_COLS.values() for k in ("landed", "att")]
    df[int_cols] = df[int_cols].astype("Int64")
    return df.sort_values(["event_date", "fight_id", "round", "corner"], ascending=[False, True, True, False],
                          ignore_index=True)


async def main(csv_filename: str = DEFAULT_CSV, limit_events: int | None = None) -> pd.DataFrame:
    df = await scrape_all_ufc_sig_strikes(output_csv=csv_filename, limit_events=limit_events)

    if not df.empty:
        logging.info(f"Data successfully saved to {csv_filename}")
        logging.info(f"Total fights extracted: {df['fight_id'].nunique()} ({len(df)} rows)")
    else:
        logging.warning("No data extracted.")
    return df


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", force=True)

    LIMIT_EVENTS = None  # e.g. 2 for a quick test; None = all events

    try:
        asyncio.get_running_loop()
    except RuntimeError:
        # Plain script (python ufc_scraper.py): no loop running yet
        df = asyncio.run(main(limit_events=LIMIT_EVENTS))
    else:
        # Jupyter: a loop is already running, so schedule the crawl on it.
        # It runs in the background; in the next cell use:  df = await scrape_task
        scrape_task = asyncio.ensure_future(main(limit_events=LIMIT_EVENTS))
