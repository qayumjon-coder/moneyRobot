"""
Utility va yordamchi funksiyalar
"""
import random
import string
from datetime import datetime
from typing import Optional


def generate_referral_code() -> str:
    """Unik referral code yaratish"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))


def format_money(amount: int) -> str:
    """Pul miqdorini formatlash"""
    return f"{amount:,}".replace(",", " ") + " so'm"


def format_date(timestamp: str) -> str:
    """Vaqtni formatlash"""
    try:
        dt = datetime.fromisoformat(timestamp)
        return dt.strftime("%d.%m.%Y %H:%M")
    except:
        return timestamp


def is_valid_referral_code(code: str) -> bool:
    """Referral code'ni tekshirish"""
    if len(code) != 8:
        return False
    return all(c.isalnum() for c in code)


def create_referral_link(bot_username: str, ref_code: str) -> str:
    """Referral linkini yaratish"""
    return f"https://t.me/{bot_username}?start={ref_code}"


def format_user_info(user: dict) -> str:
    """User ma'lumotini formatlash"""
    info = f"""
👤 <b>Foydalanuvchi Ma'lumotlari</b>

🆔 User ID: <code>{user['user_id']}</code>
📱 Username: @{user['username']}
💰 Balans: {format_money(user['balance'])}
📅 A'zolik: {format_date(user['created_at'])}
👥 Referrallar: {0}  
    """
    return info.strip()


def get_withdrawal_status_text(status: str) -> str:
    """Yechish holati matni"""
    statuses = {
        "pending": "⏳ Kutilmoqda",
        "approved": "✅ Tasdiqlandi",
        "rejected": "❌ Rad etildi",
        "completed": "💸 Yakunlandi"
    }
    return statuses.get(status, status)


def is_valid_phone(phone: str) -> bool:
    """Telefon raqamini tekshirish"""
    phone = phone.replace("+", "").replace("-", "").replace(" ", "")
    return phone.isdigit() and len(phone) >= 9


class RateLimiter:
    """Rate limiting"""
    def __init__(self):
        self.user_actions = {}
    
    def check_rate_limit(self, user_id: int, action: str, limit: int, 
                        time_window: int = 60) -> bool:
        """Rate limit tekshirish (default: 60 sekund)"""
        import time
        key = f"{user_id}_{action}"
        current_time = time.time()
        
        if key not in self.user_actions:
            self.user_actions[key] = []
        
        # Eski amallarni o'chirish
        self.user_actions[key] = [
            t for t in self.user_actions[key] 
            if current_time - t < time_window
        ]
        
        if len(self.user_actions[key]) >= limit:
            return False
        
        self.user_actions[key].append(current_time)
        return True


# Global rate limiter
rate_limiter = RateLimiter()
