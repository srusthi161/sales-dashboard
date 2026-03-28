import pandas as pd

def load_data():
    df = pd.read_csv("data/sales.csv")
    df['Date'] = pd.to_datetime(df['Date'])
    df['Revenue'] = df['Quantity'] * df['Price']
    df['Cost_Total'] = df['Quantity'] * df['Cost']
    df['Profit'] = df['Revenue'] - df['Cost_Total']
    df['Month'] = df['Date'].dt.to_period('M').astype(str)
    return df