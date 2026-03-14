from sqlalchemy import create_engine, Column, Integer, String, Text, ForeignKey, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from app.config import DATABASE_URL

Base = declarative_base()

# Initialize database connection
engine = None
SessionLocal = None

if DATABASE_URL:
    db_url = DATABASE_URL

    # Handle Railway's postgres:// URL format
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)

    try:
        # SQLite needs check_same_thread=False for FastAPI
        if db_url.startswith("sqlite"):
            engine = create_engine(db_url, connect_args={"check_same_thread": False})
        else:
            engine = create_engine(db_url)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    except Exception as e:
        print(f"Warning: Could not connect to database: {e}")
        engine = None
        SessionLocal = None


class Book(Base):
    """Stores Bible books (Genesis, Exodus, ... Revelation)"""
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, index=True)
    abbreviation = Column(String(10), unique=True)
    testament = Column(String(20))
    book_order = Column(Integer)
    chapter_count = Column(Integer)

    chapters = relationship("Chapter", back_populates="book")


class Chapter(Base):
    """Stores chapters for each book"""
    __tablename__ = "chapters"

    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id"), index=True)
    chapter_number = Column(Integer, index=True)
    verse_count = Column(Integer)

    __table_args__ = (
        UniqueConstraint('book_id', 'chapter_number', name='uq_book_chapter'),
    )

    book = relationship("Book", back_populates="chapters")
    verses = relationship("Verse", back_populates="chapter")


class Verse(Base):
    """Stores individual verses"""
    __tablename__ = "verses"

    id = Column(Integer, primary_key=True, index=True)
    chapter_id = Column(Integer, ForeignKey("chapters.id"), index=True)
    verse_number = Column(Integer)
    text = Column(Text)

    chapter = relationship("Chapter", back_populates="verses")


class Place(Base):
    """Stores biblical place names with Wikipedia links"""
    __tablename__ = "places"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, index=True)
    wikipedia_url = Column(String(255))
    is_variant = Column(Integer, default=0)
    canonical_name = Column(String(100), nullable=True)


def init_db():
    """Create all tables if database is available"""
    if engine:
        Base.metadata.create_all(bind=engine)
        return True
    return False


def get_db():
    """Dependency for FastAPI routes"""
    if SessionLocal is None:
        return None
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def db_available():
    """Check if database is configured and available"""
    return engine is not None
