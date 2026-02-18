#!/usr/bin/env python3
"""Analiz pipeline'ını test et (Telegram olmadan)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from brooks_bot.chart_generator import fetch_data, generate_chart
from brooks_bot.pattern_detector import PatternDetector
from brooks_bot.analyzer import generate_analysis_message

print("=" * 50)
print("🧪 Pipeline Testi Başlatılıyor...")
print("=" * 50)

# 1. Veri çek
print("\n1️⃣ Veri çekiliyor...")
df = fetch_data()
print(f"   ✅ {len(df)} bar çekildi")
print(f"   Son fiyat: ${df['Close'].iloc[-1]:,.2f}")
print(f"   EMA20: ${df['EMA20'].iloc[-1]:,.2f}")

# 2. Grafik oluştur
print("\n2️⃣ Grafik oluşturuluyor...")
chart_path = generate_chart(df)
print(f"   ✅ Grafik kaydedildi: {chart_path}")

# 3. Formasyon tespiti
print("\n3️⃣ Formasyon tespiti yapılıyor...")
detector = PatternDetector(df)
patterns = detector.detect_all()
levels = detector.get_key_levels()

print(f"   ✅ {len(patterns)} formasyon tespit edildi:")
for p in patterns:
    print(f"      • Figure {p['figure_id']} (skor: {p['score']}, eşleşme: %{p['match_pct']})")
    print(f"        Sebep: {p['reason']}")

print(f"\n   Seviyeler:")
print(f"      Fiyat: ${levels['current_price']:,.0f}")
print(f"      EMA20: ${levels['ema20']:,.0f}")
print(f"      Sinyal barı H: ${levels['signal_bar_high']:,.0f}")
print(f"      Sinyal barı L: ${levels['signal_bar_low']:,.0f}")
print(f"      Swing High: ${levels['swing_high']:,.0f}")
print(f"      Swing Low: ${levels['swing_low']:,.0f}")

# 4. Analiz mesajı
print("\n4️⃣ Analiz mesajı oluşturuluyor...")
message, fig_image = generate_analysis_message(patterns, levels)
print(f"   ✅ Mesaj oluşturuldu ({len(message)} karakter)")
if fig_image:
    print(f"   📖 Figür görseli: {fig_image}")

print("\n" + "=" * 50)
print("📨 TELEGRAM MESAJI ÖNİZLEME:")
print("=" * 50)
# Markdown formatını temizleyerek göster
clean = message.replace('*', '').replace('`', '')
print(clean)
print("=" * 50)
print("✅ Pipeline testi başarılı!")
