import json
import time

import pandas as pd

from src import config
from src.http_client import get_session

APP_DETAILS_URL = "https://store.steampowered.com/api/appdetails"
REVIEWS_URL = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"
PLAYERS_URL = "https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/"
HEADERS = {"User-Agent": config.USER_AGENT}
TIMEOUT = 30
REQUEST_DELAY = 1.5
SESSION = get_session()

DETAIL_COLUMNS = [
    "steam_app_id", "success", "app_type", "game_name", "is_free",
    "developers", "publishers", "currency", "price_initial_cents",
    "price_final_cents", "discount_percent", "metacritic_score",
    "recommendations_total", "release_date_text", "coming_soon",
]

REVIEW_COLUMNS = [
    "steam_app_id", "total_reviews", "total_positive",
    "total_negative", "review_score", "review_score_desc",
]

GENRE_COLUMNS = ["steam_app_id", "genre_id", "genre_name"]
CATEGORY_COLUMNS = ["steam_app_id", "category_id", "category_name"]
PLAYER_COLUMNS = ["steam_app_id", "player_count", "api_result"]


def get_app_details(steam_app_ids):
    """Return three DataFrames: game details, game-genre pairs, game-category pairs."""
    detail_rows = []
    genre_rows = []
    category_rows = []
    
    for steam_app_id in steam_app_ids:
        response = SESSION.get(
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

def get_reviews(steam_app_ids):
    """Return review summary per game, shaped like stg.steam_reviews."""
    rows = []
    
    for steam_app_id in steam_app_ids:
        input_json = {
            "appid": steam_app_id,
            "num_per_page": 0,
            "languages": ["all"],
        }
        response = SESSION.get(
            REVIEWS_URL,
            params={"input_json": json.dumps(input_json)},
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        response.raise_for_status()
        
        summary = response.json().get("response", {}).get("query_summary", {})
        
        rows.append({
            "steam_app_id": steam_app_id,
            "total_reviews": summary.get("total_reviews"),
            "total_positive": summary.get("total_positive"),
            "total_negative": summary.get("total_negative"),
            "review_score": summary.get("review_score"),
            "review_score_desc": summary.get("review_score_desc"),
        })
        time.sleep(REQUEST_DELAY)
        
    return pd.DataFrame(rows, columns=REVIEW_COLUMNS)

def get_players(steam_app_ids):
    """Return current player count per game, shaped like stg.steam_players."""
    rows = []
    
    for steam_app_id in steam_app_ids:
        response = SESSION.get(
            PLAYERS_URL,
            params={"appid": steam_app_id},
            headers=HEADERS,
            timeout=TIMEOUT,
        )
        
        if response.status_code == 404:
            data = {}
        else:
            response.raise_for_status()
            data = response.json().get("response", {})

        rows.append({
            "steam_app_id": steam_app_id,
            "player_count": data.get("player_count"),
            "api_result": data.get("result"),
        })
        
        time.sleep(REQUEST_DELAY)
        
    return pd.DataFrame(rows, columns=PLAYER_COLUMNS)

if __name__ == "__main__":
    print(get_reviews([1145360]))
    print()
    print(get_players([1145360]))