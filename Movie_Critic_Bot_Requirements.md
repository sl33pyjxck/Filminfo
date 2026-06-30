# Movie Critic Bot — Project Requirements

## 1. Project Overview
- **Goal:** Build a movie critic bot where a user enters a movie title into a text box and receives a critic-style summary/verdict.
- **Data source:** `Hollywood_Movie_Critic_Dataset_200_Movies.xlsx` (200 movies, user-provided).
- **Delivery format:** Local Flask web app with a single text input and result display.

## 2. Core Constraints (Non-Negotiable)
- **No paid resources**
  - No paid APIs, no paid cloud hosting, no paid model subscriptions.
  - Only free/open-source libraries (Flask, pandas, difflib, etc.).
- **No system burning**
  - No GPU usage, no heavy model loading, no training.
  - Lightweight enough to run on a normal laptop without spiking CPU/RAM.
- **Completed in one day**
  - Scoped to a single-session build: data prep → logic → UI → test → deliver.
- **Good technical feasibility**
  - Every component must be testable and verified working before delivery.
  - Avoid approaches that depend on unreliable or unverified external services.

## 3. Functional Requirements
- **Input**
  - User enters a movie title into a text box on a web page.
  - Input matching should be case-insensitive.
- **Output (movie found)**
  - Display a generated critic-style summary including:
    - Movie title
    - Release year
    - Genre
    - Director
    - Critic rating (out of 10)
    - Verdict (e.g., Good / Very Good / Excellent / Masterpiece)
  - Summary text should vary in phrasing per movie (not a single repeated template), to avoid sounding robotic/copy-pasted.
- **Output (movie not found)**
  - Clearly state the movie isn't in the dataset.
  - Suggest closest-matching titles using fuzzy string matching (handles typos/partial names).
  - No external web lookups (keeps it free and offline-friendly).

## 4. Data Requirements
- **Source file:** Excel (`.xlsx`) with 200 rows and the following columns:
  - `Title`
  - `Year`
  - `Genre`
  - `Director`
  - `Critic Rating (/10)`
  - `Verdict`
  - `Critic Summary`
- **Known data characteristics (validated during build):**
  - All 200 titles are unique.
  - `Critic Summary` column only has 18 unique sentences (one generic template per genre) — not unique per movie.
  - `Director` values are placeholders (`Director 1`, `Director 2`, etc.), reused across movies.
  - `Verdict` has 4 possible values: Good, Very Good, Excellent, Masterpiece.
  - `Genre` has 18 possible values.
  - Ratings range from 7.0 to 10.0; years range from 1990 to 2026.
- **Data handling decision:**
  - Since `Critic Summary` text is repetitive/templated, the bot generates its own varied summary using the *real* structured fields (Title, Year, Genre, Director, Rating, Verdict) rather than reusing the repetitive text verbatim.
  - Dataset is converted from `.xlsx` to a lightweight `.json` file once, so the app doesn't re-parse Excel on every request.

## 5. Technical Requirements
- **Language/runtime:** Python 3.
- **Framework:** Flask (lightweight web framework, free, already commonly pre-installed).
- **Libraries used:**
  - `pandas` — one-time Excel → JSON conversion.
  - `json` — fast data loading at runtime.
  - `difflib` — fuzzy title matching for typos/not-found cases (built into Python standard library, no install needed).
  - `random` (seeded) — deterministic but varied phrasing per movie.
- **Architecture:**
  - Single Python file (`app.py`) running a Flask server.
  - Data preloaded into memory as a dictionary on startup (O(1) lookup by title).
  - No database required given dataset size (200 rows).
- **Summary generation logic:**
  - Rule-based template engine with multiple phrasing options per sentence type (opener, rating line, closer).
  - Phrasing choice is seeded by movie title so the same movie always produces the same result (deterministic, reproducible).
- **Not-found logic:**
  - `difflib.get_close_matches()` used to suggest up to 5 closest titles when there's no exact match.

## 6. Non-Functional Requirements
- **Performance:** Instant response (in-memory lookup, no model inference).
- **Reliability:** Deterministic output — same input always gives same output.
- **Portability:** Runs on any machine with Python + Flask installed; no internet dependency at runtime.
- **Maintainability:** Single file, minimal dependencies, easy to extend later (e.g., swap in real review text if a richer dataset is obtained).

## 7. Out of Scope (For This Version)
- No deep learning / large language model usage.
- No real extractive summarization of actual review text (not possible with current dataset since review text isn't unique per movie).
- No external API calls or internet-based movie lookups.
- No user accounts, history, or persistent storage of searches.
- No deployment to a public server (local use only, per "no paid resources").

## 8. Validation / Testing Performed
- Verified summary generation produces varied, grammatically correct text across multiple sample movies.
- Verified fuzzy matching correctly suggests the right title for a misspelled input (e.g., "Goodfelas" → "Goodfellas").
- Verified exact-match lookups work for duplicate-style titles (e.g., "Avatar" vs "Avatar (40)").
- Ran the Flask server live and confirmed correct HTML output for both found and not-found cases via direct HTTP requests.

## 9. Possible Future Enhancements (Not Required Now)
- Add genre-based search/filtering.
- Add CSV export of search results.
- If a richer dataset with unique review text becomes available, add real extractive or light-ML summarization on top of the same structure.
