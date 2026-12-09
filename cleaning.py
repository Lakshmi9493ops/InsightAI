import pandas as pd

def remove_duplicates(df):
    before = len(df)
    cleaned = df.drop_duplicates().copy()
    return cleaned, before - len(cleaned)

def remove_missing_values(df):
    before = len(df)
    cleaned = df.dropna().copy()
    return cleaned, before - len(cleaned)

def fill_missing_values(df, method):
    """Fill numeric columns by selected statistic; fill text columns by mode."""
    result = df.copy()
    numeric_columns = result.select_dtypes(include="number").columns
    if method == "Mean":
        for col in numeric_columns:
            if result[col].notna().any():
                result[col] = result[col].fillna(result[col].mean())
    elif method == "Median":
        for col in numeric_columns:
            if result[col].notna().any():
                result[col] = result[col].fillna(result[col].median())
    elif method == "Mode":
        for col in result.columns:
            modes = result[col].mode(dropna=True)
            if not modes.empty:
                result[col] = result[col].fillna(modes.iloc[0])
    else:
        raise ValueError("Method must be Mean, Median, or Mode.")
    return result
