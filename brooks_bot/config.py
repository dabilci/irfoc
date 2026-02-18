# ============================================
# Al Brooks Trading Bot — Konfigürasyon
# ============================================

import os
from dotenv import load_dotenv

# .env dosyasını yükle
load_dotenv()

# Telegram Bot Ayarları
# .env dosyasından token'ı oku
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "BURAYA_TOKEN_YAPISTIRIN")

# Telegram Chat ID (botu başlattıktan sonra /start yazın, ID otomatik alınacak)
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", None)

# ============================================
# Trading Ayarları
# ============================================
SYMBOL = "BTCUSDT"
INTERVAL = "15m"       # Binance interval kodu (15 dakikalık — 20dk yok, en yakını 15dk)
INTERVAL_LABEL = "15M"  # Gösterim etiketi
CANDLE_COUNT = 80       # Çekilecek mum sayısı
EMA_PERIOD = 20         # EMA periyodu
CHART_BARS = 50         # Grafikte gösterilecek bar sayısı
LABELED_BARS = 15       # Numaralandırılacak son bar sayısı

# ============================================
# Zamanlama
# ============================================
ANALYSIS_INTERVAL_MINUTES = 20  # Kaç dakikada bir analiz gönderilsin

# ============================================
# Dosya Yolları
# ============================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FIGURES_DIR = os.path.join(BASE_DIR, "figures")
CHART_OUTPUT_PATH = os.path.join(BASE_DIR, "latest_chart.png")
