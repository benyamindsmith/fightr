import pandas as pd
import pyreadr
import requests

URL = "https://www.rotowire.com/mma/tables/injury-report.php"
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Referer": "https://www.rotowire.com/mma/injury-report.php",
}

def main() -> None:
    response = requests.get(URL, headers=HEADERS, timeout=15)
    response.raise_for_status()

    df = (
        pd.DataFrame(response.json())
        .loc[:, ["player", "injury", "status"]]
        .assign(player=lambda d: d["player"].str.strip())
    )

    pyreadr.write_rdata(
        "./data/ufc_injury_report.RData",
        df,
        df_name="ufc_injury_report",
        compress="gzip",
    )

if __name__ == "__main__":
    main()
