# API Notes

Reference of API endpoints used in this project, the fields kept, and where each field is used.

---

## CheapShark: Stores

**Endpoint**
`GET https://www.cheapshark.com/api/1.0/stores`

**Response shape:** array of objects (1 object = 1 store)

| Field       | Example                  | Type             | Used for             |
| ----------- | ------------------------ | ---------------- | -------------------- |
| `storeID`   | `"1"`                    | string (numeric) | `dim.store` key      |
| `storeName` | `"Steam"`                | string           | `dim.store`          |
| `isActive`  | `1`                      | integer (0/1)    | Filter active stores |
| `images`    | `{ banner, logo, icon }` | nested object    | Not used             |

**Notes**
- `storeID` is sent as a string; cast to `INT` when loading.

---


## CheapShark: Game Lookup

**Endpoint**
`GET https://www.cheapshark.com/api/1.0/games?steamAppID=1145360`

**Response shape:** array of objects (1 object = 1 matching game; usually only 1)

| Field            | Example                      | Type             | Used for                                |
| ---------------- | ---------------------------- | ---------------- | --------------------------------------- |
| `gameID`         | `"196149"`                   | string (numeric) | Key to call the Game Detail endpoint    |
| `steamAppID`     | `"1145360"`                  | string (numeric) | Join key to Steam data                  |
| `cheapest`       | `"6.24"`                     | string (decimal) | Not used (Game Detail is more complete) |
| `cheapestDealID` | `"%2FRRvRbW4trH2Me4..."`     | string           | Not used                                |
| `external`       | `"Hades"`                    | string           | Not used (game name taken from Steam)   |
| `internalName`   | `"HADES"`                    | string           | Not used                                |
| `thumb`          | `"https://shared.fastly..."` | string (URL)     | Not used                                |

**Notes**
- Bridge endpoint: translates Steam App ID into CheapShark `gameID`.
- `gameID` for Hades is `196149`; use it to call Game Detail.
- Returns an empty array `[]` if CheapShark does not track the game.

---


## CheapShark: Game Detail

**Endpoint**
`GET https://www.cheapshark.com/api/1.0/games?id=196149`

**Response shape:** 1 object with 3 fields
- `info` → object (game identity)
- `cheapestPriceEver` → object (lowest price ever recorded)
- `deals` → array of objects (1 object = 1 deal in 1 store)

| Field                     | Example           | Type             | Used for                         |
| ------------------------- | ----------------- | ---------------- | -------------------------------- |
| `info.title`              | `"Hades"`         | string           | Not used (name taken from Steam) |
| `info.steamAppID`         | `"1145360"`       | string (numeric) | Join key to Steam data           |
| `info.thumb`              | `"https://..."`   | string (URL)     | Not used                         |
| `cheapestPriceEver.price` | `"6.24"`          | string (decimal) | Discount lifecycle (page 3)      |
| `cheapestPriceEver.date`  | `1758129350`      | integer (Unix)   | Discount lifecycle (page 3)      |
| `deals[].storeID`         | `"1"`             | string (numeric) | Join to `dim.store`              |
| `deals[].dealID`          | `"%2FRRvRbW4..."` | string           | Not used                         |
| `deals[].price`           | `"6.24"`          | string (decimal) | Sale price                       |
| `deals[].retailPrice`     | `"24.99"`         | string (decimal) | Normal price                     |
| `deals[].savings`         | `"75.030012"`     | string (decimal) | Discount %                       |

**Notes**
- Field naming: `info.title` = field `title` inside `info`; `deals[].price` = field `price` in each item of `deals`.
- One game produces one row per deal in `deals`.
- A store can appear more than once in `deals`.
- `cheapestPriceEver.date` is a Unix timestamp (seconds since 1970-01-01); convert to date when loading.
- Prices and savings are strings; cast to `DECIMAL` when loading.
- `savings` of 100 means a free giveaway; flag it so it does not distort average discount.
- Validate that `info.steamAppID` matches the requested game; an invalid `id` can still return another game's data.

---


## Steam: App Details

**Endpoint**
`GET https://store.steampowered.com/api/appdetails?appids=1145360&cc=us&l=english`

**Response shape:** 1 object with 1 field named after the App ID (`"1145360"`) → `success` (boolean) + `data` (object). Only the fields below are kept; the rest (descriptions, media, PC requirements, achievements, ratings) are not used.

