"""
SQLite3 Database Boshqaruvi
"""
import sqlite3
from datetime import datetime
from config import DB_FILE
from typing import Optional, List, Dict, Tuple


class Database:
    """Database operatsiyalari"""
    
    def __init__(self):
        self.db_file = DB_FILE
        self.create_tables()
    
    def get_connection(self):
        """Database ulanishini olish"""
        return sqlite3.connect(self.db_file)
    
    def create_tables(self):
        """Jadvallarni yaratish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                phone TEXT,
                balance INTEGER DEFAULT 0,
                referral_code TEXT UNIQUE,
                referred_by INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_blocked INTEGER DEFAULT 0
            )
        """)
        
        # Referrals jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS referrals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                referrer_id INTEGER,
                referred_user_id INTEGER,
                bonus_given INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(referrer_id) REFERENCES users(user_id),
                FOREIGN KEY(referred_user_id) REFERENCES users(user_id)
            )
        """)
        
        # Transactions jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                amount INTEGER,
                type TEXT,
                description TEXT,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        """)
        
        # Promo codes jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS promo_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code TEXT UNIQUE,
                bonus INTEGER,
                max_count INTEGER,
                used_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Used promo codes (user-specific)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS used_promo_codes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                promo_code TEXT,
                used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        """)
        
        # Channels jadvali (majburiy obuna)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS channels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                channel_id INTEGER,
                channel_name TEXT UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Admins jadvali
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                admin_id INTEGER UNIQUE,
                permission_level INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    # =================== USER OPERATSIYALARI ===================
    
    def add_user(self, user_id: int, username: str, referral_code: str, 
                 referred_by: Optional[int] = None) -> bool:
        """Yangi user qo'shish"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO users (user_id, username, referral_code, referred_by)
                VALUES (?, ?, ?, ?)
            """, (user_id, username, referral_code, referred_by))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def user_exists(self, user_id: int) -> bool:
        """User mavjudligini tekshirish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,))
        result = cursor.fetchone()
        conn.close()
        return result is not None
    
    def get_user(self, user_id: int) -> Optional[Dict]:
        """User ma'lumotini olish"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        result = cursor.fetchone()
        conn.close()
        return dict(result) if result else None
    
    def update_user_phone(self, user_id: int, phone: str) -> bool:
        """User telefon raqamini o'zgartirish"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET phone = ? WHERE user_id = ?", 
                         (phone, user_id))
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def block_user(self, user_id: int) -> bool:
        """Userni bloklash"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET is_blocked = 1 WHERE user_id = ?", 
                         (user_id,))
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def unblock_user(self, user_id: int) -> bool:
        """Userni blokdan chiqarish"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET is_blocked = 0 WHERE user_id = ?", 
                         (user_id,))
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def is_user_blocked(self, user_id: int) -> bool:
        """Userning bloklanganini tekshirish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT is_blocked FROM users WHERE user_id = ?", 
                      (user_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0] == 1 if result else False
    
    # =================== BALANS OPERATSIYALARI ===================
    
    def add_balance(self, user_id: int, amount: int, description: str = "") -> bool:
        """Balansga pul qo'shish"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Balansni yangilash
            cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?",
                         (amount, user_id))
            
            # Transaksiyani yozish
            cursor.execute("""
                INSERT INTO transactions (user_id, amount, type, description)
                VALUES (?, ?, 'credit', ?)
            """, (user_id, amount, description))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def withdraw_balance(self, user_id: int, amount: int) -> bool:
        """Balansdan pul ayirish"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Tekshirish
            cursor.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
            result = cursor.fetchone()
            
            if not result or result[0] < amount:
                conn.close()
                return False
            
            # Balansni yangilash
            cursor.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?",
                         (amount, user_id))
            
            # Transaksiyani yozish
            cursor.execute("""
                INSERT INTO transactions (user_id, amount, type, status)
                VALUES (?, ?, 'debit', 'pending')
            """, (user_id, amount))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def get_balance(self, user_id: int) -> int:
        """User balansini olish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT balance FROM users WHERE user_id = ?", (user_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else 0
    
    # =================== REFERRAL OPERATSIYALARI ===================
    
    def add_referral(self, referrer_id: int, referred_user_id: int, bonus: int) -> bool:
        """Referral qo'shish"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO referrals (referrer_id, referred_user_id, bonus_given)
                VALUES (?, ?, ?)
            """, (referrer_id, referred_user_id, bonus))
            
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def get_referral_count(self, user_id: int) -> int:
        """User referrallar sonini olish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM referrals WHERE referrer_id = ?", 
                      (user_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else 0
    
    def get_user_by_referral_code(self, ref_code: str) -> Optional[int]:
        """Referral code bo'yicha user ID'ni olish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE referral_code = ?", 
                      (ref_code,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None
    
    # =================== PROMO CODE OPERATSIYALARI ===================
    
    def add_promo_code(self, code: str, bonus: int, max_count: int) -> bool:
        """Promokod qo'shish"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO promo_codes (code, bonus, max_count)
                VALUES (?, ?, ?)
            """, (code.upper(), bonus, max_count))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def use_promo_code(self, user_id: int, code: str) -> Tuple[bool, str]:
        """Promo codedan foydalanish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        code = code.upper()
        
        # Kod mavjudligini tekshirish
        cursor.execute("""
            SELECT id, bonus, max_count, used_count FROM promo_codes WHERE code = ?
        """, (code,))
        promo = cursor.fetchone()
        
        if not promo:
            conn.close()
            return False, "❌ Bu promokod mavjud emas!"
        
        promo_id, bonus, max_count, used_count = promo
        
        # Limit tekshirish
        if used_count >= max_count:
            conn.close()
            return False, "❌ Bu promokod chiqib ketgan!"
        
        # Foydalanuvchi allaqachon ishlatganini tekshirish
        cursor.execute("""
            SELECT 1 FROM used_promo_codes WHERE user_id = ? AND promo_code = ?
        """, (user_id, code))
        
        if cursor.fetchone():
            conn.close()
            return False, "❌ Siz bu promokoddan allaqachon foydalandingiz!"
        
        # Promo codedan foydalanish
        cursor.execute("""
            INSERT INTO used_promo_codes (user_id, promo_code)
            VALUES (?, ?)
        """, (user_id, code))
        
        cursor.execute("""
            UPDATE promo_codes SET used_count = used_count + 1 WHERE id = ?
        """, (promo_id,))
        
        # Balansga qo'shish
        cursor.execute("""
            UPDATE users SET balance = balance + ? WHERE user_id = ?
        """, (bonus, user_id))
        
        cursor.execute("""
            INSERT INTO transactions (user_id, amount, type, description)
            VALUES (?, ?, 'credit', ?)
        """, (user_id, bonus, f"Promo kod: {code}"))
        
        conn.commit()
        conn.close()
        
        return True, f"✅ {bonus} so'm bonus berildi!"
    
    # =================== CHANNEL OPERATSIYALARI ===================
    
    def add_channel(self, channel_id: int, channel_name: str) -> bool:
        """Kanal qo'shish"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO channels (channel_id, channel_name)
                VALUES (?, ?)
            """, (channel_id, channel_name))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def remove_channel(self, channel_id: int) -> bool:
        """Kanalni o'chirish"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM channels WHERE channel_id = ?", 
                         (channel_id,))
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False
    
    def get_all_channels(self) -> List[Dict]:
        """Barcha kanallarni olish"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM channels")
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]
    
    # =================== ADMIN OPERATSIYALARI ===================
    
    def add_admin(self, admin_id: int, permission_level: int = 1) -> bool:
        """Admin qo'shish"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO admins (admin_id, permission_level)
                VALUES (?, ?)
            """, (admin_id, permission_level))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def is_admin(self, user_id: int) -> bool:
        """Adminni tekshirish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM admins WHERE admin_id = ?", (user_id,))
        result = cursor.fetchone()
        conn.close()
        return result is not None
    
    def get_all_users(self) -> List[Dict]:
        """Barcha userlarni olish"""
        conn = self.get_connection()
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, username, balance, created_at FROM users")
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]
    
    def get_all_admins(self) -> List[int]:
        """Barcha adminlarni olish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT admin_id FROM admins")
        results = cursor.fetchall()
        conn.close()
        return [row[0] for row in results]
    
    def get_statistics(self) -> Dict:
        """Statistikani olish"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM users")
        total_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE is_blocked = 0")
        active_users = cursor.fetchone()[0]
        
        cursor.execute("SELECT SUM(amount) FROM transactions WHERE type = 'credit'")
        result = cursor.fetchone()
        total_earned = result[0] if result[0] else 0
        
        cursor.execute("SELECT COUNT(*) FROM referrals")
        total_referrals = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "total_earned": total_earned,
            "total_referrals": total_referrals
        }


# Global database instance
db = Database()
