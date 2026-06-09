#!/bin/bash
set -e

VENV_DIR=".venv"
LOG_FILE="pipeline.log"

echo "[INFO] $(date) — Démarrage du pipeline..." | tee -a "$LOG_FILE"

if [ ! -d "$VENV_DIR" ]; then
    echo "[WARNING] Création de l'environnement virtuel..." | tee -a "$LOG_FILE"
    python3 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate" || source "$VENV_DIR/Scripts/activate"

echo "[INFO] Installation des dépendances..." | tee -a "$LOG_FILE"
pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet

if [ ! -f ".env" ] || grep -q "TA_CLE_ICI" .env; then
    echo "[CRITICAL] Fichier .env mal configuré ou clé manquante." | tee -a "$LOG_FILE"
    exit 1
fi

echo "[INFO] Lancement de l'extraction..." | tee -a "$LOG_FILE"
set +e
python3 src/extractor.py >> "$LOG_FILE" 2>&1
PYTHON_EXIT_CODE=$?
set -e

if [ $PYTHON_EXIT_CODE -eq 0 ]; then
    echo "[SUCCESS] Pipeline exécuté avec succès." | tee -a "$LOG_FILE"
    exit 0
else
    echo "[ERROR] Le script Python a échoué (Code: $PYTHON_EXIT_CODE)." | tee -a "$LOG_FILE"
    exit $PYTHON_EXIT_CODE
fi
