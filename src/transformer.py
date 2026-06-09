import logging
import pandas as pd
from sqlalchemy import create_engine

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DataTransformer:
    def __init__(self, db_name="market_data.db"):
        # Connexion vers la base de données SQLite locale
        self.engine = create_engine(f"sqlite:///{db_name}")

    def transform_and_save(self, raw_data: dict, symbol: str):
        """
        Prend le JSON brut d'Alpha Vantage, le nettoie avec Pandas,
        calcule la variation journalière et le stocke dans SQLite.
        """
        time_series_key = "Time Series (Daily)"
        if time_series_key not in raw_data:
            raise KeyError(f"Le JSON fourni ne contient pas la clé '{time_series_key}'.")
        
        raw_dict = raw_data[time_series_key]

        # Ingestion dans Pandas
        df = pd.DataFrame.from_dict(raw_dict, orient='index')
        
        # Nettoyage des colonnes
        df.columns = [col.split(". ")[1] for col in df.columns]
        
        # Typage strict
        for col in df.columns:
            df[col] = pd.to_numeric(df[col])
        
        df.index = pd.to_datetime(df.index)
        df = df.sort_index()

        # Calcul de la variation quotidienne (%)
        df['daily_return'] = df['close'].pct_change() * 100
        df['symbol'] = symbol
        df = df.reset_index().rename(columns={'index': 'date'})

        # Stockage dans SQLite
        logger.info(f"Écriture de {len(df)} lignes dans la base de données pour {symbol}...")
        df.to_sql("stock_prices", con=self.engine, if_exists="append", index=False)
        logger.info(f"Données pour {symbol} enregistrées avec succès.")
        
        return df
