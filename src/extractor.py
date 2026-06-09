import os
import logging
from typing import Dict, Any
import requests
from requests.exceptions import HTTPError, ConnectionError, Timeout
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

load_dotenv()
API_KEY = os.getenv("ALPHAVANTAGE_API_KEY")

if not API_KEY or API_KEY == "TA_CLE_ICI":
    raise ValueError("Clé API manquante ou non configurée dans le fichier .env.")

class MarketDataExtractor:
    def __init__(self):
        self.base_url = "https://www.alphavantage.co/query"
        self.session = requests.Session()

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((ConnectionError, Timeout, HTTPError)),
        reraise=True
    )
    def fetch_daily_stock_data(self, symbol: str) -> Dict[str, Any]:
        params = {
            "function": "TIME_SERIES_DAILY",
            "symbol": symbol,
            "apikey": API_KEY,
            "outputsize": "compact"
        }
        logger.info(f"Tentative d'extraction pour {symbol}...")
        response = self.session.get(self.base_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        if "Note" in data:
            logger.warning(f"Rate limit atteint pour {symbol}.")
            raise HTTPError("Rate Limit Alpha Vantage atteint.")
        if "Error Message" in data:
            logger.error(f"Erreur API pour {symbol}: {data['Error Message']}")
            raise ValueError(f"Symbole {symbol} invalide.")
            
        logger.info(f"Extraction réussie pour {symbol}.")
        return data

if __name__ == "__main__":
    extractor = MarketDataExtractor()
    try:
        msft_data = extractor.fetch_daily_stock_data("MSFT")
        print(f"Succès. Clés reçues : {list(msft_data.keys())}")
    except Exception as e:
        logger.error(f"Échec de l'extraction : {e}")
        exit(1)
