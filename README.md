# 🤖 Al Brooks Trading Bot

BTC/USDT 15 dakikalık grafiği analiz ederek **Al Brooks Price Action** formasyonlarını otomatik tespit eden ve Telegram üzerinden sinyal gönderen bot.

## ✨ Özellikler

- 📊 Binance'dan gerçek zamanlı BTC/USDT verisi çekme
- 🕯️ mplfinance ile profesyonel mum grafik oluşturma (EMA20 dahil)
- 🔍 Al Brooks formasyonlarını otomatik tespit etme (Spike & Channel, Double Top/Bottom, Wedge, EMA Pullback, Barbwire vb.)
- 📖 Kitaptaki figürlerle eşleştirme ve olasılık analizi
- 💰 Brooks tarzı işlem planı önerisi (giriş, stop, hedef seviyeleri)
- ⏰ Her 20 dakikada bir otomatik analiz
- 📱 Telegram üzerinden anlık bildirim

---

## 🚀 Kurulum

### 1. Depoyu Klonlayın

```bash
git clone https://github.com/KULLANICI_ADINIZ/al-brooks-bot.git
cd al-brooks-bot
```

### 2. Python Sanal Ortam Oluşturun (Önerilir)

```bash
python -m venv venv
```

**Aktifleştirme:**

- **Windows:**
  ```bash
  venv\Scripts\activate
  ```
- **macOS/Linux:**
  ```bash
  source venv/bin/activate
  ```

### 3. Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

### 4. `.env` Dosyasını Oluşturun

Proje kök dizininde `.env.example` dosyasını kopyalayın:

```bash
copy .env.example .env        # Windows
# veya
cp .env.example .env          # macOS/Linux
```

`.env` dosyasını açıp **Telegram Bot Token**'ınızı yapıştırın:

```
TELEGRAM_BOT_TOKEN=BURAYA_BOTFATHER_DAN_ALDIGINIZ_TOKENI_YAPISTIRIN
```

> **Bot Token Nasıl Alınır?**
> 1. Telegram'da [@BotFather](https://t.me/BotFather)'a gidin
> 2. `/newbot` yazın
> 3. Bot adı ve kullanıcı adı belirleyin
> 4. Size verilen token'ı `.env` dosyasına yapıştırın

### 5. Botu Çalıştırın

```bash
python run_bot.py
```

### 6. Telegram'da Botu Başlatın

Telegram'da botunuza gidin ve `/start` yazın. ✅

---

## 📋 Telegram Komutları

| Komut     | Açıklama                        |
| --------- | ------------------------------- |
| `/start`  | Botu başlat ve kayıt ol        |
| `/analiz` | Anlık analiz al                 |
| `/help`   | Yardım mesajını göster          |

---

## 📁 Proje Yapısı

```
al-brooks-bot/
├── run_bot.py                  # Ana çalıştırma dosyası
├── requirements.txt            # Python bağımlılıkları
├── .env.example                # Ortam değişkenleri şablonu
├── .gitignore                  # Git'e dahil edilmeyecek dosyalar
├── brooks_bot/
│   ├── __init__.py
│   ├── config.py               # Konfigürasyon ayarları
│   ├── bot.py                  # Telegram bot mantığı + zamanlayıcı
│   ├── chart_generator.py      # Mum grafik oluşturucu
│   ├── pattern_detector.py     # Formasyon tespit motoru
│   ├── analyzer.py             # Analiz mesajı üretici
│   ├── figure_db.py            # Al Brooks figür veritabanı
│   └── figures/                # Figür görselleri
└── README.md
```

---

## ⚙️ Yapılandırma

`brooks_bot/config.py` dosyasından aşağıdaki ayarları değiştirebilirsiniz:

| Ayar                       | Varsayılan | Açıklama                                |
| -------------------------- | ---------- | --------------------------------------- |
| `SYMBOL`                   | `BTCUSDT`  | İzlenecek kripto çifti                  |
| `INTERVAL`                 | `15m`      | Mum zaman dilimi                        |
| `ANALYSIS_INTERVAL_MINUTES`| `20`       | Otomatik analiz sıklığı (dakika)        |
| `CANDLE_COUNT`             | `80`       | Çekilecek mum sayısı                    |
| `EMA_PERIOD`               | `20`       | EMA periyodu                            |

---

## 📌 Gereksinimler

- Python 3.10+
- İnternet bağlantısı (Binance API + Telegram API)
