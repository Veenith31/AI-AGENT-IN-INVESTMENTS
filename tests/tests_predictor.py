import json
import sys, os

# This line allows the test script to find the 'src' module
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.prediction.predictor import analyze_stock

def run_test():
    """Tests the prediction engine with a sample stock."""
    # You can change this to any ticker, e.g., "RELIANCE:NSE"
    ticker_to_test = "SBIN.NSE" 
    print(f"--- Running test for {ticker_to_test} ---")
    result = analyze_stock(ticker_to_test)
    print(json.dumps(result, indent=2))
    print("--- Test complete ---")

if __name__ == "__main__":
    run_test()