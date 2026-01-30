# ingest-service/app/db.py
import psycopg
from . import settings

def get_conn():
    return psycopg.connect(settings.POSTGRES_DSN, autocommit=True)
