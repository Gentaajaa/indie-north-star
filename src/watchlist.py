import pandas as pd

from src import config

def load_watchlist():
    """Return the Steam App IDs in config/watchlist.csv as a list of integers."""
    df = pd.read_csv(config.WATCHLIST_PATH)
    return df["steam_app_id"].astype(int).tolist()