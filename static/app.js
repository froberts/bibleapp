// New Testament Interactive Reader
// Fetches data from our FastAPI backend

const API_BASE = '/api';

// All 66 books of the Bible with chapter counts
const BOOKS = [
    // Old Testament
    { name: "Genesis", chapters: 50 },
    { name: "Exodus", chapters: 40 },
    { name: "Leviticus", chapters: 27 },
    { name: "Numbers", chapters: 36 },
    { name: "Deuteronomy", chapters: 34 },
    { name: "Joshua", chapters: 24 },
    { name: "Judges", chapters: 21 },
    { name: "Ruth", chapters: 4 },
    { name: "1 Samuel", chapters: 31 },
    { name: "2 Samuel", chapters: 24 },
    { name: "1 Kings", chapters: 22 },
    { name: "2 Kings", chapters: 25 },
    { name: "1 Chronicles", chapters: 29 },
    { name: "2 Chronicles", chapters: 36 },
    { name: "Ezra", chapters: 10 },
    { name: "Nehemiah", chapters: 13 },
    { name: "Esther", chapters: 10 },
    { name: "Job", chapters: 42 },
    { name: "Psalms", chapters: 150 },
    { name: "Proverbs", chapters: 31 },
    { name: "Ecclesiastes", chapters: 12 },
    { name: "Song of Solomon", chapters: 8 },
    { name: "Isaiah", chapters: 66 },
    { name: "Jeremiah", chapters: 52 },
    { name: "Lamentations", chapters: 5 },
    { name: "Ezekiel", chapters: 48 },
    { name: "Daniel", chapters: 12 },
    { name: "Hosea", chapters: 14 },
    { name: "Joel", chapters: 3 },
    { name: "Amos", chapters: 9 },
    { name: "Obadiah", chapters: 1 },
    { name: "Jonah", chapters: 4 },
    { name: "Micah", chapters: 7 },
    { name: "Nahum", chapters: 3 },
    { name: "Habakkuk", chapters: 3 },
    { name: "Zephaniah", chapters: 3 },
    { name: "Haggai", chapters: 2 },
    { name: "Zechariah", chapters: 14 },
    { name: "Malachi", chapters: 4 },
    // New Testament
    { name: "Matthew", chapters: 28 },
    { name: "Mark", chapters: 16 },
    { name: "Luke", chapters: 24 },
    { name: "John", chapters: 21 },
    { name: "Acts", chapters: 28 },
    { name: "Romans", chapters: 16 },
    { name: "1 Corinthians", chapters: 16 },
    { name: "2 Corinthians", chapters: 13 },
    { name: "Galatians", chapters: 6 },
    { name: "Ephesians", chapters: 6 },
    { name: "Philippians", chapters: 4 },
    { name: "Colossians", chapters: 4 },
    { name: "1 Thessalonians", chapters: 5 },
    { name: "2 Thessalonians", chapters: 3 },
    { name: "1 Timothy", chapters: 6 },
    { name: "2 Timothy", chapters: 4 },
    { name: "Titus", chapters: 3 },
    { name: "Philemon", chapters: 1 },
    { name: "Hebrews", chapters: 13 },
    { name: "James", chapters: 5 },
    { name: "1 Peter", chapters: 5 },
    { name: "2 Peter", chapters: 3 },
    { name: "1 John", chapters: 5 },
    { name: "2 John", chapters: 1 },
    { name: "3 John", chapters: 1 },
    { name: "Jude", chapters: 1 },
    { name: "Revelation", chapters: 22 }
];

let currentBook = "Genesis";
let currentChapter = 1;
let biblicalPlaces = {};
let placeVariants = {};

// DOM elements
const chapterContent = document.getElementById('chapter-content');
const bookSelect = document.getElementById('book-select');
const chapterSelect = document.getElementById('chapter-select');
const prevBtn = document.getElementById('prev-btn');
const nextBtn = document.getElementById('next-btn');
const loading = document.getElementById('loading');
const themeToggle = document.getElementById('theme-toggle');

// Get current book's chapter count
function getChapterCount() {
    const book = BOOKS.find(b => b.name === currentBook);
    return book ? book.chapters : 1;
}

