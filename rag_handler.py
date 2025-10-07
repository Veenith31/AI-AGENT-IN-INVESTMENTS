'''# rag_handler.py
import chromadb
from sentence_transformers import SentenceTransformer
import google.generativeai as genai
from config import GOOGLE_API_KEY

# --- Initialize Models and Database ---
try:
    genai.configure(api_key=GOOGLE_API_KEY)
    gemini_model = genai.GenerativeModel('gemini-1.5-flash')
    embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
    client = chromadb.Client() # Use PersistentClient for saving DB to disk
    collection = client.get_or_create_collection("financial_news_rag")
except Exception as e:
    print(f"Error during model initialization: {e}")
    # Handle the error appropriately, maybe exit or raise
    gemini_model = None


def store_documents(documents, ticker):
    """Embeds and stores documents in ChromaDB."""
    if not documents:
        return
    ids = [f"{ticker}_{i}" for i in range(len(documents))]
    collection.add(documents=documents, ids=ids, metadatas=[{"ticker": ticker} for _ in documents])
    print(f"Stored {len(documents)} articles for {ticker} in ChromaDB.")

def retrieve_documents(query, n_results=10):
    """Retrieves relevant documents from ChromaDB for a given query."""
    return collection.query(query_texts=[query], n_results=n_results)['documents'][0]

def get_gemini_rag_response(query, context):
    """Generates a response from Gemini using the provided context (RAG)."""
    if not gemini_model:
        return "Gemini model is not available. Please check API key and initialization."
    
    prompt = f"""
    You are an expert financial analyst. Your task is to provide a clear, concise, and insightful answer to the user's question based *only* on the provided context. Do not use any prior knowledge. If the context does not contain the answer, state that explicitly.

    CONTEXT:
    ---
    {' '.join(context)}
    ---

    QUESTION: {query}

    ANSWER:
    """
    try:
        response = gemini_model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"An error occurred while communicating with the Gemini API: {e}"
        '''