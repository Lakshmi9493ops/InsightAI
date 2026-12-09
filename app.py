
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.linear_model import LinearRegression

# --------------------------------------------------
# PAGE SETTINGS
# --------------------------------------------------

st.set_page_config(
    page_title="InsightAI",
    page_icon="📊",
    layout="wide"
)

st.title("📊 InsightAI")
st.caption("Business Analytics and Machine Learning Dashboard")


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

def load_sample_data():
    possible_paths = [
        Path("datasets/sample_superstore.csv/SuperStoreOrders.csv"),
        Path("datasets/SuperStoreOrders.csv"),
        Path("datasets/sample_superstore.csv"),
        Path("SuperStoreOrders.csv"),
        Path("sample_superstore.csv")
    ]

    for path in possible_paths:
        if path.exists() and path.is_file():
            try:
                if path.suffix.lower() == ".xlsx":
                    return pd.read_excel(path)
                return pd.read_csv(path)
            except Exception:
                continue

    return None


def prepare_data(data):
    data = data.copy()
    data.columns = [str(col).strip() for col in data.columns]

    for col in data.columns:
        if "date" in col.lower():
            data[col] = pd.to_datetime(data[col], errors="coerce")

    for col in data.columns:
        if col.lower() in [
            "sales", "profit", "quantity", "discount"
        ]:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    return data


def find_column(data, possible_names):
    normalized = {
        str(col).lower().replace("_", "").replace(" ", ""): col
        for col in data.columns
    }

    for name in possible_names:
        key = name.lower().replace("_", "").replace(" ", "")
        if key in normalized:
            return normalized[key]

    return None


# Load default dataset
if "original_data" not in st.session_state:
    st.session_state.original_data = load_sample_data()

if "working_data" not in st.session_state:
    if st.session_state.original_data is not None:
        st.session_state.working_data = prepare_data(
            st.session_state.original_data
        )
    else:
        st.session_state.working_data = None


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("InsightAI Navigation")

section = st.sidebar.radio(
    "Select Section",
    [
        "Dashboard",
        "Analytics",
        "Machine Learning",
        "Dataset"
    ]
)

st.sidebar.divider()

uploaded_file = st.sidebar.file_uploader(
    "Upload CSV or Excel Dataset",
    type=["csv", "xlsx"]
)

if uploaded_file is not None:
    try:
        if uploaded_file.name.lower().endswith(".xlsx"):
            uploaded_data = pd.read_excel(uploaded_file)
        else:
            uploaded_data = pd.read_csv(uploaded_file)

        st.session_state.original_data = uploaded_data
        st.session_state.working_data = prepare_data(uploaded_data)
        st.sidebar.success("Dataset uploaded successfully!")

    except Exception as error:
        st.sidebar.error(f"Upload error: {error}")


if st.session_state.working_data is None:
    st.warning(
        "No dataset found. Upload a CSV or Excel file using the sidebar."
    )
    st.stop()


df = st.session_state.working_data.copy()

if df.empty:
    st.warning("The dataset is empty.")
    st.stop()


# Identify common columns
sales_col = find_column(df, ["Sales"])
profit_col = find_column(df, ["Profit"])
quantity_col = find_column(df, ["Quantity"])
date_col = find_column(df, ["Order Date", "Date"])
category_col = find_column(df, ["Category"])
region_col = find_column(df, ["Region"])
customer_col = find_column(df, ["Customer ID", "Customer Name"])
product_col = find_column(df, ["Product ID", "Product Name"])


# --------------------------------------------------
# DASHBOARD SECTION
# --------------------------------------------------

