'''import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
gemini_model = None

try:
    if GOOGLE_API_KEY:
        genai.configure(api_key=GOOGLE_API_KEY)
        gemini_model = genai.GenerativeModel('gemini-2.0-flash')
        print("✅ Gemini 2.0 Flash model initialized successfully.")
    else:
        raise ValueError("GOOGLE_API_KEY not found in .env file.")
except Exception as e:
    print(f"🚨 Error initializing Gemini model: {e}")
    '''

import os
from dotenv import load_dotenv
from openai import OpenAI

# Load API keys from .env file
load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

# Check if the key is available
if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY not found in .env file.")

# Initialize the OpenAI client to work with OpenRouter
openrouter_client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key=OPENROUTER_API_KEY,
)
print("✅ OpenRouter client initialized successfully.")

def get_llm_response(prompt: str):
    """
    Sends a prompt to a model on OpenRouter and gets the response.
    """
    try:
        completion = openrouter_client.chat.completions.create(
          # extra_headers={
          #   "HTTP-Referer": $YOUR_SITE_URL, # Optional, for including your app on openrouter.ai rankings.
          #   "X-Title": $YOUR_SITE_NAME, # Optional.
          # },
          model="deepseek/deepseek-chat-v3.1:free", # A great, fast, and free model
          messages=[
            {
              "role": "user",
              "content": prompt,
            },
          ],
        )
        return completion.choices[0].message.content
    except Exception as e:
        print(f"🚨 Error calling OpenRouter: {e}")
        return f"Error from LLM: {e}"