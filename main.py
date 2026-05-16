import os
import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)

# =========================
# CONFIG
# =========================
BOT_TOKEN = os.getenv("8842288824:AAHD_fMA4uAQQzVOGZslWnT100kfixCSqvA")
ADMIN_USERNAME = "Sapan_11"
UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# Conversation States
ASK_FILENAME, WAIT_FILE = range(2)

# =========================
# START COMMAND
# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📁 File Upload", callback_data="file_upload")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "Welcome to File Store Bot 🚀\n\n"
        "Button click karke upload info dekho.",
        reply_markup=reply_markup,
    )


# =========================
# BUTTON HANDLER
# =========================
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "file_upload":
        await query.message.reply_text(
            "📤 File upload karne ke liye:\n\n"
            "Command use karo: /upload\n\n"
            "⚠️ Sirf admin upload kar sakta hai."
        )


# =========================
# CHECK ADMIN
# =========================
def is_admin(update: Update):
    user = update.effective_user

    if user.username:
        return user.username.lower() == ADMIN_USERNAME.lower()

    return False


# =========================
# UPLOAD COMMAND
# =========================
async def upload_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text(
            "❌ Aap admin nahi ho.\n"
            f"Admin: @{ADMIN_USERNAME}"
        )
        return ConversationHandler.END

    await update.message.reply_text(
        "📝 File ka naam bhejo."
    )

    return ASK_FILENAME


# =========================
# RECEIVE FILE NAME
# =========================
async def receive_filename(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["filename"] = update.message.text

    await update.message.reply_text(
        "📂 Ab file upload karo."
    )

    return WAIT_FILE


# =========================
# RECEIVE FILE
# =========================
async def receive_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    file_name = context.user_data.get("filename")

    document = update.message.document

    if not document:
        await update.message.reply_text(
            "❌ Please valid file upload karo."
        )
        return WAIT_FILE

    tg_file = await document.get_file()

    original_name = document.file_name
    ext = os.path.splitext(original_name)[1]

    final_name = f"{file_name}{ext}"
    save_path = os.path.join(UPLOAD_FOLDER, final_name)

    await tg_file.download_to_drive(save_path)

    await update.message.reply_text(
        f"✅ File save ho gayi:\n{final_name}"
    )

    return ConversationHandler.END


# =========================
# CANCEL
# =========================
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ Upload cancel ho gaya.")
    return ConversationHandler.END


# =========================
# MAIN FUNCTION
# =========================
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("upload", upload_command)],
        states={
            ASK_FILENAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_filename)
            ],
            WAIT_FILE: [
                MessageHandler(filters.Document.ALL, receive_file)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(conv_handler)

    print("Bot running...")
    app.run_polling()


if __name__ == "__main__":
    main()