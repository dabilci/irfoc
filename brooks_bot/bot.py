# ============================================
# Al Brooks Trading Bot — Telegram Bot
# Mesaj gönderimi + zamanlayıcı
# ============================================

import asyncio
import logging
import os
import sys
import traceback
from datetime import datetime

from telegram import Update, Bot
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

from brooks_bot.config import (
    TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID,
    ANALYSIS_INTERVAL_MINUTES, CHART_OUTPUT_PATH, INTERVAL_LABEL
)
from brooks_bot.chart_generator import fetch_data, generate_chart
from brooks_bot.pattern_detector import PatternDetector
from brooks_bot.analyzer import generate_analysis_message

# Logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Chat ID'leri sakla (birden fazla kullanıcı olabilir)
registered_chats = set()
if TELEGRAM_CHAT_ID:
    registered_chats.add(int(TELEGRAM_CHAT_ID))


# =============================================
# ANALİZ FONKSİYONU
# =============================================
def run_analysis():
    """
    Tam analiz döngüsü:
    1. Veri çek
    2. Grafik oluştur
    3. Formasyon tespiti
    4. Analiz mesajı üret
    Returns: (message_text, chart_path, figure_image_path)
    """
    logger.info("Analiz başlatılıyor...")

    # 1. Veri çek
    df = fetch_data()
    logger.info(f"Veri çekildi: {len(df)} bar, son fiyat: ${df['Close'].iloc[-1]:,.0f}")

    # 2. Grafik oluştur
    chart_path = generate_chart(df)
    logger.info(f"Grafik oluşturuldu: {chart_path}")

    # 3. Formasyon tespiti
    detector = PatternDetector(df)
    patterns = detector.detect_all()
    levels = detector.get_key_levels()
    logger.info(f"Tespit edilen formasyonlar: {[p['figure_id'] for p in patterns]}")

    # 4. Analiz mesajı
    message, fig_image = generate_analysis_message(patterns, levels)
    logger.info("Analiz mesajı oluşturuldu.")

    return message, chart_path, fig_image


