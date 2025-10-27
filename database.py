from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import datetime
from config import DATABASE_URL

Base = declarative_base()
engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine)

class GameRound(Base):
    __tablename__ = "game_rounds"
    id = Column(Integer, primary_key=True, index=True)
    round_id = Column(String, unique=True, index=True)
    coefficient = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

class AlertSent(Base):
    __tablename__ = "alert_sent"
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    coef_pred = Column(Float)
    proba = Column(Float)
    window_start = Column(DateTime, nullable=True)
    window_end = Column(DateTime, nullable=True)
    acknowledged = Column(Boolean, default=False)

def init_db():
    Base.metadata.create_all(bind=engine)
