import logging
import os
from statistics import mean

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
            "سلام! به ربات آموزشی تحلیل بورس خوش آمدی. 📈\n\n"
            "این نسخه فقط آموزشی و شبیه‌سازی است؛ قیمت زنده یا سفارش واقعی ارائه نمی‌کند.\n"
            "برای راهنما /help را بفرست."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "دستورهای موجود:\n"
            "/start - شروع ربات\n"
            "/status - وضعیت سرویس\n"
            "/demo - نمونه تحلیل با داده ساختگی\n"
            "/analyze - راهنمای تحلیل نماد\n"
            "/help - راهنما\n\n"
            "مثال: /analyze فولاد"
        )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "ربات روشن است. ✅\n"
            "حالت: آموزشی و آزمایشی\n"
            "روش دریافت پیام: webhook\n"
            "داده زنده: هنوز متصل نشده\n"
            "معامله واقعی: غیرفعال"
        )


async def analyze_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    if not context.args:
        await update.message.reply_text(
            "نام نماد را بعد از دستور بنویس.\nمثال: /analyze فولاد\n"
            "در این نسخه هنوز منبع قیمت زنده متصل نیست؛ این دستور فعلاً راهنمای آموزشی است."
        )
        return
    symbol = " ".join(context.args)
    await update.message.reply_text(
        f"نماد درخواستی: {symbol}\n\n"
        "برای تحلیل معتبر باید داده تاریخی و به‌روز نماد دریافت شود. "
        "اتصال داده بازار هنوز در این نسخه فعال نشده؛ بنابراین عدد یا سیگنال ساختگی نمایش نمی‌دهم."
    )


async def demo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    # Deliberately synthetic values: this is a teaching example, not market data.
    closes = [100, 101, 100, 102, 103, 102, 104, 105, 104, 106]
    short_ma = mean(closes[-3:])
    long_ma = mean(closes[-6:])
    changes = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    gains = [max(change, 0) for change in changes[-6:]]
    losses = [abs(min(change, 0)) for change in changes[-6:]]
    avg_gain = mean(gains)
    avg_loss = mean(losses)
    rsi = 100.0 if avg_loss == 0 else 100 - (100 / (1 + avg_gain / avg_loss))
    await update.message.reply_text(
        "🧪 نمونه آموزشی با داده کاملاً ساختگی\n"
        f"میانگین ۳ دوره‌ای: {short_ma:.2f}\n"
        f"میانگین ۶ دوره‌ای: {long_ma:.2f}\n"
        f"RSI نمونه: {rsi:.1f}\n\n"
        "این اعداد مربوط به هیچ نماد واقعی نیستند و توصیه خرید یا فروش محسوب نمی‌شوند."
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
    app.add_handler(CommandHandler("analyze", analyze_help))
    app.add_handler(CommandHandler("demo", demo))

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
