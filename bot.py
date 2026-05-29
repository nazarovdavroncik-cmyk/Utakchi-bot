import sqlite3
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from telegram.constants import ChatAction
import logging

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Token
BOT_TOKEN = "8902216767:AAGA0oiYNxzjx0h5Hb6Kz3iO9yQvlCGU28Y"
ADMIN_ID = 5764831373

# Database
DB_FILE = "utakchi_bot.db"

def init_db():
    """Database init"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def get_db():
    """Database connection"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command"""
    user_id = update.effective_user.id
    username = update.effective_user.username or f"User_{user_id}"
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if user exists
    cursor.execute('SELECT status FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    
    if result:
        status = result['status']
        if status == 'approved':
            await update.message.reply_text(
                "🎬 Xush kelibsiz! Siz xabar tarqata olasiz.\n\n"
                "Buyruqlar:\n"
                "/broadcast - Xabar tarqatish"
            )
        elif status == 'rejected':
            await update.message.reply_text("❌ Siz ruxsat olmadingiz!")
        else:
            await update.message.reply_text("⏳ Admin tasdiqini kutmoqdamiz...")
    else:
        # Add new user
        cursor.execute(
            'INSERT INTO users (user_id, username, status) VALUES (?, ?, ?)',
            (user_id, username, 'pending')
        )
        conn.commit()
        
        # Send notification to admin
        keyboard = [
            [
                InlineKeyboardButton("✅ Approve", callback_data=f"approve_{user_id}"),
                InlineKeyboardButton("❌ Reject", callback_data=f"reject_{user_id}")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"👤 Yangi foydalanuvchi kelib tushdi!\n\n"
                 f"ID: {user_id}\n"
                 f"Username: @{username}",
            reply_markup=reply_markup
        )
        
        await update.message.reply_text("⏳ Admin tasdiqini kutmoqdamiz...")
    
    conn.close()

async def approve_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Approve user"""
    query = update.callback_query
    user_id = int(query.data.split('_')[1])
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET status = ? WHERE user_id = ?', ('approved', user_id))
    conn.commit()
    conn.close()
    
    # Notify user
    await context.bot.send_message(
        chat_id=user_id,
        text="✅ Siz tasdiqlandi! Xabar tarqata olasiz.\n\n/broadcast - Xabar tarqatish"
    )
    
    await query.edit_message_text(text=f"✅ User {user_id} tasdiqlandi!")

async def reject_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Reject user"""
    query = update.callback_query
    user_id = int(query.data.split('_')[1])
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET status = ? WHERE user_id = ?', ('rejected', user_id))
    conn.commit()
    conn.close()
    
    # Notify user
    await context.bot.send_message(
        chat_id=user_id,
        text="❌ Siz ruxsat olmadingiz!"
    )
    
    await query.edit_message_text(text=f"❌ User {user_id} rad qilindi!")

async def broadcast_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start broadcast"""
    user_id = update.effective_user.id
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT status FROM users WHERE user_id = ?', (user_id,))
    result = cursor.fetchone()
    conn.close()
    
    if not result or result['status'] != 'approved':
        await update.message.reply_text("❌ Sizda ruxsat yo'q!")
        return
    
    await update.message.reply_text("📝 Xabar yozing (100 ta user-ga tarqatiladi):")
    context.user_data['broadcasting'] = True

async def handle_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle broadcast message"""
    if not context.user_data.get('broadcasting'):
        return
    
    user_id = update.effective_user.id
    message_text = update.message.text
    
    # Get approved users
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('SELECT user_id FROM users WHERE status = ? AND user_id != ?', ('approved', user_id))
    users = cursor.fetchall()
    
    # Send message to users (max 100)
    count = 0
    for user_row in users[:100]:
        try:
            await context.bot.send_message(
                chat_id=user_row['user_id'],
                text=f"{message_text}\n\n📢 @Utakchi_bot orqali yuborildi"
            )
            count += 1
        except Exception as e:
            logger.error(f"Error sending message: {e}")
    
    conn.close()
    
    await update.message.reply_text(f"✅ Xabar {count} ta user-ga tarqatildi!")
    context.user_data['broadcasting'] = False

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show statistics (only for admin)"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("❌ Faqat admin uchun!")
        return
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) as total FROM users')
    total = cursor.fetchone()['total']
    
    cursor.execute('SELECT COUNT(*) as approved FROM users WHERE status = ?', ('approved',))
    approved = cursor.fetchone()['approved']
    
    cursor.execute('SELECT COUNT(*) as pending FROM users WHERE status = ?', ('pending',))
    pending = cursor.fetchone()['pending']
    
    cursor.execute('SELECT COUNT(*) as rejected FROM users WHERE status = ?', ('rejected',))
    rejected = cursor.fetchone()['rejected']
    
    conn.close()
    
    stats_text = f"""📊 Statistika:
    
Jami foydalanuvchi: {total}
✅ Tasdiqlangan: {approved}
⏳ Kutmoqda: {pending}
❌ Rad qilingan: {rejected}
    """
    
    await update.message.reply_text(stats_text)

async def main():
    """Main function"""
    init_db()
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("broadcast", broadcast_start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CallbackQueryHandler(approve_callback, pattern="^approve_"))
    app.add_handler(CallbackQueryHandler(reject_callback, pattern="^reject_"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_broadcast))
    
    # Start bot
    await app.run_polling()

if __name__ == '__main__':
    import asyncio
    asyncio.run(main())
