"""
Seed the database with Bible chapters from bible-api.com
and biblical place names with Wikipedia links.
Designed to support all books of the Bible.
"""
import asyncio
import httpx
from sqlalchemy.orm import Session
from app.database import Book, Chapter, Verse, Place

# Delay between API calls to avoid rate limiting (in seconds)
API_DELAY = 1.5

BIBLE_API_BASE = "https://bible-api.com/"

# All 27 New Testament books
BIBLE_BOOKS = {
    "Matthew": {"abbreviation": "MAT", "testament": "New", "book_order": 40, "chapters": 28},
    "Mark": {"abbreviation": "MRK", "testament": "New", "book_order": 41, "chapters": 16},
    "Luke": {"abbreviation": "LUK", "testament": "New", "book_order": 42, "chapters": 24},
    "John": {"abbreviation": "JHN", "testament": "New", "book_order": 43, "chapters": 21},
    "Acts": {"abbreviation": "ACT", "testament": "New", "book_order": 44, "chapters": 28},
    "Romans": {"abbreviation": "ROM", "testament": "New", "book_order": 45, "chapters": 16},
    "1 Corinthians": {"abbreviation": "1CO", "testament": "New", "book_order": 46, "chapters": 16},
    "2 Corinthians": {"abbreviation": "2CO", "testament": "New", "book_order": 47, "chapters": 13},
    "Galatians": {"abbreviation": "GAL", "testament": "New", "book_order": 48, "chapters": 6},
    "Ephesians": {"abbreviation": "EPH", "testament": "New", "book_order": 49, "chapters": 6},
    "Philippians": {"abbreviation": "PHP", "testament": "New", "book_order": 50, "chapters": 4},
    "Colossians": {"abbreviation": "COL", "testament": "New", "book_order": 51, "chapters": 4},
    "1 Thessalonians": {"abbreviation": "1TH", "testament": "New", "book_order": 52, "chapters": 5},
    "2 Thessalonians": {"abbreviation": "2TH", "testament": "New", "book_order": 53, "chapters": 3},
    "1 Timothy": {"abbreviation": "1TI", "testament": "New", "book_order": 54, "chapters": 6},
    "2 Timothy": {"abbreviation": "2TI", "testament": "New", "book_order": 55, "chapters": 4},
    "Titus": {"abbreviation": "TIT", "testament": "New", "book_order": 56, "chapters": 3},
    "Philemon": {"abbreviation": "PHM", "testament": "New", "book_order": 57, "chapters": 1},
    "Hebrews": {"abbreviation": "HEB", "testament": "New", "book_order": 58, "chapters": 13},
    "James": {"abbreviation": "JAS", "testament": "New", "book_order": 59, "chapters": 5},
    "1 Peter": {"abbreviation": "1PE", "testament": "New", "book_order": 60, "chapters": 5},
    "2 Peter": {"abbreviation": "2PE", "testament": "New", "book_order": 61, "chapters": 3},
    "1 John": {"abbreviation": "1JN", "testament": "New", "book_order": 62, "chapters": 5},
    "2 John": {"abbreviation": "2JN", "testament": "New", "book_order": 63, "chapters": 1},
    "3 John": {"abbreviation": "3JN", "testament": "New", "book_order": 64, "chapters": 1},
    "Jude": {"abbreviation": "JUD", "testament": "New", "book_order": 65, "chapters": 1},
    "Revelation": {"abbreviation": "REV", "testament": "New", "book_order": 66, "chapters": 22},
}

