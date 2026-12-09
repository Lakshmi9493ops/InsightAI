import pandas as pd

def calculate_kpis(df):
    sales = pd.to_numeric(df["sales"], errors="coerce").sum() if "sales" in df else 0
    profit = pd.to_numeric(df["profit"], errors="coerce").sum() if "profit" in df else 0
    orders = df["order_id"].nunique() if "order_id" in df else len(df)
    countries = df["country"].nunique() if "country" in df else 0
    return {
        "sales": float(sales),
        "profit": float(profit),
        "orders": int(orders),
        "countries": int(countries),
    }

def profit_margin(df):
    if "sales" not in df or "profit" not in df:
        return 0.0
    sales = pd.to_numeric(df["sales"], errors="coerce").sum()
    profit = pd.to_numeric(df["profit"], errors="coerce").sum()
    return round(float(profit / sales * 100), 2) if sales else 0.0
