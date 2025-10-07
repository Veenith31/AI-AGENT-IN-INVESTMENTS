import os
import requests
from dotenv import load_dotenv
import pandas as pd


load_dotenv()
FMP_API_KEY = os.getenv("FMP_API_KEY")

def get_fmp_report(ticker):
    """
    Fetches a professional-grade report from FMP, including analyst ratings
    and the latest quarterly financial data.
    """
    if not FMP_API_KEY:
        print("⚠️ FMP_API_KEY not found. Skipping FMP.")
        return None # Return None to indicate failure
        
    ticker_base = ticker.split('.')[0]
    report = {}

    try:
        # 1. Get Analyst Ratings
        ratings_url = f"https://financialmodelingprep.com/api/v3/rating/{ticker_base}?apikey={FMP_API_KEY}"
        ratings_data = requests.get(ratings_url).json()
        if ratings_data and 'rating' in ratings_data[0]:
            report['analyst_consensus'] = ratings_data[0]['rating']['recommendation']

        # 2. Get latest quarterly income statement
        income_url = f"https://financialmodelingprep.com/api/v3/income-statement/{ticker_base}?period=quarter&limit=1&apikey={FMP_API_KEY}"
        income_data = requests.get(income_url).json()
        if income_data:
            report['latest_revenue'] = f"{income_data[0].get('revenue', 0) / 1_000_000_000:.2f}B"
            report['latest_eps'] = income_data[0].get('eps', 'N/A')

        # Return the report if we got any data
        return report if report else None

    except Exception as e:
        print(f"Error fetching FMP data for {ticker}: {e}")
        return None # Return None to indicate failure
    
def get_historical_fundamentals(ticker, limit=20): # 20 quarters = 5 years
    """
    Fetches historical quarterly income statements from FMP to calculate growth metrics.
    """
    if not FMP_API_KEY:
        return pd.DataFrame()
        
    ticker_base = ticker.split('.')[0]
    try:
        url = f"https://financialmodelingprep.com/api/v3/income-statement/{ticker_base}?period=quarter&limit={limit}&apikey={FMP_API_KEY}"
        data = requests.get(url).json()
        
        if not data or not isinstance(data, list):
            return pd.DataFrame()

        df = pd.DataFrame(data)
        df['date'] = pd.to_datetime(df['date'])
        df = df.set_index('date').sort_index()

        # Calculate Quarter-over-Quarter (QoQ) growth
        df['revenue_growth_qoq'] = df['revenue'].pct_change() * 100
        df['eps_growth_qoq'] = df['eps'].pct_change() * 100
        
        return df[['revenue_growth_qoq', 'eps_growth_qoq']]

    except Exception as e:
        print(f"Error fetching historical fundamentals for {ticker}: {e}")
        return pd.DataFrame()