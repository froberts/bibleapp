"""Script to seed all Old Testament books"""
import httpx
import time

OT_BOOKS = [
    "Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy",
    "Joshua", "Judges", "Ruth", "1 Samuel", "2 Samuel",
    "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles",
    "Ezra", "Nehemiah", "Esther", "Job", "Psalms", "Proverbs",
    "Ecclesiastes", "Song of Solomon", "Isaiah", "Jeremiah",
    "Lamentations", "Ezekiel", "Daniel", "Hosea", "Joel", "Amos",
    "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah",
    "Haggai", "Zechariah", "Malachi"
]

def main():
    total = len(OT_BOOKS)
    for i, book in enumerate(OT_BOOKS, 1):
        print(f"[{i}/{total}] Seeding {book}...")
        try:
            encoded = book.replace(" ", "%20")
            resp = httpx.get(f"http://127.0.0.1:8000/api/seed/{encoded}", timeout=600)
            if resp.status_code == 200:
                print(f"  Done: {book}")
            else:
                print(f"  Failed: {book} - {resp.text}")
        except Exception as e:
            print(f"  Error: {book} - {e}")
        time.sleep(1)
    print("Old Testament seeding complete!")

if __name__ == "__main__":
    main()
