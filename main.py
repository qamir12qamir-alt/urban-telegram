import os
import logging

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "سلام! به ربات آزمایشی تحلیل بورس خوش آمدی. 📈\n\n"
            "این نسخه هنوز فقط برای آزمایش و آموزش است و معامله‌ای انجام نمی‌دهد.\n"
            "برای دیدن دستورها /help را بفرست."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "دستورهای موجود:\n"
            "/start - شروع ربات\n"
            "/status - وضعیت ربات\n"
            "/help - راهنما"
        )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "ربات روشن است. ✅\n"
            "حالت: آزمایشی\n"
            "معامله واقعی: غیرفعال"
        )


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "متغیر محیطی TELEGRAM_BOT_TOKEN تنظیم نشده است."
        )

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("status", status))

    logger.info("Telegram bot is starting")
    app.run_polling()


if __name__ == "__main__":
    main()
