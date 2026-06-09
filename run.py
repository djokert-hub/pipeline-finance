import sys
import os
import logging

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from extractor import MarketDataExtractor
from transformer import DataTransformer
from notifier import EnterpriseNotifier

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    logger.info("=== DÉMARRAGE DU PIPELINE AUTOMATISÉ ===")
    
    if not os.path.exists(".env"):
        logger.critical("Fichier .env manquant.")
        sys.exit(1)

    symbols = ["MSFT"]
    
    # Initialisation de nos composants
    extractor = MarketDataExtractor()
    transformer = DataTransformer()
    # Tu pourras passer ton URL Slack/Discord ici plus tard : EnterpriseNotifier("https://...")
    notifier = EnterpriseNotifier()

    for symbol in symbols:
        try:
            # 1. Extraction
            raw_data = extractor.fetch_daily_stock_data(symbol)
            
            # 2. Transformation & Stockage
            df_cleaned = transformer.transform_and_save(raw_data, symbol)
            
            # 3. Analyse stratégique des alertes (Seuil arbitraire de 2% pour le test)
            last_row = df_cleaned.iloc[-1]
            last_return = last_row['daily_return']
            last_date = last_row['date'].strftime('%Y-%m-%d')

            if abs(last_return) >= 2.0:
                msg = f"Mouvement de marché majeur sur {symbol} le {last_date} : {last_return:.2f}% !"
                notifier.send_alert(msg, level="WARNING")
            else:
                msg = f"Pipeline exécuté pour {symbol}. Variation stable : {last_return:.2f}%."
                notifier.send_alert(msg, level="INFO")
            
        except Exception as e:
            error_msg = f"Échec critique du pipeline pour l'actif {symbol}: {e}"
            logger.error(error_msg)
            notifier.send_alert(error_msg, level="CRITICAL")
            sys.exit(1)

    logger.info("=== FIN DU PIPELINE AVEC SUCCÈS ===")

if __name__ == "__main__":
    main()
