import time

import pandas as pd
import requests

from src import config

APP_DETAILS_URL = "https://store.steampowered.com/api/appdetails"
HEADERS = {"User-Agent": config.USER_AGENT}
TIMEOUT = 30
REQUEST_DELAY = 1.5

DETAIL_COLUMNS = [
    "steam_app_id", "success", "app_type", "game_name", "is_free",
    "developers", "publishers", "currency", "price_initial_cents",
    "price_final_cents", "discount_percent", "metacritic_score",
    "recommendations_total", "release_date_text", "coming_soon",
]
GENRE_COLUMNS = ["steam_app_id", "genre_id", "genre_name"]
CATEGORY_COLUMNS = ["steam_app_id", "category_id", "category_name"]

def get_app_details(steam_app_ids):
    """Return three DataFrames: game details, game-genre pairs, game-category pairs."""
    detail_rows = []
    genre_rows = []
    category_rows = []
    
    for steam_app_id in steam_app_ids:
        response = requests.get(
            APP_DETAILS_URL,
            params={"appids": steam_app_id, "cc": "us", "l": "english"},
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        
        result = response.json().get(str(steam_app_id), {})
        success = result.get("success", False)
        data = result.get("data", {}) if success else{}
        
        price = data.get("price_overview", {})
        release = data.get("release_date", {})
        
        detail_rows.append({
            "steam_app_id": steam_app_id,
            "success": success,
            "app_type": data.get("type"),
            "game_name": data.get("name"),
            "is_free": data.get("is_free"),
            "developers": ", ".join(data.get("developers", [])) or None,
            "publishers": ", ".join(data.get("publishers", [])) or None,
            "currency": price.get("currency"),
            "price_initial_cents": price.get("initial"),
            "price_final_cents": price.get("final"),
            "discount_percent": price.get("discount_percent"),
            "metacritic_score": data.get("metacritic", {}).get("score"),
            "recommendations_total": data.get("recommendations", {}).get("total"),
            "release_date_text": release.get("date"),
            "coming_soon": release.get("coming_soon"),
        })
        
        for genre in data.get("genres", []):
            genre_rows.append({
                "steam_app_id": steam_app_id,
                "genre_id": genre.get("id"),
                "genre_name": genre.get("description"),
            })
            
        for category in data.get("categories", []):
            category_rows.append({
                "steam_app_id": steam_app_id,
                "category_id": category.get("id"),
                "category_name": category.get("description"),
            })
            
        time.sleep(REQUEST_DELAY)
        
    details = pd.DataFrame(detail_rows, columns=DETAIL_COLUMNS)
    genres = pd.DataFrame(genre_rows, columns=GENRE_COLUMNS)
    categories = pd.DataFrame(category_rows, columns=CATEGORY_COLUMNS)
    return details, genres, categories

if __name__ == "__main__":
    details, genres, categories = get_app_details([1145360])
    print(details.T)
    print()
    print(genres)
    print()
    print(categories)