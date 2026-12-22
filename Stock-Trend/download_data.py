"""Download AAPL stock data using yfinance."""
import yfinance as yf
import pandas as pd

# Download AAPL data from 2016 to end of 2025
ticker = yf.Ticker("AAPL")
df = ticker.history(start="2016-01-01", end="2025-12-31", interval="1d")

# Reset index to get Date as a column
df = df.reset_index()

# Rename columns to match expected format
df = df.rename(columns={'Date': 'Date', 'Open': 'Open', 'High': 'High',
                        'Low': 'Low', 'Close': 'Close', 'Volume': 'Volume'})

# Keep only required columns
df = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]

# Save to CSV
df.to_csv('aapl_us_d.csv', index=False)
print(f"Downloaded {len(df)} rows of AAPL data")
print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")
