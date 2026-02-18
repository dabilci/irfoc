# ============================================
# Al Brooks Figür Veritabanı
# Kitaptaki formasyonların kural tabanlı tanımları
# ============================================

FIGURES = {
    # =============================================
    # BEAR TREND FORMASYONLARI
    # =============================================
    "3.14": {
        "name": "Bear Spike and Channel Day",
        "name_tr": "Ayı Spike ve Kanal Günü",
        "type": "bear_continuation",
        "description": "Sert düşüş (spike) sonrası EMA'ya pullback, EMA reddi ve kanal boyunca düşüş devamı.",
        "figure_image": "fig3_14.png",
        "probabilities": {
            "continuation": 65,
            "reversal": 20,
            "sideways": 15
        },
        "trade_direction": "SELL",
        "priority": 1
    },
    "3.17": {
        "name": "Shrinking Stair in Broad Channel Bear Trend",
        "name_tr": "Geniş Kanal Ayı Trendinde Küçülen Merdiven",
        "type": "bear_continuation",
        "description": "Kademeli düşüş, her rallide daha küçük yukarı hareketler, EMA etrafında salınım.",
        "figure_image": None,
        "probabilities": {
            "continuation": 55,
            "reversal": 25,
            "sideways": 20
        },
        "trade_direction": "SELL",
        "priority": 3
    },
    "4.15": {
        "name": "Double Top Bear Flag",
        "name_tr": "Çift Tepe Ayı Bayrağı",
        "type": "bear_continuation",
        "description": "İki kez aynı direnç seviyesine (genellikle EMA) çıkıp reddedilen ayı bayrağı.",
        "figure_image": "fig4_15.png",
        "probabilities": {
            "continuation": 60,
            "reversal": 25,
            "sideways": 15
        },
        "trade_direction": "SELL",
        "priority": 2
    },
    "11.20": {
        "name": "Double Top Bear Flag (Opening)",
        "name_tr": "Açılış Çift Tepe Ayı Bayrağı",
        "type": "bear_continuation",
        "description": "Spike sonrası çift tepe oluşumu, ardından düşüş devamı.",
        "figure_image": "fig11_20.jpeg",
        "probabilities": {
            "continuation": 58,
            "reversal": 27,
            "sideways": 15
        },
        "trade_direction": "SELL",
        "priority": 4
    },

    # =============================================
    # BULL TREND FORMASYONLARI
    # =============================================
    "3.14_bull": {
        "name": "Bull Spike and Channel Day",
        "name_tr": "Boğa Spike ve Kanal Günü",
        "type": "bull_continuation",
        "description": "Sert yükseliş (spike) sonrası EMA'ya pullback, EMA desteği ve kanal boyunca yükseliş devamı.",
        "figure_image": None,
        "probabilities": {
            "continuation": 65,
            "reversal": 20,
            "sideways": 15
        },
        "trade_direction": "BUY",
        "priority": 1
    },
    "4.15_bull": {
        "name": "Double Bottom Bull Flag",
        "name_tr": "Çift Dip Boğa Bayrağı",
        "type": "bull_continuation",
        "description": "İki kez aynı destek seviyesine (genellikle EMA) inip desteklenen boğa bayrağı.",
        "figure_image": None,
        "probabilities": {
            "continuation": 60,
            "reversal": 25,
            "sideways": 15
        },
        "trade_direction": "BUY",
        "priority": 2
    },

    # =============================================
    # TERSİNE DÖNÜŞ FORMASYONLARI
    # =============================================
    "10.11": {
        "name": "Two Legs After Bear Trendline Break",
        "name_tr": "Ayı Trend Çizgisi Kırılımı Sonrası İki Bacak",
        "type": "bear_reversal",
        "description": "Güçlü ayı trend çizgisi kırıldıktan sonra iki bacaklı yukarı hareket beklenir.",
        "figure_image": None,
        "probabilities": {
            "continuation": 30,
            "reversal": 50,
            "sideways": 20
        },
        "trade_direction": "BUY",
        "priority": 5
    },

    # =============================================
    # YATAY / BARBWIRE
    # =============================================
    "11.24": {
        "name": "Barbwire",
        "name_tr": "Dikenli Tel (Barbwire)",
        "type": "barbwire",
        "description": "Sıkışmış küçük gövdeli barlar, çift taraflı fitiller. Net yön yok, işlem almaya uygun değil.",
        "figure_image": None,
        "probabilities": {
            "continuation": 35,
            "reversal": 30,
            "sideways": 35
        },
        "trade_direction": "WAIT",
        "priority": 0
    },

    # =============================================
    # BAŞARISIZ KIRILIM
    # =============================================
    "8.4": {
        "name": "Trend Channel Line Failed Breakout",
        "name_tr": "Trend Kanal Çizgisi Başarısız Kırılım",
        "type": "failed_breakout",
        "description": "Kanal çizgisini kırmaya çalışıp başarısız olma, ters yönde giriş fırsatı.",
        "figure_image": None,
        "probabilities": {
            "continuation": 40,
            "reversal": 45,
            "sideways": 15
        },
        "trade_direction": "COUNTER",
        "priority": 3
    },

    # =============================================
    # EMA PULLBACK
    # =============================================
    "4.8": {
        "name": "Gap EMA Pullbacks",
        "name_tr": "EMA Gap Pullback",
        "type": "ema_pullback",
        "description": "EMA'ya geri çekilip EMA'dan seken fiyat, trend yönünde giriş fırsatı.",
        "figure_image": None,
        "probabilities": {
            "continuation": 62,
            "reversal": 22,
            "sideways": 16
        },
        "trade_direction": "WITH_TREND",
        "priority": 2
    },
    "15.14": {
        "name": "EMA Pullbacks in a Strong Trend",
        "name_tr": "Güçlü Trendde EMA Pullback",
        "type": "ema_pullback",
        "description": "Güçlü trend içinde EMA'ya her çekilme bir giriş fırsatıdır.",
        "figure_image": None,
        "probabilities": {
            "continuation": 68,
            "reversal": 18,
            "sideways": 14
        },
        "trade_direction": "WITH_TREND",
        "priority": 1
    },

    # =============================================
    # WEDGE (KAMA) FORMASYONLARI
    # =============================================
    "4.25": {
        "name": "Wedge — Three Pushes, Two Legs",
        "name_tr": "Kama — Üç İtme, İki Bacak",
        "type": "wedge_reversal",
        "description": "Üç itişli, iki bacaklı kama formasyonu. Genellikle tersine dönüş sinyali.",
        "figure_image": None,
        "probabilities": {
            "continuation": 30,
            "reversal": 55,
            "sideways": 15
        },
        "trade_direction": "COUNTER",
        "priority": 3
    },
}


def get_figure(fig_id):
    """Belirli bir figürü döndürür."""
    return FIGURES.get(fig_id)


def get_figures_by_type(fig_type):
    """Belirli bir tipte tüm figürleri döndürür."""
    return {k: v for k, v in FIGURES.items() if v["type"] == fig_type}


def get_all_figure_ids():
    """Tüm figür ID'lerini döndürür."""
    return list(FIGURES.keys())
