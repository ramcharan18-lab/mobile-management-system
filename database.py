from sqlalchemy import create_engine, URL
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = URL.create(
    drivername="mysql+mysqlconnector",
    username="root",
    password="Ramcharan@18",
    host="localhost",
    port=3306,
    database="mobile_shop_db"
)

engine = create_engine(DATABASE_URL, echo=True)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()