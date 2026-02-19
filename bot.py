from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import sqlite3
from datetime import datetime

TOKEN = "YOUR_BOT_TOKEN"
ADMIN_ID = 123456789  # তোমার Telegram ID বসাও

# Database Setup
conn = sqlite3.connect("accounts.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS accounts (
    user_id INTEGER,
    age INTEGER,
    connections INTEGER,
    price TEXT,
    submit_date TEXT,
    payment_status TEXT,
    payment_method TEXT,
    payment_date TEXT
)
""")
conn.commit()

# Price Logic
def calculate_price(age, connections):
    if age == 1 and connections == 0:
        return "500 Taka"
    elif age == 2 and connections >= 100:
        return "1000 Taka"
    elif age == 3 and connections >= 300:
        return "1500 Taka"
    else:
        return "Manual Review"

# Start Menu
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("💰 Check Price", callback_data='price')],
        [InlineKeyboardButton("📤 Submit Account", callback_data='submit')],
        [InlineKeyboardButton("📞 Contact Admin", callback_data='contact')],
    ]
    await update.message.reply_text(
        "LinkedIn Account Buyer Bot",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# Button Actions
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "price":
        await query.message.reply_text("Format: Age Connections\nExample: 2 150")

    elif query.data == "submit":
        await query.message.reply_text("Send Age and Connections\nExample: 2 150")

    elif query.data == "contact":
        await query.message.reply_text(
            "Admin Contact:\n"
            "📱 WhatsApp: 01944190032\n"
            "📨 Telegram: @KAMRULxORJINAL"
        )

    elif query.data.startswith("paid_"):
        user_id = int(query.data.split("_")[1])
        payment_date = datetime.now().strftime("%Y-%m-%d %H:%M")
        cursor.execute("""
            UPDATE accounts
            SET payment_status=?, payment_method=?, payment_date=?
            WHERE user_id=?
        """, ("Paid", "Manual Entry", payment_date, user_id))
        conn.commit()
        await query.message.reply_text("Payment Marked as Paid ✅")

# Handle Submission
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        age, connections = map(int, update.message.text.split())
        price = calculate_price(age, connections)
        submit_date = datetime.now().strftime("%Y-%m-%d %H:%M")

        cursor.execute("""
            INSERT INTO accounts VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (update.message.from_user.id, age, connections, price,
              submit_date, "Pending", "None", "None"))
        conn.commit()

        await update.message.reply_text(f"Estimated Price: {price}")

        # Notify Admin
        keyboard = [[InlineKeyboardButton("✅ Mark Paid", callback_data=f"paid_{update.message.from_user.id}")]]
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"""
New Submission
User: {update.message.from_user.id}
Age: {age}
Connections: {connections}
Price: {price}
Submitted: {submit_date}
Status: Pending
""",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    except:
        await update.message.reply_text("Invalid Format. Example: 2 150")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(MessageHandler(filters.TEXT, handle_message))

app.run_polling()
