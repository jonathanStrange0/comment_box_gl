import sqlalchemy as db
import os

from dotenv import load_dotenv
load_dotenv()


def create_engine():
   #  ssl_config = {"ca": "ca-certificate.crt"}
    engine = db.create_engine(
       os.environ.get("DATABASE_URL"))

    return engine
