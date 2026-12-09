import os
import streamlit as st
import pandas as pd
import plotly.express as px

from backend.loader import load_dataset
from backend.cleaning import remove_duplicates, remove_missing_values, fill_missing_values
from backend.converter import convert_numeric
from backend.correlation_insights import strongest_correlations
from backend.report import dataset_report
from backend.summary import dataset_summary
from backend.kpi import calculate_kpis, profit_margin
from backend.exporter import convert_to_csv
from backend.eda import numerical_summary, correlation_heatmap, histogram
from backend.charts import (
    sales_by_category, sales_by_region, monthly_sales_trend,
    profit_by_category, sales_by_segment, sales_by_market,
    sales_by_year, sales_by_ship_mode, sales_by_priority
)
from backend.customer_segmentation import customer_segmentation
from backend.product_segmentation import product_segmentation
from backend.products import top_products
from backend.customers import top_customers
from backend.states import top_states
from backend.countries import top_countries
from backend.score import dashboard_score
from backend.insights import business_insights
from backend.forecasting import sales_forecast
from backend.anomaly import detect_sales_outliers
from backend.ml_sales_prediction import train_sales_model, predict_sales

st.set_page_config(
    page_title="InsightAI | Business Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Optional CSS file: create assets/style.css to customize the appearance.
css_path = os.path.join("assets", "style.css")
if os.path.exists(css_path):
    try:
        with open(css_path, "r", encoding="utf-8") as css_file:
            st.markdown(f"<style>{css_file.read()}</style>", unsafe_allow_html=True)
    except OSError:
        pass

st.sidebar.title("📊 InsightAI")
st.sidebar.caption("AI-Powered Business Analytics")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Analytics", "Machine Learning", "Dataset"],
    key="navigation_page"
)

st.title("📊 InsightAI")
st.caption("Explore your data, understand performance, and discover business opportunities.")

SAMPLE_PATH = os.path.join(
    "datasets", "sample_superstore.csv", "SuperStoreOrders.csv"
)

st.sidebar.divider()
st.sidebar.subheader("Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV or Excel",
    type=["csv", "xlsx"],
    key="insightai_upload"
)

try:
    if uploaded_file is not None:
        source_df = load_dataset(uploaded_file)
        source_label = uploaded_file.name
    elif os.path.exists(SAMPLE_PATH):
        source_df = pd.read_csv(SAMPLE_PATH)
        source_label = "Built-in Superstore sample"
    else:
        st.info("Upload a CSV or Excel file to begin. The built-in sample dataset was not found.")
        st.stop()

    if source_df.empty:
        st.error("The selected dataset is empty.")
        st.stop()

    # Keep a clean source copy so changing filters does not permanently remove rows.
    if (
        "loaded_source_name" not in st.session_state
        or st.session_state.loaded_source_name != source_label
        or uploaded_file is not None
    ):
        st.session_state.base_dataframe = source_df.copy()
        st.session_state.loaded_source_name = source_label

except Exception as exc:
    st.error(f"Could not load the dataset: {exc}")
    st.stop()

base_df = st.session_state.base_dataframe.copy()

# Data-cleaning actions are applied to the saved working dataset.
if "working_dataframe" not in st.session_state:
    st.session_state.working_dataframe = base_df.copy()

if st.session_state.get("working_source_name") != source_label:
    st.session_state.working_dataframe = base_df.copy()
    st.session_state.working_source_name = source_label

with st.sidebar.expander("🧹 Data cleaning", expanded=False):
    clean_duplicates = st.checkbox("Remove duplicate rows")
    drop_missing = st.checkbox("Remove rows with missing values")
    fill_method = st.selectbox("Fill missing values", ["Do not fill", "Mean", "Median", "Mode"])
    if st.button("Apply cleaning", use_container_width=True):
        cleaned = st.session_state.working_dataframe.copy()
        if clean_duplicates:
            cleaned, removed = remove_duplicates(cleaned)
            st.sidebar.success(f"Removed {removed} duplicate rows.")
        if drop_missing:
            cleaned, removed = remove_missing_values(cleaned)
            st.sidebar.success(f"Removed {removed} rows with missing values.")
        if fill_method != "Do not fill":
            cleaned = fill_missing_values(cleaned, fill_method)
        st.session_state.working_dataframe = cleaned
        st.rerun()
    if st.button("Reset to original dataset", use_container_width=True):
        st.session_state.working_dataframe = base_df.copy()
        st.rerun()

