import requests, time, logging
from database import SessionLocal, GameRound
from config import CRASH_API_URL, CRASH_CUSTOMER_ID, CRASH_SESSION_ID
import datetime

logger = logging.getLogger("data_collector")
HEADERS = {}
if CRASH_CUSTOMER_ID:
    HEADERS["CRASH_CUSTOMER_ID"] = CRASH_CUSTOMER_ID
if CRASH_SESSION_ID:
    HEADERS["CRASH_SESSION_ID"] = CRASH_SESSION_ID

def fetch_history():
    try:
        r = requests.get(CRASH_API_URL, headers=HEADERS, timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        logger.exception("Erreur fetch_history: %s", e)
        return []

def store_rounds(items):
    db = SessionLocal()
    added = 0
    for it in items:
        rid = it.get("id")
        coef = float(it.get("topCoefficient", 1.0))
        if not db.query(GameRound).filter_by(round_id=rid).first():
            gr = GameRound(round_id=rid, coefficient=coef, timestamp=datetime.datetime.utcnow())
            db.add(gr)
            added += 1
    db.commit()
    db.close()
    logger.info("Stored %d new rounds", added)

def run_collector(interval=0.2):
    logger.info("Collecteur démarré (interval=%.2fs)", interval)
    while True:
        items = fetch_history()
        if items:
            store_rounds(items[::-1])  # reverse if API retourne du plus récent au plus ancien
        time.sleep(interval)

if __name__ == "__main__":
    run_collector(0.5)
