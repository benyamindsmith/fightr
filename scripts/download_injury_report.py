from pathlib import Path
import pandas as pd
import pyreadr
import requests

URL = "https://www.rotowire.com/mma/tables/injury-report.php"
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Referer": "https://www.rotowire.com/mma/injury-report.php",
}
OUTPUT_PATH = Path("./data/ufc_injury_report.RData")

def main() -> None:
    response = requests.get(URL, headers=HEADERS, timeout=15)
    response.raise_for_status()

    df = (
        pd.DataFrame(response.json())
        .loc[:, ["player", "injury", "status"]]
        .assign(player=lambda d: d["player"].str.strip())
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    pyreadr.write_rdata(
        str(OUTPUT_PATH),
        df,
        df_name="ufc_injury_report",
        compress="gzip",
    )

if __name__ == "__main__":
    main()
