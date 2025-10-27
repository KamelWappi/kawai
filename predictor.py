from database import SessionLocal, GameRound, AlertSent
import numpy as np
from config import WINDOW_SIZE, MIN_DATA_FOR_ALERT
import datetime
import logging

logger = logging.getLogger("predictor")

def fetch_recent_coefs(n=WINDOW_SIZE):
    db = SessionLocal()
    rounds = db.query(GameRound).order_by(GameRound.id.desc()).limit(n).all()
    db.close()
    return [r.coefficient for r in reversed(rounds)]  # oldest->newest

def compute_gaps(coefs, threshold=10.0):
    # returns list of gaps (in number of rounds) between successive coef >= threshold
    gaps = []
    last_idx = None
    for i, c in enumerate(coefs):
        if c >= threshold:
            if last_idx is None:
                last_idx = i
                continue
            gap = i - last_idx
            gaps.append(gap)
            last_idx = i
    return gaps

def probability_10x_imminent(window_coefs, lookahead_k=5):
    # window_coefs : list of recent coefs oldest->newest
    n = len(window_coefs)
    if n < 10:
        return 0.0, {}
    # indices of 10x+ in this window
    ten_idxs = [i for i, v in enumerate(window_coefs) if v >= 10.0]
    if not ten_idxs:
        # no 10x in window; probability based on empirical rate:
        rate = sum(1 for v in window_coefs if v >= 10.0) / max(1, n)
        return min(0.1, rate * 2), {"method": "no_history_rate", "rate": rate}
    # gaps between 10x in full window
    gaps = []
    last = None
    for idx in ten_idxs:
        if last is None:
            last = idx
            continue
        gaps.append(idx - last)
        last = idx
    if not gaps:
        # only one 10x in window -> rely on mean gap from outside? fallback to small prob
        mean_gap = n  # conservative
    else:
        mean_gap = np.mean(gaps)
    # current gap (rounds since last 10x)
    last_10_idx = ten_idxs[-1]
    current_gap = n - 1 - last_10_idx
    # empirical probability: proportion of observed gaps <= current_gap + lookahead_k
    if gaps:
        prop = sum(1 for g in gaps if g <= current_gap + lookahead_k) / max(1, len(gaps))
    else:
        prop = min(0.5, 1.0 / max(1, mean_gap))
    # volatility adjuster
    vols = np.std(window_coefs[-min(200, n):]) / (np.mean(window_coefs[-min(200, n):]) + 1e-6)
    vol_factor = 1.0 + min(1.0, vols)  # 1..2
    proba = min(0.999, prop * vol_factor)
    meta = {"mean_gap": mean_gap, "current_gap": current_gap, "prop": prop, "vols": vols}
    return float(proba), meta

def should_alert(proba, n_rounds):
    if n_rounds < MIN_DATA_FOR_ALERT:
        return False, "Not enough data"
    return proba >= 1.0 * 0.0 + 0.0, None  # decision made outside. Keep for extension.
