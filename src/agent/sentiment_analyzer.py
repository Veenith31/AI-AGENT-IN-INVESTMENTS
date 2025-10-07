from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

class SentimentAnalyzer:
    def __init__(self, model_name="ProsusAI/finbert"):
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(model_name)
            print("✅ FinBERT sentiment model loaded successfully.")
        except Exception as e:
            print(f"🚨 Error loading FinBERT model: {e}")
            self.model = None

    def analyze(self, texts):
        if not self.model or not texts:
            return 0.0, "Neutral"
        try:
            inputs = self.tokenizer(texts, padding=True, truncation=True, return_tensors='pt', max_length=512)
            with torch.no_grad():
                outputs = self.model(**inputs)
            scores = torch.nn.functional.softmax(outputs.logits, dim=-1)
            agg_score = (scores[:, 0].mean() - scores[:, 1].mean()).item() # Positive - Negative
            label = "Positive" if agg_score > 0.1 else "Negative" if agg_score < -0.1 else "Neutral"
            return agg_score, label
        except Exception as e:
            print(f"🚨 Error during sentiment analysis: {e}")
            return 0.0, "Neutral"

sentiment_analyzer = SentimentAnalyzer()