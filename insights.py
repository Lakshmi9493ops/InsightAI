import pandas as pd

def business_insights(df):
    insights = []
    temp = df.copy()
    if "sales" in temp.columns:
        temp["sales"] = pd.to_numeric(temp["sales"], errors="coerce")
        total = temp["sales"].sum()
        insights.append(f"💰 Total sales in the selected data: ${total:,.2f}")
        if "category" in temp.columns:
            category_sales = temp.groupby("category")["sales"].sum().dropna()
            if not category_sales.empty:
                insights.append(f"🏆 Highest-sales category: {category_sales.idxmax()}")
        if "region" in temp.columns:
            region_sales = temp.groupby("region")["sales"].sum().dropna()
            if not region_sales.empty:
                insights.append(f"🌍 Highest-sales region: {region_sales.idxmax()}")
    if "profit" in temp.columns:
        temp["profit"] = pd.to_numeric(temp["profit"], errors="coerce")
        insights.append(f"📈 Total profit in the selected data: ${temp['profit'].sum():,.2f}")
    return insights
