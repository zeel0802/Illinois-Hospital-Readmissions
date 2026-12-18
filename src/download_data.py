from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parents[1]
RAW_FOLDER = ROOT / "data" / "raw"
RAW_FOLDER.mkdir(parents=True, exist_ok=True)

CDC_URL = "https://data.cdc.gov/resource/swc5-untb.csv"
PARAMETERS = {
    "$limit": 50000,
    "stateabbr": "IL",
}

OUTPUT_FILE = RAW_FOLDER / "cdc_places_illinois_county_2025.csv"


def download_cdc_places():
    response = requests.get(
        CDC_URL,
        params=PARAMETERS,
        timeout=60,
        headers={"User-Agent": "Mozilla/5.0"},
    )
    response.raise_for_status()

    OUTPUT_FILE.write_bytes(response.content)

    print(f"Saved: {OUTPUT_FILE}")
    print(f"File size: {len(response.content):,} bytes")


if __name__ == "__main__":
    download_cdc_places()