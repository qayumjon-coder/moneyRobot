# 🚀 DEPLOYMENT - BOTNI ISHGA TUSHIRISH

Bu fayl botni production'da ishga tushirish bo'yicha ko'rsatmalarni o'z ichiga oladi.

---

## 🖥️ LOKAL O'RNATISH (Development)

### 1. Asosiy sozlamalar

```bash
# Repository'ni klonlash
git clone <repo-url>
cd Pul_ishlash_uchun_bot

# Virtual environment yaratish
python -m venv venv
source venv/bin/activate  # Linux/Mac
# yoki
venv\Scripts\activate  # Windows (PowerShell yoki CMD)

# Kutubxonalarni o'rnatish
pip install -r requirements.txt
```

### 2. .env faylini sozlash

```bash
cp .env.example .env
nano .env  # yoki o'zingiz sevgan editorni ishlatting
```

Keyin quyidagini kiriting:
```
BOT_TOKEN=YOUR_ACTUAL_BOT_TOKEN
ADMIN_IDS=YOUR_USER_ID,OTHER_ADMIN_ID
```

### 3. Botni ishga tushirish

```bash
python main.py
```

Xabar bo'lsa:
```
2024-XX-XX XX:XX:XX - __main__ - INFO - 🤖 Bot ishga tushmoqda...
```

---

## ☁️ CLOUD DEPLOYMENT

### 1. Heroku'da (DEPRECATED ⚠️ - Heroku free tier o'chirildi)

Alternative'larni ishlating: **Render**, **Replit**, **Railway**, **Vercel**

### 2. Render'da o'rnatish

#### 2.1 Repository'ni GitHub'ga push qiling

```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/USERNAME/Pul_ishlash_uchun_bot.git
git push -u origin main
```

#### 2.2 Render'da yangi Web Service yaratish

