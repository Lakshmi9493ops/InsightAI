import pandas as pd
import plotly.express as px
from sklearn.cluster import KMeans

def customer_segmentation(df):
    required = {"customer_name", "sales"}
    if not required.issubset(df.columns):
        return None
    temp = df[["customer_name", "sales"]].copy()
    temp["sales"] = pd.to_numeric(temp["sales"], errors="coerce")
    summary = temp.dropna().groupby("customer_name", as_index=False)["sales"].sum()
    if len(summary) < 2:
        return None
    clusters = min(3, len(summary))
    model = KMeans(n_clusters=clusters, random_state=42, n_init=10)
    summary["Cluster"] = model.fit_predict(summary[["sales"]]).astype(str)
    return px.scatter(
        summary, x="customer_name", y="sales", color="Cluster",
        title="Customer Segmentation", labels={"customer_name": "Customer", "sales": "Total sales"}
    ).update_layout(template="plotly_white", height=550)
