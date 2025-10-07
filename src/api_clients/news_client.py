import os
import requests
from dotenv import load_dotenv
import json
from datetime import datetime

load_dotenv()
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
CACHE_DIR = "data"

def get_news_articles(query, page_size=20):
    """
    Fetches financial news articles, using a local cache to avoid re-downloading
    the same news on the same day.
    """
    if not NEWS_API_KEY:
        raise ValueError("NEWS_API_KEY not found in .env file.")
        
    # Create a unique filename based on the query and the current date
    today_str = datetime.now().strftime('%Y-%m-%d')
    query_slug = "".join(filter(str.isalnum, query)) # Clean query for filename
    cache_file = os.path.join(CACHE_DIR, f"news_{query_slug}_{today_str}.json")

    # --- 1. Check if the news is already cached for today ---
    if os.path.exists(cache_file):
        print(f"✅ Loading '{query}' news from local cache...")
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error reading news cache file: {e}. Refetching...")

    # --- 2. If not cached, download it ---
    print(f"⬇️ Downloading '{query}' news from NewsAPI...")
    url = f"https://newsapi.org/v2/everything?q={query}&apiKey={NEWS_API_KEY}&language=en&sortBy=publishedAt&pageSize={page_size}"
    try:
        response = requests.get(url)
        response.raise_for_status()
        articles = response.json().get("articles", [])
        
        # Format the articles for our use
        formatted_articles = [f"{a['title']}. {a.get('description', '')}" for a in articles if a.get('description')]

        # --- 3. Save the newly downloaded news to the cache ---
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(formatted_articles, f, ensure_ascii=False, indent=4)
        print(f"💾 Saved '{query}' news to cache.")

        return formatted_articles
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching news for {query}: {e}")
        return []