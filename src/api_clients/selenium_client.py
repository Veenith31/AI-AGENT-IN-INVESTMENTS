from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def get_yahoo_finance_data(ticker):
    """
    Uses Selenium to scrape key summary data from Yahoo Finance.
    This is much more robust and works for global stocks.
    """
    url = f"https://finance.yahoo.com/quote/{ticker}"
    print(f"🤖 Launching browser to scrape Yahoo Finance for: {ticker}")

    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36")
    
    driver = None
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        driver.get(url)
        wait = WebDriverWait(driver, 20)

        # --- IMPORTANT: Handle the Cookie Consent Pop-up ---
        try:
            # Wait for the cookie consent button to be clickable and then click it
            cookie_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[name="agree"]')))
            cookie_button.click()
            print("  -> Accepted cookie consent.")
        except Exception:
            print("  -> No cookie consent form found or could not click. Continuing...")

        # --- Scrape the data using robust selectors ---
        # We use XPath to find elements by their text label, which is more stable
        def get_data_by_label(label):
            try:
                # Find the table cell next to the cell containing the label
                return driver.find_element(By.XPATH, f'//td[span[text()="{label}"]]//following-sibling::td').text
            except Exception:
                return "N/A"

        print("  -> Scraping key financial data...")
        report = {
            "market_cap": get_data_by_label("Market Cap"),
            "pe_ratio": get_data_by_label("PE Ratio (TTM)"),
            "eps_ttm": get_data_by_label("EPS (TTM)"),
            "price_target": get_data_by_label("1y Target Est")
        }
        return report

    except Exception as e:
        print(f"Error during Selenium scrape for {ticker}: {e}")
        return { "market_cap": "Error", "pe_ratio": "Error", "eps_ttm": "Error", "price_target": "Error" }
    finally:
        if driver:
            driver.quit()