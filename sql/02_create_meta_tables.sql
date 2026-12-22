IF OBJECT_ID('meta.pipeline_run') IS NULL 
BEGIN
	CREATE TABLE meta.pipeline_run (
		run_id INT IDENTITY(1,1) PRIMARY KEY,
		started_at DATETIME2(0) NOT NULL DEFAULT SYSDATETIME(),
		finished_at DATETIME2(0) NULL,
		status VARCHAR(20) NOT NULL
			CONSTRAINT CK_pipeline_run_status
			CHECK(status IN('running', 'success', 'failed')),
		rows_loaded INT NULL,
		error_message NVARCHAR(MAX) NULL
);
END
GO