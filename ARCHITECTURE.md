# 🏗️ BOT ARXITEKTURASI

## 📊 TIZIM DIAGRAMMASI

```
┌─────────────────────────────────────────────────────────────┐
│                      TELEGRAM USER                          │
│                    (Foydalanuvchi)                          │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ /start, tugmalar, xabarlar
                         ↓
┌─────────────────────────────────────────────────────────────┐
│                    🤖 MAIN BOT                              │
│                     main.py                                 │
│              (Aiogram Dispatcher)                           │
└────────────────┬──────────────────────────┬────────────────┘
                 │                          │
         ┌───────▼─────────┬─────────┬──────▼────────┐
         │                 │         │                │
    ┌────▼────┐    ┌──────▼───┐  ┌──▼──────┐  ┌────▼─────┐
    │  START   │    │  USER    │  │ ADMIN   │  │ CALLBACK │
    │ HANDLER  │    │ HANDLER  │  │ HANDLER │  │ HANDLER  │
    └────┬─────┘    └─────┬────┘  └────┬────┘  └────┬─────┘
         │                │            │             │
    ┌────▼─────────────────▼────────────▼─────────────▼────┐
    │                  DATABASE (SQLite3)                   │
    │                                                       │
    │  ┌──────────┐ ┌──────────┐ ┌────────────┐ ┌────────┐ │
    │  │  USERS   │ │REFERRALS │ │TRANSACTIONS│ │ PROMO  │ │
    │  └──────────┘ └──────────┘ └────────────┘ └────────┘ │
    │                                                       │
    │  ┌──────────┐ ┌──────────┐ ┌────────────┐            │
    │  │ CHANNELS │ │  ADMINS  │ │USED_PROMO │            │
    │  └──────────┘ └──────────┘ └────────────┘            │
    └───────────────────────────────────────────────────────┘
```

---

## 👥 USER FLOW (Foydalanuvchi Oqimi)

```
                    ┌─────────────┐
                    │   START     │
                    └──────┬──────┘
                           │
                           ▼
                    ┌──────────────┐
                    │  NEW USER?   │
                    └──┬───────┬───┘
                       │       │
                    YES│       │NO (Existing)
                       ▼       ▼
              ┌─────────────┐ ┌──────────────┐
              │ Referral    │ │ Check Blocked│
              │ Check       │ │              │
              └──────┬──────┘ └──────┬───────┘
                     │               │
                     ▼               ▼
              ┌──────────────┐ ┌──────────────┐
              │ Add User     │ │ Admin Check  │
              │ Save Phone   │ │              │
              └──────┬───────┘ └──────┬───────┘
                     │               │
                     ▼               ▼
              ┌──────────────┐ ┌──────────────┐
              │ Check Subs   │ │ Admin Panel  │
              │              │ │              │
              └──────┬───────┘ └──────┬───────┘
                     │               │
                     ▼               ▼
              ┌──────────────────────────────┐
              │      MAIN MENU              │
              │ 💰 Earn 👤 Profile 💳 Withdraw
              │ 📢 Channel ℹ️ About
              └──────────────────────────────┘
```

---

## 💰 REFERRAL TIZIMI

```
┌──────────────────────────────────────┐
│   Referrer (Taklif qiluvchi)        │
│   referal_code: ABC123XY            │
└──────────────────────────────────────┘
           │
           │ Creates Link
           ▼
  https://t.me/bot?start=ABC123XY
           │
           │ Shares
           ▼
┌──────────────────────────────────────┐
│   New User (Yangi Foydalanuvchi)    │
│   referred_by: ABC123XY             │
└──────────────────────────────────────┘
           │
           │ Opens Link, /start
           ▼
    ┌─────────────────┐
    │ Add Referral    │
    │ +5000 so'm      │
    │ (Referrer)      │
    └─────────────────┘
```

---

## 💾 DATABASE SXEMASI

```
┌─────────────────────────────────────────────┐
│                   USERS                     │
├─────────────────────────────────────────────┤
│ user_id (PK)                                │
│ username, phone, balance                    │
│ referral_code (UNIQUE)                      │
│ referred_by (FK) → users.user_id            │
│ is_blocked, created_at                      │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│                 REFERRALS                   │
├─────────────────────────────────────────────┤
│ id (PK)                                     │
│ referrer_id (FK) → users.user_id            │
│ referred_user_id (FK) → users.user_id       │
│ bonus_given, created_at                     │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│              TRANSACTIONS                   │
├─────────────────────────────────────────────┤
│ id (PK)                                     │
│ user_id (FK) → users.user_id                │
│ amount, type (credit/debit)                 │
│ description, status, created_at             │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│               PROMO_CODES                   │
├─────────────────────────────────────────────┤
│ id (PK)                                     │
│ code (UNIQUE) - "WELCOME2024"               │
│ bonus, max_count, used_count                │
│ created_at                                  │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│             USED_PROMO_CODES                │
├─────────────────────────────────────────────┤
│ id (PK)                                     │
│ user_id (FK) → users.user_id                │
│ promo_code (FK) → promo_codes.code          │
│ used_at                                     │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│                CHANNELS                     │
├─────────────────────────────────────────────┤
│ id (PK)                                     │
│ channel_id (Telegram ID)                    │
│ channel_name (UNIQUE) - "@my_channel"       │
│ created_at                                  │
└─────────────────────────────────────────────┘

┌─────────────────────────────────────────────┐
│                  ADMINS                     │
├─────────────────────────────────────────────┤
│ id (PK)                                     │
│ admin_id (UNIQUE) (FK) → users.user_id      │
│ permission_level                            │
│ created_at                                  │
└─────────────────────────────────────────────┘
```

