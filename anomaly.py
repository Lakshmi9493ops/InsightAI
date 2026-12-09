import pandas as pd

def detect_sales_outliers(df):
    if "sales" not in df.columns:
        return pd.DataFrame()
    result = df.copy()
    result["sales"] = pd.to_numeric(result["sales"], errors="coerce")
    valid = result["sales"].dropna()
    if len(valid) < 4:
        return result.iloc[0:0].copy()
    q1, q3 = valid.quantile([0.25, 0.75])
    iqr = q3 - q1
    if iqr == 0:
        return result.iloc[0:0].copy()
    lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return result[result["sales"].lt(lower) | result["sales"].gt(upper)].copy()
