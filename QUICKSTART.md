# ⚡ TEZKOR START - BOSHLANISH

Botni **5 minutda** ishga tushiring! 🚀

---

## 1️⃣ BOT TOKEN OLISH

### Telegram'da BotFather'ga yozing:

```
@BotFather
```

### Komandalari:
```
/start
/newbot

Bot nomi: Pul Ishlash Boti
Bot username: pul_ishlash_bot

✅ Tokenni saqlang: 123456789:ABCDEFghijklmnopqrstu
```

---

## 2️⃣ REPOSITORY KLONLASH

```bash
git clone https://github.com/USERNAME/Pul_ishlash_uchun_bot.git
cd Pul_ishlash_uchun_bot
```

---

## 3️⃣ SETUP (Jami 2 DAQIQA)

### MacOS / Linux:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### Windows (PowerShell):

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

---

## 4️⃣ .ENV SOZLASH

```bash
nano .env
# yoki NotePad / VS Code
```

Quyidagini yozing:

```
BOT_TOKEN=123456789:ABCDEFghijklmnopqrstu
ADMIN_IDS=YOUR_USER_ID
```

**Admin ID ni bilish uchun:**
- Telegram'da `@userinfobot` ga yozing
- ID'ni ko'ring va `.env`'ga qo'ying

---

## 5️⃣ BOTNI ISHGA TUSHIRISH

```bash
python main.py
```

Agar bu xabari ko'rsa - TAYYOR:
```
2024-04-26 12:34:56 - __main__ - INFO - 🤖 Bot ishga tushmoqda...
```

---

## 6️⃣ BOTNI TEST QILISH

Telegram'da bot usernamingizni yozing:
```
@pul_ishlash_bot
```

Yoki bot link:
```
https://t.me/pul_ishlash_bot
```

**`/start`** bosing va menyu paydo bo'ladi! ✅

---

## 🎯 KEYINGI QADAMLAR

### Konfiguratsiyani O'zgartirish

`config.py` faylida o'zgartiring:

```python
REFERRAL_BONUS = 5000        # Referral bonusi (so'm)
MIN_WITHDRAW = 50000         # Minimal yechish miqdori
```

### Admin Panelni Tekshirish

Botda **`/start`** bosing va admin tugmalarini ko'ring.

### Majburiy Kanallarni Qo'shish

```python
# config.py
REQUIRED_CHANNELS = [
    {"channel_id": -1001234567890, "channel_name": "@my_channel"},
]
```

---

## ❓ QO'NG'IROQQA DUCH KELGAN?

### Problem: Bot ishga tushmadi

```bash
# 1. Python versiyasini tekshiring
python --version  # 3.8+ kerak

# 2. Token'ni tekshiring
echo $BOT_TOKEN

# 3. Qayta o'rnatting
pip install -r requirements.txt --force-reinstall
```

### Problem: "ModuleNotFoundError"

```bash
# Oxirgi kutubxonalarni o'rnatting
pip install -r requirements.txt
```

### Problem: Database xatoligi

```bash
# Database'ni o'chirish
rm bot_data.db

# Botni qayta boshlang
python main.py
```

---

## 📚 BA'ZI KOMMANDALAR

| Komanda | Nima qiladi |
|---------|-----------|
| `/start` | Bot boshlash |
| `/menu` | Menyu |
| `/help` | Yordam |

---

## 🚀 CLOUD'DA JOYLASHTIRISH

Agar lokal'da ishlagandan keyin cloud'da joylashtirmoqchi bo'lsangiz:

👉 [DEPLOYMENT.md](DEPLOYMENT.md) o'qing

**Top 3 Tavsiya:**
1. **Render** - Eng oson (FREE)
2. **Railway** - Juda tez
3. **Replit** - Dastlabki boshlash uchun

---

## ✅ KICHIK CHECKLIST

- [ ] Bot token saqlandi
- [ ] Repo klonlandi
- [ ] Virtual env yaratildi
- [ ] `.env` sozlandi
- [ ] `python main.py` ishga tushdi
- [ ] Bot testga oson ✅

---

## 🎉 TUGADI!

Siz endi **ishchi Telegram boti** yaratdingiz! 🎊

**Keyingi qadamlar:**
- Promokodlarni qo'shish
- Kanallarni qo'shish
- Admin panel'ni tekshirish
- Deployment

---

**Savollar bo'lsa, GitHub Issues'da yozing!**

Happy Coding! 🚀💻
