// Gospel of Luke Interactive Reader
// Fetches data from our FastAPI backend

const TOTAL_CHAPTERS = 24;
const API_BASE = '/api';

let currentChapter = 1;
let biblicalPlaces = {};
let placeVariants = {};

// DOM elements
const chapterContent = document.getElementById('chapter-content');
const chapterSelect = document.getElementById('chapter-select');
const prevBtn = document.getElementById('prev-btn');
const nextBtn = document.getElementById('next-btn');
const loading = document.getElementById('loading');
const themeToggle = document.getElementById('theme-toggle');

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

// Initialize the chapter selector dropdown
function initChapterSelect() {
    for (let i = 1; i <= TOTAL_CHAPTERS; i++) {
        const option = document.createElement('option');
        option.value = i;
        option.textContent = `Chapter ${i}`;
        chapterSelect.appendChild(option);
    }

    chapterSelect.addEventListener('change', (e) => {
        loadChapter(parseInt(e.target.value));
    });
}

// Update navigation buttons state
function updateNavButtons() {
    prevBtn.disabled = currentChapter <= 1;
    nextBtn.disabled = currentChapter >= TOTAL_CHAPTERS;
    chapterSelect.value = currentChapter;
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
            biblicalPlaces = data.places;
            placeVariants = data.variants;
            console.log('Loaded places from database');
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
// Comprehensive list of places appearing in Luke
function loadFallbackPlaces() {
    biblicalPlaces = {
        // Regions and territories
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
        "Phoenicia": "https://en.wikipedia.org/wiki/Phoenicia",

        // Major cities
        "Jerusalem": "https://en.wikipedia.org/wiki/Jerusalem",
        "Bethlehem": "https://en.wikipedia.org/wiki/Bethlehem",
        "Nazareth": "https://en.wikipedia.org/wiki/Nazareth",
        "Capernaum": "https://en.wikipedia.org/wiki/Capernaum",
        "Rome": "https://en.wikipedia.org/wiki/Ancient_Rome",

        // Towns and villages in Luke
        "Bethsaida": "https://en.wikipedia.org/wiki/Bethsaida",
        "Chorazin": "https://en.wikipedia.org/wiki/Chorazin",
        "Nain": "https://en.wikipedia.org/wiki/Nain_(biblical_village)",
        "Emmaus": "https://en.wikipedia.org/wiki/Emmaus",
        "Bethany": "https://en.wikipedia.org/wiki/Bethany_(biblical_village)",
        "Bethphage": "https://en.wikipedia.org/wiki/Bethphage",
        "Jericho": "https://en.wikipedia.org/wiki/Jericho",
        "Arimathea": "https://en.wikipedia.org/wiki/Arimathea",
        "Cana": "https://en.wikipedia.org/wiki/Cana",

        // Coastal cities
        "Tyre": "https://en.wikipedia.org/wiki/Tyre,_Lebanon",
        "Sidon": "https://en.wikipedia.org/wiki/Sidon",
        "Zarephath": "https://en.wikipedia.org/wiki/Zarephath",
        "Sarepta": "https://en.wikipedia.org/wiki/Zarephath",
        "Cyrene": "https://en.wikipedia.org/wiki/Cyrene,_Libya",

        // Old Testament places referenced
        "Sodom": "https://en.wikipedia.org/wiki/Sodom_and_Gomorrah",
        "Gomorrah": "https://en.wikipedia.org/wiki/Sodom_and_Gomorrah",
        "Nineveh": "https://en.wikipedia.org/wiki/Nineveh",
        "Sheba": "https://en.wikipedia.org/wiki/Sheba",
        "Babylon": "https://en.wikipedia.org/wiki/Babylon",
        "Ur": "https://en.wikipedia.org/wiki/Ur",
        "Haran": "https://en.wikipedia.org/wiki/Harran",
        "Canaan": "https://en.wikipedia.org/wiki/Canaan",

        // Bodies of water
        "Jordan": "https://en.wikipedia.org/wiki/Jordan_River",
        "Gennesaret": "https://en.wikipedia.org/wiki/Sea_of_Galilee",
        "Sea of Galilee": "https://en.wikipedia.org/wiki/Sea_of_Galilee",

        // Mountains and landmarks
        "Mount of Olives": "https://en.wikipedia.org/wiki/Mount_of_Olives",
        "Olivet": "https://en.wikipedia.org/wiki/Mount_of_Olives",
        "Gethsemane": "https://en.wikipedia.org/wiki/Gethsemane",
        "Golgotha": "https://en.wikipedia.org/wiki/Calvary",
        "Calvary": "https://en.wikipedia.org/wiki/Calvary",
        "Skull": "https://en.wikipedia.org/wiki/Calvary",

        // Territory references
        "Gerasenes": "https://en.wikipedia.org/wiki/Gadara",
        "Gadarenes": "https://en.wikipedia.org/wiki/Gadara",
        "Gadara": "https://en.wikipedia.org/wiki/Gadara",
        "Gerasa": "https://en.wikipedia.org/wiki/Jerash",

        // Temple
        "Temple": "https://en.wikipedia.org/wiki/Second_Temple",

        // Cities mentioned in context
        "Damascus": "https://en.wikipedia.org/wiki/Damascus",
        "Antioch": "https://en.wikipedia.org/wiki/Antioch"
    };

    placeVariants = {
        "Galilean": "Galilee",
        "Galileans": "Galilee",
        "Samaritan": "Samaria",
        "Samaritans": "Samaria",
        "Judean": "Judea",
        "Nazarene": "Nazareth",
        "Cyrenian": "Cyrene",
        "Jews": "Judea",
        "Jewish": "Judea"
    };

    console.log(`Loaded ${Object.keys(biblicalPlaces).length} places`);
}

// Fetch and display a chapter
async function loadChapter(chapterNum) {
    currentChapter = chapterNum;
    updateNavButtons();

    loading.style.display = 'block';
    chapterContent.innerHTML = '';

    try {
        // Try our API first
        let data;
        const apiResponse = await fetch(`${API_BASE}/chapters/${chapterNum}`);

        if (apiResponse.ok) {
            data = await apiResponse.json();
        } else {
            // Fallback to bible-api.com for local testing
            const fallbackResponse = await fetch(`https://bible-api.com/luke+${chapterNum}`);
            if (!fallbackResponse.ok) {
                throw new Error('Could not load chapter');
            }
            data = await fallbackResponse.json();
        }

        displayChapter(data);
        window.location.hash = `chapter-${chapterNum}`;

    } catch (error) {
        console.error('Error fetching chapter:', error);
        chapterContent.innerHTML = `
            <div class="error">
                <h2>Error Loading Chapter</h2>
                <p>Could not load Luke chapter ${chapterNum}. Please check your connection and try again.</p>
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
    let html = `<h2>Luke Chapter ${chapterNum}</h2>`;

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
            <p class="verse">
                <span class="verse-number">${verseNum}</span>
                ${linkedText}
            </p>
        `;
    }

    chapterContent.innerHTML = html;
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Navigation event listeners
prevBtn.addEventListener('click', () => {
    if (currentChapter > 1) {
        loadChapter(currentChapter - 1);
    }
});

nextBtn.addEventListener('click', () => {
    if (currentChapter < TOTAL_CHAPTERS) {
        loadChapter(currentChapter + 1);
    }
});

// Keyboard navigation
document.addEventListener('keydown', (e) => {
    if (e.key === 'ArrowLeft' && currentChapter > 1) {
        loadChapter(currentChapter - 1);
    } else if (e.key === 'ArrowRight' && currentChapter < TOTAL_CHAPTERS) {
        loadChapter(currentChapter + 1);
    }
});

// Get initial chapter from URL hash
function getInitialChapter() {
    const hash = window.location.hash;
    const match = hash.match(/chapter-(\d+)/);
    if (match) {
        const chapter = parseInt(match[1]);
        if (chapter >= 1 && chapter <= TOTAL_CHAPTERS) {
            return chapter;
        }
    }
    return 1;
}

// Handle browser back/forward
window.addEventListener('hashchange', () => {
    const chapter = getInitialChapter();
    if (chapter !== currentChapter) {
        loadChapter(chapter);
    }
});

// Initialize the app
async function init() {
    initTheme();
    initChapterSelect();
    await loadPlaces();
    const initialChapter = getInitialChapter();
    loadChapter(initialChapter);
}

init();
