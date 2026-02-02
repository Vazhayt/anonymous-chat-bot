from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import random
import asyncio

# Your bot token
TOKEN = '8232245490:AAGi2uNqFzV-izEm04T7RESpjgPQic8T1lM'

# In-memory storage (use a DB like sqlite3 for production)
waiting_users = []  # List of user IDs waiting to chat
active_chats = {}   # Dict: user_id -> partner_user_id

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in active_chats:
        await update.message.reply_text("You're already in a chat! Use /stop to leave.")
        return
    if user_id in waiting_users:
        await update.message.reply_text("You're already waiting. Please wait for a partner.")
        return
    waiting_users.append(user_id)
    await update.message.reply_text("Joined the waiting pool! Looking for a partner...")
    await try_pair_users(context)

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id in active_chats:
        partner = active_chats[user_id]
        del active_chats[user_id]
        del active_chats[partner]
        await context.bot.send_message(chat_id=partner, text="Your partner left the chat.")
    if user_id in waiting_users:
        waiting_users.remove(user_id)
    await update.message.reply_text("Chat ended. Use /start to join again.")

async def skip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in active_chats:
        await update.message.reply_text("You're not in a chat. Use /start to join.")
        return
    partner = active_chats[user_id]
    del active_chats[user_id]
    del active_chats[partner]
    await context.bot.send_message(chat_id=partner, text="Your partner skipped. Finding a new one...")
    waiting_users.append(partner)
    await try_pair_users(context)
    waiting_users.append(user_id)
    await update.message.reply_text("Skipped! Looking for a new partner...")
    await try_pair_users(context)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in active_chats:
        await update.message.reply_text("You're not in a chat. Use /start to join.")
        return
    partner = active_chats[user_id]
    await context.bot.send_message(chat_id=partner, text=update.message.text)

async def try_pair_users(context: ContextTypes.DEFAULT_TYPE):
    while len(waiting_users) >= 2:
        user1 = waiting_users.pop(0)
        user2 = waiting_users.pop(0)
        active_chats[user1] = user2
        active_chats[user2] = user1
        await context.bot.send_message(chat_id=user1, text="Partner found! Start chatting.")
        await context.bot.send_message(chat_id=user2, text="Partner found! Start chatting.")

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CommandHandler("skip", skip))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == '__main__':
    main()