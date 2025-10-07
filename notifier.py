'''import asyncio
import telegram
import google.generativeai as genai

from config import GOOGLE_API_KEY, TELEGRAM_TOKEN, TELEGRAM_CHAT_ID
from data_fetcher import get_newsapi_articles, scrape_google_finance

# Configure the Gemini model
genai.configure(api_key=GOOGLE_API_KEY)
gemini_model = genai.GenerativeModel('gemini-1.5-flash')

# --- Stocks to watch daily ---
# Add Indian stocks like "RELIANCE:NSE" or "TCS:NSE"
WATCHLIST = ["AAPL", "GOOG", "TSLA", "RELIANCE:NSE", "TCS:NSE"]

async def send_daily_report():
    """Fetches prices, gets a Gemini summary of news, and sends to Telegram."""
    bot = telegram.Bot(token=TELEGRAM_TOKEN)
    
    # 1. Fetch current prices
    prices_info = []
    for ticker in WATCHLIST:
        price = scrape_google_finance(ticker)
        prices_info.append(f"• *{ticker}:* {price}")
    
    price_summary = "\n".join(prices_info)
    
    # 2. Fetch news and generate Gemini summary
    query = f"Provide a brief, bulleted summary of the most important financial news today for {', '.join(WATCHLIST)}."
    news_items = get_newsapi_articles(query, page_size=25)
    
    news_summary = "No significant news found today."
    if news_items:
        try:
            prompt = f"Summarize the following financial news articles into 3-4 critical bullet points for an investor. Focus on market-moving information.\n\nNEWS:\n{' '.join(news_items)}"
            response = gemini_model.generate_content(prompt)
            news_summary = response.text
        except Exception as e:
            news_summary = f"Could not generate news summary: {e}"

    # 3. Combine and send the message
    full_report = f"""
    🔔 *Your Daily Investor Briefing* 🔔

    *Live Prices:*
    {price_summary}

    *Top News Summary (via Gemini):*
    {news_summary}
    """
    
    await bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=full_report, parse_mode='Markdown')
    print(f"Daily report sent successfully to Telegram chat ID {TELEGRAM_CHAT_ID}!")

if __name__ == "__main__":
    asyncio.run(send_daily_report())
    '''