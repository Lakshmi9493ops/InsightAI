import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

FEATURES = ["quantity", "discount", "profit"]

def train_sales_model(df):
    required = FEATURES + ["sales"]
    if not set(required).issubset(df.columns):
        return None, None
    temp = df[required].copy()
    for col in required:
        temp[col] = pd.to_numeric(temp[col], errors="coerce")
    temp = temp.dropna()
    if len(temp) < 2:
        return None, None
    X = temp[FEATURES]
    y = temp["sales"]
    model = LinearRegression()
    model.fit(X, y)
    predictions = model.predict(X)
    score = float(r2_score(y, predictions)) if len(temp) > 1 else 0.0
    return model, score

def predict_sales(model, quantity, discount, profit):
    prediction = model.predict(pd.DataFrame(
        [[quantity, discount, profit]], columns=FEATURES
    ))
    return round(float(prediction[0]), 2)