df = st.session_state.working_dataframe.copy()

# Convert common numeric fields safely, even when a CSV stores them as text.
for col in ["sales", "profit", "quantity", "discount", "shipping_cost", "year"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

st.sidebar.subheader("🔎 Filters")
if "region" in df.columns:
    region_options = ["All"] + sorted(df["region"].dropna().astype(str).unique().tolist())
    chosen_region = st.sidebar.selectbox("Region", region_options)
    if chosen_region != "All":
        df = df[df["region"].astype(str) == chosen_region]

if "category" in df.columns:
    category_options = ["All"] + sorted(df["category"].dropna().astype(str).unique().tolist())
    chosen_category = st.sidebar.selectbox("Category", category_options)
    if chosen_category != "All":
        df = df[df["category"].astype(str) == chosen_category]

if df.empty:
    st.warning("No rows match the selected filters. Change the filters in the sidebar.")
    st.stop()

st.sidebar.caption(f"{len(df):,} rows in current view")
st.caption(f"Dataset: **{source_label}** · {len(df):,} rows · {len(df.columns)} columns")

def display_result(result, title, key):
    """Display a backend result whether it is a Plotly figure, DataFrame, or scalar."""
    if result is None:
        st.info(f"{title} is not available for these columns.")
    elif isinstance(result, pd.DataFrame):
        st.dataframe(result, use_container_width=True)
    elif hasattr(result, "to_dict") and not hasattr(result, "to_plotly_json"):
        st.write(result)
    elif hasattr(result, "to_plotly_json"):
        st.plotly_chart(result, use_container_width=True, key=key)
    else:
        st.write(result)

def safe_call(function, title, key, *args):
    try:
        result = function(*args)
        display_result(result, title, key)
        return result
    except Exception as exc:
        st.warning(f"{title} could not be generated: {exc}")
        return None

def metric_value(value, currency=False):
    try:
        number = float(value)
        return f"${number:,.2f}" if currency else f"{number:,.0f}"
    except (TypeError, ValueError):
        return str(value)

# ---------------- Dashboard ----------------
if page == "Dashboard":
    st.header("Executive Dashboard")
    kpis = calculate_kpis(df)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total sales", metric_value(kpis["sales"], True))
    c2.metric("Total profit", metric_value(kpis["profit"], True))
    c3.metric("Orders", metric_value(kpis["orders"]))
    c4.metric("Countries", metric_value(kpis["countries"]))
    c5.metric("Profit margin", f'{profit_margin(df):.2f}%')

    st.divider()
    left, right = st.columns([1, 2])
    with left:
        st.subheader("Business health")
        st.metric("Data quality score", f"{dashboard_score(df)}/100")
        summary = dataset_summary(df)
        st.write(f"**Rows:** {summary['rows']:,}")
        st.write(f"**Columns:** {summary['columns']}")
        st.write(f"**Numeric columns:** {summary['numeric']}")
        st.write(f"**Text columns:** {summary['text']}")
        st.write(f"**Date columns:** {summary['date']}")
    with right:
        st.subheader("Business insights")
        insights = business_insights(df)
        if insights:
            for insight in insights:
                st.success(insight)
        else:
            st.info("No automatic insights could be generated from these columns.")

    st.divider()
    st.subheader("Sales overview")
    col1, col2 = st.columns(2)
    with col1:
        safe_call(sales_by_category, "Sales by category", "dash_category", df)
    with col2:
        safe_call(sales_by_region, "Sales by region", "dash_region", df)

# ---------------- Analytics ----------------
elif page == "Analytics":
    st.header("Business Analytics")
    chart_functions = [
        ("Sales by category", sales_by_category),
        ("Sales by region", sales_by_region),
        ("Monthly sales trend", monthly_sales_trend),
        ("Profit by category", profit_by_category),
        ("Top products", top_products),
        ("Top customers", top_customers),
        ("Sales by segment", sales_by_segment),
        ("Sales by market", sales_by_market),
        ("Sales by year", sales_by_year),
        ("Sales by shipping mode", sales_by_ship_mode),
        ("Sales by order priority", sales_by_priority),
        ("Top states", top_states),
        ("Top countries", top_countries),
    ]
    for index, (title, function) in enumerate(chart_functions):
        with st.expander(title, expanded=index < 2):
            safe_call(function, title, f"analytics_chart_{index}", df)

    st.divider()
    st.subheader("Customer segmentation")
    safe_call(customer_segmentation, "Customer segmentation", "customer_segments", df)
    st.subheader("Product segmentation")
    safe_call(product_segmentation, "Product segmentation", "product_segments", df)
    st.subheader("Strongest numeric correlations")
    safe_call(strongest_correlations, "Correlation results", "correlation_results", df)

# ---------------- Machine Learning ----------------
elif page == "Machine Learning":
    st.header("Machine Learning")
    st.subheader("Sales prediction model")
    st.write("The model uses quantity, discount, and profit to estimate sales. This is a simple educational regression model, not a guarantee of future sales.")

    model_available = all(c in df.columns for c in ["quantity", "discount", "profit", "sales"])
    if not model_available:
        st.info("Sales prediction requires quantity, discount, profit, and sales columns.")
    else:
        if st.button("Train sales prediction model", type="primary"):
            try:
                model, score = train_sales_model(df)
                if model is None:
                    st.error("Not enough valid data to train the model.")
                    st.session_state.pop("sales_model", None)
                else:
                    st.session_state.sales_model = model
                    st.session_state.sales_model_score = score
                    st.success("Model trained successfully.")
            except Exception as exc:
                st.error(f"Model training failed: {exc}")

        if "sales_model" in st.session_state:
            st.metric("Training R² score", f"{st.session_state.sales_model_score:.3f}")
            p1, p2, p3 = st.columns(3)
            with p1:
                quantity = st.number_input("Quantity", min_value=0.0, value=1.0, step=1.0)
            with p2:
                discount = st.number_input("Discount", min_value=0.0, value=0.0, step=0.05)
            with p3:
                profit = st.number_input("Profit", value=10.0, step=1.0)
            if st.button("Predict sales"):
                try:
                    prediction = predict_sales(
                        st.session_state.sales_model, quantity, discount, profit
                    )
                    st.success(f"Estimated sales: ${prediction:,.2f}")
                except Exception as exc:
                    st.error(f"Prediction failed: {exc}")

    st.divider()
    st.subheader("Sales forecast")
    if st.button("Generate forecast"):
        safe_call(sales_forecast, "Sales forecast", "sales_forecast_chart", df)

    st.divider()
    st.subheader("Sales anomaly detection")
    if st.button("Detect unusual sales rows"):
        anomalies = safe_call(detect_sales_outliers, "Sales anomalies", "sales_anomalies", df)
        if isinstance(anomalies, pd.DataFrame):
            st.caption(f"{len(anomalies):,} potential outlier rows found.")

# ---------------- Dataset ----------------
elif page == "Dataset":
    st.header("Dataset Explorer")
    st.subheader("Data preview")
    st.dataframe(df.head(200), use_container_width=True)

    st.divider()
    st.subheader("Column information")
    info = pd.DataFrame({
        "Column": df.columns,
        "Data type": df.dtypes.astype(str).values,
        "Missing values": df.isna().sum().values,
        "Unique values": df.nunique(dropna=True).values,
    })
    st.dataframe(info, use_container_width=True)

    st.divider()
    st.subheader("Numerical summary")
    safe_call(numerical_summary, "Numerical summary", "numerical_summary", df)

    st.divider()
    st.subheader("Correlation heatmap")
    safe_call(correlation_heatmap, "Correlation heatmap", "dataset_heatmap", df)

    numeric_columns = df.select_dtypes(include="number").columns.tolist()
    if numeric_columns:
        st.divider()
        st.subheader("Column distribution")
        chosen_numeric = st.selectbox("Choose a numeric column", numeric_columns)
        safe_call(histogram, "Histogram", "dataset_histogram", df, chosen_numeric)

    st.divider()
    st.subheader("Dataset quality report")
    st.json(dataset_report(df))

    st.divider()
    st.download_button(
        "Download current dataset as CSV",
        data=convert_to_csv(df),
        file_name="insightai_dataset.csv",
        mime="text/csv",
        use_container_width=True,
    )

st.divider()
st.caption("InsightAI · AI-Powered Business Analytics Platform")
