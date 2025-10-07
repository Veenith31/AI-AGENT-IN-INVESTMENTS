import os
import requests
from dotenv import load_dotenv

load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

def get_news_articles(query, page_size=20):
    """
    Fetches financial news articles from NewsAPI.
    """
    if not NEWS_API_KEY:
        raise ValueError("NEWS_API_KEY not found in .env file.")
        
    url = f"https://newsapi.org/v2/everything?q={query}&apiKey={NEWS_API_KEY}&language=en&sortBy=publishedAt&pageSize={page_size}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        articles = response.json().get("articles", [])
        # Return a list of clean, descriptive strings
        return [f"{a['title']}. {a.get('description', '')}" for a in articles if a.get('description')]
    except requests.exceptions.RequestException as e:
        print(f"Error fetching news for {query}: {e}")
        return []