// Theme handling
function initTheme() {
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        document.documentElement.setAttribute('data-theme', savedTheme);
        updateThemeIcon(savedTheme);
    } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
        document.documentElement.setAttribute('data-theme', 'dark');
        updateThemeIcon('dark');
    }
}

function updateThemeIcon(theme) {
    themeToggle.textContent = theme === 'dark' ? '☀️' : '🌙';
    themeToggle.title = theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode';
}

function toggleTheme() {
    const current = document.documentElement.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    updateThemeIcon(next);
}

themeToggle.addEventListener('click', toggleTheme);

// Initialize the book selector dropdown
function initBookSelect() {
    for (const book of BOOKS) {
        const option = document.createElement('option');
        option.value = book.name;
        option.textContent = book.name;
        bookSelect.appendChild(option);
    }

    bookSelect.addEventListener('change', (e) => {
        currentBook = e.target.value;
        currentChapter = 1;
        updateChapterSelect();
        loadChapter(1);
    });
}

// Initialize the chapter selector dropdown
function initChapterSelect() {
    updateChapterSelect();
    chapterSelect.addEventListener('change', (e) => {
        loadChapter(parseInt(e.target.value));
    });
}

// Update chapter dropdown based on current book
function updateChapterSelect() {
    chapterSelect.innerHTML = '';
    const chapters = getChapterCount();
    for (let i = 1; i <= chapters; i++) {
        const option = document.createElement('option');
        option.value = i;
        option.textContent = `Chapter ${i}`;
        chapterSelect.appendChild(option);
    }
}

// Update navigation buttons state
function updateNavButtons() {
    const chapters = getChapterCount();
    prevBtn.disabled = currentChapter <= 1;
    nextBtn.disabled = currentChapter >= chapters;
    chapterSelect.value = currentChapter;
    bookSelect.value = currentBook;
}

