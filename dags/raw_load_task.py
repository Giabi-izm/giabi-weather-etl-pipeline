def raw_load_task(ti):
    from src.load import load_raw_weather_data  # pyrefly: ignore [missing-import]

    raw_data = ti.xcom_pull(task_ids="extract")
    inserted_rows = load_raw_weather_data(raw_data)
    print(f"Loaded {inserted_rows} raw weather row(s) into PostgreSQL.")
