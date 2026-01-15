from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "sqlite:///./url.db"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread":False} # specific connect args configuration only for SQLite
)

SessionLocal = sessionmaker(autoflush=False,autocommit=False,bind=engine)

Base = declarative_base()

# Defining the Table

from sqlalchemy import DateTime, String, Integer, Column
from sqlalchemy.sql import func

class url_mapping(Base):
    __tablename__ = "url_mapping"

    id = Column(Integer,primary_key=True)
    longUrl = Column(String,nullable=False)
    url_code = Column(String, index=True, unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True),server_default=func.now())

    def __repr__(self):
        return f"----------\nOriginal URL: {self.longUrl} \nShortened URL: {self.url_code} \ncreated at: {self.created_at}"

Base.metadata.create_all(bind=engine)