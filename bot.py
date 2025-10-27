from telegram.ext import Updater, CommandHandler
from config import TELEGRAM_TOKEN, ADMIN_CHAT_ID, MIN_DATA_FOR_ALERT
from database import SessionLocal, GameRound, init_db
from predictor import fetch_recent_coefs, probability_10x_imminent
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def start(update, context):
    user = update.effective_user
    update.message.reply_text(f"Salut {user.first_name}! Bot d'alerte 10X+. Tape /stats ou /signal_now")

def stats(update, context):
    db = SessionLocal()
    total = db.query(GameRound).count()
    last = db.query(GameRound).order_by(GameRound.id.desc()).first()
    db.close()
    last_coef = last.coefficient if last else None
    update.message.reply_text(f"📊 Tours en base: {total}\nDernier coef: {last_coef}X\nMin requis pour Premium: {MIN_DATA_FOR_ALERT}")

def signal_now(update, context):
    coefs = fetch_recent_coefs()
    proba, meta = probability_10x_imminent(coefs, lookahead_k=5)
    update.message.reply_text(
        f"Signal now\nProba 10X+ : {proba*100:.1f}%\nMeta: {meta}"
    )

def main():
    init_db()
    updater = Updater(TELEGRAM_TOKEN, use_context=True)
    dp = updater.dispatcher
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("stats", stats))
    dp.add_handler(CommandHandler("signal_now", signal_now))
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
