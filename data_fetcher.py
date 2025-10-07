'''import requests
from bs4 import BeautifulSoup
import pandas as pd
from config import ALPHA_VANTAGE_API_KEY, NEWS_API_KEY

def get_alpha_vantage_data(ticker):
    """Fetches historical daily stock data from Alpha Vantage for US stocks."""
    url = f'https://www.alphavantage.co/query?function=TIME_SERIES_DAILY_ADJUSTED&symbol={ticker}&apikey={ALPHA_VANTAGE_API_KEY}&outputsize=full'
    try:
        r = requests.get(url)
        r.raise_for_status()
        data = r.json()
        if "Time Series (Daily)" not in data:
            print(f"Could not fetch data for {ticker}. Response: {data}")
            return pd.DataFrame()
        
        df = pd.DataFrame(data['Time Series (Daily)']).T
        df = df.rename(columns={'5. adjusted close': 'Adj Close'})
        df.index = pd.to_datetime(df.index)
        df = df['Adj Close'].astype(float).sort_index()
        return df
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data for {ticker}: {e}")
        return pd.DataFrame()

def scrape_google_finance(ticker):
    """Scrapes the current price of a stock from Google Finance (good for IN stocks)."""
    url = f"https://www.google.com/finance/quote/{ticker}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        # This class name is what Google uses for the main price element as of late 2025. It might change.
        price_div = soup.find('div', class_='YMlKec fxKbKc')
        if price_div:
            return price_div.text
        else:
            return "Price not found"
    except requests.exceptions.RequestException as e:
        print(f"Error scraping {ticker}: {e}")
        return "Error"

def get_newsapi_articles(query, page_size=20):
    """Fetches financial news articles from NewsAPI."""
    url = f"https://newsapi.org/v2/everything?q={query}&apiKey={NEWS_API_KEY}&language=en&sortBy=publishedAt&pageSize={page_size}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        articles = response.json().get("articles", [])
        return [f"{a['title']}. {a.get('description', '')}" for a in articles if a['description']]
    except requests.exceptions.RequestException as e:
        print(f"Error fetching news for {query}: {e}")
        return []
        '''