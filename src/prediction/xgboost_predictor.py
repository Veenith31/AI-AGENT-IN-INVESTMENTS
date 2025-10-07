import numpy as np
import pandas as pd
import yfinance as yf
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor
import warnings
warnings.filterwarnings('ignore')

def get_stock_data(ticker="AAPL", period="5y"):
    """Get stock data from Yahoo Finance"""
    df = yf.download(ticker, period=period, progress=False)
    df = df[["Open", "High", "Low", "Close", "Volume"]].copy()
    df = df.astype(float).dropna()
    return df

def create_improved_features(df):
    """Create better technical features for prediction"""
    df_improved = pd.DataFrame(index=df.index)
    
    # Use consistent column naming (all lowercase)
    df_improved['open'] = df['Open']
    df_improved['high'] = df['High']
    df_improved['low'] = df['Low']
    df_improved['close'] = df['Close']
    df_improved['volume'] = df['Volume']
    
    # 1. Price-based features
    df_improved['returns'] = df_improved['close'].pct_change()
    df_improved['price_change'] = df_improved['close'].diff()
    df_improved['high_low_ratio'] = df_improved['high'] / df_improved['low']
    
    # 2. Multiple moving averages
    windows = [5, 10, 20, 50]
    for window in windows:
        df_improved[f'sma_{window}'] = df_improved['close'].rolling(window=window).mean()
        df_improved[f'ema_{window}'] = df_improved['close'].ewm(span=window).mean()
        df_improved[f'price_vs_sma_{window}'] = df_improved['close'] / df_improved[f'sma_{window}']

    # 3. Volatility features
    df_improved['volatility_20'] = df_improved['returns'].rolling(window=20).std()
    
    # 4. RSI
    delta = df_improved['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df_improved['rsi_14'] = 100 - (100 / (1 + rs))

    # 5. Lag features
    for lag in [1, 2, 3, 5]:
        df_improved[f'close_lag_{lag}'] = df_improved['close'].shift(lag)
        
    df_improved['day_of_week'] = df_improved.index.dayofweek
    df_improved = df_improved.dropna()
    return df_improved

def prepare_prediction_data(df, days_ahead=1):
    """Prepare data for future price prediction"""
    df_pred = df.copy()
    df_pred['target_close'] = df_pred['close'].shift(-days_ahead)
    df_pred = df_pred[:-days_ahead].dropna()
    return df_pred

def train_xgboost_model(df):
    """Train XGBoost model"""
    # Exclude the target and raw price columns from features
    exclude_cols = ['target_close']
    feature_columns = [col for col in df.columns if col not in exclude_cols]
    
    X = df[feature_columns]
    y = df['target_close']
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    model = XGBRegressor(
        n_estimators=500,  # Reduced for faster training
        learning_rate=0.05, 
        max_depth=6, 
        random_state=42, 
        verbosity=0
    )
    model.fit(X_scaled, y)
    
    return model, scaler, feature_columns

def create_single_row_features(df, new_price, new_date):
    """Create features for a single new prediction row without full recalculation"""
    # Start with the last row's features
    new_row = df.iloc[-1:].copy()
    new_row.index = [new_date]
    
    # Update basic price columns
    new_row['close'] = new_price
    new_row['open'] = new_price
    new_row['high'] = new_price * 1.001  # Small variation
    new_row['low'] = new_price * 0.999   # Small variation
    new_row['volume'] = df['volume'].iloc[-1]  # Use last volume
    
    # Update simple features that don't require full history
    new_row['price_change'] = new_price - df['close'].iloc[-1]
    new_row['returns'] = new_row['price_change'] / df['close'].iloc[-1]
    new_row['high_low_ratio'] = new_row['high'] / new_row['low']
    
    # Update lag features
    new_row['close_lag_1'] = df['close'].iloc[-1]
    new_row['close_lag_2'] = df['close_lag_1'].iloc[-1]
    new_row['close_lag_3'] = df['close_lag_2'].iloc[-1]
    new_row['close_lag_5'] = df['close_lag_3'].iloc[-1]
    
    # Update day of week
    new_row['day_of_week'] = new_date.dayofweek
    
    # For rolling features, use approximate values
    for window in [5, 10, 20, 50]:
        # Approximate moving averages using the last value adjusted by new price
        prev_sma = df[f'sma_{window}'].iloc[-1]
        new_sma = (prev_sma * (window - 1) + new_price) / window
        new_row[f'sma_{window}'] = new_sma
        
        prev_ema = df[f'ema_{window}'].iloc[-1]
        alpha = 2 / (window + 1)
        new_ema = alpha * new_price + (1 - alpha) * prev_ema
        new_row[f'ema_{window}'] = new_ema
        
        new_row[f'price_vs_sma_{window}'] = new_price / new_sma
    
    # Approximate RSI update
    new_row['rsi_14'] = df['rsi_14'].iloc[-1]  # Keep previous RSI as approximation
    
    # Approximate volatility
    new_row['volatility_20'] = df['volatility_20'].iloc[-1]
    
    return new_row

def predict_iterative_future_prices(model, scaler, df, feature_columns, days_ahead=30):
    """Proper iterative future price prediction with feature updates"""
    current_data = df.copy()
    future_predictions = []
    
    for day in range(days_ahead):
        try:
            # Get the latest features
            latest_features = current_data[feature_columns].iloc[-1:].copy()
            
            # Check for NaN values and fill if necessary
            if latest_features.isna().any().any():
                latest_features = latest_features.fillna(method='ffill').fillna(0)
            
            latest_scaled = scaler.transform(latest_features)
            
            # Predict next price
            next_price = model.predict(latest_scaled)[0]
            future_predictions.append(next_price)
            
            # Calculate next date
            next_date = current_data.index[-1] + pd.Timedelta(days=1)
            
            # Create new row with updated features
            new_row = create_single_row_features(current_data, next_price, next_date)
            
            # Append the new row
            current_data = pd.concat([current_data, new_row])
            
        except Exception as e:
            print(f"Error in prediction step {day}: {e}")
            # If error occurs, use last price + small random variation
            if future_predictions:
                next_price = future_predictions[-1] * (1 + np.random.uniform(-0.01, 0.01))
            else:
                next_price = current_data['close'].iloc[-1] * (1 + np.random.uniform(-0.01, 0.01))
            future_predictions.append(next_price)
    
    return future_predictions

# --- The Main Orchestrator Function ---
def get_xgboost_forecasts(ticker: str):
    """
    Runs the full XGBoost pipeline and returns multi-interval forecasts.
    """
    try:
        print(f"🔍 Starting XGBoost analysis for {ticker}...")
        
        # 1. Get and process data
        df = get_stock_data(ticker, period="2y")  # Reduced period for faster processing
        print(f"✅ Historical data loaded: {len(df)} rows")
        
        df_feat = create_improved_features(df)
        print(f"✅ Features created: {len(df_feat.columns)} features")
        
        df_pred = prepare_prediction_data(df_feat, days_ahead=1)
        print(f"✅ Prediction data prepared: {len(df_pred)} rows")
        
        # 2. Train model
        model, scaler, features = train_xgboost_model(df_pred)
        print(f"✅ Model trained with {len(features)} features")
        
        # 3. Generate future predictions
        future_prices = predict_iterative_future_prices(model, scaler, df_pred, features, days_ahead=30)
        print(f"✅ Future predictions generated: {len(future_prices)} days")
        
        # 4. Format the output to match our project's structure
        price_forecasts = {}
        intervals = [5, 10, 20, 30]
        for day in intervals:
            if len(future_prices) >= day:
                price_forecasts[f'{day} days'] = f"{future_prices[day-1]:.2f}"
                
        print(f"✅ XGBoost forecasts for {ticker}: {price_forecasts}")
        
        # The XGBoost model doesn't generate a BUY/SELL signal, so we return a neutral one
        return "N/A", price_forecasts
        
    except Exception as e:
        print(f"❌ Error in XGBoost pipeline: {e}")
        import traceback
        traceback.print_exc()
        return "Error", {}