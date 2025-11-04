import pandas as pd
import yfinance as yf
import mplfinance as mpf
import os
import plotly.graph_objects as go

# os.system('cls')   # since you're on Windows

# Parameters
symbol = "^GSPC"   # S&P 500 index ticker in Yahoo Finance
start_date = "1995-01-01"
end_date = "2025-09-14"   # or any recent date

# Download data
df = yf.download(symbol, start=start_date, end=end_date, interval="1d")

# Flatten MultiIndex if present
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)

print(df.tail())

# Drop missing rows (important!)
df = df.dropna()

# Ensure datetime index is timezone-naive
df.index = pd.to_datetime(df.index).tz_localize(None)

# Force numeric types on OHLCV columns
ohlc_cols = ["Close", "High", "Low", "Open", "Volume"]

# Convert everything to float
for col in df.columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Drop rows with NaN after conversion
df = df.dropna()

# Compute EMA (for example 50-day EMA)
ema_period = 200
df[f"EMA_{ema_period}"] = df['Close'].ewm(span=ema_period, adjust=False).mean()

# To plot:
# Use mplfinance, where we provide the dataframe with OHLC & volume; and add EMA line
add_plots = [
    mpf.make_addplot(df[f"EMA_{ema_period}"], color='blue', width=1.0)
]

print(df.dtypes)
# print(df.head())
# print(df.tail())
print(df.isna().sum())

# mpf.plot(
#     df,
#     type='candle',
#     style='yahoo',        # or 'classic', 'default', etc.
#     title=f"S&P 500 Candlestick chart with {ema_period}-day EMA",
#     ylabel='Price',
#     volume=False,         # set True if you want volume bars
#     addplot=add_plots,
#     figsize=(12,8)
# )

# Create candlestick chart
fig = go.Figure(data=[
    go.Candlestick(
        x=df.index,
        open=df["Open"],
        high=df["High"],
        low=df["Low"],
        close=df["Close"],
        name="Candlestick"
    ),
    go.Scatter(
        x=df.index,
        y=df[f"EMA_{ema_period}"],
        mode="lines",
        line=dict(color="blue", width=1.5),
        name=f"EMA {ema_period}"
    )
])

# Layout
fig.update_layout(
    title=f"S&P 500 with {ema_period}-day EMA",
    xaxis_title="Date",
    yaxis_title="Price",
    xaxis_rangeslider_visible=False,
    hovermode="x unified"   # shows price + EMA together when hovering
)

fig.show()