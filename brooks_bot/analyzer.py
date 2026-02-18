# ============================================
# Al Brooks Analiz + İşlem Planı Üretici
# Figür eşleştirmesi + mesaj formatı
# ============================================

import os
from brooks_bot.figure_db import FIGURES
from brooks_bot.config import SYMBOL, INTERVAL_LABEL, FIGURES_DIR


def generate_analysis_message(patterns, levels):
    """
    Pattern detector sonuçlarını Telegram mesajına çevirir.

    patterns: PatternDetector.detect_all() çıktısı
    levels: PatternDetector.get_key_levels() çıktısı
    """
    if not patterns:
        return "⚠️ Analiz yapılamadı.", None

    top = patterns[0]
    figure = FIGURES.get(top['figure_id'], {})

    pair_label = f"{SYMBOL[:3]}/{SYMBOL[3:]}"
    price = levels['current_price']
    ema = levels['ema20']
    ema_dist = (price - ema) / ema * 100
    ema_pos = "üzerinde" if price > ema else "altında"

    # =============================================
    # ANA MESAJ
    # =============================================
    msg = f"""📊 *{pair_label} {INTERVAL_LABEL} Analiz*
━━━━━━━━━━━━━━━━━━━━

📍 *Fiyat:* `${price:,.0f}` | *EMA20:* `${ema:,.0f}` ({ema_pos}, %{abs(ema_dist):.2f})

"""

    # =============================================
    # FIGÜR EŞLEŞTİRMESİ
    # =============================================
    if figure.get('trade_direction') == 'WAIT':
        msg += """⚠️ *BARBWIRE TESPİT EDİLDİ*
┌──────────────────────────────────┐
│  Piyasa kararsız durumda.       │
│  Net bir yön oluşana kadar      │
│  İŞLEM ALMA.                    │
└──────────────────────────────────┘

"""
        msg += f"🔍 *Sebep:* {top.get('reason', '')}\n"
        return msg, None

    # Figür detayları
    medal = "🏆"
    msg += f"""{medal} *Figür Eşleştirmesi:*
┌──────────────────────────────────┐
│  *Figure {top['figure_id']}* (%{top['match_pct']} eşleşme)
│  {figure.get('name_tr', figure.get('name', 'Bilinmiyor'))}
│
"""

    probs = figure.get('probabilities', {})
    if probs:
        cont = probs.get('continuation', 0)
        rev = probs.get('reversal', 0)
        side = probs.get('sideways', 0)

        direction = figure.get('trade_direction', '')
        if direction in ('SELL', 'COUNTER') or 'bear' in figure.get('type', ''):
            msg += f"│  📉 Düşüş devam: *%{cont}*\n"
            msg += f"│  📈 Tersine dönüş: %{rev}\n"
        else:
            msg += f"│  📈 Yükseliş devam: *%{cont}*\n"
            msg += f"│  📉 Tersine dönüş: %{rev}\n"
        msg += f"│  ➡️  Yatay: %{side}\n"

    msg += "└──────────────────────────────────┘\n\n"

    # Eşleşme sebebi
    msg += f"🔍 *Sebep:* {top.get('reason', '')}\n\n"

    # İkincil eşleşmeler
    if len(patterns) > 1:
        msg += "📋 *Diğer Eşleşmeler:*\n"
        for p in patterns[1:3]:
            fig2 = FIGURES.get(p['figure_id'], {})
            name2 = fig2.get('name_tr', fig2.get('name', p['figure_id']))
            msg += f"  • Figure {p['figure_id']} — {name2} (%{p['match_pct']})\n"
        msg += "\n"

    # =============================================
    # BROOKS İŞLEM PLANI
    # =============================================
    trade_plan = _generate_trade_plan(figure, levels, top)
    msg += trade_plan

    # Figür görseli varsa yolunu döndür
    fig_image = None
    if figure.get('figure_image'):
        img_path = os.path.join(FIGURES_DIR, figure['figure_image'])
        if os.path.exists(img_path):
            fig_image = img_path

    return msg, fig_image


def _generate_trade_plan(figure, levels, pattern):
    """Brooks'un işlem planını oluştur."""
    direction = figure.get('trade_direction', 'WAIT')
    price = levels['current_price']
    ema = levels['ema20']
    sig_high = levels['signal_bar_high']
    sig_low = levels['signal_bar_low']
    swing_high = levels['swing_high']
    swing_low = levels['swing_low']

    if direction == 'WAIT':
        return """💰 *BROOKS NE YAPAR:*
┌─────────────────────────────────┐
│  HİÇBİR ŞEY YAPMAZ.           │
│  Barbwire / belirsiz piyasa.   │
│  Net sinyal bekler.            │
└─────────────────────────────────┘
"""

    if direction == 'SELL' or (direction == 'COUNTER' and price < ema):
        # SELL planı
        entry = sig_low
        stop = max(sig_high, ema) + (swing_high - swing_low) * 0.01
        risk = stop - entry
        target1 = swing_low
        target2 = entry - (risk * 2)

        return f"""💰 *BROOKS NE YAPAR:*
┌─────────────────────────────────┐
│  *GİRİŞ:* `${entry:,.0f}` altı
│          SELL STOP emri
│
│  *STOP:*  `${stop:,.0f}`
│          (sinyal barı tepesi üzeri)
│
│  *HEDEF 1:* `${target1:,.0f}`
│          (önceki dip — ~1:1 R/R)
│
│  *HEDEF 2:* `${target2:,.0f}`
│          (ölçülü hareket — ~1:2 R/R)
│
│  📏 Risk: ~${risk:,.0f}
└─────────────────────────────────┘

📌 *Strateji:* Hedef 1'de yarısını kapat, kalanını Hedef 2'ye taşı.
"""

    elif direction == 'BUY' or (direction == 'WITH_TREND' and price > ema):
        # BUY planı
        entry = sig_high
        stop = min(sig_low, ema) - (swing_high - swing_low) * 0.01
        risk = entry - stop
        target1 = swing_high
        target2 = entry + (risk * 2)

        return f"""💰 *BROOKS NE YAPAR:*
┌─────────────────────────────────┐
│  *GİRİŞ:* `${entry:,.0f}` üstü
│          BUY STOP emri
│
│  *STOP:*  `${stop:,.0f}`
│          (sinyal barı dibi altı)
│
│  *HEDEF 1:* `${target1:,.0f}`
│          (önceki tepe — ~1:1 R/R)
│
│  *HEDEF 2:* `${target2:,.0f}`
│          (ölçülü hareket — ~1:2 R/R)
│
│  📏 Risk: ~${risk:,.0f}
└─────────────────────────────────┘

📌 *Strateji:* Hedef 1'de yarısını kapat, kalanını Hedef 2'ye taşı.
"""

    else:
        # WITH_TREND ama yön belirsiz
        return """💰 *BROOKS NE YAPAR:*
┌─────────────────────────────────┐
│  Trendle uyumlu giriş arar.    │
│  Şu an net sinyal barı yok.    │
│  Bir sonraki barı bekle.       │
└─────────────────────────────────┘
"""
