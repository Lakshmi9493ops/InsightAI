import pandas as pd

def convert_numeric(df, column):
    if column not in df.columns:
        raise KeyError(f"Column '{column}' was not found.")
    result = df.copy()
    result[column] = pd.to_numeric(result[column], errors="coerce")
    return result
