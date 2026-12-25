USE IndieNorthStar
GO

-- Table: stg.cheapshark_stores
IF OBJECT_ID ('stg.cheapshark_stores') IS NULL
BEGIN
	CREATE TABLE stg.cheapshark_stores (
		run_id INT NOT NULL,
		store_id NVARCHAR(10) NOT NULL, 
		store_name NVARCHAR(100) NULL,
		is_active INT NULL,
		loaded_at DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
		CONSTRAINT PK_cheapshark_stores PRIMARY KEY (run_id, store_id)
	);
END
GO

-- Table: stg.cheapshark_game_map
IF OBJECT_ID ('stg.cheapshark_game_map') IS NULL
BEGIN
	CREATE TABLE stg.cheapshark_game_map (
		run_id INT NOT NULL, 
		steam_app_id NVARCHAR(20) NOT NULL, 
		cheapshark_game_id NVARCHAR(20) NULL, 
		loaded_at DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
		CONSTRAINT PK_cheapshark_game_map PRIMARY KEY (run_id, steam_app_id)
	);
END
GO

-- Table: stg.cheapshark_price_history
IF OBJECT_ID ('stg.cheapshark_price_history') IS NULL
BEGIN
	CREATE TABLE stg.cheapshark_price_history (
		run_id INT NOT NULL,
		cheapshark_game_id NVARCHAR(20) NOT NULL,
		steam_app_id NVARCHAR(20) NULL,
		cheapest_price NVARCHAR(20) NULL,
		cheapest_price_unix BIGINT NULL,
		loaded_at DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
		CONSTRAINT PK_cheapshark_price_history PRIMARY KEY (run_id, cheapshark_game_id)
	)
END
GO

-- Table: stg.cheapshark_deals
IF OBJECT_ID ('stg.cheapshark_deals') IS NULL
BEGIN
	CREATE TABLE stg.cheapshark_deals (
		run_id INT NOT NULL,
		cheapshark_game_id NVARCHAR(20) NOT NULL,
		deal_id NVARCHAR(200) NOT NULL,
		store_id NVARCHAR(10) NULL,
		sale_price NVARCHAR(20) NULL,
		retail_price NVARCHAR(20) NULL,
		savings NVARCHAR(20) NULL,
		loaded_at DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
		CONSTRAINT PK_cheapshark_deals PRIMARY KEY (run_id, deal_id)
	)
END
GO