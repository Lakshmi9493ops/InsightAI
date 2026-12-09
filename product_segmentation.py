import pandas as pd
import plotly.express as px
from sklearn.cluster import KMeans

def product_segmentation(df):
    if not {"product_name", "sales"}.issubset(df.columns):
        return None
    temp = df[["product_name", "sales"]].copy()
    temp["sales"] = pd.to_numeric(temp["sales"], errors="coerce")
    summary = temp.dropna().groupby("product_name", as_index=False)["sales"].sum()
    if len(summary) < 2:
        return None
    model = KMeans(n_clusters=min(3, len(summary)), random_state=42, n_init=10)
    summary["Cluster"] = model.fit_predict(summary[["sales"]]).astype(str)
    return px.scatter(
        summary, x="product_name", y="sales", color="Cluster",
        title="Product Segmentation", labels={"product_name": "Product", "sales": "Total sales"}
    ).update_layout(template="plotly_white", height=550)
