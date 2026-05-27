def transform_task(ti):
    from src.transform import transform_weather_data  # pyrefly: ignore [missing-import]
    
    raw_data = ti.xcom_pull(task_ids="extract")
    df = transform_weather_data(raw_data)
    for column in ("created_at", "extracted_at"):
        if column in df.columns:
            df[column] = df[column].map(lambda value: value.isoformat())
    
    # Convert DataFrame to list of dicts for standard JSON serialization in XCom
    return df.to_dict(orient="records")