# Biblical places appearing in Luke with Wikipedia URLs
# Source: https://en.wikipedia.org/wiki/List_of_biblical_places
BIBLICAL_PLACES = {
    # Major regions
    "Israel": "https://en.wikipedia.org/wiki/Land_of_Israel",
    "Judea": "https://en.wikipedia.org/wiki/Judea_(Roman_province)",
    "Judaea": "https://en.wikipedia.org/wiki/Judea_(Roman_province)",
    "Galilee": "https://en.wikipedia.org/wiki/Galilee",
    "Samaria": "https://en.wikipedia.org/wiki/Samaria",
    "Syria": "https://en.wikipedia.org/wiki/Syria_(Roman_province)",
    "Decapolis": "https://en.wikipedia.org/wiki/Decapolis",
    "Perea": "https://en.wikipedia.org/wiki/Perea",
    "Iturea": "https://en.wikipedia.org/wiki/Iturea",
    "Ituraea": "https://en.wikipedia.org/wiki/Iturea",
    "Trachonitis": "https://en.wikipedia.org/wiki/Trachonitis",
    "Abilene": "https://en.wikipedia.org/wiki/Abilene_(ancient_city)",
    "Egypt": "https://en.wikipedia.org/wiki/Ancient_Egypt",

    # Cities and towns
    "Jerusalem": "https://en.wikipedia.org/wiki/Jerusalem",
    "Bethlehem": "https://en.wikipedia.org/wiki/Bethlehem",
    "Nazareth": "https://en.wikipedia.org/wiki/Nazareth",
    "Capernaum": "https://en.wikipedia.org/wiki/Capernaum",
    "Bethsaida": "https://en.wikipedia.org/wiki/Bethsaida",
    "Chorazin": "https://en.wikipedia.org/wiki/Chorazin",
    "Nain": "https://en.wikipedia.org/wiki/Nain_(biblical_village)",
    "Emmaus": "https://en.wikipedia.org/wiki/Emmaus",
    "Bethany": "https://en.wikipedia.org/wiki/Bethany_(biblical_village)",
    "Bethphage": "https://en.wikipedia.org/wiki/Bethphage",
    "Jericho": "https://en.wikipedia.org/wiki/Jericho",
    "Tyre": "https://en.wikipedia.org/wiki/Tyre,_Lebanon",
    "Sidon": "https://en.wikipedia.org/wiki/Sidon",
    "Zarephath": "https://en.wikipedia.org/wiki/Zarephath",
    "Sarepta": "https://en.wikipedia.org/wiki/Zarephath",
    "Sodom": "https://en.wikipedia.org/wiki/Sodom_and_Gomorrah",
    "Gomorrah": "https://en.wikipedia.org/wiki/Sodom_and_Gomorrah",
    "Nineveh": "https://en.wikipedia.org/wiki/Nineveh",
    "Gennesaret": "https://en.wikipedia.org/wiki/Gennesaret",
    "Gadara": "https://en.wikipedia.org/wiki/Gadara",
    "Gerasa": "https://en.wikipedia.org/wiki/Jerash",

    # Bodies of water
    "Jordan": "https://en.wikipedia.org/wiki/Jordan_River",

    # Mountains and landmarks
    "Mount of Olives": "https://en.wikipedia.org/wiki/Mount_of_Olives",
    "Olivet": "https://en.wikipedia.org/wiki/Mount_of_Olives",

    # Other places referenced
    "Sheba": "https://en.wikipedia.org/wiki/Sheba",
    "Arimathea": "https://en.wikipedia.org/wiki/Arimathea",
    "Cyrene": "https://en.wikipedia.org/wiki/Cyrene,_Libya",
    "Babylon": "https://en.wikipedia.org/wiki/Babylon",
    "Ur": "https://en.wikipedia.org/wiki/Ur",
    "Haran": "https://en.wikipedia.org/wiki/Harran",
    "Canaan": "https://en.wikipedia.org/wiki/Canaan",
    "Rome": "https://en.wikipedia.org/wiki/Rome",

    # Additional places from Luke
    "Gerasenes": "https://en.wikipedia.org/wiki/Gadara",
    "Gadarenes": "https://en.wikipedia.org/wiki/Gadara",
    "Cana": "https://en.wikipedia.org/wiki/Cana",
    "Gethsemane": "https://en.wikipedia.org/wiki/Gethsemane",
    "Golgotha": "https://en.wikipedia.org/wiki/Calvary",
    "Calvary": "https://en.wikipedia.org/wiki/Calvary",
}

