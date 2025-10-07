import requests
from bs4 import BeautifulSoup

def get_realtime_price(ticker):
    """
    Scrapes the current real-time price of a stock from Google Finance.
    This version is more robust and checks multiple common locations for the price.
    """
    formatted_ticker = ticker.replace(':', '%3A')
    url = f"https://www.google.com/finance/quote/{formatted_ticker}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
        'Accept-Language': 'en-US,en;q=0.9',
    }
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Google often uses this specific class for the price.
        price_div = soup.find('div', class_='YMlKec fxKbKc')
        
        if price_div:
            return price_div.text
        else:
            # Fallback: Sometimes the price is in a different element, let's try to find it.
            # This makes the scraper more resilient to small HTML changes.
            price_span = soup.find('span', {'jsname': 'vWLAgc'})
            if price_span:
                return price_span.text
            else:
                return "N/A"
            
    except requests.exceptions.RequestException as e:
        print(f"Error scraping {ticker}: {e}")
        return "Error"

# You can run this file directly to test the scraper on its own
if __name__ == '__main__':
    for stock_ticker in ["NVDA", "AAPL", "RELIANCE:NSE", "TCS:NSE"]:
        price = get_realtime_price(stock_ticker)
        print(f"The live price of {stock_ticker} is: {price}")