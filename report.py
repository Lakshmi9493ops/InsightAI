def dataset_report(df):
    return {
        "Rows": int(len(df)),
        "Columns": int(len(df.columns)),
        "Missing cells": int(df.isna().sum().sum()),
        "Duplicate rows": int(df.duplicated().sum()),
        "Memory (KB)": round(float(df.memory_usage(deep=True).sum() / 1024), 2),
    }
