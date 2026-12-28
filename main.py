import logging
import os
from datetime import datetime, timezone
from statistics import mean

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

DISCLAIMER = (
    "⚠️ این ربات آموزشی است. داده‌های نمونه، قیمت بازار نیستند و خروجی آن "
    "توصیه سرمایه‌گذاری یا سفارش خریدوفروش محسوب نمی‌شود."
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "سلام! به دستیار آموزشی بورس ایران خوش آمدی. 📈\n\n"
            "برای دیدن امکانات /help را بفرست.\n\n" + DISCLAIMER
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "📚 راهنمای ربات\n"
            "/start - شروع\n"
            "/help - راهنما\n"
            "/status - وضعیت سرویس\n"
            "/market - وضعیت اتصال داده بازار\n"
            "/analyze SYMBOL - راهنمای تحلیل یک نماد\n"
            "/demo - نمونه محاسبات با داده ساختگی\n"
            "/watchlist - فهرست پیگیری نمونه\n\n"
            "مثال: /analyze فولاد\n\n" + DISCLAIMER
        )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        await update.message.reply_text(
            "✅ ربات روشن است.\n"
            "حالت: آموزشی و آزمایشی\n"
            "اتصال تلگرام: فعال\n"
            "داده زنده بازار: هنوز پیکربندی نشده\n"
            "معامله واقعی: غیرفعال\n"
            f"زمان سرور: {now}"
        )


async def market(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "📊 ماژول بازار\n"
            "هنوز منبع معتبر قیمت و تاریخچه بازار متصل نشده است.\n"
            "برای جلوگیری از نمایش قیمت ساختگی، فعلاً عددی گزارش نمی‌شود.\n\n"
            + DISCLAIMER
        )


async def analyze(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    if not context.args:
        await update.message.reply_text("نام نماد را وارد کن. نمونه: /analyze فولاد")
        return
    symbol = " ".join(context.args)
    await update.message.reply_text(
        f"🔎 درخواست تحلیل آموزشی: {symbol}\n\n"
        "برای تحلیل معتبر باید داده تاریخی و به‌روز نماد دریافت شود. "
        "این اتصال هنوز پیکربندی نشده؛ بنابراین قیمت یا سیگنال حدسی نمایش نمی‌دهم.\n\n"
        + DISCLAIMER
    )


async def demo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    # Synthetic values for demonstrating moving averages and RSI only.
    closes = [100, 101, 100, 102, 103, 102, 104, 105, 104, 106]
    short_ma = mean(closes[-3:])
    long_ma = mean(closes[-6:])
    changes = [closes[i] - closes[i - 1] for i in range(1, len(closes))]
    recent = changes[-6:]
    avg_gain = mean(max(x, 0) for x in recent)
    avg_loss = mean(abs(min(x, 0)) for x in recent)
    rsi = 100.0 if avg_loss == 0 else 100 - (100 / (1 + avg_gain / avg_loss))
    await update.message.reply_text(
        "🧪 نمونه آموزشی با داده کاملاً ساختگی\n"
        f"میانگین ۳ دوره‌ای: {short_ma:.2f}\n"
        f"میانگین ۶ دوره‌ای: {long_ma:.2f}\n"
        f"RSI نمونه: {rsi:.1f}\n\n"
        "این اعداد مربوط به هیچ نماد واقعی نیستند.\n" + DISCLAIMER
    )


async def watchlist(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(
            "⭐ فهرست پیگیری هنوز خالی است.\n"
            "ذخیره‌سازی پایدار فهرست و هشدارها در مرحله بعد اضافه می‌شود."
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
    app.add_handler(CommandHandler("market", market))
    app.add_handler(CommandHandler("analyze", analyze))
    app.add_handler(CommandHandler("demo", demo))
    app.add_handler(CommandHandler("watchlist", watchlist))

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
