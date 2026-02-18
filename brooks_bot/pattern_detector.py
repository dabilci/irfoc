# ============================================
# Al Brooks Formasyon Tespit Motoru
# Bar verisinden otomatik pattern tanıma
# ============================================

import pandas as pd
import numpy as np
from brooks_bot.figure_db import FIGURES


class PatternDetector:
    """Bar verisini analiz ederek Al Brooks formasyonlarını tespit eder."""

    def __init__(self, df):
        """
        df: OHLCV DataFrame (Open, High, Low, Close, Volume, EMA20 sütunları)
        En az 40 bar olmalı.
        """
        self.df = df.copy()
        self._prepare_data()

    def _prepare_data(self):
        """Bar özelliklerini hesapla."""
        df = self.df
        df['Body'] = abs(df['Close'] - df['Open'])
        df['Range'] = df['High'] - df['Low']
        df['BodyPct'] = np.where(df['Range'] > 0, df['Body'] / df['Range'] * 100, 0)
        df['UpperWick'] = df['High'] - df[['Open', 'Close']].max(axis=1)
        df['LowerWick'] = df[['Open', 'Close']].min(axis=1) - df['Low']
        df['IsBull'] = df['Close'] > df['Open']
        df['IsBear'] = df['Close'] < df['Open']
        df['IsDoji'] = df['BodyPct'] < 25
        df['IsTrendBar'] = df['BodyPct'] > 55
        df['AboveEMA'] = df['Close'] > df['EMA20']
        df['BelowEMA'] = df['Close'] < df['EMA20']

        # EMA eğimi (son 5 bar)
        if len(df) >= 5:
            ema_vals = df['EMA20'].tail(5).values
            df.loc[df.index[-1], 'EMA_Slope'] = ema_vals[-1] - ema_vals[0]
        else:
            df.loc[df.index[-1], 'EMA_Slope'] = 0

        self.df = df

    def detect_all(self):
        """Tüm formasyonları kontrol et ve eşleşenleri döndür."""
        results = []

        # Önce barbwire kontrolü
        barbwire = self._check_barbwire()
        if barbwire:
            results.append(barbwire)
            return results  # Barbwire varsa başka formasyon arama

        # Bear formasyonları
        spike_channel_bear = self._check_bear_spike_channel()
        if spike_channel_bear:
            results.append(spike_channel_bear)

        double_top_bear_flag = self._check_double_top_bear_flag()
        if double_top_bear_flag:
            results.append(double_top_bear_flag)

        broad_channel_bear = self._check_broad_channel_bear()
        if broad_channel_bear:
            results.append(broad_channel_bear)

        # Bull formasyonları
        spike_channel_bull = self._check_bull_spike_channel()
        if spike_channel_bull:
            results.append(spike_channel_bull)

        double_bottom_bull_flag = self._check_double_bottom_bull_flag()
        if double_bottom_bull_flag:
            results.append(double_bottom_bull_flag)

        # EMA pullback
        ema_pullback = self._check_ema_pullback()
        if ema_pullback:
            results.append(ema_pullback)

        # Wedge
        wedge = self._check_wedge()
        if wedge:
            results.append(wedge)

        # Sonuçları skora göre sırala
        results.sort(key=lambda x: x['score'], reverse=True)

        # Hiçbir formasyon bulunmazsa genel trend analizi yap
        if not results:
            results.append(self._fallback_analysis())

        return results

    # =============================================
    # BARBWIRE KONTROLÜ
    # =============================================
    def _check_barbwire(self):
        """Son 4 barın barbwire olup olmadığını kontrol et."""
        last_bars = self.df.tail(4)

        doji_count = last_bars['IsDoji'].sum()
        avg_body_pct = last_bars['BodyPct'].mean()

        # Overlap kontrolü: barlar birbirinin aralığında mı?
        highs = last_bars['High'].values
        lows = last_bars['Low'].values
        total_range = highs.max() - lows.min()
        avg_bar_range = last_bars['Range'].mean()

        overlap_ratio = avg_bar_range / total_range if total_range > 0 else 0

        # Barbwire: çoğu doji + yüksek overlap + küçük gövdeler
        if doji_count >= 3 and avg_body_pct < 30 and overlap_ratio > 0.5:
            return {
                'figure_id': '11.24',
                'score': 90,
                'match_pct': 85,
                'reason': f"Son 4 barda {doji_count} doji, ort. gövde %{avg_body_pct:.0f}, yüksek overlap"
            }
        return None

    # =============================================
    # BEAR SPIKE & CHANNEL
    # =============================================
    def _check_bear_spike_channel(self):
        """Figure 3.14: Bear Spike and Channel Day."""
        df = self.df
        last_20 = df.tail(20)
        last_5 = df.tail(5)

        score = 0
        reasons = []

        # 1) EMA aşağı eğimli mi?
        ema_slope = df['EMA_Slope'].iloc[-1]
        if ema_slope < 0:
            score += 20
            reasons.append("EMA aşağı eğimli")

        # 2) Son 20 barda güçlü ayı barları var mı? (spike tespiti)
        strong_bear_bars = last_20[
            (last_20['IsBear']) & (last_20['IsTrendBar'])
        ]
        if len(strong_bear_bars) >= 3:
            score += 20
            reasons.append(f"{len(strong_bear_bars)} güçlü ayı barı (spike)")

        # 3) Fiyat EMA altında mı?
        if last_5['BelowEMA'].sum() >= 3:
            score += 15
            reasons.append("Fiyat EMA altında")

        # 4) Son 10 barda pullback sonrası red var mı?
        last_10 = df.tail(10)
        touched_ema = (abs(last_10['High'] - last_10['EMA20']) / last_10['EMA20'] < 0.003).any()
        if touched_ema and last_5['BelowEMA'].sum() >= 3:
            score += 20
            reasons.append("EMA'ya pullback + red")

        # 5) Kanal yapısı: lower highs ve lower lows
        highs = last_10['High'].values
        if len(highs) >= 6:
            recent_high = max(highs[-3:])
            earlier_high = max(highs[:4])
            if recent_high < earlier_high:
                score += 15
                reasons.append("Lower highs (kanal)")

        # 6) Son bar ayı barı mı?
        if df['IsBear'].iloc[-1] or df['IsBear'].iloc[-2]:
            score += 10
            reasons.append("Son barlarda ayı baskısı")

        if score >= 50:
            match_pct = min(95, score)
            return {
                'figure_id': '3.14',
                'score': score,
                'match_pct': match_pct,
                'reason': ", ".join(reasons)
            }
        return None

    # =============================================
    # BULL SPIKE & CHANNEL
    # =============================================
    def _check_bull_spike_channel(self):
        """Bull Spike and Channel — ayı versiyonunun tersi."""
        df = self.df
        last_20 = df.tail(20)
        last_5 = df.tail(5)

        score = 0
        reasons = []

        # EMA yukarı eğimli
        ema_slope = df['EMA_Slope'].iloc[-1]
        if ema_slope > 0:
            score += 20
            reasons.append("EMA yukarı eğimli")

        # Güçlü boğa barları
        strong_bull_bars = last_20[
            (last_20['IsBull']) & (last_20['IsTrendBar'])
        ]
        if len(strong_bull_bars) >= 3:
            score += 20
            reasons.append(f"{len(strong_bull_bars)} güçlü boğa barı (spike)")

        # Fiyat EMA üzerinde
        if last_5['AboveEMA'].sum() >= 3:
            score += 15
            reasons.append("Fiyat EMA üzerinde")

        # EMA'ya pullback + destek
        last_10 = df.tail(10)
        touched_ema = (abs(last_10['Low'] - last_10['EMA20']) / last_10['EMA20'] < 0.003).any()
        if touched_ema and last_5['AboveEMA'].sum() >= 3:
            score += 20
            reasons.append("EMA'ya pullback + destek")

        # Higher lows
        lows = last_10['Low'].values
        if len(lows) >= 6:
            recent_low = min(lows[-3:])
            earlier_low = min(lows[:4])
            if recent_low > earlier_low:
                score += 15
                reasons.append("Higher lows (kanal)")

        if df['IsBull'].iloc[-1] or df['IsBull'].iloc[-2]:
            score += 10
            reasons.append("Son barlarda boğa baskısı")

        if score >= 50:
            match_pct = min(95, score)
            return {
                'figure_id': '3.14_bull',
                'score': score,
                'match_pct': match_pct,
                'reason': ", ".join(reasons)
            }
        return None

    # =============================================
    # DOUBLE TOP BEAR FLAG
    # =============================================
    def _check_double_top_bear_flag(self):
        """Figure 4.15: Double Top Bear Flag."""
        df = self.df
        last_15 = df.tail(15)

        score = 0
        reasons = []

        # EMA aşağı eğimli
        ema_slope = df['EMA_Slope'].iloc[-1]
        if ema_slope < 0:
            score += 15

        # Son 15 barda iki benzer tepe bul (EMA yakınında)
        highs = last_15['High'].values
        ema_vals = last_15['EMA20'].values

        peaks = []
        for i in range(1, len(highs) - 1):
            if highs[i] > highs[i-1] and highs[i] > highs[i+1]:
                # EMA yakınında veya üstünde mi?
                if highs[i] >= ema_vals[i] * 0.998:
                    peaks.append((i, highs[i]))

        if len(peaks) >= 2:
            # İki tepe benzer seviyede mi?
            p1, p2 = peaks[-2], peaks[-1]
            diff_pct = abs(p1[1] - p2[1]) / p1[1] * 100
            if diff_pct < 0.5:  # %0.5'ten az fark
                score += 30
                reasons.append(f"Çift tepe tespit edildi (fark %{diff_pct:.2f})")
            elif diff_pct < 1.0:
                score += 20
                reasons.append(f"Yaklaşık çift tepe (fark %{diff_pct:.2f})")

        # Son barlar düşüyor mu?
        last_3 = df.tail(3)
        if last_3['IsBear'].sum() >= 2:
            score += 15
            reasons.append("Son barlarda satış baskısı")

        # Fiyat EMA altında mı?
        if df['BelowEMA'].iloc[-1]:
            score += 10
            reasons.append("Fiyat EMA altında")

        if score >= 40:
            match_pct = min(90, score)
            return {
                'figure_id': '4.15',
                'score': score,
                'match_pct': match_pct,
                'reason': ", ".join(reasons)
            }
        return None

    # =============================================
    # DOUBLE BOTTOM BULL FLAG
    # =============================================
    def _check_double_bottom_bull_flag(self):
        """Double Bottom Bull Flag — ayı versiyonunun tersi."""
        df = self.df
        last_15 = df.tail(15)

        score = 0
        reasons = []

        ema_slope = df['EMA_Slope'].iloc[-1]
        if ema_slope > 0:
            score += 15

        lows = last_15['Low'].values
        ema_vals = last_15['EMA20'].values

        valleys = []
        for i in range(1, len(lows) - 1):
            if lows[i] < lows[i-1] and lows[i] < lows[i+1]:
                if lows[i] <= ema_vals[i] * 1.002:
                    valleys.append((i, lows[i]))

        if len(valleys) >= 2:
            v1, v2 = valleys[-2], valleys[-1]
            diff_pct = abs(v1[1] - v2[1]) / v1[1] * 100
            if diff_pct < 0.5:
                score += 30
                reasons.append(f"Çift dip tespit edildi (fark %{diff_pct:.2f})")
            elif diff_pct < 1.0:
                score += 20
                reasons.append(f"Yaklaşık çift dip (fark %{diff_pct:.2f})")

        last_3 = df.tail(3)
        if last_3['IsBull'].sum() >= 2:
            score += 15
            reasons.append("Son barlarda alış baskısı")

        if df['AboveEMA'].iloc[-1]:
            score += 10
            reasons.append("Fiyat EMA üzerinde")

        if score >= 40:
            match_pct = min(90, score)
            return {
                'figure_id': '4.15_bull',
                'score': score,
                'match_pct': match_pct,
                'reason': ", ".join(reasons)
            }
        return None

    # =============================================
    # BROAD CHANNEL BEAR
    # =============================================
    def _check_broad_channel_bear(self):
        """Figure 3.17: Geniş Kanal Ayı Trendi."""
        df = self.df
        last_30 = df.tail(30)

        score = 0
        reasons = []

        # Genel trend aşağı mı?
        if last_30['Close'].iloc[-1] < last_30['Close'].iloc[0]:
            price_drop = (last_30['Close'].iloc[0] - last_30['Close'].iloc[-1]) / last_30['Close'].iloc[0] * 100
            if price_drop > 1:
                score += 20
                reasons.append(f"Son 30 barda %{price_drop:.1f} düşüş")

        # EMA etrafında salınım (bazen üstte bazen altta)
        above_count = last_30['AboveEMA'].sum()
        below_count = last_30['BelowEMA'].sum()
        if above_count > 5 and below_count > 5:
            score += 15
            reasons.append("EMA etrafında salınım")

        # Küçülen ralliler
        last_highs = []
        for i in range(5, len(last_30), 5):
            chunk = last_30.iloc[max(0, i-5):i]
            rally = chunk['High'].max() - chunk['Low'].min()
            last_highs.append(rally)

        if len(last_highs) >= 3 and last_highs[-1] < last_highs[0]:
            score += 15
            reasons.append("Küçülen ralliler")

        # EMA aşağı eğimli
        ema_slope = df['EMA_Slope'].iloc[-1]
        if ema_slope < 0:
            score += 10
            reasons.append("EMA aşağı eğimli")

        if score >= 40:
            return {
                'figure_id': '3.17',
                'score': score,
                'match_pct': min(80, score),
                'reason': ", ".join(reasons)
            }
        return None

    # =============================================
    # EMA PULLBACK
    # =============================================
    def _check_ema_pullback(self):
        """Figure 4.8 / 15.14: EMA Pullback."""
        df = self.df
        last_5 = df.tail(5)

        score = 0
        reasons = []

        ema_slope = df['EMA_Slope'].iloc[-1]

        # Bearish EMA pullback
        if ema_slope < 0:
            # Fiyat EMA'ya dokunduktan sonra red mi aldı?
            touched = False
            rejected = False
            for i in range(-5, -1):
                if abs(df['High'].iloc[i] - df['EMA20'].iloc[i]) / df['EMA20'].iloc[i] < 0.002:
                    touched = True
                if touched and df['IsBear'].iloc[i]:
                    rejected = True

            if touched and rejected:
                score += 40
                reasons.append("EMA'ya pullback + bearish red")

                if df['BelowEMA'].iloc[-1]:
                    score += 15
                    reasons.append("Fiyat tekrar EMA altına döndü")

                fig_id = '15.14' if score >= 50 else '4.8'
                return {
                    'figure_id': fig_id,
                    'score': score,
                    'match_pct': min(85, score),
                    'reason': ", ".join(reasons)
                }

        # Bullish EMA pullback
        elif ema_slope > 0:
            touched = False
            supported = False
            for i in range(-5, -1):
                if abs(df['Low'].iloc[i] - df['EMA20'].iloc[i]) / df['EMA20'].iloc[i] < 0.002:
                    touched = True
                if touched and df['IsBull'].iloc[i]:
                    supported = True

            if touched and supported:
                score += 40
                reasons.append("EMA'ya pullback + bullish destek")

                if df['AboveEMA'].iloc[-1]:
                    score += 15
                    reasons.append("Fiyat tekrar EMA üzerinde")

                fig_id = '15.14' if score >= 50 else '4.8'
                return {
                    'figure_id': fig_id,
                    'score': score,
                    'match_pct': min(85, score),
                    'reason': ", ".join(reasons)
                }
        return None

    # =============================================
    # WEDGE (KAMA)
    # =============================================
    def _check_wedge(self):
        """Figure 4.25: Wedge — Three Pushes."""
        df = self.df
        last_20 = df.tail(20)

        score = 0
        reasons = []

        # Bear wedge: üç ardışık yükselen dip (düşüş trendinde)
        lows = last_20['Low'].values
        rising_lows = []
        for i in range(1, len(lows) - 1):
            if lows[i] < lows[i-1] and lows[i] < lows[i+1]:
                rising_lows.append((i, lows[i]))

        if len(rising_lows) >= 3:
            # Son 3 dip kademeli mi?
            l1, l2, l3 = rising_lows[-3][1], rising_lows[-2][1], rising_lows[-1][1]
            if l1 < l2 < l3 or l1 > l2 > l3:
                score += 35
                reasons.append("Üç kademeli dip (wedge)")

        # Bull wedge: üç ardışık düşen tepe
        highs = last_20['High'].values
        falling_highs = []
        for i in range(1, len(highs) - 1):
            if highs[i] > highs[i-1] and highs[i] > highs[i+1]:
                falling_highs.append((i, highs[i]))

        if len(falling_highs) >= 3:
            h1, h2, h3 = falling_highs[-3][1], falling_highs[-2][1], falling_highs[-1][1]
            if h1 > h2 > h3 or h1 < h2 < h3:
                score += 35
                reasons.append("Üç kademeli tepe (wedge)")

        if score >= 30:
            return {
                'figure_id': '4.25',
                'score': score,
                'match_pct': min(75, score),
                'reason': ", ".join(reasons)
            }
        return None

    # =============================================
    # FALLBACK ANALİZ
    # =============================================
    def _fallback_analysis(self):
        """Hiçbir formasyon eşleşmezse genel trend analizi."""
        df = self.df
        ema_slope = df['EMA_Slope'].iloc[-1]
        above = df['AboveEMA'].iloc[-1]

        if ema_slope > 0 and above:
            return {
                'figure_id': '15.14',
                'score': 30,
                'match_pct': 40,
                'reason': "Net formasyon yok — genel boğa trendi, EMA desteği"
            }
        elif ema_slope < 0 and not above:
            return {
                'figure_id': '3.17',
                'score': 30,
                'match_pct': 40,
                'reason': "Net formasyon yok — genel ayı trendi, EMA direnci"
            }
        else:
            return {
                'figure_id': '11.24',
                'score': 25,
                'match_pct': 35,
                'reason': "Net yön belirsiz — kararsız piyasa, bekleme modunda"
            }

    # =============================================
    # YARDIMCI: SEVİYE HESAPLAMA
    # =============================================
    def get_key_levels(self):
        """İşlem planı için kritik seviyeleri hesapla."""
        df = self.df
        last_bar = df.iloc[-1]
        prev_bar = df.iloc[-2]
        last_20 = df.tail(20)

        # Swing high/low (son 20 bar)
        swing_high = last_20['High'].max()
        swing_low = last_20['Low'].min()

        # Son tamamlanan barın seviyeleri
        signal_bar_high = prev_bar['High']
        signal_bar_low = prev_bar['Low']

        # EMA seviyesi
        current_ema = last_bar['EMA20']

        # Önceki önemli seviyeler
        recent_highs = []
        recent_lows = []
        for i in range(-15, -1):
            h = df['High'].iloc[i]
            l = df['Low'].iloc[i]
            if h > df['High'].iloc[i-1] and h > df['High'].iloc[i+1]:
                recent_highs.append(h)
            if l < df['Low'].iloc[i-1] and l < df['Low'].iloc[i+1]:
                recent_lows.append(l)

        return {
            'current_price': last_bar['Close'],
            'ema20': current_ema,
            'signal_bar_high': signal_bar_high,
            'signal_bar_low': signal_bar_low,
            'swing_high': swing_high,
            'swing_low': swing_low,
            'recent_highs': recent_highs[-3:] if recent_highs else [],
            'recent_lows': recent_lows[-3:] if recent_lows else [],
        }