# Variant spellings that map to canonical places
PLACE_VARIANTS = {
    "Judean": "Judea",
    "Galilean": "Galilee",
    "Samaritan": "Samaria",
    "Samaritans": "Samaria",
    "Nazarene": "Nazareth",
    "Cyrenian": "Cyrene",
}


async def fetch_chapter(book_name: str, chapter_num: int, retries: int = 5) -> dict:
    """Fetch a chapter from bible-api.com with retry logic"""
    # Convert book name to API format (e.g., "1 Corinthians" -> "1corinthians")
    api_name = book_name.lower().replace(" ", "")
    url = f"{BIBLE_API_BASE}{api_name}+{chapter_num}"

    async with httpx.AsyncClient() as client:
        for attempt in range(retries):
            try:
                response = await client.get(url, timeout=30.0)
                if response.status_code == 429:
                    # Rate limited - wait longer with each retry
                    wait_time = (attempt + 1) * 5
                    print(f"    Rate limited, waiting {wait_time}s...")
                    await asyncio.sleep(wait_time)
                    continue
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as e:
                if attempt < retries - 1:
                    wait_time = (attempt + 1) * 3
                    print(f"    Error, retrying in {wait_time}s...")
                    await asyncio.sleep(wait_time)
                    continue
                raise
    raise Exception(f"Failed to fetch {book_name} {chapter_num} after {retries} attempts")


def seed_places(db: Session):
    """Seed biblical places into database"""
    # Check if already seeded
    existing = db.query(Place).first()
    if existing:
        print("Places already seeded, skipping...")
        return

    print("Seeding biblical places...")

    # Add main places
    for name, url in BIBLICAL_PLACES.items():
        place = Place(name=name, wikipedia_url=url, is_variant=0)
        db.add(place)

    # Add variant spellings
    for variant, canonical in PLACE_VARIANTS.items():
        if canonical in BIBLICAL_PLACES:
            place = Place(
                name=variant,
                wikipedia_url=BIBLICAL_PLACES[canonical],
                is_variant=1,
                canonical_name=canonical
            )
            db.add(place)

    db.commit()
    print(f"Seeded {len(BIBLICAL_PLACES) + len(PLACE_VARIANTS)} places")


async def seed_book(db: Session, book_name: str):
    """Seed a single book from bible-api.com"""
    if book_name not in BIBLE_BOOKS:
        print(f"Book '{book_name}' not configured, skipping...")
        return

    book_info = BIBLE_BOOKS[book_name]

    # Check if book already exists
    existing_book = db.query(Book).filter(Book.name == book_name).first()
    if existing_book:
        print(f"{book_name} already seeded, skipping...")
        return

    print(f"Seeding {book_name} from bible-api.com...")

    # Create book record
    book = Book(
        name=book_name,
        abbreviation=book_info["abbreviation"],
        testament=book_info["testament"],
        book_order=book_info["book_order"],
        chapter_count=book_info["chapters"]
    )
    db.add(book)
    db.flush()

    # Seed each chapter
    for chapter_num in range(1, book_info["chapters"] + 1):
        print(f"  Fetching {book_name} chapter {chapter_num}...")
        data = await fetch_chapter(book_name, chapter_num)
        await asyncio.sleep(API_DELAY)  # Rate limit protection

        chapter = Chapter(
            book_id=book.id,
            chapter_number=chapter_num,
            verse_count=len(data["verses"])
        )
        db.add(chapter)
        db.flush()

        for verse_data in data["verses"]:
            verse = Verse(
                chapter_id=chapter.id,
                verse_number=verse_data["verse"],
                text=verse_data["text"]
            )
            db.add(verse)

    db.commit()
    print(f"Seeded {book_name} ({book_info['chapters']} chapters)")


async def seed_all(db: Session, books: list = None):
    """Run all seeders. If books is None, seed all configured books."""
    seed_places(db)

    if books is None:
        books = list(BIBLE_BOOKS.keys())

    for book_name in books:
        await seed_book(db, book_name)

    print("Database seeding complete!")
