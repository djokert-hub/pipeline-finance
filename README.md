# Pipeline de Renseignement Financier (ETF & Tech)

Pipeline de données industriel (ETF / Actions) automatisant l'extraction, le nettoyage, le stockage et l'alerting.

## Architecture du Projet
* `src/extractor.py` : Client HTTP résilient avec gestion du rate limit et exponential backoff.
* `src/transformer.py` : Nettoyage, typage strict et enrichissement statistique via pandas et persistance via sqlalchemy.
* `src/notifier.py` : Composant d'observabilité et d'alerting critique.
* `run.py` : Orchestrateur central du workflow.

## Installation & Exécution

1. Installer les dépendances :
   pip install -r requirements.txt

2. Configurer la clé API dans un fichier .env à la racine :
   ALPHAVANTAGE_API_KEY=ta_cle_api_ici

3. Lancer le pipeline :
   python run.py
