import logging
import os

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
            "این نسخه برای آزمایش و آموزش است و معامله واقعی انجام نمی‌دهد.\n"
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
            "روش دریافت پیام: webhook\n"
            "معامله واقعی: غیرفعال"
        )


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    public_url = os.getenv("RENDER_EXTERNAL_URL") or os.getenv("WEBHOOK_URL")
    port = int(os.getenv("PORT", "10000"))

    if not token:
        raise RuntimeError("متغیر محیطی TELEGRAM_BOT_TOKEN تنظیم نشده است.")
    if not public_url:
        raise RuntimeError(
            "آدرس عمومی سرویس پیدا نشد؛ RENDER_EXTERNAL_URL یا WEBHOOK_URL را تنظیم کن."
        )

    public_url = public_url.rstrip("/")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("status", status))

    logger.info("Starting Telegram webhook on port %s", port)
    app.run_webhook(
        listen="0.0.0.0",
        port=port,
        url_path=token,
        webhook_url=f"{public_url}/{token}",
        allowed_updates=Update.ALL_TYPES,
    )


if __name__ == "__main__":
    main()
