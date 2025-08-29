import ccxt
import pandas as pd
import numpy as np
import asyncio
from telegram import Bot

# ===================== SETTINGS =====================
BOT_TOKEN = "8325764791:AAFHa4927MTf1ZrIBemQqCU-1VqYogwSyTw"  # Telegram bot token
CHAT_ID = "92991518"                                          # Telegram chat ID
TIMEFRAME = "1h"                                              # Timeframe 1 hour

bot = Bot(token=BOT_TOKEN)
exchange = ccxt.binance()

# ===================== GET ALL USDT PAIRS =====================
markets = exchange.load_markets()
SYMBOLS = [symbol for symbol in markets if "/USDT" in symbol]

# ===================== RSI CALCULATION =====================
def rsi(series, period=14):
    delta = series.diff()
    gain = np.where(delta > 0, delta, 0)
    loss = np.where(delta < 0, -delta, 0)
    avg_gain = pd.Series(gain).rolling(period).mean()
    avg_loss = pd.Series(loss).rolling(period).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

# ===================== SIMPLE DIVERGENCE CHECK =====================
def check_divergence(symbol, timeframe="1h"):
    try:
        ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=100)
        df = pd.DataFrame(ohlcv, columns=["time", "open", "high", "low", "close", "volume"])
        df["rsi"] = rsi(df["close"])

        # Simple divergence detection
        if df["close"].iloc[-1] > df["close"].iloc[-3] and df["rsi"].iloc[-1] < df["rsi"].iloc[-3]:
            return "Bearish Divergence"
        elif df["close"].iloc[-1] < df["close"].iloc[-3] and df["rsi"].iloc[-1] > df["rsi"].iloc[-3]:
            return "Bullish Divergence"
        return None
    except Exception as e:
        print(f"Error for {symbol}: {e}")
        return None

# ===================== MAIN LOOP =====================
async def main():
    while True:
        for sym in SYMBOLS:
            signal = check_divergence(sym, TIMEFRAME)
            if signal:
                text = f"{sym} → {signal} in {TIMEFRAME} timeframe"
                await bot.send_message(chat_id=CHAT_ID, text=text)
                print(text)
            await asyncio.sleep(2)  # small delay to avoid API rate limits
        await asyncio.sleep(3600)  # check every 1 hour

if name == "__main__":
    asyncio.run(main())