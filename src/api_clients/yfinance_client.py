'''import yfinance as yf
import pandas as pd
import os

CACHE_DIR = "data"

def get_historical_data(ticker, period="1y"):
    """
    Fetches the full historical DataFrame for a stock, using a local cache.
    """
    if not os.path.exists(CACHE_DIR):
        os.makedirs(CACHE_DIR)
    cache_file = os.path.join(CACHE_DIR, f"{ticker}_{period}_df.csv")

    if os.path.exists(cache_file):
        print(f"✅ Loading '{ticker}' DataFrame from local cache...")
        try:
            return pd.read_csv(cache_file, index_col='Date', parse_dates=True)
        except Exception as e:
            print(f"Error reading cache file {cache_file}: {e}")

    print(f"⬇️ Downloading '{ticker}' DataFrame from yfinance...")
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(period=period)
        if data.empty:
            print(f"No historical data found for {ticker}")
            return pd.DataFrame()
        data.to_csv(cache_file)
        print(f"💾 Saved '{ticker}' DataFrame to cache.")
        return data
    except Exception as e:
        print(f"An error occurred in get_historical_data for {ticker}: {e}")
        return pd.DataFrame()

def get_performance_data(historical_data: pd.DataFrame):
    """Calculates performance over 1-month, 6-months, and 1-year."""
    if historical_data.empty:
        return {"1_month": "N/A", "6_month": "N/A", "1_year": "N/A"}
        
    performance = {}
    periods = {"1_month": 21, "6_month": 126, "1_year": 252} # Approx. trading days
    
    for name, days in periods.items():
        if len(historical_data) > days:
            performance[name] = f"{(historical_data['Close'].iloc[-1] / historical_data['Close'].iloc[-days-1] - 1) * 100:.2f}%"
        else:
            performance[name] = "N/A"
    return performance

def get_realtime_price(ticker):
    """Fetches the most recent price and currency for a ticker using yfinance."""
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(period="1d")
        if not data.empty:
            currency = stock.info.get('currency', '')
            price = data['Close'].iloc[-1]
            return f"{currency} {price:.2f}"
        else:
            return "N/A"
    except Exception:
        return "N/A"

def get_comprehensive_report(ticker):
    """
    Fetches a single, comprehensive report of fundamentals, earnings, and analyst ratings.
    This replaces all previous fundamental/earnings functions.
    """
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        report = {
            "pe_ratio": info.get('trailingPE', 'N/A'),
            "debt_to_equity": info.get('debtToEquity', 'N/A'),
            "upcoming_earnings_date": "N/A",
            "analyst_recommendation": "N/A",
            "analyst_price_target": info.get('targetMeanPrice', 'N/A'),
            "latest_revenue": "N/A",
            "latest_eps": "N/A",
            "eps_surprise_pct": "N/A"
        }

        # Analyst Recommendations
        recs = stock.recommendations
        if isinstance(recs, pd.DataFrame) and not recs.empty:
            latest_rec = recs.iloc[-1].to_dict()
            if latest_rec.get("strongBuy", 0) > 0: report["analyst_recommendation"] = "Strong Buy"
            elif latest_rec.get("buy", 0) > 0: report["analyst_recommendation"] = "Buy"
            elif latest_rec.get("hold", 0) > 0: report["analyst_recommendation"] = "Hold"
            else: report["analyst_recommendation"] = "Sell"

        # Earnings Date
        calendar = stock.calendar
        if isinstance(calendar, pd.DataFrame) and not calendar.empty:
            report["upcoming_earnings_date"] = calendar.iloc[0, 0].strftime('%Y-%m-%d')
            
        # Quarterly Earnings
        earnings = stock.quarterly_earnings
        if isinstance(earnings, pd.DataFrame) and not earnings.empty:
            latest_qtr = earnings.iloc[-1]
            report["latest_revenue"] = f"{latest_qtr.get('Revenue', 0) / 1_000_000_000:.2f}B"
            report["latest_eps"] = f"{latest_qtr.get('Earnings', 0):.2f}"

        # EPS Surprise
        earnings_history = stock.earnings_history
        if isinstance(earnings_history, pd.DataFrame) and not earnings_history.empty:
            surprise_pct = earnings_history.iloc[-1].get('Surprise(%)')
            if surprise_pct is not None:
                 report["eps_surprise_pct"] = f"{surprise_pct * 100:.2f}%"

        return report
    except Exception as e:
        print(f"Error fetching comprehensive report for {ticker}: {e}")
        return {key: "Error" for key in report}
    
def get_historical_growth_metrics(ticker):
    """
    Fetches historical quarterly financials from yfinance and calculates
    QoQ (Quarter-over-Quarter) and YoY (Year-over-Year) growth rates.
    """
    try:
        stock = yf.Ticker(ticker)
        financials = stock.quarterly_financials
        
        if financials.empty:
            return pd.DataFrame()

        # Transpose the DataFrame so dates are rows
        financials = financials.T
        
        # Select the key metrics we want
        growth_df = financials[['Total Revenue', 'Net Income']].copy()
        
        # Calculate growth rates using pandas' powerful pct_change() method
        growth_df['Revenue QoQ Growth'] = growth_df['Total Revenue'].pct_change(periods=1) * 100
        growth_df['Revenue YoY Growth'] = growth_df['Total Revenue'].pct_change(periods=4) * 100
        growth_df['EPS QoQ Growth'] = growth_df['Net Income'].pct_change(periods=1) * 100
        growth_df['EPS YoY Growth'] = growth_df['Net Income'].pct_change(periods=4) * 100
        
        # Return a clean DataFrame with just the growth metrics
        return growth_df[['Revenue QoQ Growth', 'Revenue YoY Growth', 'EPS QoQ Growth', 'EPS YoY Growth']]

    except Exception as e:
        print(f"Could not fetch historical growth metrics for {ticker}: {e}")
        return pd.DataFrame()'''

