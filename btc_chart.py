import requests
import pandas as pd
import mplfinance as mpf
import matplotlib.pyplot as plt
from datetime import datetime
import os

# Fetch BTC/USDT 1H klines from Binance
url = "https://api.binance.com/api/v3/klines"
params = {
    "symbol": "BTCUSDT",
    "interval": "1h",
    "limit": 60  # Last 60 bars for context
}

response = requests.get(url, params=params)
data = response.json()

# Parse into DataFrame
df = pd.DataFrame(data, columns=[
    'Open time', 'Open', 'High', 'Low', 'Close', 'Volume',
    'Close time', 'Quote asset volume', 'Number of trades',
    'Taker buy base', 'Taker buy quote', 'Ignore'
])

df['Open'] = df['Open'].astype(float)
df['High'] = df['High'].astype(float)
df['Low'] = df['Low'].astype(float)
df['Close'] = df['Close'].astype(float)
df['Volume'] = df['Volume'].astype(float)
df['Date'] = pd.to_datetime(df['Open time'], unit='ms')
df.set_index('Date', inplace=True)

# Calculate 20 EMA
df['EMA20'] = df['Close'].ewm(span=20, adjust=False).mean()

# Print last 15 bars data for analysis
print("=" * 80)
print("BTC/USDT H1 - LAST 15 BARS DATA")
print("=" * 80)
last_bars = df.tail(15).copy()
last_bars['Bar#'] = range(len(last_bars) - 14, len(last_bars) + 1)
last_bars['Body'] = abs(last_bars['Close'] - last_bars['Open'])
last_bars['Range'] = last_bars['High'] - last_bars['Low']
last_bars['UpperWick'] = last_bars.apply(
    lambda r: r['High'] - max(r['Open'], r['Close']), axis=1
)
last_bars['LowerWick'] = last_bars.apply(
    lambda r: min(r['Open'], r['Close']) - r['Low'], axis=1
)
last_bars['Type'] = last_bars.apply(
    lambda r: 'BULL' if r['Close'] > r['Open'] else ('BEAR' if r['Close'] < r['Open'] else 'DOJI'), axis=1
)
last_bars['BodyPct'] = (last_bars['Body'] / last_bars['Range'] * 100).round(1)

for _, row in last_bars.iterrows():
    bar_num = int(row['Bar#'])
    label = " (CURRENT/LIVE)" if bar_num == len(last_bars) else ""
    print(f"\nBar #{bar_num}{label}:")
    print(f"  O: {row['Open']:.2f}  H: {row['High']:.2f}  L: {row['Low']:.2f}  C: {row['Close']:.2f}")
    print(f"  Type: {row['Type']}  |  Body: {row['Body']:.2f}  |  Range: {row['Range']:.2f}  |  Body%: {row['BodyPct']}%")
    print(f"  UpperWick: {row['UpperWick']:.2f}  |  LowerWick: {row['LowerWick']:.2f}")
    print(f"  EMA20: {row['EMA20']:.2f}  |  Price vs EMA: {'ABOVE' if row['Close'] > row['EMA20'] else 'BELOW'}")

print("\n" + "=" * 80)
print(f"Current Price: {df['Close'].iloc[-1]:.2f}")
print(f"Current EMA20: {df['EMA20'].iloc[-1]:.2f}")
print(f"Distance from EMA: {((df['Close'].iloc[-1] - df['EMA20'].iloc[-1]) / df['EMA20'].iloc[-1] * 100):.2f}%")
print("=" * 80)

# Generate the chart - show last 40 bars
chart_df = df.tail(40).copy()

# EMA as addplot
ema_plot = mpf.make_addplot(chart_df['EMA20'], color='royalblue', width=2)

# Custom style
mc = mpf.make_marketcolors(
    up='#26a69a', down='#ef5350',
    edge={'up': '#26a69a', 'down': '#ef5350'},
    wick={'up': '#26a69a', 'down': '#ef5350'},
    volume='in'
)
s = mpf.make_mpf_style(
    marketcolors=mc,
    gridstyle='--',
    gridcolor='#2a2a2a',
    facecolor='#1a1a2e',
    edgecolor='#1a1a2e',
    figcolor='#1a1a2e',
    rc={'axes.labelcolor': 'white', 'xtick.color': 'white', 'ytick.color': 'white'}
)

save_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'btc_h1_chart.png')

fig, axes = mpf.plot(
    chart_df,
    type='candle',
    style=s,
    addplot=ema_plot,
    volume=True,
    title='\n',
    figsize=(16, 9),
    returnfig=True,
    tight_layout=True
)

# Add title manually
axes[0].set_title('BTC/USDT H1 - Price Action Analysis', color='white', fontsize=16, fontweight='bold', pad=15)

# Number the last 15 bars
num_bars_to_label = 15
start_idx = len(chart_df) - num_bars_to_label
for i in range(num_bars_to_label):
    idx = start_idx + i
    bar_num = i + 1
    y_pos = chart_df['Low'].iloc[idx] - (chart_df['High'].max() - chart_df['Low'].min()) * 0.03
    label = str(bar_num)
    if i == num_bars_to_label - 1:
        label = f"{bar_num}★"
    axes[0].annotate(
        label, (idx, y_pos),
        ha='center', va='top',
        fontsize=8, fontweight='bold',
        color='#FFD700' if i == num_bars_to_label - 1 else '#AAAAAA'
    )

# Mark current bar
last_idx = len(chart_df) - 1
axes[0].annotate(
    'LIVE', (last_idx, chart_df['High'].iloc[-1] + (chart_df['High'].max() - chart_df['Low'].min()) * 0.02),
    ha='center', va='bottom',
    fontsize=9, fontweight='bold',
    color='#FFD700',
    bbox=dict(boxstyle='round,pad=0.3', facecolor='#333333', edgecolor='#FFD700', alpha=0.8)
)

fig.savefig(save_path, dpi=150, bbox_inches='tight', facecolor='#1a1a2e')
print(f"\nChart saved to: {save_path}")
plt.close()
