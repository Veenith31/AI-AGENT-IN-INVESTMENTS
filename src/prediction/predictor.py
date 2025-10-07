import re
from src.api_clients import yfinance_client, news_client, fmp_client
from src.agent.sentiment_analyzer import sentiment_analyzer
from src.agent.agent_core import get_llm_response
from src.prediction.classification_predictor import get_ml_predictions

def analyze_stock(ticker):
    """Performs a full analysis using the final hybrid data-gathering strategy."""
    print(f"--- 🚀 Starting full analysis for {ticker} ---")
    
    # --- 1. Gather Data ---
    hist_dataframe = yfinance_client.get_historical_data(ticker, period="13mo")
    
    if hist_dataframe.empty:
        return {"error": "Could not fetch historical data."}

    # a) Try FMP first as the primary source for fundamentals
    print("Fetching professional data from FMP...")
    fundamental_report = fmp_client.get_fmp_report(ticker)

    # b) If FMP fails or returns no data, use yfinance as the fallback
    if not fundamental_report:
        print("⚠️ FMP failed. Using yfinance as fallback for fundamentals.")
        fundamental_report = yfinance_client.get_comprehensive_report(ticker)
    
    live_price_str = yfinance_client.get_realtime_price(ticker)
    performance_data = yfinance_client.get_performance_data(hist_dataframe)
    news = news_client.get_news_articles(f'"{ticker}" stock')

    # --- 2. Run All Analysis ---
    classification_signal, price_forecasts = get_ml_predictions(hist_dataframe, ticker)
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
    - Analyst 12-Month Price Target: **{fundamental_report.get('analyst_price_target', 'N/A')}**
    - Last Quarter's Revenue: **{fundamental_report.get('latest_revenue', 'N/A')}**
    - Last Quarter's EPS: **{fundamental_report.get('latest_eps', 'N/A')}**
    - P/E Ratio: **{fundamental_report.get('pe_ratio', 'N/A')}**

    **2. Performance Snapshot:**
    - 1-Month Performance: {performance_data['1_month']}
    - 6-Month Performance: {performance_data['6_month']}

    **3. Machine Learning Models Report:**
    - The short-term Classification model issued a **'{classification_signal}'** signal.
    - The Regression models provide the following price forecasts:
{forecast_str}

    **4. Market Research Report (News & Sentiment):**
    - Recent News Sentiment is: **{sentiment_label}**

    **Your Final Task:**
    Synthesize all reports. Your justification must state how the company's recent earnings and analyst consensus influence your final decision.
    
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
                "ml_signal": classification_signal,
                "ml_price_forecasts": price_forecasts,
                "news_sentiment": sentiment_label
            }
        }
        return result
    except Exception as e:
        return {"error": f"Failed to generate or parse AI response: {e}"}
