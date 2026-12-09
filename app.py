
import streamlit as st
import pandas as pd
import inspect

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="InsightAI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# BACKEND IMPORTS
# =====================================================

from backend.loader import load_dataset

from backend.cleaning import (
    remove_duplicates,
    remove_missing_values,
    fill_missing_values
)

from backend.converter import convert_numeric
from backend.correlation_insights import strongest_correlations
from backend.report import dataset_report
from backend.summary import dataset_summary
from backend.kpi import calculate_kpis
from backend.exporter import convert_to_csv

from backend.eda import (
    numerical_summary,
    correlation_heatmap,
    histogram
)

from backend.charts import (
    sales_by_category,
    sales_by_region,
    monthly_sales_trend,
    profit_by_category,
    sales_by_segment,
    sales_by_market,
    sales_by_year,
    sales_by_ship_mode,
    sales_by_priority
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

from backend.ml_sales_prediction import (
    train_sales_model,
    predict_sales
)

# =====================================================
# HELPER FUNCTION
# =====================================================

def show_chart(function, df, title, key):

    try:
        result = function(df)

        if result is not None:
            if isinstance(result, pd.DataFrame):
                st.dataframe(result, use_container_width=True)
            else:
                st.plotly_chart(
                    result,
                    use_container_width=True,
                    key=key
                )
        else:
            st.info(f"{title} is not available for this dataset.")

    except Exception as e:
        st.warning(f"{title} could not be displayed: {e}")


def show_dataframe_result(result, title):

    if isinstance(result, pd.DataFrame):
        st.subheader(title)
        st.dataframe(result, use_container_width=True)

    elif result is not None:
        st.subheader(title)
        st.write(result)

    else:
        st.info(f"{title} is not available.")


# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.title("📊 InsightAI")
st.sidebar.caption("AI-Powered Business Analytics")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Analytics",
        "Machine Learning",
        "Dataset"
    ]
)

st.sidebar.divider()

# =====================================================
# MAIN TITLE
# =====================================================

st.title("📊 InsightAI")
st.caption("AI-Powered Business Analytics Platform")
st.divider()

# =====================================================
# DATASET UPLOAD
# =====================================================

uploaded_file = st.file_uploader(
    "📂 Upload CSV or Excel Dataset",
    type=["csv", "xlsx"],
    key="dataset_upload"
)

if uploaded_file is None:
    st.info("Please upload a CSV or Excel file to continue.")
    st.stop()

# =====================================================
# LOAD DATASET
# =====================================================

try:
    loaded_df = load_dataset(uploaded_file)

    if not isinstance(loaded_df, pd.DataFrame):
        st.error("The dataset loader did not return a valid DataFrame.")
        st.stop()

    if loaded_df.empty:
        st.error("The uploaded dataset is empty.")
        st.stop()

except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()

# Keep the original loaded dataset
df = loaded_df.copy()

# =====================================================
# SIDEBAR FILTERS
# =====================================================

st.sidebar.header("🔎 Dashboard Filters")

if "region" in df.columns:

    regions = sorted(df["region"].dropna().unique().tolist())

    selected_region = st.sidebar.selectbox(
        "Select Region",
        ["All"] + regions
    )

    if selected_region != "All":
        df = df[df["region"] == selected_region]

if "category" in df.columns:

    categories = sorted(df["category"].dropna().unique().tolist())

    selected_category = st.sidebar.selectbox(
        "Select Category",
        ["All"] + categories
    )

    if selected_category != "All":
        df = df[df["category"] == selected_category]

if df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

st.sidebar.success(f"{len(df)} records selected")

# =====================================================
# DATA CLEANING
# =====================================================

with st.expander("🧹 Data Cleaning", expanded=False):

    c1, c2, c3 = st.columns(3)

    with c1:
        remove_dup = st.checkbox("Remove Duplicates")

    with c2:
        remove_null = st.checkbox("Remove Missing Values")

    with c3:
        fill_method = st.selectbox(
            "Fill Missing Values",
            ["None", "Mean", "Median", "Mode"]
        )

    if remove_dup:
        try:
            df, _ = remove_duplicates(df)
            st.success("Duplicate rows removed.")
        except Exception as e:
            st.warning(f"Duplicate removal failed: {e}")

    if remove_null:
        try:
            df, _ = remove_missing_values(df)
            st.success("Rows with missing values removed.")
        except Exception as e:
            st.warning(f"Missing value removal failed: {e}")

    if fill_method != "None":
        try:
            df = fill_missing_values(df, fill_method)
            st.success(f"Missing values processed using {fill_method}.")
        except Exception as e:
            st.warning(f"Filling missing values failed: {e}")

