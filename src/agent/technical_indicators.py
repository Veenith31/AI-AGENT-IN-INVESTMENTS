import pandas as pd

def calculate_rsi(data: pd.DataFrame, period=14):
    """Calculates the Relative Strength Index (RSI)."""
    delta = data['Close'].diff()
    gain = (delta.where(delta > 0, 0)).ewm(alpha=1/period, adjust=False).mean()
    loss = (-delta.where(delta < 0, 0)).ewm(alpha=1/period, adjust=False).mean()
    
    rs = gain / loss
    data['RSI_14'] = 100 - (100 / (1 + rs))
    return data

def calculate_macd(data: pd.DataFrame, slow=26, fast=12, signal=9):
    """Calculates the Moving Average Convergence Divergence (MACD)."""
    exp1 = data['Close'].ewm(span=fast, adjust=False).mean()
    exp2 = data['Close'].ewm(span=slow, adjust=False).mean()
    
    data['MACD_12_26_9'] = exp1 - exp2
    data['MACDs_12_26_9'] = data['MACD_12_26_9'].ewm(span=signal, adjust=False).mean()
    data['MACDh_12_26_9'] = data['MACD_12_26_9'] - data['MACDs_12_26_9']
    return data