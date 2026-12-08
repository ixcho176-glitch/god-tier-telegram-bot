
import os
import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")
VIDEO_URL = os.getenv("VIDEO_URL", "")
MUSIC_URL = os.getenv("MUSIC_URL", "")
ADULT_CONTENT_URL = os.getenv("ADULT_CONTENT_URL", "")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))


def main_menu():
    keyboard = [
        [
            InlineKeyboardButton("🎬 Video", callback_data="video"),
            InlineKeyboardButton("🎵 Music", callback_data="music")
        ],
        [
            InlineKeyboardButton("🔞 18+ Section", callback_data="adult"),
            InlineKeyboardButton("⚙️ Settings", callback_data="settings")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["age_verified"] = False

    keyboard = [
        [InlineKeyboardButton("✅ I am 18 or older",
                              callback_data="verify")],
        [InlineKeyboardButton("❌ I am under 18",
                              callback_data="underage")]
    ]

    await update.message.reply_text(
        "👋 Welcome to Entertainment Bot!\n\n"
        "Please confirm that you are 18 or older "
        "to continue to the age-restricted section.\n\n"
        "By continuing, you agree to use the bot legally.",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    choice = query.data

    if choice == "verify":
        context.user_data["age_verified"] = True
        await query.edit_message_text(
            "🎉 Welcome!\n\nChoose a section:",
            reply_markup=main_menu()
        )

    elif choice == "underage":
        context.user_data["age_verified"] = False
        await query.edit_message_text(
            "Access denied. This section is for adults only."
        )

    elif choice == "video":
        keyboard = []
        if VIDEO_URL:
            keyboard.append([
                InlineKeyboardButton("▶️ Open Videos", url=VIDEO_URL)
            ])
        keyboard.append([
            InlineKeyboardButton("⬅️ Main Menu", callback_data="home")
        ])
        await query.edit_message_text(
            "🎬 VIDEO SECTION\n\n"
            "Explore videos from authorized free sources.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif choice == "music":
        keyboard = []
        if MUSIC_URL:
            keyboard.append([
                InlineKeyboardButton("🎵 Open Music", url=MUSIC_URL)
            ])
        keyboard.append([
            InlineKeyboardButton("⬅️ Main Menu", callback_data="home")
        ])
        await query.edit_message_text(
            "🎵 MUSIC SECTION\n\n"
            "Discover music from authorized sources.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif choice == "adult":
        if not context.user_data.get("age_verified"):
            await query.edit_message_text(
                "🔞 Please verify your age first. Use /start."
            )
            return

        keyboard = []
        if ADULT_CONTENT_URL:
            keyboard.append([
                InlineKeyboardButton(
                    "🔞 Open Adult Section",
                    url=ADULT_CONTENT_URL
                )
            ])
        keyboard.append([
            InlineKeyboardButton("⬅️ Main Menu", callback_data="home")
        ])

        await query.edit_message_text(
            "🔞 ADULT SECTION\n\n"
            "Access only lawful, consensual adult content "
            "from authorized providers.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif choice == "settings":
        await query.edit_message_text(
            "⚙️ SETTINGS\n\n"
            "• Free bot access\n"
            "• Use /start to reopen the menu\n"
            "• Respect content restrictions",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton(
                    "⬅️ Main Menu", callback_data="home"
                )]
            ])
        )

    elif choice == "home":
        await query.edit_message_text(
            "🤖 Main Menu",
            reply_markup=main_menu()
        )


async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID or ADMIN_ID == 0:
        await update.message.reply_text("⛔ Admin only.")
        return

    await update.message.reply_text(
        "👑 ADMIN PANEL\n\n"
        "Your bot is running.\n"
        "Use this command to check admin access."
    )


def main():
    if not TOKEN:
        raise RuntimeError("Set BOT_TOKEN in your environment.")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CallbackQueryHandler(buttons))

    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
      