'''
import yfinance as yf
import pandas as pd
import os

CACHE_DIR = "data"

def get_historical_data(ticker, period="1y"):
    """Fetches the full historical DataFrame, using a local cache."""
    if not os.path.exists(CACHE_DIR):
        os.makedirs(CACHE_DIR)
    cache_file = os.path.join(CACHE_DIR, f"{ticker}_{period}_df.csv")

    if os.path.exists(cache_file):
        print(f"✅ Loading '{ticker}' DataFrame from local cache...")
        try:
            return pd.read_csv(cache_file, index_col='Date', parse_dates=True)
        except Exception as e:
            print(f"Error reading cache file {cache_file}: {e}")

    print(f"⬇️ Downloading '{ticker}' DataFrame from yfinance...")
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(period=period)
        if data.empty:
            return pd.DataFrame()
        data.to_csv(cache_file)
        print(f"💾 Saved '{ticker}' DataFrame to cache.")
        return data
    except Exception as e:
        print(f"An error occurred in get_historical_data for {ticker}: {e}")
        return pd.DataFrame()

def get_performance_data(historical_data: pd.DataFrame):
    """Calculates performance over 1-month, 6-months, and 1-year."""
    if historical_data.empty:
        return {"1_month": "N/A", "6_month": "N/A", "1_year": "N/A"}
    performance = {}
    periods = {"1_month": 21, "6_month": 126, "1_year": 252}
    for name, days in periods.items():
        if len(historical_data) > days:
            performance[name] = f"{(historical_data['Close'].iloc[-1] / historical_data['Close'].iloc[-days-1] - 1) * 100:.2f}%"
        else:
            performance[name] = "N/A"
    return performance

def get_realtime_price(ticker):
    """Fetches the most recent price and currency for a ticker."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        currency = info.get('currency', '')
        price = info.get('currentPrice')
        if price:
            return f"{currency} {price:.2f}"
        else: # Fallback for when currentPrice isn't available
            data = stock.history(period="1d")
            return f"{currency} {data['Close'].iloc[-1]:.2f}" if not data.empty else "N/A"
    except Exception:
        return "N/A"

def get_comprehensive_report(ticker):
    """Fetches a single, comprehensive report of fundamentals and analyst ratings."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        report = {
            "pe_ratio": info.get('trailingPE', 'N/A'),
            "debt_to_equity": info.get('debtToEquity', 'N/A'),
            "analyst_recommendation": "N/A",
            "analyst_price_target": info.get('targetMeanPrice', 'N/A'),
        }
        recs = stock.recommendations
        if isinstance(recs, pd.DataFrame) and not recs.empty:
            latest_rec = recs.iloc[-1].to_dict()
            if latest_rec.get("strongBuy", 0) > 0: report["analyst_recommendation"] = "Strong Buy"
            elif latest_rec.get("buy", 0) > 0: report["analyst_recommendation"] = "Buy"
            elif latest_rec.get("hold", 0) > 0: report["analyst_recommendation"] = "Hold"
            else: report["analyst_recommendation"] = "Sell"
        return report
    except Exception as e:
        print(f"Error fetching comprehensive report for {ticker}: {e}")
        return {key: "Error" for key in report}

def get_historical_growth_metrics(ticker):
    """Fetches historical quarterly financials and calculates growth rates."""
    try:
        stock = yf.Ticker(ticker)
        financials = stock.quarterly_financials
        if financials.empty:
            return pd.DataFrame()
        financials = financials.T
        growth_df = financials[['Total Revenue', 'Net Income']].copy()
        growth_df['Revenue QoQ Growth'] = growth_df['Total Revenue'].pct_change(periods=1) * 100
        growth_df['Revenue YoY Growth'] = growth_df['Total Revenue'].pct_change(periods=4) * 100
        growth_df['EPS QoQ Growth'] = growth_df['Net Income'].pct_change(periods=1) * 100
        growth_df['EPS YoY Growth'] = growth_df['Net Income'].pct_change(periods=4) * 100
        return growth_df[['Revenue QoQ Growth', 'Revenue YoY Growth', 'EPS QoQ Growth', 'EPS YoY Growth']]
    except Exception as e:
        print(f"Could not fetch historical growth metrics for {ticker}: {e}")
        return pd.DataFrame()

        '''

