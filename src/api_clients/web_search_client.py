from googlesearch import search
from src.agent.agent_core import get_llm_response

def get_analyst_ratings_summary(ticker):
    """
    Performs a web search for analyst ratings and uses an LLM to find the consensus.
    """
    query = f"{ticker} stock analyst ratings consensus"
    print(f"🔍 Searching web for: '{query}'...")
    
    try:
        # Get the top 5 search result descriptions
        search_results = [result.description for result in search(query, num_results=5)]
        
        if not search_results:
            return "No information found."
        
        # Use our LLM to read the search results and find the consensus
        summary_prompt = f"""
        Read the following search result snippets about analyst ratings for {ticker}.
        Based *only* on this text, what is the consensus rating?
        Answer with one word only: **Buy, Hold, or Sell**.

        Snippets:
        - {" ".join(search_results)}
        """
        
        consensus = get_llm_response(summary_prompt)
        return consensus.strip()

    except Exception as e:
        print(f"Error during web search for analyst ratings: {e}")
        return "Error"

# Add this new function to the file
def get_filings_summary(ticker):
    """
    As a last resort, searches for official filings and has the LLM summarize them.
    """
    query = f"{ticker} investor relations latest quarterly report OR SEBI filings"
    print(f"‼️ Ultimate Fallback: Searching for official filings with query: '{query}'...")
    
    try:
        urls = [url for url in search(query, num_results=2, lang="en")]
        if not urls:
            return "Could not find any official filings in search results."

        all_text = ""
        headers = {'User-Agent': 'Mozilla/5.0'}
        for url in urls:
            try:
                print(f"  -> Reading filing from: {url}")
                response = requests.get(url, headers=headers, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                all_text += soup.get_text(separator=' ', strip=True) + "\n\n"
            except Exception:
                continue

        if not all_text:
            return "Could not extract text from filing URLs."

        summary_prompt = f"""
        Read the following text from a company's official financial report for {ticker}.
        Summarize the key financial results (revenue, profit/loss) and the overall tone (positive, negative, or neutral).
        Keep the summary to two sentences.

        --- REPORT TEXT ---
        {all_text[:8000]}
        --- END OF TEXT ---

        Summary:
        """
        summary = get_llm_response(summary_prompt)
        return summary.strip()

    except Exception as e:
        print(f"Error during filings search: {e}")
        return "Error searching filings."