# =============================================
# TELEGRAM KOMUTLARI
# =============================================
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Bot başlatıldığında çalışır."""
    chat_id = update.effective_chat.id
    registered_chats.add(chat_id)

    await update.message.reply_text(
        f"🤖 <b>Al Brooks Trading Bot</b> aktif!\n\n"
        f"📊 Her {ANALYSIS_INTERVAL_MINUTES} dakikada bir otomatik analiz gönderilecek.\n"
        f"📌 Manuel analiz için /analiz yazın.\n"
        f"ℹ️ Chat ID: <code>{chat_id}</code>\n\n"
        f"<i>Zaman dilimi: {INTERVAL_LABEL}</i>",
        parse_mode='HTML'
    )
    logger.info(f"Yeni kullanıcı kayıt: chat_id={chat_id}")


async def analyze_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Manuel analiz komutu."""
    chat_id = update.effective_chat.id
    registered_chats.add(chat_id)

    await update.message.reply_text("🔄 Analiz yapılıyor, lütfen bekleyin...")

    try:
        message, chart_path, fig_image = run_analysis()

        # Grafik gönder
        if chart_path and os.path.exists(chart_path):
            with open(chart_path, 'rb') as photo:
                await context.bot.send_photo(
                    chat_id=chat_id,
                    photo=photo,
                    caption=f"📊 BTC/USDT {INTERVAL_LABEL} Grafik"
                )

        # Figür görseli gönder (varsa)
        if fig_image and os.path.exists(fig_image):
            with open(fig_image, 'rb') as photo:
                await context.bot.send_photo(
                    chat_id=chat_id,
                    photo=photo,
                    caption="📖 Eşleşen Al Brooks Figürü"
                )

        # Analiz mesajı gönder
        await context.bot.send_message(
            chat_id=chat_id,
            text=message,
            parse_mode='HTML'
        )

    except Exception as e:
        logger.error(f"Analiz hatası: {e}")
        traceback.print_exc()
        await update.message.reply_text(f"❌ Analiz sırasında hata oluştu:\n<code>{str(e)}</code>",
                                        parse_mode='HTML')


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Yardım komutu."""
    await update.message.reply_text(
        "📋 <b>Komutlar:</b>\n\n"
        "/start — Botu başlat\n"
        "/analiz — Anlık analiz al\n"
        "/help — Bu mesaj\n\n"
        f"⏰ Otomatik analiz her {ANALYSIS_INTERVAL_MINUTES} dakikada bir gönderilir.",
        parse_mode='HTML'
    )


# =============================================
# ZAMANLANMIŞ ANALİZ GÖNDERİMİ
# =============================================
async def scheduled_analysis(context: ContextTypes.DEFAULT_TYPE):
    """Zamanlayıcı tarafından çağrılır — tüm kayıtlı chatlara analiz gönderir."""
    if not registered_chats:
        logger.warning("Kayıtlı chat yok, analiz gönderilemiyor. Bota /start yazın.")
        return

    try:
        message, chart_path, fig_image = run_analysis()

        for chat_id in registered_chats.copy():
            try:
                # Grafik
                if chart_path and os.path.exists(chart_path):
                    with open(chart_path, 'rb') as photo:
                        await context.bot.send_photo(
                            chat_id=chat_id,
                            photo=photo,
                            caption=f"📊 BTC/USDT {INTERVAL_LABEL} Grafik (Otomatik)"
                        )

                # Figür görseli
                if fig_image and os.path.exists(fig_image):
                    with open(fig_image, 'rb') as photo:
                        await context.bot.send_photo(
                            chat_id=chat_id,
                            photo=photo,
                            caption="📖 Eşleşen Al Brooks Figürü"
                        )

                # Analiz mesajı
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode='HTML'
                )

                logger.info(f"Otomatik analiz gönderildi: chat_id={chat_id}")

            except Exception as e:
                logger.error(f"Chat {chat_id}'ye gönderim hatası: {e}")
                if "Forbidden" in str(e) or "blocked" in str(e):
                    registered_chats.discard(chat_id)
                    logger.info(f"Chat {chat_id} kaldırıldı (bot engellenmiş)")

    except Exception as e:
        logger.error(f"Zamanlanmış analiz hatası: {e}")
        traceback.print_exc()


# =============================================
# BOT BAŞLATMA
# =============================================
def run_bot():
    """Telegram botunu başlat."""
    if TELEGRAM_BOT_TOKEN == "BURAYA_TOKEN_YAPISTIRIN":
        print("\n" + "=" * 50)
        print("❌ HATA: Telegram Bot Token ayarlanmamış!")
        print("=" * 50)
        print("\n1. Telegram'da @BotFather'a gidin")
        print("2. /newbot yazın ve bir bot oluşturun")
        print("3. Aldığınız token'ı şu dosyaya yapıştırın:")
        print(f"   brooks_bot/config.py")
        print(f"   TELEGRAM_BOT_TOKEN = \"sizin_tokeniniz\"")
        print("=" * 50 + "\n")
        sys.exit(1)

    print("\n" + "=" * 50)
    print("🤖 Al Brooks Trading Bot Başlatılıyor...")
    print(f"⏰ Otomatik analiz: Her {ANALYSIS_INTERVAL_MINUTES} dakikada bir")
    print(f"📊 Zaman dilimi: {INTERVAL_LABEL}")
    print("=" * 50 + "\n")

    # Uygulama oluştur
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

    # Komut handler'ları
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("analiz", analyze_command))
    app.add_handler(CommandHandler("help", help_command))

    # Zamanlayıcı — her X dakikada bir analiz gönder
    job_queue = app.job_queue
    job_queue.run_repeating(
        scheduled_analysis,
        interval=ANALYSIS_INTERVAL_MINUTES * 60,  # saniye cinsinden
        first=10  # İlk çalıştırma: 10 saniye sonra
    )

    print("✅ Bot hazır! Telegram'da bota /start yazın.")
    print("   Durdurmak için Ctrl+C\n")

    # Çalıştır
    app.run_polling(drop_pending_updates=True)
