import time
import pandas as pd
import requests

from src import config

BASE_URL = "https://www.cheapshark.com/api/1.0"
HEADERS = {"User-Agent": config.USER_AGENT}
TIMEOUT = 30
REQUEST_DELAY = 1

def get_stores():
    """Return all CheapShark stores as a DataFrame shaped like stg.cheapshark_stores."""
    responses = requests.get(f"{BASE_URL}/stores", headers=HEADERS, timeout=TIMEOUT)
    responses.raise_for_status()
    
    data = responses.json()
    df = pd.DataFrame(data)
    
    df = df.rename(columns={
        "storeID": "store_id",
        "storeName": "store_name",
        "isActive": "is_active",
    })
    return df[["store_id", "store_name", "is_active"]]

def get_game_map(steam_app_ids):
    """Translate Steam App IDs into CheapShark game IDs, shaped like stg.cheapshark_game_map."""
    rows = []

    for steam_app_id in steam_app_ids:
        response = requests.get(
            f"{BASE_URL}/games",
            params={"steamAppID": steam_app_id},
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        results = response.json()

        cheapshark_game_id = results[0]["gameID"] if results else None
        rows.append({
            "steam_app_id": str(steam_app_id),
            "cheapshark_game_id": cheapshark_game_id,
        })

        time.sleep(REQUEST_DELAY)

    return pd.DataFrame(rows)

if __name__ == "__main__":
    game_map = get_game_map([1145360, 413150, 367520])
    print(game_map)