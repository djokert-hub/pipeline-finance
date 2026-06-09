import logging
import requests

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnterpriseNotifier:
    def __init__(self, webhook_url=None):
        self.webhook_url = webhook_url

    def send_alert(self, message: str, level="INFO"):
        """
        Envoie une alerte textuelle. Pour l'instant, écrit dans les logs,
        et si un Webhook est configuré, pousse une notification HTTP POST.
        """
        formatted_message = f"[{level}] {message}"
        logger.info(f"Notification générée : {formatted_message}")

        if self.webhook_url:
            try:
                # Payload standard attendu par la majorité des webhooks (Slack, Discord, Teams)
                payload = {"text": formatted_message}
                response = requests.post(self.webhook_url, json=payload, timeout=5)
                response.raise_for_status()
            except Exception as e:
                logger.error(f"Impossible d'envoyer la notification externe : {e}")
        else:
            logger.info("Aucun Webhook configuré. L'alerte reste locale.")
