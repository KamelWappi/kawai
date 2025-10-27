import os
from dotenv import load_dotenv
load_dotenv()

# Env
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
ADMIN_CHAT_ID = int(os.getenv("ADMIN_CHAT_ID", "0"))
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///db.sqlite")
CRASH_API_URL = os.getenv("CRASH_API_URL", "https://crash-gateway-grm-cr.100hp.app/history")
CRASH_CUSTOMER_ID = os.getenv("CRASH_CUSTOMER_ID")
CRASH_SESSION_ID = os.getenv("CRASH_SESSION_ID")

# Paramètres analytiques
WINDOW_SIZE = int(os.getenv("WINDOW_SIZE", "1000"))     # fenêtre glissante recommandée (1000)
MIN_DATA_FOR_ALERT = int(os.getenv("MIN_DATA_FOR_ALERT", "500"))  # min tours avant alertes sérieuses
ALERT_THRESHOLD = float(os.getenv("ALERT_THRESHOLD", "0.75"))    # proba seuil pour 10x+
CHECK_INTERVAL = float(os.getenv("CHECK_INTERVAL", "3.0"))   # secs entre checks d'alerte
MAX_ALERTS_PER_HOUR = int(os.getenv("MAX_ALERTS_PER_HOUR", "4"))  # anti-spam