// Escape regex special characters
function escapeRegex(string) {
    return string.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

// Add Wikipedia links to place names in text
function addPlaceLinks(text) {
    let result = text;

    // Sort places by length (longest first) to avoid partial replacements
    const sortedPlaces = Object.keys(biblicalPlaces).sort((a, b) => b.length - a.length);

    for (const place of sortedPlaces) {
        const url = biblicalPlaces[place];
        const regex = new RegExp(`\\b(${escapeRegex(place)})\\b`, 'gi');

        result = result.replace(regex, (match, p1) => {
            return `<a href="${url}" class="place-link" target="_blank" title="Learn about ${place} on Wikipedia">${p1}</a>`;
        });
    }

    // Handle variant spellings
    for (const [variant, canonical] of Object.entries(placeVariants)) {
        if (biblicalPlaces[canonical]) {
            const url = biblicalPlaces[canonical];
            const regex = new RegExp(`\\b(${escapeRegex(variant)})\\b`, 'gi');
            result = result.replace(regex, `<a href="${url}" class="place-link" target="_blank" title="Related to ${canonical} - Wikipedia">$1</a>`);
        }
    }

    return result;
}

// Fetch places from our API
async function loadPlaces() {
    try {
        const response = await fetch(`${API_BASE}/places`);
        if (response.ok) {
            const data = await response.json();
            // Check if we got actual data, otherwise use fallback
            if (data.places && Object.keys(data.places).length > 0) {
                biblicalPlaces = data.places;
                placeVariants = data.variants || {};
                console.log(`Loaded ${Object.keys(biblicalPlaces).length} places from database`);
            } else {
                console.warn('Database has no places, using fallback');
                loadFallbackPlaces();
            }
        } else {
            // API returned error (404, 503, etc.) - use fallback
            console.warn('API not available, using fallback places');
            loadFallbackPlaces();
        }
    } catch (error) {
        console.warn('Could not load places from API, using fallback');
        loadFallbackPlaces();
    }
}

// Fallback places for testing without database
// Comprehensive list of places appearing in the Bible
function loadFallbackPlaces() {
    biblicalPlaces = {
        // Old Testament regions & nations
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

        // Old Testament cities
        "Shechem": "https://en.wikipedia.org/wiki/Shechem",
        "Hebron": "https://en.wikipedia.org/wiki/Hebron",
        "Beersheba": "https://en.wikipedia.org/wiki/Beersheba",
        "Bethel": "https://en.wikipedia.org/wiki/Bethel",
        "Shiloh": "https://en.wikipedia.org/wiki/Shiloh_(biblical_city)",
        "Gilgal": "https://en.wikipedia.org/wiki/Gilgal",
        "Ai": "https://en.wikipedia.org/wiki/Ai_(Bible)",
        "Hazor": "https://en.wikipedia.org/wiki/Hazor",
        "Megiddo": "https://en.wikipedia.org/wiki/Megiddo",
        "Samaria": "https://en.wikipedia.org/wiki/Samaria",
        "Dan": "https://en.wikipedia.org/wiki/Tel_Dan",
        "Gaza": "https://en.wikipedia.org/wiki/Gaza_City",
        "Ashdod": "https://en.wikipedia.org/wiki/Ashdod",
        "Ashkelon": "https://en.wikipedia.org/wiki/Ashkelon",
        "Ekron": "https://en.wikipedia.org/wiki/Ekron",
        "Gath": "https://en.wikipedia.org/wiki/Gath_(city)",
        "Susa": "https://en.wikipedia.org/wiki/Susa",
        "Persepolis": "https://en.wikipedia.org/wiki/Persepolis",

        // Mountains
        "Sinai": "https://en.wikipedia.org/wiki/Mount_Sinai",
        "Horeb": "https://en.wikipedia.org/wiki/Mount_Sinai",
        "Ararat": "https://en.wikipedia.org/wiki/Mount_Ararat",
        "Carmel": "https://en.wikipedia.org/wiki/Mount_Carmel",
        "Hermon": "https://en.wikipedia.org/wiki/Mount_Hermon",
        "Nebo": "https://en.wikipedia.org/wiki/Mount_Nebo",
        "Tabor": "https://en.wikipedia.org/wiki/Mount_Tabor",
        "Moriah": "https://en.wikipedia.org/wiki/Mount_Moriah",
        "Ebal": "https://en.wikipedia.org/wiki/Mount_Ebal",
        "Gerizim": "https://en.wikipedia.org/wiki/Mount_Gerizim",

        // Rivers & bodies of water
        "Euphrates": "https://en.wikipedia.org/wiki/Euphrates",
        "Tigris": "https://en.wikipedia.org/wiki/Tigris",
        "Nile": "https://en.wikipedia.org/wiki/Nile",
        "Dead Sea": "https://en.wikipedia.org/wiki/Dead_Sea",
        "Red Sea": "https://en.wikipedia.org/wiki/Red_Sea",

        // Major regions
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
        "Phoenicia": "https://en.wikipedia.org/wiki/Phoenicia",
        "Crete": "https://en.wikipedia.org/wiki/Crete",
        "Cyprus": "https://en.wikipedia.org/wiki/Cyprus",
        "Malta": "https://en.wikipedia.org/wiki/Malta",
        "Italy": "https://en.wikipedia.org/wiki/Italia_(Roman_province)",
        "Spain": "https://en.wikipedia.org/wiki/Hispania",

        // Cities - Gospels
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
        "Cana": "https://en.wikipedia.org/wiki/Cana",
        "Sychar": "https://en.wikipedia.org/wiki/Sychar",
        "Tyre": "https://en.wikipedia.org/wiki/Tyre,_Lebanon",
        "Sidon": "https://en.wikipedia.org/wiki/Sidon",

        // Cities - Acts & Epistles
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
        "Tarsus": "https://en.wikipedia.org/wiki/Tarsus,_Mersin",
        "Cyrene": "https://en.wikipedia.org/wiki/Cyrene,_Libya",
        "Rome": "https://en.wikipedia.org/wiki/Rome",

        // Seven Churches of Revelation
        "Smyrna": "https://en.wikipedia.org/wiki/Smyrna",
        "Pergamum": "https://en.wikipedia.org/wiki/Pergamon",
        "Pergamos": "https://en.wikipedia.org/wiki/Pergamon",
        "Thyatira": "https://en.wikipedia.org/wiki/Thyatira",
        "Sardis": "https://en.wikipedia.org/wiki/Sardis",
        "Philadelphia": "https://en.wikipedia.org/wiki/Ala%C5%9Fehir",
        "Patmos": "https://en.wikipedia.org/wiki/Patmos",

        // Old Testament places referenced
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

        // Bodies of water & geography
        "Jordan": "https://en.wikipedia.org/wiki/Jordan_River",
        "Gennesaret": "https://en.wikipedia.org/wiki/Sea_of_Galilee",
        "Sea of Galilee": "https://en.wikipedia.org/wiki/Sea_of_Galilee",
        "Tiberias": "https://en.wikipedia.org/wiki/Sea_of_Galilee",

        // Mountains and landmarks
        "Mount of Olives": "https://en.wikipedia.org/wiki/Mount_of_Olives",
        "Olivet": "https://en.wikipedia.org/wiki/Mount_of_Olives",
        "Gethsemane": "https://en.wikipedia.org/wiki/Gethsemane",
        "Golgotha": "https://en.wikipedia.org/wiki/Calvary",
        "Calvary": "https://en.wikipedia.org/wiki/Calvary",
        "Areopagus": "https://en.wikipedia.org/wiki/Areopagus",
        "Armageddon": "https://en.wikipedia.org/wiki/Armageddon",
        "Temple": "https://en.wikipedia.org/wiki/Second_Temple",

        // Other places
        "Arimathea": "https://en.wikipedia.org/wiki/Arimathea",
        "Gadara": "https://en.wikipedia.org/wiki/Gadara",
        "Gerasa": "https://en.wikipedia.org/wiki/Jerash",
        "Gerasenes": "https://en.wikipedia.org/wiki/Gadara",
        "Gadarenes": "https://en.wikipedia.org/wiki/Gadara",
        "Zarephath": "https://en.wikipedia.org/wiki/Zarephath"
    };

    placeVariants = {
        "Galilean": "Galilee",
        "Galileans": "Galilee",
        "Samaritan": "Samaria",
        "Samaritans": "Samaria",
        "Judean": "Judea",
        "Nazarene": "Nazareth",
        "Cyrenian": "Cyrene",
        "Ephesian": "Ephesus",
        "Ephesians": "Ephesus",
        "Corinthian": "Corinth",
        "Corinthians": "Corinth",
        "Macedonian": "Macedonia",
        "Thessalonians": "Thessalonica",
        "Philippian": "Philippi",
        "Colossian": "Colossae"
    };

    console.log(`Loaded ${Object.keys(biblicalPlaces).length} places`);
}

// Convert book name to bible-api.com format
function bookToApiName(bookName) {
    return bookName.toLowerCase().replace(/\s+/g, '');
}

// Fetch and display a chapter
async function loadChapter(chapterNum) {
    currentChapter = chapterNum;
    updateNavButtons();

    loading.style.display = 'block';
    chapterContent.innerHTML = '';

    const apiBookName = bookToApiName(currentBook);

    try {
        // Try our API first
        let data;
        const apiResponse = await fetch(`${API_BASE}/books/${currentBook}/chapters/${chapterNum}`);

        if (apiResponse.ok) {
            data = await apiResponse.json();
        } else {
            // Fallback to bible-api.com for local testing
            const fallbackResponse = await fetch(`https://bible-api.com/${apiBookName}+${chapterNum}`);
            if (!fallbackResponse.ok) {
                throw new Error('Could not load chapter');
            }
            data = await fallbackResponse.json();
        }

        displayChapter(data);
        window.location.hash = `${apiBookName}-${chapterNum}`;

    } catch (error) {
        console.error('Error fetching chapter:', error);
        chapterContent.innerHTML = `
            <div class="error">
                <h2>Error Loading Chapter</h2>
                <p>Could not load ${currentBook} chapter ${chapterNum}. Please check your connection and try again.</p>
                <button onclick="loadChapter(${chapterNum})">Retry</button>
            </div>
        `;
    } finally {
        loading.style.display = 'none';
    }
}

// Display the chapter content with place name links
function displayChapter(data) {
    const chapterNum = data.chapter || data.verses[0].chapter;
    const bookName = data.book || currentBook;
    let html = `<h2>${bookName} ${chapterNum}</h2>`;

    html += `
        <div class="legend">
            <span class="legend-item">
                <span class="legend-sample">Green text</span> = Click to learn about this place on Wikipedia
            </span>
        </div>
    `;

    const verses = data.verses;
    for (const verse of verses) {
        const verseNum = verse.verse || verse.verse_number;
        const linkedText = addPlaceLinks(verse.text);

        html += `
            <p class="verse" id="verse-${verseNum}">
                <span class="verse-number" data-verse="${verseNum}" title="Click to copy link">${verseNum}</span>
                ${linkedText}
            </p>
        `;
    }

    chapterContent.innerHTML = html;

    // Add click handlers to verse numbers for sharing
    document.querySelectorAll('.verse-number').forEach(el => {
        el.addEventListener('click', (e) => {
            e.stopPropagation();
            const verseNum = el.dataset.verse;
            const shareUrl = `${window.location.origin}${window.location.pathname}#${bookToApiName(currentBook)}-${currentChapter}-${verseNum}`;
            copyToClipboard(shareUrl, el);
        });
    });

    // Highlight and scroll to specific verse if set
    if (highlightVerse) {
        const verseEl = document.getElementById(`verse-${highlightVerse}`);
        if (verseEl) {
            verseEl.classList.add('verse-highlight');
            setTimeout(() => {
                verseEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }, 100);
            // Remove highlight after animation
            setTimeout(() => {
                verseEl.classList.remove('verse-highlight');
            }, 3000);
        }
        highlightVerse = null;
    } else {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}

// Navigation event listeners
prevBtn.addEventListener('click', () => {
    if (currentChapter > 1) {
        loadChapter(currentChapter - 1);
    }
});

nextBtn.addEventListener('click', () => {
    if (currentChapter < getChapterCount()) {
        loadChapter(currentChapter + 1);
    }
});

// Parse URL hash to get book, chapter, and optional verse
function parseHash() {
    const hash = window.location.hash.slice(1); // remove #
    if (!hash) return { book: "Genesis", chapter: 1, verse: null };

    // Try format: bookname-chapter-verse (e.g., "john-3-16")
    const verseMatch = hash.match(/^(.+)-(\d+)-(\d+)$/);
    if (verseMatch) {
        const hashBook = verseMatch[1].toLowerCase();
        const chapter = parseInt(verseMatch[2]);
        const verse = parseInt(verseMatch[3]);

        for (const book of BOOKS) {
            if (bookToApiName(book.name) === hashBook) {
                const validChapter = Math.min(Math.max(1, chapter), book.chapters);
                return { book: book.name, chapter: validChapter, verse: verse };
            }
        }
    }

    // Try format: bookname-chapter (e.g., "john-3", "1corinthians-5")
    const match = hash.match(/^(.+)-(\d+)$/);
    if (match) {
        const hashBook = match[1].toLowerCase();
        const chapter = parseInt(match[2]);

        // Find matching book
        for (const book of BOOKS) {
            if (bookToApiName(book.name) === hashBook) {
                const validChapter = Math.min(Math.max(1, chapter), book.chapters);
                return { book: book.name, chapter: validChapter, verse: null };
            }
        }
    }

    // Legacy format: chapter-N (assume Matthew)
    const legacyMatch = hash.match(/chapter-(\d+)/);
    if (legacyMatch) {
        return { book: "Matthew", chapter: parseInt(legacyMatch[1]), verse: null };
    }

    return { book: "Genesis", chapter: 1, verse: null };
}

// Handle browser back/forward
window.addEventListener('hashchange', () => {
    const { book, chapter, verse } = parseHash();
    if (book !== currentBook || chapter !== currentChapter) {
        currentBook = book;
        highlightVerse = verse;
        updateChapterSelect();
        loadChapter(chapter);
    } else if (verse) {
        // Same chapter, just highlight the verse
        const verseEl = document.getElementById(`verse-${verse}`);
        if (verseEl) {
            verseEl.classList.add('verse-highlight');
            verseEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
            setTimeout(() => verseEl.classList.remove('verse-highlight'), 3000);
        }
    }
});

// Search functionality
const searchInput = document.getElementById('search-input');
const searchBtn = document.getElementById('search-btn');
const searchResults = document.getElementById('search-results');
const searchSummary = document.getElementById('search-summary');
const searchList = document.getElementById('search-list');
const closeSearch = document.getElementById('close-search');

async function performSearch() {
    const query = searchInput.value.trim();
    if (query.length < 2) {
        alert('Please enter at least 2 characters to search');
        return;
    }

    searchSummary.textContent = 'Searching...';
    searchResults.classList.remove('hidden');
    searchList.innerHTML = '';

    try {
        const response = await fetch(`${API_BASE}/search?q=${encodeURIComponent(query)}&limit=50`);

        if (!response.ok) {
            if (response.status === 503) {
                searchSummary.textContent = 'Search requires database (not available in demo mode)';
                return;
            }
            throw new Error('Search failed');
        }

        const data = await response.json();
        displaySearchResults(data);

    } catch (error) {
        console.error('Search error:', error);
        searchSummary.textContent = 'Search failed. Please try again.';
    }
}

function displaySearchResults(data) {
    searchSummary.textContent = `Found ${data.count} results for "${data.query}"`;

    if (data.results.length === 0) {
        searchList.innerHTML = '<p class="no-results">No verses found matching your search.</p>';
        return;
    }

    let html = '';
    for (const result of data.results) {
        const highlighted = highlightMatch(result.text, data.query);
        html += `
            <div class="search-result" data-book="${result.book}" data-chapter="${result.chapter}" data-verse="${result.verse}">
                <div class="search-ref">${result.book} ${result.chapter}:${result.verse}</div>
                <div class="search-text">${highlighted}</div>
            </div>
        `;
    }

    searchList.innerHTML = html;

    // Add click handlers to results
    document.querySelectorAll('.search-result').forEach(el => {
        el.addEventListener('click', () => {
            const book = el.dataset.book;
            const chapter = parseInt(el.dataset.chapter);
            const verse = parseInt(el.dataset.verse);
            navigateToVerse(book, chapter, verse);
        });
    });
}

function highlightMatch(text, query) {
    const regex = new RegExp(`(${escapeRegex(query)})`, 'gi');
    return text.replace(regex, '<mark>$1</mark>');
}

let highlightVerse = null;  // Verse to highlight after loading

// Copy text to clipboard and show feedback
function copyToClipboard(text, element) {
    navigator.clipboard.writeText(text).then(() => {
        // Show feedback
        const original = element.textContent;
        element.textContent = '✓';
        element.classList.add('copied');
        setTimeout(() => {
            element.textContent = original;
            element.classList.remove('copied');
        }, 1500);
    }).catch(err => {
        console.error('Failed to copy:', err);
        alert('Link: ' + text);
    });
}

function navigateToVerse(book, chapter, verse) {
    currentBook = book;
    highlightVerse = verse;
    updateChapterSelect();
    searchResults.classList.add('hidden');
    loadChapter(chapter);
}

// Search event listeners
searchBtn.addEventListener('click', performSearch);
searchInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        performSearch();
    }
});
closeSearch.addEventListener('click', () => {
    searchResults.classList.add('hidden');
});

// Update keyboard navigation to not trigger when typing in search
document.addEventListener('keydown', (e) => {
    // Skip if focused on search input
    if (document.activeElement === searchInput) return;

    if (e.key === 'ArrowLeft' && currentChapter > 1) {
        loadChapter(currentChapter - 1);
    } else if (e.key === 'ArrowRight' && currentChapter < getChapterCount()) {
        loadChapter(currentChapter + 1);
    }
});

// Initialize the app
async function init() {
    initTheme();
    initBookSelect();
    initChapterSelect();
    await loadPlaces();

    // Load from URL hash or defaults
    const { book, chapter, verse } = parseHash();
    currentBook = book;
    highlightVerse = verse;
    updateChapterSelect();
    loadChapter(chapter);
}

init();
