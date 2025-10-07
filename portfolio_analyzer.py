'''# portfolio_analyzer.py
import pandas as pd
from pypfopt import EfficientFrontier, risk_models, expected_returns
from data_fetcher import get_alpha_vantage_data

def optimize_portfolio(tickers):
    """
    Optimizes a portfolio for the maximal Sharpe ratio.
    Returns weights, performance metrics.
    """
    # Fetch data for all tickers and combine into a single DataFrame
    price_series = [get_alpha_vantage_data(ticker) for ticker in tickers]
    all_prices = pd.concat(price_series, axis=1)
    all_prices.columns = tickers
    all_prices = all_prices.dropna()

    if all_prices.empty or len(all_prices) < 2:
        print("Not enough historical data to optimize.")
        return None, None

    # Calculate expected returns and covariance matrix
    mu = expected_returns.mean_historical_return(all_prices)
    S = risk_models.sample_cov(all_prices)

    # Find the optimal portfolio
    ef = EfficientFrontier(mu, S)
    weights = ef.max_sharpe()
    cleaned_weights = ef.clean_weights()
    
    performance = ef.portfolio_performance(verbose=False)
    
    return cleaned_weights, performance
    '''