import yfinance as yf
import pandas as pd
import os

CACHE_DIR = "data"

def get_historical_data(ticker, period="1y"):
    """Fetches the full historical DataFrame, using a local cache."""
    if not os.path.exists(CACHE_DIR):
        os.makedirs(CACHE_DIR)
    cache_file = os.path.join(CACHE_DIR, f"{ticker}_{period}_df.csv")

    if os.path.exists(cache_file):
        print(f"✅ Loading '{ticker}' DataFrame from local cache...")
        try:
            return pd.read_csv(cache_file, index_col='Date', parse_dates=True)
        except Exception as e:
            print(f"Error reading cache file {cache_file}: {e}")

    print(f"⬇️ Downloading '{ticker}' DataFrame from yfinance...")
    try:
        stock = yf.Ticker(ticker)
        data = stock.history(period=period)
        if data.empty:
            return pd.DataFrame()
        data.to_csv(cache_file)
        print(f"💾 Saved '{ticker}' DataFrame to cache.")
        return data
    except Exception as e:
        print(f"An error occurred in get_historical_data for {ticker}: {e}")
        return pd.DataFrame()

def get_performance_data(historical_data: pd.DataFrame):
    """Calculates performance over 1-month, 6-months, and 1-year."""
    if historical_data.empty:
        return {"1_month": "N/A", "6_month": "N/A", "1_year": "N/A"}
        
    performance = {}
    periods = {"1_month": 21, "6_month": 126, "1_year": 252} # Approx. trading days
    
    for name, days in periods.items():
        if len(historical_data) > days:
            performance[name] = f"{(historical_data['Close'].iloc[-1] / historical_data['Close'].iloc[-days-1] - 1) * 100:.2f}%"
        else:
            performance[name] = "N/A"
    return performance

