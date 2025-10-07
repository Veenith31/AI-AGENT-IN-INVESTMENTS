'''# app.py
import streamlit as st
import pandas as pd
import plotly.express as px

# Import our custom modules
from data_fetcher import get_newsapi_articles
from rag_handler import store_documents, retrieve_documents, get_gemini_rag_response
from portfolio_analyzer import optimize_portfolio

st.set_page_config(layout="wide", page_title="AI Investor Agent")

st.title("🤖 AI Investor Agent")
st.markdown("An intelligent agent for stock analysis and portfolio optimization powered by Google Gemini.")

# --- Sidebar for User Input ---
st.sidebar.header("Portfolio Builder 📊")
tickers_input = st.sidebar.text_area("Enter US stock tickers (comma-separated)", "AAPL,GOOG,MSFT,NVDA")
tickers = [ticker.strip().upper() for ticker in tickers_input.split(',')]

if st.sidebar.button("🚀 Analyze Portfolio"):
    if not tickers_input:
        st.warning("Please enter at least one stock ticker.")
    else:
        # --- 1. Portfolio Optimization ---
        st.header("📈 Optimized Portfolio Allocation")
        with st.spinner("Calculating optimal weights..."):
            weights, performance = optimize_portfolio(tickers)
        
        if weights:
            col1, col2 = st.columns([1, 2])
            with col1:
                st.subheader("Optimal Weights")
                weights_df = pd.DataFrame.from_dict(weights, orient='index', columns=['Weight'])
                st.dataframe(weights_df.style.format("{:.2%}"))
                
                st.subheader("Expected Performance")
                st.metric("Annual Return", f"{performance[0]:.2%}", delta_color="off")
                st.metric("Annual Volatility", f"{performance[1]:.2%}", delta_color="off")
                st.metric("Sharpe Ratio", f"{performance[2]:.2f}", delta_color="off")

            with col2:
                fig = px.pie(weights_df, names=weights_df.index, values='Weight', title='Portfolio Allocation')
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.error("Could not optimize the portfolio. Check if tickers are valid US stocks and have sufficient history.")

        # --- 2. RAG-Based Risk Analysis ---
        st.header("📰 AI-Powered News & Risk Summary")
        with st.spinner("Fetching news and generating insights with Gemini..."):
            risk_query = f"Based on recent news, what are the primary business, financial, and market risks for the companies: {', '.join(tickers)}?"
            
            all_news = []
            for ticker in tickers:
                news = get_newsapi_articles(f"{ticker} stock")
                if news:
                    store_documents(news, ticker)
                    all_news.extend(news)
            
            if all_news:
                context = retrieve_documents(risk_query, n_results=15)
                summary = get_gemini_rag_response(risk_query, context)
                st.success(summary)
            else:
                st.warning("Could not fetch recent news for the selected tickers.")
                '''
