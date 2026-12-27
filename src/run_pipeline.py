from src.db import get_engine
from src.extract_cheapshark import get_game_details, get_game_map, get_stores
from src.load import finish_run, load_to_staging, start_run
from src.watchlist import load_watchlist
from src.extract_steam import get_app_details, get_players, get_reviews


def main():
    engine = get_engine()
    run_id = start_run(engine)
    rows_loaded = 0

    try:
        stores = get_stores()
        rows_loaded += load_to_staging(stores, "cheapshark_stores", run_id, engine)

        steam_app_ids = load_watchlist()
        game_map = get_game_map(steam_app_ids)
        rows_loaded += load_to_staging(game_map, "cheapshark_game_map", run_id, engine)

        cheapshark_game_ids = game_map["cheapshark_game_id"].dropna().tolist()
        prices, deals = get_game_details(cheapshark_game_ids)
        rows_loaded += load_to_staging(prices, "cheapshark_price_history", run_id, engine)
        rows_loaded += load_to_staging(deals, "cheapshark_deals", run_id, engine)
        
        details, genres, categories = get_app_details(steam_app_ids)
        rows_loaded += load_to_staging(details, "steam_app_details", run_id, engine)
        rows_loaded += load_to_staging(genres, "steam_app_genres", run_id, engine)
        rows_loaded += load_to_staging(categories, "steam_app_categories", run_id, engine)
        
        reviews = get_reviews(steam_app_ids)
        rows_loaded += load_to_staging(reviews, "steam_reviews", run_id, engine)
        
        players = get_players(steam_app_ids)
        rows_loaded += load_to_staging(players, "steam_players", run_id, engine)

        finish_run(engine, run_id, "success", rows_loaded)
        print(f"Run {run_id} success: {rows_loaded} rows loaded")

    except Exception as error:
        finish_run(engine, run_id, "failed", rows_loaded, str(error))
        print(f"Run {run_id} failed: {error}")
        raise


if __name__ == "__main__":
    main()