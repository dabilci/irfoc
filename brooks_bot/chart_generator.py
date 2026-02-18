# ============================================
# BTC/USDT Chart Üretici
# mplfinance ile grafik oluşturma
# ============================================

import requests
import pandas as pd
import mplfinance as mpf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from brooks_bot.config import (
    SYMBOL, INTERVAL, INTERVAL_LABEL, CANDLE_COUNT,
    EMA_PERIOD, CHART_BARS, LABELED_BARS, CHART_OUTPUT_PATH
)


def fetch_data():
    """Binance'dan OHLCV verisini çek ve DataFrame olarak döndür."""
    url = "https://api.binance.com/api/v3/klines"
    params = {
        "symbol": SYMBOL,
        "interval": INTERVAL,
        "limit": CANDLE_COUNT
    }

    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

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

    # 20 EMA
    df['EMA20'] = df['Close'].ewm(span=EMA_PERIOD, adjust=False).mean()

    return df


def generate_chart(df, output_path=None):
    """mplfinance ile grafik oluştur ve kaydet."""
    if output_path is None:
        output_path = CHART_OUTPUT_PATH

    chart_df = df.tail(CHART_BARS).copy()

    # EMA addplot
    ema_plot = mpf.make_addplot(chart_df['EMA20'], color='royalblue', width=2)

    # Koyu tema stili
    mc = mpf.make_marketcolors(
        up='#26a69a', down='#ef5350',
        edge={'up': '#26a69a', 'down': '#ef5350'},
        wick={'up': '#26a69a', 'down': '#ef5350'},
        volume='in'
    )
    style = mpf.make_mpf_style(
        marketcolors=mc,
        gridstyle='--',
        gridcolor='#2a2a2a',
        facecolor='#1a1a2e',
        edgecolor='#1a1a2e',
        figcolor='#1a1a2e',
        rc={'axes.labelcolor': 'white', 'xtick.color': 'white', 'ytick.color': 'white'}
    )

    fig, axes = mpf.plot(
        chart_df,
        type='candle',
        style=style,
        addplot=ema_plot,
        volume=True,
        title='\n',
        figsize=(16, 9),
        returnfig=True,
        tight_layout=True
    )

    pair_label = f"{SYMBOL[:3]}/{SYMBOL[3:]}"
    axes[0].set_title(
        f'{pair_label} {INTERVAL_LABEL} — Al Brooks Analiz',
        color='white', fontsize=16, fontweight='bold', pad=15
    )

    # Son barları numaralandır
    n = LABELED_BARS
    start_idx = len(chart_df) - n
    price_range = chart_df['High'].max() - chart_df['Low'].min()

    for i in range(n):
        idx = start_idx + i
        bar_num = i + 1
        y_pos = chart_df['Low'].iloc[idx] - price_range * 0.03

        if i == n - 1:
            label = f"{bar_num}★"
            color = '#FFD700'
        else:
            label = str(bar_num)
            color = '#AAAAAA'

        axes[0].annotate(
            label, (idx, y_pos),
            ha='center', va='top',
            fontsize=8, fontweight='bold', color=color
        )

    # LIVE etiketi
    last_idx = len(chart_df) - 1
    axes[0].annotate(
        'LIVE',
        (last_idx, chart_df['High'].iloc[-1] + price_range * 0.02),
        ha='center', va='bottom',
        fontsize=9, fontweight='bold', color='#FFD700',
        bbox=dict(boxstyle='round,pad=0.3', facecolor='#333333',
                  edgecolor='#FFD700', alpha=0.8)
    )

    fig.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='#1a1a2e')
    plt.close(fig)

    return output_path
