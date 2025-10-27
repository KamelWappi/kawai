import time, logging, datetime
from predictor import fetch_recent_coefs, probability_10x_imminent
from config import CHECK_INTERVAL, ALERT_THRESHOLD, MIN_DATA_FOR_ALERT, MAX_ALERTS_PER_HOUR
from database import SessionLocal, AlertSent
from telegram import Bot
from config import TELEGRAM_TOKEN, ADMIN_CHAT_ID

logger = logging.getLogger("alerter")
bot = Bot(token=TELEGRAM_TOKEN)

# helper: count alerts last hour
def alerts_last_hour():
    db = SessionLocal()
    one_hour_ago = datetime.datetime.utcnow() - datetime.timedelta(hours=1)
    cnt = db.query(AlertSent).filter(AlertSent.created_at >= one_hour_ago).count()
    db.close()
    return cnt

def record_alert(proba, coef_pred, window_start=None, window_end=None):
    db = SessionLocal()
    a = AlertSent(proba=proba, coef_pred=coef_pred, window_start=window_start, window_end=window_end)
    db.add(a)
    db.commit()
    db.close()

def run_alerter():
    logger.info("Alerter démarré (check interval %.1fs)", CHECK_INTERVAL)
    while True:
        coefs = fetch_recent_coefs()
        n = len(coefs)
        if n < 10:
            time.sleep(CHECK_INTERVAL)
            continue
        proba, meta = probability_10x_imminent(coefs, lookahead_k=5)
        # anti-spam: limit alerts per hour
        if alerts_last_hour() >= MAX_ALERTS_PER_HOUR:
            logger.info("Max alerts per hour reached, skipping")
        else:
            if n >= MIN_DATA_FOR_ALERT and proba >= ALERT_THRESHOLD:
                # prepare message info
                last_coef = coefs[-1]
                coef_pred = 10.0  # we trigger for 10x+ but can score predicted coef higher from heuristics
                message = (
                    f"🚨 ALERT 10X+ probable !\n"
                    f"📊 Probabilité estimée : {proba*100:.1f}%\n"
                    f"🔢 Dernier coefficient : {last_coef}X\n"
                    f"📈 Meta: mean_gap={meta.get('mean_gap'):.1f}, current_gap={meta.get('current_gap')}\n"
                    f"⏱ Fenêtre estimée : maintenant → +{meta.get('current_gap')+5} tours\n"
                )
                try:
                    bot.send_message(chat_id=ADMIN_CHAT_ID, text=message)
                    record_alert(proba=proba, coef_pred=coef_pred)
                    logger.info("Alert sent: proba=%.3f", proba)
                except Exception as e:
                    logger.exception("Erreur envoi alerte: %s", e)
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    run_alerter()
