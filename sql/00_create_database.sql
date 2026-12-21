IF DB_ID('IndieNorthStar') IS NULL
BEGIN 
	CREATE DATABASE IndieNorthStar;
END
GO
-- Create project database (Safe to re-run)
-- File_name: 00_create_database.sql