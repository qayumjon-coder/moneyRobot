"""
Bot Konfiguratsiyasi
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Bot token
BOT_TOKEN = "6216522291:AAFQNklJoHCJsxqu9lZ0vGP-0xPwL18JPNA"

# Admin ID'lari
ADMIN_IDS = [252770882]

# Majburiy obuna kanallar
REQUIRED_CHANNELS = [
    {"channel_id": -1002840443940, "channel_name": "@paytocity"},
    
]

# Referral bonus (so'z)
REFERRAL_BONUS = 1000

# Minimal pul yechish miqdori
MIN_WITHDRAW = 5000

# Database fayli
DB_FILE = "bot_data.db"

# Promokod tizimi
PROMO_CODES = {
    "WELCOME2024": {"bonus": 1000, "count": 15, "used": 0},
    
}