# =====================================================
# COLUMN CONVERSION
# =====================================================

with st.expander("🔄 Convert Column to Numeric"):

    selected_column = st.selectbox(
        "Select Column",
        df.columns.tolist()
    )

    if st.button("Convert Column"):

        try:
            df = convert_numeric(df, selected_column)
            st.success(f"{selected_column} converted successfully.")

        except Exception as e:
            st.error(f"Conversion failed: {e}")

# =====================================================
# DASHBOARD PAGE
# =====================================================

if page == "Dashboard":

    st.header("📊 Executive Dashboard")

    try:
        kpi = calculate_kpis(df)

        if not isinstance(kpi, dict):
            raise ValueError("KPI function did not return a dictionary.")

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            st.metric(
                "💰 Total Sales",
                f"${kpi.get('sales', 0):,.2f}"
            )

        with c2:
            st.metric(
                "📈 Total Profit",
                f"${kpi.get('profit', 0):,.2f}"
            )

        with c3:
            st.metric(
                "📦 Total Orders",
                kpi.get("orders", 0)
            )

        with c4:
            st.metric(
                "🌍 Countries",
                kpi.get("countries", 0)
            )

    except Exception as e:
        st.warning(f"Unable to calculate KPIs: {e}")

    st.divider()

    # Business Health Score
    st.subheader("⭐ Business Health Score")

    try:
        score = dashboard_score(df)
        st.metric("Overall Dashboard Score", score)

    except Exception as e:
        st.warning(f"Unable to calculate dashboard score: {e}")

    st.divider()

    # Dataset Summary
    st.subheader("📑 Dataset Summary")

    try:
        summary = dataset_summary(df)

        if isinstance(summary, dict):

            s1, s2, s3, s4, s5 = st.columns(5)

            with s1:
                st.metric("Rows", summary.get("rows", 0))

            with s2:
                st.metric("Columns", summary.get("columns", 0))

            with s3:
                st.metric("Numeric", summary.get("numeric", 0))

            with s4:
                st.metric("Text", summary.get("text", 0))

            with s5:
                st.metric("Date", summary.get("date", 0))

    except Exception as e:
        st.warning(f"Dataset summary failed: {e}")

    st.divider()

    # Business Insights
    st.subheader("🤖 AI Business Insights")

    try:
        insights = business_insights(df)

        if insights:
            for item in insights:
                st.success(str(item))
        else:
            st.info("No business insights available.")

    except Exception as e:
        st.warning(f"Business insights failed: {e}")


# =====================================================
# ANALYTICS PAGE
# =====================================================

elif page == "Analytics":

    st.header("📈 Business Analytics")

    charts = [
        ("Sales by Category", sales_by_category),
        ("Sales by Region", sales_by_region),
        ("Monthly Sales Trend", monthly_sales_trend),
        ("Profit by Category", profit_by_category),
        ("Top Products", top_products),
        ("Top Customers", top_customers),
        ("Sales by Segment", sales_by_segment),
        ("Sales by Market", sales_by_market),
        ("Sales by Year", sales_by_year),
        ("Sales by Ship Mode", sales_by_ship_mode),
        ("Sales by Priority", sales_by_priority),
        ("Top States", top_states),
        ("Top Countries", top_countries)
    ]

    for index, (title, function) in enumerate(charts):

        with st.expander(f"📊 {title}", expanded=True):

            show_chart(
                function,
                df,
                title,
                f"analytics_chart_{index}"
            )

    st.divider()

    st.subheader("🔗 Strongest Correlations")

    try:
        corr_df = strongest_correlations(df)
        show_dataframe_result(corr_df, "Correlation Results")

    except Exception as e:
        st.warning(f"Correlation analysis failed: {e}")

    st.divider()

    st.subheader("👥 Customer Segmentation")

    show_chart(
        customer_segmentation,
        df,
        "Customer Segmentation",
        "customer_segmentation_chart"
    )

    st.divider()

    st.subheader("📦 Product Segmentation")

    show_chart(
        product_segmentation,
        df,
        "Product Segmentation",
        "product_segmentation_chart"
    )