1. [Render.com](https://render.com) ga boring
2. "New" → "Web Service" bosing
3. GitHub repository'ni tanlang
4. Quyidagi sozlamalarni o'rnatting:

| Sozlama | Qiymat |
|---------|--------|
| Name | `pul-ishlash-bot` |
| Environment | `Python 3` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `python main.py` |

#### 2.3 Environment Variables'ni sozlash

1. "Environment" tabiga boring
2. Quyidagilarni qo'shting:
   - `BOT_TOKEN` = your_token
   - `ADMIN_IDS` = 123456789,987654321

#### 2.4 Deploy qiling

"Deploy" tugmasini bosing va kutting.

---

### 3. Railway'da o'rnatish

1. [Railway.app](https://railway.app) ga boring
2. "New Project" → "Deploy from GitHub"
3. Repository'ni tanlang
4. "Add Variables" bo'limida:
   - `BOT_TOKEN`
   - `ADMIN_IDS`
5. "Deploy" bosing

---

### 4. Replit'da o'rnatish (Eng oson!)

1. [Replit.com](https://replit.com) ga boring
2. "New Repl" → "Import from GitHub"
3. GitHub linkini kiriting
4. "Secrets" bo'limida `.env` o'zgaruvchilarini qo'shting
5. "Run" bosing

---

## 🐳 DOCKER'DA O'RNATISH

### Dockerfile yaratish

```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  bot:
    build: .
    environment:
      - BOT_TOKEN=${BOT_TOKEN}
      - ADMIN_IDS=${ADMIN_IDS}
    volumes:
      - ./bot_data.db:/app/bot_data.db
    restart: unless-stopped
```

### Deploy

```bash
docker-compose up -d
```

---

## 🐧 LINUX SERVER'DA (VPS/Dedicated)

### Kontol qilish uchun Systemd service yaratish

```bash
sudo nano /etc/systemd/system/pul-bot.service
```

Quyidagini yozing:

```ini
[Unit]
Description=Pul Ishlash Bot
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/Pul_ishlash_uchun_bot
ExecStart=/home/ubuntu/Pul_ishlash_uchun_bot/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Aktivatsiya

```bash
sudo systemctl daemon-reload
sudo systemctl enable pul-bot
sudo systemctl start pul-bot

# Statusni tekshirish
sudo systemctl status pul-bot

# Loglarni ko'rish
sudo journalctl -u pul-bot -f
```

---

## 📊 LOGGING VA MONITORING

### Loglarni saqlash

```bash
# Bot faylini loglar bilan ishga tushirish
nohup python main.py > bot.log 2>&1 &
```

### Log rotatsiyasi

```bash
# /etc/logrotate.d/pul-bot faylini yaratish
/home/ubuntu/Pul_ishlash_uchun_bot/bot.log {
    daily
    rotate 7
    compress
    missingok
    notifempty
}
```

---

## 🔒 XAVFSIZLIK

### 1. .env faylini xavfsiz saqlash

```bash
# Faylni readonly qilish
chmod 600 .env

# Git'dan yashirilganini tekshirish
grep ".env" .gitignore
```

### 2. Database backupi

```bash
# Kunlik backup
0 2 * * * cp /home/ubuntu/Pul_ishlash_uchun_bot/bot_data.db /home/ubuntu/backups/bot_data_$(date +\%Y\%m\%d).db
```

### 3. Admin ID'larni tekshirish

Bot bir marta ishga tushadimi, `config.py'dagi ADMIN_IDS'ni tekshiring.

---

## 🐛 TROUBLESHOOTING

### Problem: Bot ishga tushmasligi

```bash
# Token'ni tekshiring
echo $BOT_TOKEN

# Python versiyasini tekshiring
python --version  # 3.8+ bo'lishi kerak

# Kutubxonalarni qayta o'rnatting
pip install -r requirements.txt --force-reinstall
```

### Problem: Database xatoligi

```bash
# Database'ni o'chirish (OGOHLANTI: Barcha ma'lumotlar o'chadi!)
rm bot_data.db

# Botni qayta ishga tushirish
python main.py
```

### Problem: Ramadan billari/Memory xatoligi

```bash
# Process'ni ko'rish
ps aux | grep python

# RAM'ni tekshirish
free -h

# O'tqir jarayonni to'xtatish
kill -9 <PID>
```

---

## 📈 PERFORMANCE TUNING

### 1. Database o'ptimizatsiyasi

```python
# database.py'da indekslar qo'shish
cursor.execute("CREATE INDEX idx_user_id ON users(user_id)")
cursor.execute("CREATE INDEX idx_referrer_id ON referrals(referrer_id)")
```

### 2. Caching (Opsional)

Redis yoki in-memory cache'ni ishlating:

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def get_user_cached(user_id):
    return db.get_user(user_id)
```

### 3. Connection Pool

PostgreSQL'ga o'tganingizda:

```python
import psycopg2.pool

connection_pool = psycopg2.pool.SimpleConnectionPool(
    1, 20, 
    dbname="bot_db",
    user="postgres",
    password="password",
    host="localhost"
)
```

---

## 📱 UPDATES VA MAINTENANCE

### Bot'ni yangilash

```bash
git pull origin main
pip install -r requirements.txt
sudo systemctl restart pul-bot
```

### Backup'dan restore qilish

```bash
cp /home/ubuntu/backups/bot_data_20240426.db /home/ubuntu/Pul_ishlash_uchun_bot/bot_data.db
```

---

## ✅ DEPLOYMENT CHECKLIST

- [ ] Bot token o'rnatildi
- [ ] Admin ID'lari o'rnatildi
- [ ] .env fayli .gitignore'da
- [ ] Database backupi o'rnatildi
- [ ] Logging o'rnatildi
- [ ] Systemd service o'rnatildi
- [ ] Firewall port 80/443 ochiq
- [ ] SSL sertifikatlar o'rnatildi (opsional)
- [ ] Monitoring o'rnatildi
- [ ] Error tracking o'rnatildi (Sentry, etc)

---

## 📞 QO'SHIMCHA RESURSLAR

- [Aiogram Documentation](https://docs.aiogram.dev/)
- [Render Docs](https://render.com/docs)
- [Railway Docs](https://docs.railway.app/)
- [Telegram Bot API](https://core.telegram.org/bots/api)

---

**Omad tilar! 🚀**
