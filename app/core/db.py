# app/core/db.py
import os
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_PASS = os.getenv("DB_PASS")
DB_NAME = os.getenv("DB_NAME")

# Correct path: db.py → core → app → TMS (root)
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# certs folder is directly inside TMS
SSL_CA_PATH = str(BASE_DIR / "certs" / "ca.pem")

# Debug (VERY IMPORTANT)
print("BASE_DIR:", BASE_DIR)
print("SSL_CA_PATH:", SSL_CA_PATH)
print("CA exists:", (Path(SSL_CA_PATH).exists()))

DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

connect_args = {
    "ssl": {
        "ca": SSL_CA_PATH
    }
}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
    pool_recycle=3600
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
