from sqlalchemy import create_engine, Column, Integer, String, JSON, Text
from sqlalchemy.orm import declarative_base, sessionmaker

# Update with your local PostgreSQL credentials
DATABASE_URL = "postgresql://postgres:sai@localhost:5432/deepklarity"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class QuizHistory(Base):
    __tablename__ = "quiz_history"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, unique=True, index=True)
    title = Column(String)
    summary = Column(Text)
    full_json = Column(JSON)  # We will store the entire LLM response here

# Generate the table in the database
Base.metadata.create_all(bind=engine)

# Dependency to get the DB session in FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()