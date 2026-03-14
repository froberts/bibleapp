"""Script to seed all remaining NT books"""
import httpx
import time

BOOKS = [
    "Acts", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians",
    "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians",
    "1 Timothy", "2 Timothy", "Titus", "Philemon", "Hebrews", "James",
    "1 Peter", "2 Peter", "1 John", "2 John", "3 John", "Jude", "Revelation"
]

def main():
    for book in BOOKS:
        print(f"Seeding {book}...")
        try:
            encoded = book.replace(" ", "%20")
            resp = httpx.get(f"http://127.0.0.1:8000/api/seed/{encoded}", timeout=600)
            if resp.status_code == 200:
                print(f"  Done: {book}")
            else:
                print(f"  Failed: {book} - {resp.text}")
        except Exception as e:
            print(f"  Error: {book} - {e}")
        time.sleep(1)  # Small pause between books
    print("All books seeded!")

if __name__ == "__main__":
    main()