if section == "Dashboard":

    st.header("📊 Business Dashboard")
    st.write("Overview of your business performance.")

    col1, col2, col3, col4 = st.columns(4)

    total_sales = df[sales_col].sum() if sales_col else 0
    total_profit = df[profit_col].sum() if profit_col else 0
    total_orders = len(df)
    total_customers = (
        df[customer_col].nunique()
        if customer_col else 0
    )

    col1.metric("Total Sales", f"{total_sales:,.2f}")
    col2.metric("Total Profit", f"{total_profit:,.2f}")
    col3.metric("Total Records", f"{total_orders:,}")
    col4.metric("Unique Customers", f"{total_customers:,}")

    st.divider()

    if date_col and sales_col:
        chart_data = df.dropna(subset=[date_col]).copy()
        chart_data["Month"] = (
            chart_data[date_col].dt.to_period("M").astype(str)
        )

        monthly_sales = (
            chart_data.groupby("Month")[sales_col]
            .sum()
            .reset_index()
        )

        st.subheader("Monthly Sales Trend")
        fig = px.line(
            monthly_sales,
            x="Month",
            y=sales_col,
            markers=True,
            title="Sales Over Time"
        )
        st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)

    with col1:
        if category_col and sales_col:
            category_sales = (
                df.groupby(category_col)[sales_col]
                .sum()
                .reset_index()
            )

            st.subheader("Sales by Category")
            fig = px.bar(
                category_sales,
                x=category_col,
                y=sales_col,
                color=category_col
            )
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        if region_col and sales_col:
            region_sales = (
                df.groupby(region_col)[sales_col]
                .sum()
                .reset_index()
            )

            st.subheader("Sales by Region")
            fig = px.pie(
                region_sales,
                names=region_col,
                values=sales_col
            )
            st.plotly_chart(fig, use_container_width=True)


# --------------------------------------------------
# ANALYTICS SECTION
# --------------------------------------------------

