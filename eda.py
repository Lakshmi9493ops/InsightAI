import pandas as pd
import plotly.express as px

def numerical_summary(df):
    numeric = df.select_dtypes(include="number")
    if numeric.empty:
        return pd.DataFrame()
    return numeric.describe().T

def correlation_heatmap(df):
    numeric = df.select_dtypes(include="number")
    if numeric.shape[1] < 2:
        return None
    return px.imshow(
        numeric.corr(), text_auto=".2f", color_continuous_scale="RdBu_r",
        title="Correlation Heatmap", aspect="auto"
    ).update_layout(template="plotly_white", height=550)

def histogram(df, column):
    if column not in df.columns:
        return None
    return px.histogram(df, x=column, title=f"{column} Distribution").update_layout(
        template="plotly_white", height=450
    )
