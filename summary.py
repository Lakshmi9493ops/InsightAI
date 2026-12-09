import pandas as pd

def dataset_summary(df):
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "numeric": int(len(df.select_dtypes(include="number").columns)),
        "text": int(len(df.select_dtypes(include=["object", "string", "category"]).columns)),
        "date": int(len(df.select_dtypes(include=["datetime", "datetimetz"]).columns)),
    }
