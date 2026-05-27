import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# 1. Load environment variables from .env file
# This reads the key-value pairs from the .env file and adds them to the environment variables
load_dotenv()

# Retrieve the database URL from the environment
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set in the .env file")

# 2. Create the SQLAlchemy engine
# The engine is the entry point to the database, handling connection pooling and SQL execution
engine = create_engine(DATABASE_URL)

# 3. Create a SessionLocal factory
# SessionLocal is a class whose instances represent actual database connections/sessions
# autocommit=False prevents automatically committing transactions without explicit call
# autoflush=False prevents sending queries to the database before committing/flushing
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Create a Base class
# All database models will inherit from this Base class to register with SQLAlchemy's metadata
Base = declarative_base()

# 5. Dependency function to get a database session
# This helper function yields a database session for a single request,
# and guarantees it will be closed once the request is complete.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
