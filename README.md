# 🎬 Utakchi Bot - Admin Approval System

Bu bot foydalanuvchilarni admin tasdiqi orqali qo'shadi va xabarlarni tarqatib beradi.

## ✨ Funksiyalari

- ✅ **Admin Approval** - Yangi user-lar admin tasdiqi kerak
- 📢 **Broadcast** - Tasdiqlangan user-larga xabar tarqatish
- 📊 **Statistics** - Foydalanuvchi statistikasi
- 🔔 **Notifications** - Yangi user haqida admin xabari

## 🚀 Railway-ga Deploy Qilish

### 1. Railway.app-ga kirish
- https://railway.app ga kirish
- GitHub-ga ulash

### 2. New Project yaratish
- "New Project" → "Deploy from GitHub repo"
- utakchi-bot repositoriyasini tanlash

### 3. Environment Variables
Projectda quyidagi o'zgaruvchilarni qo'shish:

```
BOT_TOKEN=8902216767:AAGA0oiYNxzjx0h5Hb6Kz3iO9yQvlCGU28Y
ADMIN_ID=5764831373
```

### 4. Deploy
- "Deploy" tugmasini bosing
- Bot 24/7 ishga tushadi!

## 📖 Buyruqlar

- `/start` - Bot-ga kirish
- `/broadcast` - Xabar tarqatish (faqat tasdiqlangan user-lar)
- `/stats` - Statistika (faqat admin)

## 🔧 Lokal Ishlatish

```bash
# Requirements o'rnatish
pip install -r requirements.txt

# Bot ishga tushirish
python bot.py
```

## 📊 Database

Bot SQLite database-dan foydalanadi (`utakchi_bot.db`).

## ⚙️ Sozlamalar

`bot.py` faylida:
- `BOT_TOKEN` - Telegram bot token
- `ADMIN_ID` - Admin Telegram ID
- `DB_FILE` - Database fayli

## 👨‍💻 Yaratuvchi

@Utakchi_bot

## 📝 Litsenziya

MIT
