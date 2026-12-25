from sqlalchemy import text

def start_run(engine):
    """Insert a new 'running' row into meta.pipeline_run and return its run_id."""
    with engine.begin() as conn:
        run_id = conn.execute(
            text("""
                INSERT INTO meta.pipeline_run (status)
                OUTPUT INSERTED.run_id
                VALUES ('running')
                """)
        ).scalar()
    return run_id

def finish_run(engine, run_id, status, rows_loaded, error_message=None):
    """Update the run row with its final status, row count and error (if any)."""
    with engine.begin() as conn:
        conn.execute(
            text("""
                UPDATE meta.pipeline_run
                SET finished_at   = SYSDATETIME(),
                    status        = :status,
                    rows_loaded   = :rows_loaded,
                    error_message = :error_message
                WHERE run_id = :run_id 
                """),
            {
                "status": status,
                "rows_loaded": rows_loaded,
                "error_message": error_message,
                "run_id": run_id,
            },
        )
        
def load_to_staging(df, table_name, run_id, engine):
    """Append a DataFrame to stg.<table_name>, tagged with run_id. Return rows loaded."""
    df = df.copy()
    df.insert(0, "run_id", run_id)
    df.to_sql(table_name, engine, schema="stg", if_exists="append", index=False)
    return len(df)