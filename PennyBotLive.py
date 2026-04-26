from telegram.ext import Application, CommandHandler, ContextTypes
from telegram import Update
import requests
import yfinance as yf
TOKEN = "8249633005:AAGrJqESD9jaYoZ3JoIzNx-YubBHwZ0EWy0"
CHAT_ID = "8537053646"
# --- Wind Alert (Halifax) ---
async def check_wind(context: ContextTypes.DEFAULT_TYPE):
    url = "https://api.open-meteo.com/v1/forecast?latitude=44.6488&longitude=-63.5752&daily=windgusts_10m_max&timezone=America%2FHalifax&forecast_days=3"
    response = requests.get(url)
    data = response.json()
    # Get the wind gust forecast for 2 days from now
    wind_in_two_days = data["daily"]["windgusts_10m_max"][2]
    if wind_in_two_days > 60:
        await context.bot.send_message(
            chat_id=CHAT_ID,
            text=f"💨 Wind Alert! Gusts of {wind_in_two_days} km/h forecasted in Halifax in 2 days!"
        )
# --- XEQT Drop Alert ---
async def check_xeqt(context: ContextTypes.DEFAULT_TYPE):
    ticker = yf.Ticker("XEQT.TO")
    history = ticker.history(period="1y")
    if history.empty:
        return
    peak = history["High"].max()
    current = history["Close"].iloc[-1]
    drop = ((peak - current) / peak) * 100
    if drop >= 10:
        await context.bot.send_message(
            chat_id=CHAT_ID,
            text=f"📉 XEQT Alert! It's down {drop:.1f}% from its 1-year peak of ${peak:.2f}. Current price: ${current:.2f}"
        )
# --- Commands ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✅ Penny11bot is active!\n\n📍 Monitoring:\n💨 Halifax wind gusts (2 day forecast)\n📉 XEQT.TO drop from peak")
async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Wind
    url = "https://api.open-meteo.com/v1/forecast?latitude=44.6488&longitude=-63.5752&daily=windgusts_10m_max&timezone=America%2FHalifax&forecast_days=3"
    response = requests.get(url)
    data = response.json()
    wind_in_two_days = data["daily"]["windgusts_10m_max"][2]
    # XEQT
    ticker = yf.Ticker("XEQT.TO")
    history = ticker.history(period="1y")
    peak = history["High"].max()
    current = history["Close"].iloc[-1]
    drop = ((peak - current) / peak) * 100
    await update.message.reply_text(
        f"📊 Current Status:\n\n"
        f"💨 Wind gusts in 2 days: {wind_in_two_days} km/h\n"
        f"📉 XEQT: ${current:.2f} ({drop:.1f}% below 1yr peak of ${peak:.2f})"
    )
# --- Run the bot ---
app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("status", status))
# Check wind once a day at startup
app.job_queue.run_repeating(check_wind, interval=86400, first=10)
# Check XEQT every hour
app.job_queue.run_repeating(check_xeqt, interval=3600, first=15)
print("Penny11bot is running!")
app.run_polling()