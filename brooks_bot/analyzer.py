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
    # ANA MESAJ (HTML formatı)
    # =============================================
    msg = f"""📊 <b>{pair_label} {INTERVAL_LABEL} Analiz</b>
━━━━━━━━━━━━━━━━━━━━

📍 <b>Fiyat:</b> <code>${price:,.0f}</code> | <b>EMA20:</b> <code>${ema:,.0f}</code> ({ema_pos}, %{abs(ema_dist):.2f})

"""

    # =============================================
    # FIGÜR EŞLEŞTİRMESİ
    # =============================================
    if figure.get('trade_direction') == 'WAIT':
        msg += """⚠️ <b>BARBWIRE TESPİT EDİLDİ</b>
┌──────────────────────────────────┐
│  Piyasa kararsız durumda.       │
│  Net bir yön oluşana kadar      │
│  İŞLEM ALMA.                    │
└──────────────────────────────────┘

"""
        msg += f"🔍 <b>Sebep:</b> {top.get('reason', '')}\n"
        return msg, None

    # Figür detayları
    medal = "🏆"
    fig_id_safe = top['figure_id'].replace('_', ' ')
    msg += f"""{medal} <b>Figür Eşleştirmesi:</b>
┌──────────────────────────────────┐
│  <b>Figure {fig_id_safe}</b> (%{top['match_pct']} eşleşme)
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
            msg += f"│  📉 Düşüş devam: <b>%{cont}</b>\n"
            msg += f"│  📈 Tersine dönüş: %{rev}\n"
        else:
            msg += f"│  📈 Yükseliş devam: <b>%{cont}</b>\n"
            msg += f"│  📉 Tersine dönüş: %{rev}\n"
        msg += f"│  ➡️  Yatay: %{side}\n"

    msg += "└──────────────────────────────────┘\n\n"

    # Eşleşme sebebi
    msg += f"🔍 <b>Sebep:</b> {top.get('reason', '')}\n\n"

    # İkincil eşleşmeler
    if len(patterns) > 1:
        msg += "📋 <b>Diğer Eşleşmeler:</b>\n"
        for p in patterns[1:3]:
            fig2 = FIGURES.get(p['figure_id'], {})
            name2 = fig2.get('name_tr', fig2.get('name', p['figure_id']))
            fig_id2 = p['figure_id'].replace('_', ' ')
            msg += f"  • Figure {fig_id2} — {name2} (%{p['match_pct']})\n"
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
        return """💰 <b>BROOKS NE YAPAR:</b>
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

        return f"""💰 <b>BROOKS NE YAPAR:</b>
┌─────────────────────────────────┐
│  <b>GİRİŞ:</b> <code>${entry:,.0f}</code> altı
│          SELL STOP emri
│
│  <b>STOP:</b>  <code>${stop:,.0f}</code>
│          (sinyal barı tepesi üzeri)
│
│  <b>HEDEF 1:</b> <code>${target1:,.0f}</code>
│          (önceki dip — ~1:1 R/R)
│
│  <b>HEDEF 2:</b> <code>${target2:,.0f}</code>
│          (ölçülü hareket — ~1:2 R/R)
│
│  📏 Risk: ~${risk:,.0f}
└─────────────────────────────────┘

📌 <b>Strateji:</b> Hedef 1'de yarısını kapat, kalanını Hedef 2'ye taşı.
"""

    elif direction == 'BUY' or (direction == 'WITH_TREND' and price > ema):
        # BUY planı
        entry = sig_high
        stop = min(sig_low, ema) - (swing_high - swing_low) * 0.01
        risk = entry - stop
        target1 = swing_high
        target2 = entry + (risk * 2)

        return f"""💰 <b>BROOKS NE YAPAR:</b>
┌─────────────────────────────────┐
│  <b>GİRİŞ:</b> <code>${entry:,.0f}</code> üstü
│          BUY STOP emri
│
│  <b>STOP:</b>  <code>${stop:,.0f}</code>
│          (sinyal barı dibi altı)
│
│  <b>HEDEF 1:</b> <code>${target1:,.0f}</code>
│          (önceki tepe — ~1:1 R/R)
│
│  <b>HEDEF 2:</b> <code>${target2:,.0f}</code>
│          (ölçülü hareket — ~1:2 R/R)
│
│  📏 Risk: ~${risk:,.0f}
└─────────────────────────────────┘

📌 <b>Strateji:</b> Hedef 1'de yarısını kapat, kalanını Hedef 2'ye taşı.
"""

    else:
        # WITH_TREND ama yön belirsiz
        return """💰 <b>BROOKS NE YAPAR:</b>
┌─────────────────────────────────┐
│  Trendle uyumlu giriş arar.    │
│  Şu an net sinyal barı yok.    │
│  Bir sonraki barı bekle.       │
└─────────────────────────────────┘
"""
