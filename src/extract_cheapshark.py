import pandas as pd
import requests

from src import config

BASE_URL = "https://www.cheapshark.com/api/1.0"
HEADERS = {"User-Agent": config.USER_AGENT}
TIMEOUT = 30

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

if __name__ == "__main__":
    stores = get_stores()
    print(stores.head(10))
    print(f"\nTotal stores: {len(stores)}")
    print(f"\nColumn types:\n{stores.dtypes}")