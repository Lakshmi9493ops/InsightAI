import pandas as pd
import plotly.express as px
from sklearn.linear_model import LinearRegression

def sales_forecast(df):
    if "sales" not in df.columns:
        return None
    temp = df.copy()
    temp["sales"] = pd.to_numeric(temp["sales"], errors="coerce")
    if "order_date" in temp.columns:
        temp["order_date"] = pd.to_datetime(temp["order_date"], errors="coerce", dayfirst=True)
        temp = temp.dropna(subset=["order_date", "sales"])
        if temp.empty:
            return None
        temp["period"] = temp["order_date"].dt.to_period("M").dt.to_timestamp()
        summary = temp.groupby("period", as_index=False)["sales"].sum().sort_values("period")
        if len(summary) < 2:
            return None
        summary["step"] = range(len(summary))
        model = LinearRegression().fit(summary[["step"]], summary["sales"])
        future_steps = list(range(len(summary), len(summary) + 3))
        future = pd.DataFrame({"step": future_steps})
        future["sales"] = model.predict(future[["step"]])
        future["period"] = pd.date_range(
            summary["period"].max() + pd.offsets.MonthBegin(1), periods=3, freq="MS"
        )
        plot_data = pd.concat([summary[["period", "sales"]], future[["period", "sales"]]], ignore_index=True)
        fig = px.line(plot_data, x="period", y="sales", markers=True, title="Monthly Sales Forecast (next 3 months)")
    elif "year" in temp.columns:
        temp["year"] = pd.to_numeric(temp["year"], errors="coerce")
        summary = temp.dropna(subset=["year", "sales"]).groupby("year", as_index=False)["sales"].sum().sort_values("year")
        if len(summary) < 2:
            return None
        model = LinearRegression().fit(summary[["year"]], summary["sales"])
        next_years = pd.DataFrame({"year": [summary["year"].max() + i for i in range(1, 4)]})
        next_years["sales"] = model.predict(next_years[["year"]])
        plot_data = pd.concat([summary, next_years], ignore_index=True)
        fig = px.line(plot_data, x="year", y="sales", markers=True, title="Yearly Sales Forecast (next 3 years)")
    else:
        return None
    fig.update_layout(template="plotly_white", height=500, yaxis_title="Sales")
    return fig
