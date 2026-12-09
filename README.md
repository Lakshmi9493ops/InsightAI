# InsightAI – AI-Powered Business Analytics

InsightAI is a Streamlit dashboard for exploring business datasets. It includes KPI summaries, interactive charts, data cleaning, correlations, customer/product segmentation, sales prediction, forecasting, anomaly detection, and CSV export.

## 1. Requirements
- Python 3.10 or newer
- Git (optional)

## 2. Install and run (Windows)
Open Command Prompt in the project folder:

```cmd
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## 3. Use the application
- The bundled Superstore sample dataset loads automatically.
- Upload a CSV or XLSX file from the sidebar to use your own data.
- Use the sidebar navigation to switch between Dashboard, Analytics, Machine Learning, and Dataset.
- The data-cleaning panel allows applying changes to the current working copy. Use Reset to restore the original uploaded/sample data.

## 4. Expected columns
The sample dataset includes fields such as `order_id`, `order_date`, `customer_name`, `region`, `category`, `product_name`, `sales`, `quantity`, `discount`, and `profit`.

Some visualizations and ML functions require specific columns. If your uploaded dataset does not contain them, the app displays an availability message rather than inventing a result.

## 5. Notes
- The sales prediction model is a basic linear-regression demonstration, not a guaranteed business forecast.
- Forecasts are simple trend estimates and should be interpreted cautiously.
- Do not upload confidential or personally identifying customer information to services unless you have permission.