def get_realtime_price(ticker):
    """Fetches the most recent price and currency for a ticker."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        currency = info.get('currency', '')
        price = info.get('currentPrice')
        if price:
            return f"{currency} {price:.2f}"
        else:
            data = stock.history(period="1d")
            return f"{currency} {data['Close'].iloc[-1]:.2f}" if not data.empty else "N/A"
    except Exception:
        return "N/A"

def get_comprehensive_report(ticker):
    """
    Fetches a single, comprehensive report of fundamentals and analyst ratings
    to be used as a FALLBACK if FMP fails.
    """
    report = {}
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        if not info or info.get('trailingPE') is None:
             raise ValueError("Info dictionary is incomplete or empty.")

        report = {
            "pe_ratio": info.get('trailingPE', 'N/A'),
            "debt_to_equity": info.get('debtToEquity', 'N/A'),
            "analyst_recommendation": "N/A",
            "analyst_price_target": info.get('targetMeanPrice', 'N/A'),
            "latest_revenue": "N/A",
            "latest_eps": "N/A",
            "eps_surprise_pct": "N/A"
        }

        recs = stock.recommendations
        if isinstance(recs, pd.DataFrame) and not recs.empty:
            latest_rec = recs.iloc[-1].to_dict()
            if latest_rec.get("strongBuy", 0) > 0: report["analyst_recommendation"] = "Strong Buy"
            elif latest_rec.get("buy", 0) > 0: report["analyst_recommendation"] = "Buy"
            elif latest_rec.get("hold", 0) > 0: report["analyst_recommendation"] = "Hold"
            else: report["analyst_recommendation"] = "Sell"

        return report
    except Exception as e:
        print(f"Error fetching yfinance comprehensive report for {ticker}: {e}")
        return {key: "Error" for key in report}

def get_historical_growth_metrics(ticker):
    """
    Fetches historical quarterly financials and calculates growth rates,
    using a robust local cache.
    """
    cache_file = os.path.join(CACHE_DIR, f"{ticker}_growth_metrics.csv")
    if os.path.exists(cache_file):
        try:
            return pd.read_csv(cache_file, index_col='Date', parse_dates=True)
        except Exception:
            pass # Ignore cache errors and refetch
            
    try:
        stock = yf.Ticker(ticker)
        financials = stock.quarterly_financials
        if financials.empty:
            return pd.DataFrame()
        financials = financials.T
        
        # --- THE FIX: Make the index timezone-naive right away ---
        financials.index = pd.to_datetime(financials.index).tz_localize(None)
        
        financials.index.name = 'Date'
        growth_df = financials[['Total Revenue', 'Net Income']].copy()
        
        # Calculate growth rates and add them as new columns
        growth_df['Revenue QoQ Growth'] = growth_df['Total Revenue'].pct_change(periods=1) * 100
        growth_df['Revenue YoY Growth'] = growth_df['Total Revenue'].pct_change(periods=4) * 100
        growth_df['EPS QoQ Growth'] = growth_df['Net Income'].pct_change(periods=1) * 100
        growth_df['EPS YoY Growth'] = growth_df['Net Income'].pct_change(periods=4) * 100
        
        # --- THE FIX: We no longer need to select only a subset of columns ---
        # The 'growth_df' now contains everything we need.
        
        growth_df.to_csv(cache_file)
        print(f"💾 Saved '{ticker}' growth metrics to cache.")

        return growth_df

    except Exception as e:
        print(f"Could not fetch historical growth metrics for {ticker}: {e}")
        return pd.DataFrame()