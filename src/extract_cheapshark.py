import time
import pandas as pd

from src import config
from src.http_client import get_session

BASE_URL = "https://www.cheapshark.com/api/1.0"
HEADERS = {"User-Agent": config.USER_AGENT}
TIMEOUT = 30
REQUEST_DELAY = 1
SESSION = get_session()

def get_stores():
    """Return all CheapShark stores as a DataFrame shaped like stg.cheapshark_stores."""
    responses = SESSION.get(f"{BASE_URL}/stores", headers=HEADERS, timeout=TIMEOUT)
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
        response = SESSION.get(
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

PRICE_COLUMNS = ["cheapshark_game_id", "steam_app_id", "cheapest_price", "cheapest_price_unix"]
DEAL_COLUMNS = ["cheapshark_game_id", "deal_id", "store_id", "sale_price", "retail_price", "savings"]

def get_game_details(cheapshark_game_ids):
    """Return two DataFrames: cheapest price ever per game, and current deals per store."""
    price_rows = []
    deal_rows = []
    
    for game_id in cheapshark_game_ids:
        response = SESSION.get(
            f"{BASE_URL}/games",
            params={"id": game_id},
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
        
        info = data.get("info", {})
        cheapest = data.get("cheapestPriceEver", {})
        
        price_rows.append({
            "cheapshark_game_id": str(game_id),
            "steam_app_id": info.get("steamAppID"),
            "cheapest_price": cheapest.get("price"),
            "cheapest_price_unix": cheapest.get("date"),
        })
        
        for deal in data.get("deals", []):
            deal_rows.append({
                "cheapshark_game_id": str(game_id),
                "deal_id": deal.get("dealID"),
                "store_id": deal.get("storeID"),
                "sale_price": deal.get("price"),
                "retail_price": deal.get("retailPrice"),
                "savings": deal.get("savings"),
            })
        time.sleep(REQUEST_DELAY)
    
    prices = pd.DataFrame(price_rows, columns=PRICE_COLUMNS)
    deals = pd.DataFrame(deal_rows, columns=DEAL_COLUMNS)
    return prices, deals

if __name__ == "__main__":
    prices, deals = get_game_details(["196149"])
    print(prices)
    print()
    print(deals)