# =====================================================
# MACHINE LEARNING PAGE
# =====================================================

elif page == "Machine Learning":

    st.header("🤖 Machine Learning Center")

    st.subheader("🔮 Sales Prediction")

    st.write("Train and use your sales prediction model.")

    if st.button("Train Sales Prediction Model"):

        try:
            model = train_sales_model(df)

            st.session_state["sales_model"] = model

            st.success("Model training completed.")

        except Exception as e:
            st.error(f"Model training failed: {e}")

    if "sales_model" in st.session_state:

        st.info("Sales prediction model is available.")

        st.write("Prediction input depends on your model's required features.")

        try:
            st.write(
                "Model object:",
                type(st.session_state["sales_model"]).__name__
            )

        except Exception as e:
            st.warning(f"Model display failed: {e}")

    st.divider()

    # Sales Forecasting
    st.subheader("📈 Sales Forecasting")

    if st.button("Generate Sales Forecast"):

        try:
            forecast = sales_forecast(df)
            show_dataframe_result(forecast, "Sales Forecast Results")

        except Exception as e:
            st.error(f"Forecasting failed: {e}")

    st.divider()

    # Anomaly Detection
    st.subheader("🚨 Sales Anomaly Detection")

    if st.button("Detect Sales Anomalies"):

        try:
            anomalies = detect_sales_outliers(df)
            show_dataframe_result(anomalies, "Anomaly Detection Results")

        except Exception as e:
            st.error(f"Anomaly detection failed: {e}")


# =====================================================
# DATASET PAGE
# =====================================================

elif page == "Dataset":

    st.header("📂 Dataset Explorer")

    st.subheader("Dataset Preview")

    st.dataframe(
        df.head(100),
        use_container_width=True
    )

    st.divider()

    st.subheader("Dataset Information")

    info = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Unique Values": df.nunique().values
    })

    st.dataframe(info, use_container_width=True)

    st.divider()

    st.subheader("📊 Numerical Summary")

    try:
        numerical = numerical_summary(df)
        show_dataframe_result(numerical, "Numerical Summary")

    except Exception as e:
        st.warning(f"Numerical summary failed: {e}")

    st.divider()

    st.subheader("🔗 Correlation Heatmap")

    show_chart(
        correlation_heatmap,
        df,
        "Correlation Heatmap",
        "dataset_correlation_heatmap"
    )

    st.divider()

    st.subheader("📉 Histogram")

    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    if numeric_columns:

        selected_numeric = st.selectbox(
            "Select Numeric Column",
            numeric_columns
        )

        try:
            histogram_result = histogram(df, selected_numeric)

            if histogram_result is not None:
                if isinstance(histogram_result, pd.DataFrame):
                    st.dataframe(histogram_result, use_container_width=True)
                else:
                    st.plotly_chart(
                        histogram_result,
                        use_container_width=True,
                        key="dataset_histogram"
                    )
            else:
                st.info("Histogram is unavailable.")

        except Exception as e:
            st.warning(f"Histogram failed: {e}")

    else:
        st.info("No numeric columns available.")

    st.divider()

    st.subheader("📄 Dataset Report")

    try:
        report = dataset_report(df)
        st.json(report)

    except Exception as e:
        st.warning(f"Dataset report failed: {e}")

    st.divider()

    st.subheader("⬇️ Download Dataset")

    try:
        csv_data = convert_to_csv(df)

        st.download_button(
            label="Download Cleaned Dataset CSV",
            data=csv_data,
            file_name="insightai_cleaned_dataset.csv",
            mime="text/csv"
        )

    except Exception as e:
        st.warning(f"CSV export failed: {e}")


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption(
    "InsightAI | AI-Powered Business Analytics Platform"
)
