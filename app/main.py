"""
Interactive Bible Reader - FastAPI Application
Supports multiple books of the Bible with Wikipedia place links.
Works without database for local testing (falls back to bible-api.com on frontend).
"""
from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pathlib import Path
from typing import Optional

from app.database import get_db, init_db, db_available, Book, Chapter, Verse, Place
from app.config import SEED_DATABASE

app = FastAPI(title="Interactive Bible Reader")

BASE_DIR = Path(__file__).resolve().parent.parent


@app.on_event("startup")
async def startup():
    """Initialize database on startup if available"""
    if db_available():
        init_db()
        print("Database initialized")

        if SEED_DATABASE:
            from app.database import SessionLocal
            from app.seeder import seed_all
            db = SessionLocal()
            try:
                await seed_all(db)
            finally:
                db.close()
    else:
        print("No database configured - running in frontend-only mode")
        print("The frontend will fetch data directly from bible-api.com")


# Mount static files
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


# API Routes
@app.get("/api/health")
def health_check():
    """Health check endpoint for Railway"""
    return {
        "status": "healthy",
        "app": "bible-reader",
        "database": "connected" if db_available() else "not configured"
    }


@app.get("/api/books")
def list_books(db: Optional[Session] = Depends(get_db)):
    """List all available books"""
    if db is None:
        raise HTTPException(status_code=503, detail="Database not configured")

    books = db.query(Book).order_by(Book.book_order).all()
    return [
        {
            "name": b.name,
            "abbreviation": b.abbreviation,
            "testament": b.testament,
            "chapters": b.chapter_count
        }
        for b in books
    ]


@app.get("/api/books/{book_name}/chapters")
def list_chapters(book_name: str, db: Optional[Session] = Depends(get_db)):
    """List all chapters for a book"""
    if db is None:
        raise HTTPException(status_code=503, detail="Database not configured")

    book = db.query(Book).filter(Book.name.ilike(book_name)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    chapters = db.query(Chapter).filter(
        Chapter.book_id == book.id
    ).order_by(Chapter.chapter_number).all()

    return {
        "book": book.name,
        "chapters": [
            {"chapter": c.chapter_number, "verse_count": c.verse_count}
            for c in chapters
        ]
    }


@app.get("/api/books/{book_name}/chapters/{chapter_num}")
def get_chapter(book_name: str, chapter_num: int, db: Optional[Session] = Depends(get_db)):
    """Get a specific chapter with all verses"""
    if db is None:
        raise HTTPException(status_code=503, detail="Database not configured")

    book = db.query(Book).filter(Book.name.ilike(book_name)).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    chapter = db.query(Chapter).filter(
        Chapter.book_id == book.id,
        Chapter.chapter_number == chapter_num
    ).first()

    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")

    verses = db.query(Verse).filter(
        Verse.chapter_id == chapter.id
    ).order_by(Verse.verse_number).all()

    return {
        "book": book.name,
        "chapter": chapter.chapter_number,
        "verse_count": chapter.verse_count,
        "verses": [
            {"verse": v.verse_number, "text": v.text}
            for v in verses
        ]
    }


# Legacy routes for backward compatibility (Luke-specific)
@app.get("/api/chapters")
def list_luke_chapters(db: Optional[Session] = Depends(get_db)):
    """List Luke chapters (legacy route)"""
    if db is None:
        raise HTTPException(status_code=503, detail="Database not configured - frontend uses bible-api.com fallback")
    return list_chapters("Luke", db)


@app.get("/api/chapters/{chapter_num}")
def get_luke_chapter(chapter_num: int, db: Optional[Session] = Depends(get_db)):
    """Get Luke chapter (legacy route)"""
    if db is None:
        raise HTTPException(status_code=503, detail="Database not configured - frontend uses bible-api.com fallback")
    return get_chapter("Luke", chapter_num, db)


@app.get("/api/places")
def list_places(db: Optional[Session] = Depends(get_db)):
    """List all biblical places with Wikipedia links"""
    if db is None:
        raise HTTPException(status_code=503, detail="Database not configured - frontend uses fallback places")

    places = db.query(Place).filter(Place.is_variant == 0).order_by(Place.name).all()
    variants = db.query(Place).filter(Place.is_variant == 1).all()

    return {
        "places": {p.name: p.wikipedia_url for p in places},
        "variants": {v.name: v.canonical_name for v in variants}
    }


@app.get("/api/search")
def search_verses(q: str, limit: int = 50, db: Optional[Session] = Depends(get_db)):
    """Search for verses containing the query term"""
    if db is None:
        raise HTTPException(status_code=503, detail="Database not configured - search requires database")

    if not q or len(q) < 2:
        raise HTTPException(status_code=400, detail="Search query must be at least 2 characters")

    # Search verses containing the query (case-insensitive)
    results = db.query(Verse, Chapter, Book).join(
        Chapter, Verse.chapter_id == Chapter.id
    ).join(
        Book, Chapter.book_id == Book.id
    ).filter(
        Verse.text.ilike(f"%{q}%")
    ).order_by(
        Book.book_order, Chapter.chapter_number, Verse.verse_number
    ).limit(limit).all()

    return {
        "query": q,
        "count": len(results),
        "results": [
            {
                "book": book.name,
                "chapter": chapter.chapter_number,
                "verse": verse.verse_number,
                "text": verse.text
            }
            for verse, chapter, book in results
        ]
    }


@app.get("/api/refresh-places")
def refresh_places(db: Optional[Session] = Depends(get_db)):
    """Refresh biblical places (delete and reseed)"""
    if db is None:
        raise HTTPException(status_code=503, detail="Database not configured")

    from app.seeder import seed_places
    # Delete existing places
    db.query(Place).delete()
    db.commit()
    # Reseed
    seed_places(db)
    return {"status": "success", "message": "Places refreshed"}


@app.get("/api/seed")
async def trigger_seed(db: Optional[Session] = Depends(get_db)):
    """Manually trigger database seeding"""
    if db is None:
        raise HTTPException(status_code=503, detail="Database not configured")

    from app.seeder import seed_all
    try:
        await seed_all(db)
        return {"status": "success", "message": "Database seeded"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/seed/{book_name}")
async def seed_book(book_name: str, db: Optional[Session] = Depends(get_db)):
    """Seed a specific book"""
    if db is None:
        raise HTTPException(status_code=503, detail="Database not configured")

    from app.seeder import seed_book as do_seed_book
    try:
        await do_seed_book(db, book_name)
        return {"status": "success", "message": f"{book_name} seeded"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Serve the frontend
@app.get("/")
def serve_frontend():
    """Serve the main HTML page"""
    return FileResponse(BASE_DIR / "static" / "index.html")