---

## 📁 HANDLERS ROUTING

```
message: /start
    │
    ▼
┌──────────────────┐
│ start_handler.py │ → NEW USER? → add_user() → phone
└──────────────────┘
                        ↓ EXISTING
                   subscription_check()

message: "💰 Pul ishlash"
    │
    ▼
┌──────────────────┐
│ user_handlers.py │ → referral_menu_keyboard
└──────────────────┘

message: "👤 Profil"
    │
    ▼
┌──────────────────┐
│ user_handlers.py │ → show_profile()
└──────────────────┘

message: "💳 Pul yechish"
    │
    ▼
┌──────────────────┐
│ user_handlers.py │ → amount input → confirm
└──────────────────┘

callback_query: "confirm_withdraw_5000"
    │
    ▼
┌───────────────────────┐
│ callback_handlers.py  │ → withdraw_balance() → notify_admin()
└───────────────────────┘

message: ADMIN_ID
    │
    ▼
┌──────────────────────┐
│ admin_handlers.py    │ → admin_menu_keyboard
└──────────────────────┘

callback_query: "list_users"
    │
    ▼
┌───────────────────────┐
│ admin_handlers.py     │ → get_all_users() → display
└───────────────────────┘
```

---

## 🔐 SECURITY LAYERS

```
┌─────────────────────────────────────────┐
│         REQUEST ENTRY POINT             │
└────────────────────┬────────────────────┘
                     │
        ┌────────────▼─────────────┐
        │   Rate Limiting Check    │
        │ (5 requests per 60 sec)  │
        └────────────┬─────────────┘
                     │
        ┌────────────▼─────────────┐
        │  User Blocked Check      │
        │ (is_blocked = 0)         │
        └────────────┬─────────────┘
                     │
        ┌────────────▼─────────────┐
        │ Admin Verification       │
        │ (for admin commands)     │
        └────────────┬─────────────┘
                     │
        ┌────────────▼─────────────┐
        │ Process Request          │
        │ (Execute handler)        │
        └─────────────────────────┘
```

---

## ⚙️ MESSAGE PROCESSING FLOW

```
Telegram Message
    │
    ▼
Aiogram receives
    │
    ▼
Dispatcher routes to handler
    │
    ├─► TextMessage Handler
    ├─► CallbackQuery Handler
    ├─► ContactMessage Handler
    └─► Other Handlers
    │
    ▼
Handler executes:
    ├─► Database query (if needed)
    ├─► Validation
    ├─► Business logic
    └─► Response generation
    │
    ▼
Keyboard created (if needed)
    │
    ├─► ReplyKeyboardMarkup (main menu)
    ├─► InlineKeyboardMarkup (buttons)
    └─► ContactKeyboard (phone)
    │
    ▼
Message sent to Telegram
    │
    ▼
User receives reply
```

---

## 🎯 ADMIN PANEL HIERARCHY

```
┌────────────────────────────────────────┐
│         ADMIN COMMAND RECEIVED         │
└────────────┬─────────────────────────┘
             │
             ▼
    ┌────────────────────┐
    │ Check if Admin?    │
    └────┬───────────┬───┘
         │YES        │NO
         ▼           ▼
    ┌─────────┐  ❌ Deny
    │Show Menu│
    └────┬────┘
         │
    ┌────▼──────────────────────────┐
    │  Admin Menu Options            │
    ├────────────────────────────────┤
    │ 📊 Statistics                  │
    │ 👥 Users Management            │
    │ 💰 Balance Management          │
    │ 📢 Broadcast                   │
    │ 🛠️ Channels Management         │
    │ 👑 Admin Management            │
    └────────────────────────────────┘
```

---

## 🚀 DEPLOYMENT FLOW

```
Git Repository
    │
    ▼
GitHub / GitLab
    │
    ├─► Render
    ├─► Railway
    ├─► Replit
    ├─► Docker → Cloud
    └─► VPS / Server
    │
    ▼
Environment Variables
    │
    ├─► BOT_TOKEN
    ├─► ADMIN_IDS
    └─► Other config
    │
    ▼
pip install -r requirements.txt
    │
    ▼
python main.py
    │
    ▼
Bot running in production
    │
    ▼
Monitoring & Logging
```

---

**Bu tizim diagrammasi botning ishlash prinsipini ko'rsatadi! 🏗️**