| Field                                  | Example                | Type             | Used for                       |
| -------------------------------------- | ---------------------- | ---------------- | ------------------------------ |
| `success`                              | `true`                 | boolean          | Skip game if `false`           |
| `data.type`                            | `"game"`               | string           | Keep only `game` (exclude DLC) |
| `data.name`                            | `"Hades"`              | string           | `dim.game`                     |
| `data.steam_appid`                     | `1145360`              | integer          | `dim.game` key                 |
| `data.is_free`                         | `false`                | boolean          | Separate free vs paid games    |
| `data.developers`                      | `["Supergiant Games"]` | array of strings | `dim.game`                     |
| `data.publishers`                      | `["Supergiant Games"]` | array of strings | `dim.game`                     |
| `data.price_overview.currency`         | `"USD"`                | string           | Check currency is USD          |
| `data.price_overview.initial`          | `2499`                 | integer (cents)  | Normal price (page 2)          |
| `data.price_overview.final`            | `624`                  | integer (cents)  | Current price                  |
| `data.price_overview.discount_percent` | `75`                   | integer          | Steam discount %               |
| `data.platforms.windows/mac/linux`     | `true / true / false`  | boolean          | Optional feature               |
| `data.metacritic.score`                | `93`                   | integer          | Satisfaction (page 2)          |
| `data.categories[].description`        | `"Single-player"`      | string           | Features: co-op, multiplayer   |
| `data.genres[].description`            | `"Action"`             | string           | Genre (pages 1, 2, 3)          |
| `data.recommendations.total`           | `289433`               | integer          | Cross-check for total reviews  |
| `data.release_date.date`               | `"17 Sep, 2020"`       | string           | Game age (page 3)              |
| `data.release_date.coming_soon`        | `false`                | boolean          | Exclude unreleased games       |

**Notes**
- The top-level field name is the App ID as a string; read it dynamically in code.
- Add `cc=us` so prices are in USD (same currency as CheapShark). Without it, Steam uses the local currency (IDR).
- Prices are in cents: `2499` = $24.99. Divide by 100 when loading.
- `price_overview` is missing for free games; `metacritic` is missing for many games. Handle missing fields.
- `genres[].id` is a string, `categories[].id` is an integer.
- `release_date.date` is text (e.g. `"17 Sep, 2020"`); convert to `DATE` when loading.
- One game has many genres and categories → stored in separate tables (one row per game–genre pair).

---


## Steam: Review Summary

**Endpoint**
`GET https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/?input_json={"appid":1145360,"num_per_page":0,"languages":["all"]}`

**Response shape:** object → `response` (object) → `query_summary` (object). Only `query_summary` is used.

| Field                                      | Example                     | Type    | Used for                                |
| ------------------------------------------ | --------------------------- | ------- | --------------------------------------- |
| `response.query_summary.total_reviews`     | `289264`                    | integer | Popularity / sales proxy (page 1)       |
| `response.query_summary.total_positive`    | `283387`                    | integer | Satisfaction: positive % (page 2)       |
| `response.query_summary.total_negative`    | `5877`                      | integer | Satisfaction: positive % (page 2)       |
| `response.query_summary.review_score`      | `9`                         | integer | Not used (scale not documented)         |
| `response.query_summary.review_score_desc` | `"Overwhelmingly Positive"` | string  | Optional label for dashboard            |
| `response.query_summary.num_reviews`       | `20`                        | integer | Not used (reviews on current page only) |

**Notes**
- Parameters are passed inside one `input_json` parameter (a JSON object).
- `"languages":["all"]` is required; without it only English reviews are counted (about half the total).
- `num_per_page: 0` is ignored; the response still includes 20 reviews. Only `query_summary` is kept.
- Positive % = `total_positive / total_reviews * 100`, calculated later in SQL.
- No `success` field; check the HTTP status code instead.
- No key needed, but anonymous calls are rate-limited (HTTP 429) and may be cached for up to 10 minutes.
- Cross-check `total_reviews` against `data.recommendations.total` from App Details.

---

## Change Log

| Date       | Change                                                                                                                                                                                                          |
| ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 2026-12-22 | Old review endpoint `store.steampowered.com/appreviews/<appid>?json=1` no longer works (shut down by Steam on 22 Oct 2026; redirects to store homepage). Replaced with `IUserReviewsService/GetAppReviews/v1/`. |
| 2026-12-22 | Added `cc=us` to App Details so prices are in USD, matching CheapShark.                                                                                                                                         |
| 2026-12-22 | Added `"languages":["all"]` to Review Summary; default counted English reviews only.                                                                                                                            |