import pandas as pd

def strongest_correlations(df, limit=10):
    numeric = df.select_dtypes(include="number")
    if numeric.shape[1] < 2:
        return pd.DataFrame(columns=["Column1", "Column2", "Correlation"])
    corr = numeric.corr()
    pairs = corr.where(~pd.DataFrame(
        [[i == j for j in range(len(corr.columns))] for i in range(len(corr.columns))],
        index=corr.index, columns=corr.columns
    )).stack().reset_index()
    pairs.columns = ["Column1", "Column2", "Correlation"]
    pairs["Absolute correlation"] = pairs["Correlation"].abs()
    pairs = pairs.sort_values("Absolute correlation", ascending=False)
    pairs = pairs.drop_duplicates(subset=["Absolute correlation"]).head(limit)
    return pairs.drop(columns=["Absolute correlation"]).reset_index(drop=True)
