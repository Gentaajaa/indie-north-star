USE IndieNorthStar;
GO

-- Table: stg.steam_app_details
IF OBJECT_ID('stg.steam_app_details') IS NULL
BEGIN 
	CREATE TABLE stg.steam_app_details (
		run_id INT NOT NULL,
		steam_app_id INT NOT NULL,
		success BIT NULL, 
		app_type NVARCHAR(20) NULL,
		game_name NVARCHAR(200) NULL, 
		is_free BIT NULL,
		developers NVARCHAR(500) NULL,
		publishers NVARCHAR(500) NULL,
		currency NVARCHAR(10) NULL,
		price_initial_cents INT NULL,
		price_final_cents INT NULL,
		discount_percent INT NULL,
		metacritic_score INT NULL,
		recommendations_total INT NULL,
		release_date_text NVARCHAR(50) NULL,
		coming_soon BIT NULL,
		loaded_at DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
		CONSTRAINT PK_steam_app_details PRIMARY KEY(run_id, steam_app_id)
	);
END 
GO

-- Table: stg.steam_app_genres
IF OBJECT_ID ('stg.steam_app_genres') IS NULL
BEGIN
	CREATE TABLE stg.steam_app_genres (
		run_id INT NOT NULL,
		steam_app_id INT NOT NULL,
		genre_id NVARCHAR(10) NOT NULL,
		genre_name NVARCHAR(100) NULL,
		loaded_at DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
		CONSTRAINT PK_steam_app_genres PRIMARY KEY (run_id, steam_app_id, genre_id)
	)
END
GO

-- Table: stg.steam_app_categories
IF OBJECT_ID ('stg.steam_app_categories') IS NULL
BEGIN
	CREATE TABLE stg.steam_app_categories (
		run_id INT NOT NULL,
		steam_app_id INT NOT NULL,
		category_id INT NOT NULL,
		category_name NVARCHAR(100) NULL,
		loaded_at DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
		CONSTRAINT PK_steam_app_categories PRIMARY KEY (run_id, steam_app_id, category_id)
	)
END
GO

-- Table: stg.steam_reviews
IF OBJECT_ID ('stg.steam_reviews') IS NULL
BEGIN
	CREATE TABLE stg.steam_reviews (
		run_id INT NOT NULL,
		steam_app_id INT NOT NULL,
		total_reviews INT NULL,
		total_positive INT NULL,
		total_negative INT NULL,
		review_score INT NULL,
		review_score_desc NVARCHAR(50) NULL,
		loaded_at DATETIME2(0) NOT NULL DEFAULT SYSDATETIME()
		CONSTRAINT PK_steam_reviews PRIMARY KEY (run_id, steam_app_id)
	)
END 
GO

-- Table: stg.steam_players
IF OBJECT_ID ('stg.steam_players') IS NULL
BEGIN
	CREATE TABLE stg.steam_players (
		run_id INT NOT NULL,
		steam_app_id INT NOT NULL,
		player_count INT NULL,
		api_result INT NULL,
		loaded_at DATETIME2(0) NOT NULL DEFAULT SYSDATETIME()
		CONSTRAINT PK_steam_players PRIMARY KEY (run_id, steam_app_id)
	);
END
GO