elif section == "Analytics":

    st.header("📈 Business Analytics")
    st.write("Explore patterns and relationships in your business data.")

    if sales_col:
        st.subheader("Sales Statistics")
        st.write(df[sales_col].describe())

    if profit_col:
        st.subheader("Profit Statistics")
        st.write(df[profit_col].describe())

    col1, col2 = st.columns(2)

    with col1:
        if category_col and sales_col:
            st.subheader("Category Performance")

            category_analysis = (
                df.groupby(category_col)
                .agg({sales_col: "sum"})
                .reset_index()
            )

            if profit_col:
                profit_analysis = (
                    df.groupby(category_col)[profit_col]
                    .sum()
                    .reset_index()
                )
                category_analysis = category_analysis.merge(
                    profit_analysis,
                    on=category_col
                )

            st.dataframe(
                category_analysis,
                use_container_width=True
            )

            fig = px.bar(
                category_analysis,
                x=category_col,
                y=sales_col,
                title="Category Sales Comparison"
            )
            st.plotly_chart(fig, use_container_width=True)

    with col2:
        if region_col and sales_col:
            st.subheader("Regional Performance")

            region_analysis = (
                df.groupby(region_col)[sales_col]
                .sum()
                .reset_index()
            )

            st.dataframe(
                region_analysis,
                use_container_width=True
            )

            fig = px.bar(
                region_analysis,
                x=region_col,
                y=sales_col,
                title="Regional Sales Comparison"
            )
            st.plotly_chart(fig, use_container_width=True)

    st.subheader("Correlation Analysis")

    numeric_data = df.select_dtypes(include=np.number)

    if numeric_data.shape[1] >= 2:
        correlation = numeric_data.corr()

        fig = px.imshow(
            correlation,
            text_auto=True,
            aspect="auto",
            title="Correlation Heatmap"
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("At least two numeric columns are needed for correlation.")

    if customer_col and sales_col:
        st.subheader("Top Customers")

        top_customers = (
            df.groupby(customer_col)[sales_col]
            .sum()
            .sort_values(ascending=False)
            .head(10)
            .reset_index()
        )

        st.dataframe(top_customers, use_container_width=True)


# --------------------------------------------------
# MACHINE LEARNING SECTION
# --------------------------------------------------

elif section == "Machine Learning":

    st.header("🤖 Machine Learning")
    st.write("Sales prediction, forecasting and anomaly detection.")

    if not sales_col:
        st.warning("A Sales column is required for machine learning.")
        st.stop()

    # Sales prediction
    st.subheader("1. Sales Prediction")

    excluded_columns = [
        sales_col,
        date_col,
        customer_col,
        product_col
    ]

    feature_data = df.drop(
        columns=[
            col for col in excluded_columns
            if col is not None and col in df.columns
        ],
        errors="ignore"
    )

    feature_data = feature_data.select_dtypes(
        include=[np.number, "object", "category"]
    )

    feature_data = feature_data.loc[
        :, feature_data.nunique(dropna=True) > 1
    ]

    feature_data = feature_data.replace(
        [np.inf, -np.inf], np.nan
    )

    feature_data = pd.get_dummies(
        feature_data,
        drop_first=True
    )

    model_data = pd.concat(
        [feature_data, df[sales_col].rename("target")],
        axis=1
    ).dropna()

    if (
        model_data.shape[0] >= 10
        and model_data.shape[1] >= 2
    ):
        X = model_data.drop(columns=["target"])
        y = model_data["target"]

        if X.shape[1] > 0:
            X_train, X_test, y_train, y_test = train_test_split(
                X,
                y,
                test_size=0.2,
                random_state=42
            )

            model = RandomForestRegressor(
                n_estimators=100,
                random_state=42
            )

            model.fit(X_train, y_train)
            predictions = model.predict(X_test)

            mae = mean_absolute_error(y_test, predictions)
            score = r2_score(y_test, predictions)

            col1, col2 = st.columns(2)
            col1.metric("Mean Absolute Error", f"{mae:,.2f}")
            col2.metric("R² Score", f"{score:.3f}")

            prediction_results = pd.DataFrame({
                "Actual Sales": y_test.values,
                "Predicted Sales": predictions
            })

            st.write("Prediction Results")
            st.dataframe(
                prediction_results.head(20),
                use_container_width=True
            )

            fig = px.scatter(
                prediction_results,
                x="Actual Sales",
                y="Predicted Sales",
                title="Actual vs Predicted Sales"
            )
            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No suitable feature columns were found.")
    else:
        st.info(
            "Not enough usable rows or features for sales prediction."
        )

    # Sales forecasting
    st.divider()
    st.subheader("2. Sales Forecasting")

    if date_col:
        forecast_data = df.dropna(
            subset=[date_col, sales_col]
        ).copy()

        if not forecast_data.empty:
            forecast_data["Month"] = (
                forecast_data[date_col]
                .dt.to_period("M")
                .dt.to_timestamp()
            )

            monthly = (
                forecast_data.groupby("Month")[sales_col]
                .sum()
                .reset_index()
                .sort_values("Month")
            )

            if len(monthly) >= 3:
                monthly["Time"] = np.arange(len(monthly))

                forecast_model = LinearRegression()
                forecast_model.fit(
                    monthly[["Time"]],
                    monthly[sales_col]
                )

                periods = st.slider(
                    "Forecast months",
                    min_value=1,
                    max_value=12,
                    value=3
                )

                future_time = np.arange(
                    len(monthly),
                    len(monthly) + periods
                )

                future_dates = pd.date_range(
                    start=monthly["Month"].max()
                    + pd.DateOffset(months=1),
                    periods=periods,
                    freq="MS"
                )

                future_sales = forecast_model.predict(
                    future_time.reshape(-1, 1)
                )

                future = pd.DataFrame({
                    "Month": future_dates,
                    "Sales": future_sales,
                    "Type": "Forecast"
                })

                historical = monthly[["Month", sales_col]].rename(
                    columns={sales_col: "Sales"}
                )
                historical["Type"] = "Historical"

                combined = pd.concat(
                    [historical, future],
                    ignore_index=True
                )

                fig = px.line(
                    combined,
                    x="Month",
                    y="Sales",
                    color="Type",
                    markers=True,
                    title="Historical Sales and Forecast"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.dataframe(future, use_container_width=True)

            else:
                st.info(
                    "At least three months of data are needed for forecasting."
                )
        else:
            st.info("No valid dates were found.")
    else:
        st.info("A date column is needed for sales forecasting.")

    # Anomaly detection
    st.divider()
    st.subheader("3. Anomaly Detection")

    anomaly_columns = [
        col for col in [sales_col, profit_col, quantity_col]
        if col is not None
    ]

    if anomaly_columns and len(df) >= 10:
        anomaly_data = df[anomaly_columns].apply(
            pd.to_numeric,
            errors="coerce"
        ).dropna()

        if len(anomaly_data) >= 10:
            detector = IsolationForest(
                contamination=0.05,
                random_state=42
            )

            labels = detector.fit_predict(anomaly_data)

            anomaly_results = df.loc[
                anomaly_data.index
            ].copy()

            anomaly_results["Anomaly"] = np.where(
                labels == -1,
                "Anomaly",
                "Normal"
            )

            st.write(
                anomaly_results[
                    anomaly_results["Anomaly"] == "Anomaly"
                ]
            )

            st.metric(
                "Anomalies Detected",
                int((labels == -1).sum())
            )
        else:
            st.info("Not enough valid numeric records.")
    else:
        st.info("More data is needed for anomaly detection.")


# --------------------------------------------------
# DATASET SECTION
# --------------------------------------------------

# =========================
# DATASET PREVIEW
# =========================

elif page == "Dataset":

    st.title("📁 Dataset Preview")
    st.markdown("Explore your uploaded dataset, column details, and distributions.")

    if df is None or df.empty:
        st.warning("Please upload a dataset to view the preview.")
    else:

        # Dataset overview
        st.subheader("📊 Dataset Overview")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Rows", df.shape[0])

        with col2:
            st.metric("Total Columns", df.shape[1])

        with col3:
            st.metric("Missing Values", int(df.isnull().sum().sum()))

        # Dataset preview
        st.subheader("👀 Dataset Preview")
        st.dataframe(df.head(20), use_container_width=True)

        # Data types
        st.subheader("🔍 Column Information")

        column_info = pd.DataFrame({
            "Column Name": df.columns,
            "Data Type": df.dtypes.astype(str).values,
            "Missing Values": df.isnull().sum().values,
            "Unique Values": df.nunique().values
        })

        st.dataframe(column_info, use_container_width=True)

        # Statistical summary
        st.subheader("📈 Statistical Summary")

        st.dataframe(
            df.describe(include="all").transpose(),
            use_container_width=True
        )

        # Histogram
        st.subheader("📊 Histogram")

        numeric_columns = df.select_dtypes(include=["number"]).columns.tolist()

        if numeric_columns:

            selected_column = st.selectbox(
                "Select a column for histogram",
                numeric_columns
            )

            try:
                import plotly.express as px

                histogram_data = df[[selected_column]].dropna()

                if not histogram_data.empty:
                    fig = px.histogram(
                        histogram_data,
                        x=selected_column,
                        nbins=30,
                        title=f"Distribution of {selected_column}",
                        labels={selected_column: selected_column}
                    )

                    fig.update_layout(
                        template="plotly_white",
                        height=450,
                        xaxis_title=selected_column,
                        yaxis_title="Frequency"
                    )

                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No valid numeric values available for this column.")

            except Exception as e:
                st.error(f"Histogram error: {e}")

        else:
            st.info("No numeric columns found. Histogram cannot be generated.")

        # Missing value analysis
        st.subheader("🧹 Missing Value Analysis")

        missing_data = df.isnull().sum()
        missing_data = missing_data[missing_data > 0]

        if not missing_data.empty:
            missing_df = missing_data.reset_index()
            missing_df.columns = ["Column", "Missing Values"]

            st.bar_chart(
                missing_df.set_index("Column")
            )
        else:
            st.success("No missing values found in the dataset.")
