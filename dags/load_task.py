def load_task(ti):
    import pandas as pd
    from src.load import load_weather_data  # pyrefly: ignore [missing-import]

    transformed_records = ti.xcom_pull(task_ids="transform")
    df = pd.DataFrame(transformed_records)
    for column in ("created_at", "extracted_at"):
        if column in df.columns:
            df[column] = pd.to_datetime(df[column], utc=True)

    inserted_rows = load_weather_data(df)
    print(f"Loaded {inserted_rows} weather row(s) into PostgreSQL.")
