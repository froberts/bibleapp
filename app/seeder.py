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

# All 66 books of the Bible
BIBLE_BOOKS = {
    # Old Testament (39 books)
    "Genesis": {"abbreviation": "GEN", "testament": "Old", "book_order": 1, "chapters": 50},
    "Exodus": {"abbreviation": "EXO", "testament": "Old", "book_order": 2, "chapters": 40},
    "Leviticus": {"abbreviation": "LEV", "testament": "Old", "book_order": 3, "chapters": 27},
    "Numbers": {"abbreviation": "NUM", "testament": "Old", "book_order": 4, "chapters": 36},
    "Deuteronomy": {"abbreviation": "DEU", "testament": "Old", "book_order": 5, "chapters": 34},
    "Joshua": {"abbreviation": "JOS", "testament": "Old", "book_order": 6, "chapters": 24},
    "Judges": {"abbreviation": "JDG", "testament": "Old", "book_order": 7, "chapters": 21},
    "Ruth": {"abbreviation": "RUT", "testament": "Old", "book_order": 8, "chapters": 4},
    "1 Samuel": {"abbreviation": "1SA", "testament": "Old", "book_order": 9, "chapters": 31},
    "2 Samuel": {"abbreviation": "2SA", "testament": "Old", "book_order": 10, "chapters": 24},
    "1 Kings": {"abbreviation": "1KI", "testament": "Old", "book_order": 11, "chapters": 22},
    "2 Kings": {"abbreviation": "2KI", "testament": "Old", "book_order": 12, "chapters": 25},
    "1 Chronicles": {"abbreviation": "1CH", "testament": "Old", "book_order": 13, "chapters": 29},
    "2 Chronicles": {"abbreviation": "2CH", "testament": "Old", "book_order": 14, "chapters": 36},
    "Ezra": {"abbreviation": "EZR", "testament": "Old", "book_order": 15, "chapters": 10},
    "Nehemiah": {"abbreviation": "NEH", "testament": "Old", "book_order": 16, "chapters": 13},
    "Esther": {"abbreviation": "EST", "testament": "Old", "book_order": 17, "chapters": 10},
    "Job": {"abbreviation": "JOB", "testament": "Old", "book_order": 18, "chapters": 42},
    "Psalms": {"abbreviation": "PSA", "testament": "Old", "book_order": 19, "chapters": 150},
    "Proverbs": {"abbreviation": "PRO", "testament": "Old", "book_order": 20, "chapters": 31},
    "Ecclesiastes": {"abbreviation": "ECC", "testament": "Old", "book_order": 21, "chapters": 12},
    "Song of Solomon": {"abbreviation": "SNG", "testament": "Old", "book_order": 22, "chapters": 8},
    "Isaiah": {"abbreviation": "ISA", "testament": "Old", "book_order": 23, "chapters": 66},
    "Jeremiah": {"abbreviation": "JER", "testament": "Old", "book_order": 24, "chapters": 52},
    "Lamentations": {"abbreviation": "LAM", "testament": "Old", "book_order": 25, "chapters": 5},
    "Ezekiel": {"abbreviation": "EZK", "testament": "Old", "book_order": 26, "chapters": 48},
    "Daniel": {"abbreviation": "DAN", "testament": "Old", "book_order": 27, "chapters": 12},
    "Hosea": {"abbreviation": "HOS", "testament": "Old", "book_order": 28, "chapters": 14},
    "Joel": {"abbreviation": "JOL", "testament": "Old", "book_order": 29, "chapters": 3},
    "Amos": {"abbreviation": "AMO", "testament": "Old", "book_order": 30, "chapters": 9},
    "Obadiah": {"abbreviation": "OBA", "testament": "Old", "book_order": 31, "chapters": 1},
    "Jonah": {"abbreviation": "JON", "testament": "Old", "book_order": 32, "chapters": 4},
    "Micah": {"abbreviation": "MIC", "testament": "Old", "book_order": 33, "chapters": 7},
    "Nahum": {"abbreviation": "NAM", "testament": "Old", "book_order": 34, "chapters": 3},
    "Habakkuk": {"abbreviation": "HAB", "testament": "Old", "book_order": 35, "chapters": 3},
    "Zephaniah": {"abbreviation": "ZEP", "testament": "Old", "book_order": 36, "chapters": 3},
    "Haggai": {"abbreviation": "HAG", "testament": "Old", "book_order": 37, "chapters": 2},
    "Zechariah": {"abbreviation": "ZEC", "testament": "Old", "book_order": 38, "chapters": 14},
    "Malachi": {"abbreviation": "MAL", "testament": "Old", "book_order": 39, "chapters": 4},
    # New Testament (27 books)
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

# Biblical places appearing in the Bible with Wikipedia URLs
# Source: https://en.wikipedia.org/wiki/List_of_biblical_places
BIBLICAL_PLACES = {
    # Old Testament regions & nations
    "Eden": "https://en.wikipedia.org/wiki/Garden_of_Eden",
    "Mesopotamia": "https://en.wikipedia.org/wiki/Mesopotamia",
    "Assyria": "https://en.wikipedia.org/wiki/Assyria",
    "Persia": "https://en.wikipedia.org/wiki/Persia",
    "Philistia": "https://en.wikipedia.org/wiki/Philistia",
    "Moab": "https://en.wikipedia.org/wiki/Moab",
    "Edom": "https://en.wikipedia.org/wiki/Edom",
    "Ammon": "https://en.wikipedia.org/wiki/Ammon",
    "Midian": "https://en.wikipedia.org/wiki/Midian",
    "Gilead": "https://en.wikipedia.org/wiki/Gilead",
    "Bashan": "https://en.wikipedia.org/wiki/Bashan",
    "Lebanon": "https://en.wikipedia.org/wiki/Lebanon",

    # Old Testament cities
    "Shechem": "https://en.wikipedia.org/wiki/Shechem",
    "Hebron": "https://en.wikipedia.org/wiki/Hebron",
    "Beersheba": "https://en.wikipedia.org/wiki/Beersheba",
    "Bethel": "https://en.wikipedia.org/wiki/Bethel",
    "Shiloh": "https://en.wikipedia.org/wiki/Shiloh_(biblical_city)",
    "Gilgal": "https://en.wikipedia.org/wiki/Gilgal",
    "Ai": "https://en.wikipedia.org/wiki/Ai_(Bible)",
    "Hazor": "https://en.wikipedia.org/wiki/Hazor",
    "Megiddo": "https://en.wikipedia.org/wiki/Megiddo",
    "Dan": "https://en.wikipedia.org/wiki/Tel_Dan",
    "Gaza": "https://en.wikipedia.org/wiki/Gaza_City",
    "Ashdod": "https://en.wikipedia.org/wiki/Ashdod",
    "Ashkelon": "https://en.wikipedia.org/wiki/Ashkelon",
    "Ekron": "https://en.wikipedia.org/wiki/Ekron",
    "Gath": "https://en.wikipedia.org/wiki/Gath_(city)",
    "Susa": "https://en.wikipedia.org/wiki/Susa",
    "Persepolis": "https://en.wikipedia.org/wiki/Persepolis",

    # Mountains
    "Horeb": "https://en.wikipedia.org/wiki/Mount_Sinai",
    "Ararat": "https://en.wikipedia.org/wiki/Mount_Ararat",
    "Carmel": "https://en.wikipedia.org/wiki/Mount_Carmel",
    "Hermon": "https://en.wikipedia.org/wiki/Mount_Hermon",
    "Nebo": "https://en.wikipedia.org/wiki/Mount_Nebo",
    "Tabor": "https://en.wikipedia.org/wiki/Mount_Tabor",
    "Moriah": "https://en.wikipedia.org/wiki/Mount_Moriah",
    "Ebal": "https://en.wikipedia.org/wiki/Mount_Ebal",
    "Gerizim": "https://en.wikipedia.org/wiki/Mount_Gerizim",

    # Rivers & bodies of water
    "Euphrates": "https://en.wikipedia.org/wiki/Euphrates",
    "Tigris": "https://en.wikipedia.org/wiki/Tigris",
    "Nile": "https://en.wikipedia.org/wiki/Nile",
    "Dead Sea": "https://en.wikipedia.org/wiki/Dead_Sea",
    "Red Sea": "https://en.wikipedia.org/wiki/Red_Sea",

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
    "Asia": "https://en.wikipedia.org/wiki/Asia_(Roman_province)",
    "Macedonia": "https://en.wikipedia.org/wiki/Macedonia_(Roman_province)",
    "Achaia": "https://en.wikipedia.org/wiki/Achaea_(Roman_province)",
    "Galatia": "https://en.wikipedia.org/wiki/Galatia",
    "Cappadocia": "https://en.wikipedia.org/wiki/Cappadocia",
    "Pontus": "https://en.wikipedia.org/wiki/Pontus_(region)",
    "Bithynia": "https://en.wikipedia.org/wiki/Bithynia",
    "Pamphylia": "https://en.wikipedia.org/wiki/Pamphylia",
    "Lycia": "https://en.wikipedia.org/wiki/Lycia",
    "Cilicia": "https://en.wikipedia.org/wiki/Cilicia",
    "Arabia": "https://en.wikipedia.org/wiki/Arabia_Petraea",
    "Libya": "https://en.wikipedia.org/wiki/Libya_(ancient_region)",
    "Crete": "https://en.wikipedia.org/wiki/Crete",
    "Cyprus": "https://en.wikipedia.org/wiki/Cyprus",
    "Malta": "https://en.wikipedia.org/wiki/Malta",
    "Italy": "https://en.wikipedia.org/wiki/Italia_(Roman_province)",
    "Spain": "https://en.wikipedia.org/wiki/Hispania",

    # Cities and towns - Gospels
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
    "Cana": "https://en.wikipedia.org/wiki/Cana",
    "Sychar": "https://en.wikipedia.org/wiki/Sychar",

    # Cities - Acts & Epistles
    "Antioch": "https://en.wikipedia.org/wiki/Antioch",
    "Damascus": "https://en.wikipedia.org/wiki/Damascus",
    "Caesarea": "https://en.wikipedia.org/wiki/Caesarea_Maritima",
    "Joppa": "https://en.wikipedia.org/wiki/Jaffa",
    "Lydda": "https://en.wikipedia.org/wiki/Lod",
    "Ephesus": "https://en.wikipedia.org/wiki/Ephesus",
    "Corinth": "https://en.wikipedia.org/wiki/Ancient_Corinth",
    "Athens": "https://en.wikipedia.org/wiki/Athens",
    "Philippi": "https://en.wikipedia.org/wiki/Philippi",
    "Thessalonica": "https://en.wikipedia.org/wiki/Thessaloniki",
    "Berea": "https://en.wikipedia.org/wiki/Berea_(Bible)",
    "Troas": "https://en.wikipedia.org/wiki/Troas",
    "Miletus": "https://en.wikipedia.org/wiki/Miletus",
    "Colossae": "https://en.wikipedia.org/wiki/Colossae",
    "Laodicea": "https://en.wikipedia.org/wiki/Laodicea_on_the_Lycus",
    "Hierapolis": "https://en.wikipedia.org/wiki/Hierapolis",
    "Derbe": "https://en.wikipedia.org/wiki/Derbe",
    "Lystra": "https://en.wikipedia.org/wiki/Lystra",
    "Iconium": "https://en.wikipedia.org/wiki/Iconium",
    "Perga": "https://en.wikipedia.org/wiki/Perga",
    "Attalia": "https://en.wikipedia.org/wiki/Antalya",
    "Salamis": "https://en.wikipedia.org/wiki/Salamis,_Cyprus",
    "Paphos": "https://en.wikipedia.org/wiki/Paphos",
    "Puteoli": "https://en.wikipedia.org/wiki/Puteoli",
    "Syracuse": "https://en.wikipedia.org/wiki/Syracuse,_Sicily",
    "Rhegium": "https://en.wikipedia.org/wiki/Reggio_Calabria",
    "Tarsus": "https://en.wikipedia.org/wiki/Tarsus,_Mersin",
    "Ptolemais": "https://en.wikipedia.org/wiki/Acre,_Israel",

    # Seven Churches of Revelation
    "Smyrna": "https://en.wikipedia.org/wiki/Smyrna",
    "Pergamum": "https://en.wikipedia.org/wiki/Pergamon",
    "Pergamos": "https://en.wikipedia.org/wiki/Pergamon",
    "Thyatira": "https://en.wikipedia.org/wiki/Thyatira",
    "Sardis": "https://en.wikipedia.org/wiki/Sardis",
    "Philadelphia": "https://en.wikipedia.org/wiki/Ala%C5%9Fehir",
    "Patmos": "https://en.wikipedia.org/wiki/Patmos",

    # Old Testament places referenced
    "Sodom": "https://en.wikipedia.org/wiki/Sodom_and_Gomorrah",
    "Gomorrah": "https://en.wikipedia.org/wiki/Sodom_and_Gomorrah",
    "Nineveh": "https://en.wikipedia.org/wiki/Nineveh",
    "Babylon": "https://en.wikipedia.org/wiki/Babylon",
    "Ur": "https://en.wikipedia.org/wiki/Ur",
    "Haran": "https://en.wikipedia.org/wiki/Harran",
    "Canaan": "https://en.wikipedia.org/wiki/Canaan",
    "Sheba": "https://en.wikipedia.org/wiki/Sheba",
    "Sinai": "https://en.wikipedia.org/wiki/Mount_Sinai",
    "Zion": "https://en.wikipedia.org/wiki/Zion",

    # Bodies of water
    "Jordan": "https://en.wikipedia.org/wiki/Jordan_River",
    "Gennesaret": "https://en.wikipedia.org/wiki/Sea_of_Galilee",
    "Galilee": "https://en.wikipedia.org/wiki/Sea_of_Galilee",
    "Tiberias": "https://en.wikipedia.org/wiki/Sea_of_Galilee",
    "Adriatic": "https://en.wikipedia.org/wiki/Adriatic_Sea",

    # Mountains and landmarks
    "Mount of Olives": "https://en.wikipedia.org/wiki/Mount_of_Olives",
    "Olivet": "https://en.wikipedia.org/wiki/Mount_of_Olives",
    "Gethsemane": "https://en.wikipedia.org/wiki/Gethsemane",
    "Golgotha": "https://en.wikipedia.org/wiki/Calvary",
    "Calvary": "https://en.wikipedia.org/wiki/Calvary",
    "Areopagus": "https://en.wikipedia.org/wiki/Areopagus",
    "Armageddon": "https://en.wikipedia.org/wiki/Armageddon",

    # Other places
    "Rome": "https://en.wikipedia.org/wiki/Rome",
    "Arimathea": "https://en.wikipedia.org/wiki/Arimathea",
    "Cyrene": "https://en.wikipedia.org/wiki/Cyrene,_Libya",
    "Gadara": "https://en.wikipedia.org/wiki/Gadara",
    "Gerasa": "https://en.wikipedia.org/wiki/Jerash",
    "Gerasenes": "https://en.wikipedia.org/wiki/Gadara",
    "Gadarenes": "https://en.wikipedia.org/wiki/Gadara",
}

# Variant spellings that map to canonical places
PLACE_VARIANTS = {
    "Judean": "Judea",
    "Galilean": "Galilee",
    "Galileans": "Galilee",
    "Samaritan": "Samaria",
    "Samaritans": "Samaria",
    "Nazarene": "Nazareth",
    "Cyrenian": "Cyrene",
    "Ephesian": "Ephesus",
    "Ephesians": "Ephesus",
    "Corinthian": "Corinth",
    "Corinthians": "Corinth",
    "Macedonian": "Macedonia",
    "Thessalonians": "Thessalonica",
    "Philippian": "Philippi",
    "Colossian": "Colossae",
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
