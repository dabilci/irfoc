#!/usr/bin/env python3
# ============================================
# Al Brooks Trading Bot — Ana Çalıştırma
# ============================================

import sys
import os

# Proje kök dizinini path'e ekle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from brooks_bot.bot import run_bot

if __name__ == "__main__":
    run_bot()
