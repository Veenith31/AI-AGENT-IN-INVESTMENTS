import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from src.agent.technical_indicators import calculate_rsi, calculate_macd
from src.api_clients.yfinance_client import get_historical_growth_metrics

def get_ml_predictions(historical_data: pd.DataFrame, ticker: str):
    """
    Trains models using a combination of technical and historical fundamental data.
    """
    if len(historical_data) < 260:
        return "Not Enough Data", {}

    try:
        # 1. Prepare Technical Features & ENSURE CORRECT DATE FORMAT
        tech_features_df = historical_data.copy()
        
        # --- THE PERMANENT FIX: Unconditionally convert index to timezone-naive datetime ---
        tech_features_df.index = pd.to_datetime(tech_features_df.index).tz_localize(None)
        
        tech_features_df = calculate_rsi(tech_features_df)
        tech_features_df = calculate_macd(tech_features_df)

        # 2. Get Historical Fundamental Features
        growth_features_df = get_historical_growth_metrics(ticker)
        
        # 3. Merge Datasets
        if not growth_features_df.empty:
            print("✅ Merging historical growth data with technical data...")
            merged_df = pd.merge_asof(
                left=tech_features_df.sort_index(), 
                right=growth_features_df.sort_index(), 
                left_index=True, right_index=True, direction='backward'
            ).ffill()
        else:
            print("⚠️ Could not get historical growth data. Using technical indicators only.")
            merged_df = tech_features_df
        
        merged_df.dropna(inplace=True)
        if merged_df.empty: return "Not Enough Data After Merge", {}
        
        # 4. Dynamically Build the Feature List
        base_features = ['RSI_14', 'MACD_12_26_9', 'MACDh_12_26_9', 'MACDs_12_26_9']
        growth_features = ['Revenue QoQ Growth', 'Revenue YoY Growth', 'EPS QoQ Growth', 'EPS YoY Growth']
        
        available_features = base_features.copy()
        for feature in growth_features:
            if feature in merged_df.columns:
                available_features.append(feature)
        
        print(f"🧠 Training ML models with features: {available_features}")
        X = merged_df[available_features]

        # 5. Train the Short-Term (5-day) Classifier
        lookahead_5_days = merged_df['Close'].shift(-5)
        target_class = (lookahead_5_days > merged_df['Close'] * 1.02).astype(int)
        valid_indices = target_class.dropna().index
        X_class, y_class = X.loc[valid_indices], target_class.loc[valid_indices]

        model_class = RandomForestClassifier(n_estimators=100, random_state=42)
        model_class.fit(X_class.iloc[:-1], y_class.iloc[:-1])
        class_prediction = model_class.predict(X_class.iloc[-1:])
        signal = "BUY" if class_prediction[0] == 1 else "SELL"

        # 6. Train a Regressor for each Interval
        price_forecasts = {}
        intervals = [5, 10, 20, 30]
        for days in intervals:
            future_close = merged_df['Close'].shift(-days)
            target_price = future_close
            valid_indices_reg = target_price.dropna().index
            X_reg, y_reg = X.loc[valid_indices_reg], target_price.loc[valid_indices_reg]

            model_reg = RandomForestRegressor(n_estimators=100, random_state=42)
            model_reg.fit(X_reg.iloc[:-1], y_reg.iloc[:-1])
            price_prediction = model_reg.predict(X_reg.iloc[-1:])
            price_forecasts[f'{days} days'] = f"{price_prediction[0]:.2f}"

        return signal, price_forecasts

    except Exception as e:
        print(f"Error in ML models: {e}")
        return "Error", {}

