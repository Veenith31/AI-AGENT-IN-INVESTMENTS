import re
from src.api_clients import yfinance_client, news_client, fmp_client
from src.agent.sentiment_analyzer import sentiment_analyzer
from src.agent.agent_core import get_llm_response
# --- IMPORT THE NEW XGBOOST FUNCTION ---
from src.prediction.xgboost_predictor import get_xgboost_forecasts

def analyze_stock(ticker):
    """Performs a full analysis using the new XGBoost model."""
    print(f"--- 🚀 Starting full analysis for {ticker} ---")
    
    # --- 1. Gather Data ---
    hist_dataframe = yfinance_client.get_historical_data(ticker, period="13mo")
    if hist_dataframe.empty:
        return {"error": "Could not fetch historical data."}
    
    fundamental_report = fmp_client.get_fmp_report(ticker)
    if not fundamental_report:
        fundamental_report = yfinance_client.get_comprehensive_report(ticker)
    
    live_price_str = yfinance_client.get_realtime_price(ticker)
    performance_data = yfinance_client.get_performance_data(hist_dataframe)
    news = news_client.get_news_articles(f'"{ticker}" stock')

    # --- 2. Run All Analysis ---
    # The XGBoost function does not return a signal, so we only need the forecasts
    _, price_forecasts = get_xgboost_forecasts(ticker)
    
    forecast_str = "\n".join([f"  - In {period}: ~{price}" for period, price in price_forecasts.items()])
    hist_data_3m = hist_dataframe['Close'].iloc[-90:]
    trend = ((hist_data_3m.iloc[-1] - hist_data_3m.iloc[0]) / hist_data_3m.iloc[0]) * 100
    sentiment_score, sentiment_label = sentiment_analyzer.analyze(news[:10])

    # --- 3. Assemble the Grand Unified Prompt ---
    prompt = f"""
    You are a senior financial analyst. Synthesize findings from ALL expert reports to provide a final recommendation.

    **Stock:** {ticker}
    **Current Live Price:** {live_price_str} 

    --- Analyst Reports ---
    **1. Earnings & Fundamentals Report:**
    - Human Analyst Consensus: **'{fundamental_report.get('analyst_recommendation', 'N/A')}'**
    - P/E Ratio: **{fundamental_report.get('pe_ratio', 'N/A')}**

    **2. Performance Snapshot:**
    - 1-Month Performance: {performance_data['1_month']}
    - 6-Month Performance: {performance_data['6_month']}

    **3. Machine Learning Price Forecasts (XGBoost):**
    - The Regression model provides the following price forecasts:
{forecast_str}

    **4. Market Research Report (News & Sentiment):**
    - Recent News Sentiment is: **{sentiment_label}**

    **Your Final Task:**
    Synthesize all reports to provide a final outlook, recommendation, and justification.
    
    **Format:**
    **Outlook:** [Your 2-sentence summary]
    **Recommendation:** [State one word: **BUY**, **HOLD**, or **SELL**.]
    **Justification:** [Your single sentence explaining your choice.]
    **Confidence:** [State **Low, Medium, or High**.]
    """
    
    # --- 4. Call LLM and Parse the Enriched Response ---
    try:
        response_text = get_llm_response(prompt)
        text_response = response_text.strip()
        
        outlook, recommendation, justification, confidence = "N/A", "N/A", "N/A", "N/A"

        for line in text_response.split('\n'):
            if "Outlook:" in line: outlook = line.replace("Outlook:", "").strip()
            elif "Recommendation:" in line: recommendation = line.replace("Recommendation:", "").strip()
            elif "Justification:" in line: justification = line.replace("Justification:", "").strip()
            elif "Confidence:" in line: confidence = line.replace("Confidence:", "").strip()
        
        result = {
            "ticker": ticker,
            "live_price": live_price_str,
            "outlook": outlook,
            "recommendation": recommendation,
            "justification": justification,
            "confidence": confidence,
            "data_points": {
                "performance": performance_data,
                "earnings_report": fundamental_report,
                # --- THIS IS THE FIX: 'ml_signal' is removed ---
                "ml_price_forecasts": price_forecasts,
                "news_sentiment": sentiment_label
            }
        }
        return result
    except Exception as e:
        return {"error": f"Failed to generate or parse AI response: {e}"}