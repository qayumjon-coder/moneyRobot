# 💰 PUL ISHLASH BOTI

Telegram orqali **referal tizimi**, **promokodlar** va **balans boshqaruvi** orqali pul ishlash platformasi.

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Aiogram](https://img.shields.io/badge/Aiogram-3.2+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 🎯 Asosiy Funksiyalar

### 👤 Foydalanuvchi Oqimi

- ✅ `/start` komandasi bilan ro'yxatdan o'tish
- ✅ Referral kodi bilan taklif qilish
- ✅ Telefon raqam tasdiqlanishi
- ✅ Majburiy obuna tekshiruvi
- ✅ Asosiy menyu orqali navigatsiya

### 💰 Pul Ishlash Bo'limi

- 🔗 Shaxsiy referral linki
- 👥 Referrallar sonini kuzatish
- 💵 Har bir referral uchun bonus (default: 5000 so'm)
- 🎁 Promokod tizimi
- 💳 Pul yechish (manual admin tekshiruvi)

### 👮 Admin Panel

- 📊 **Statistika**: Jami userlar, aktiv userlar, umumiy ishlangan
- 👥 **Foydalanuvchilar**: Ro'yxat, bloklash/unblock
- 💰 **Balans boshqaruvi**: Pul qo'shish/ayirish
- 📢 **Broadcast**: Barcha userlarga xabar
- 🛠️ **Kanallar**: Majburiy obuna kanallarini boshqarish
- 👑 **Admin boshqaruvi**: Yangi admin qo'shish

---

## 🛠️ Texnologiya Stack

```
Backend:        Python 3.8+
Bot Framework:  Aiogram 3.2+
Database:       SQLite3
async/await:    asyncio
```

---

## 📦 O'rnatish

### 1. Repository'ni klonlash
```bash
git clone <repo-url>
cd Pul_ishlash_uchun_bot
```

### 2. Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# yoki
venv\Scripts\activate  # Windows
```

### 3. Kutubxonalar
```bash
pip install -r requirements.txt
```

### 4. .env fayli
```bash
cp .env.example .env
```

Keyin `.env` faylini tahrir qiling:
```
BOT_TOKEN=YOUR_BOT_TOKEN
ADMIN_IDS=123456789,987654321
```

### 5. Botni ishga tushirish
```bash
python main.py
```

---

## 🔑 Bot Token Olish

1. **Telegram'da** `@BotFather`'ga yozing
2. `/newbot` buyrugini bajaring
3. Bot nomi va usernameni kiriting
4. Olingan tokenni `.env`'ga qo'ying

---

## 👤 Admin Setup

1. Telegram'da `@userinfobot`'ga yozing
2. O'zingizning user ID'ngizni oladiski
3. `.env`'da `ADMIN_IDS` ga qo'ying:
   ```
   ADMIN_IDS=YOUR_USER_ID,OTHER_ADMIN_ID
   ```

---

## 📋 Komandalar

### Foydalanuvchi Komandalar
```
/start          - Bot boshlash va ro'yxatdan o'tish
/menu           - Asosiy menyu
/help           - Yordam
```

### Admin Komandalar
```
📊 Statistika    - Bot statistikasi
👥 Foydalanuvchilar  - User boshqaruvi
💰 Balans        - Balans boshqaruvi
📢 Broadcast     - Xabar yuborish
🛠 Kanallar      - Obuna kanallarini boshqarish
👑 Admin         - Admin boshqaruvi
```

---

## 💾 Database Sxemasi

### users
- `user_id` (PRIMARY KEY)
- `username`
- `phone`
- `balance`
- `referral_code`
- `referred_by`
- `is_blocked`
- `created_at`

### referrals
- `id` (PRIMARY KEY)
- `referrer_id` (FK)
- `referred_user_id` (FK)
- `bonus_given`
- `created_at`

### transactions
- `id` (PRIMARY KEY)
- `user_id` (FK)
- `amount`
- `type` (credit/debit)
- `status` (pending/approved/rejected)
- `created_at`

### promo_codes
- `id` (PRIMARY KEY)
- `code` (UNIQUE)
- `bonus`
- `max_count`
- `used_count`

### channels
- `id` (PRIMARY KEY)
- `channel_id`
- `channel_name` (UNIQUE)

### admins
- `id` (PRIMARY KEY)
- `admin_id` (UNIQUE)
- `permission_level`

---

## ⚙️ Konfiguratsiya

`config.py` faylida o'zgartiring:

```python
# Referral bonus (so'm)
REFERRAL_BONUS = 5000

# Minimal pul yechish miqdori
MIN_WITHDRAW = 50000

# Majburiy obuna kanallar
REQUIRED_CHANNELS = [
    {"channel_id": -1001234567890, "channel_name": "@channel_name"}
]

# Promokodlar
PROMO_CODES = {
    "WELCOME2024": {"bonus": 10000, "count": 100, "used": 0},
}
```

---

## 🏗️ Loyiha Struktura

```
Pul_ishlash_uchun_bot/
├── config.py                    # Konfiguratsiya
├── database.py                  # SQLite3 DB
├── main.py                      # Asosiy bot fayli
├── handlers/
│   ├── __init__.py
│   ├── start_handler.py         # /start komandasi
│   ├── user_handlers.py         # Foydalanuvchi menyu
│   └── admin_handlers.py        # Admin panel
├── keyboards/
│   ├── __init__.py
│   └── user_keyboards.py        # Tugmalar
├── utils/
│   ├── __init__.py
│   └── helper.py                # Yordamchi funksiyalar
├── .env                         # Sozlamalar (git'dan yashirina)
├── .env.example                 # Namuna
├── .gitignore
├── README.md
└── requirements.txt
```

---

## 🚀 Loyiha Kengaytirish

### Email orqali balans yechish qo'shish
```python
# handlers/email_handler.py
# Email konfirmatsiyasi bilan pul yechish
```

### Cryptocurrency bilan to'lov
```python
# handlers/crypto_handler.py
# Bitcoin, Ethereum va boshqalari bilan to'lov
```

### Statistika exporti
```python
# utils/export.py
# CSV, Excel formatida export
```

---

## 🐛 Debugging

### Muammo: Bot ishga tushmasligi
```bash
# 1. Token tekshiring
python -c "from config import BOT_TOKEN; print(BOT_TOKEN)"

# 2. Internet ulanishini tekshiring
ping 8.8.8.8

# 3. Log'larni ko'ring
python main.py
```

### Muammo: Database xatoligi
```bash
# Database'ni qayta yaratish
rm bot_data.db
python main.py
```

---

## 📞 Qo'shimcha

- **GitHub Issues**: Xatoliklar uchun
- **Discussions**: Savollar va takliflar uchun
- **Pull Requests**: Hissa qo'shish uchun

---

## 📄 Litsenziya

MIT License - Qo'shni foydalaning!

---

## 💡 Maslahat

- Hozirda bot **SQLite3** ishlatadi, keyinchalik **PostgreSQL** o'zgartirilishi mumkin
- Admin panel **Broadcast** funksiyasi haqli foydalanuvchilar uchun qo'llanilishi kerak
- Rate limiting spam'dan himoya qiladi

---

**Happy Coding! 🎉🚀**

Agar sizga yoqsa, ⭐ qo'ying!
