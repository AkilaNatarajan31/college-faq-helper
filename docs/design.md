# Design

## Build route

**Python + Flask, no database.**

- Approved FAQ rules are stored in `data/faq.md` and loaded into memory once when the app starts.
- No login, no database, and no intentional storage of students' questions or personal information.
- Build order: **U1 → U2 → U3 → U4** (see `docs/units.md`).

---

## 1. Application flow

```mermaid
flowchart TD
    A["Student opens GET /"] --> B["Browser shows question page"]
    B --> C["Student submits question"]
    C --> D["Page sends JSON to POST /api/ask"]
    D --> E{"Empty after trimming spaces?"}
    E -- Yes --> F["JSON error: Please enter a question. (R1)"]
    E -- No --> G{"Longer than 300 characters?"}
    G -- Yes --> H["JSON error: Question is too long message (R1)"]
    G -- No --> I["faq_search.py searches data/faq.md"]
    I --> J{"Matching FAQ section found?"}
    J -- No --> K["JSON answer: I do not know. Please contact the office. (R3)"]
    J -- Yes --> L["ai_helper.py asks AI using ONLY that section"]
    L --> M{"AI answered OK?"}
    M -- Yes, grounded answer --> N["JSON: matching heading + AI answer (R2)"]
    M -- Yes, AI says unknown --> K
    M -- No, AI failed / unavailable --> O["Fallback JSON: matching heading + FAQ text (R4)"]
    F --> P["Page displays message to student"]
    H --> P
    K --> P
    N --> P
    O --> P
```

**Step-by-step:**
1. When the app starts, `app.py` loads `data/faq.md` once into memory using `faq_reader.py`.
2. A student opens `GET /` on a desktop or mobile browser and sees the English question form (no login required).
3. When the student submits a question, the page sends it as JSON to `POST /api/ask`.
4. `app.py` trims leading and trailing spaces and checks input validation (`R1`):
   - Empty input returns `"Please enter a question."`
   - More than 300 characters is refused with a clear too-long message.
   - 1 to 300 characters continues to FAQ search.
5. `faq_search.py` searches the loaded sections from `data/faq.md` (`R2`):
   - If no section matches, `POST /api/ask` returns `"I do not know. Please contact the office."` (`R3`).
6. If a section matches, `ai_helper.py` sends **only** that matched section (wrapped in `<faq>...</faq>` fences) and the student's question to the AI API (`R2`, `R5`), asking for a short answer strictly from that section without storing the prompt.
   - If the AI says the answer is not in that section, return `"I do not know. Please contact the office."` (`R3`).
   - If the AI answers successfully, return the matching FAQ heading and the short grounded answer (`R2`).
7. If the AI cannot be used for any reason (missing key, no internet, timeout under the 10-second target, HTTP/API error, rate limit `429`, or blank/unexpected reply), the app catches the failure safely without crashing or leaking secrets and returns the **matching FAQ heading and exact FAQ section text** from `data/faq.md` (`R4`).
8. The browser displays the result cleanly. The question exists only for that single request and is never intentionally saved.

---

## 2. Files and their responsibilities

| File | Status | One responsibility | Unit |
|---|---|---|---|
| `data/faq.md` | Exists | Approved college FAQ sections (single source of truth; no database). | — |
| `faq_reader.py` | Exists | Reads `data/faq.md` and splits it into sections (`title` and `text`). | U2 |
| `faq_search.py` | Planned (new) | Searches loaded FAQ sections and returns the best matching section (or none). | U2 |
| `ai_helper.py` | Planned (new) | Calls the AI API using the key from `.env` and only the matched FAQ section; signals failure cleanly. | U3, U4 |
| `app.py` | Exists | Runs Flask, serves the three routes, validates input (`R1`), and coordinates search → AI → fallback (`R2`–`R4`, `R6`). | U1–U4 |
| `templates/index.html` | Exists | Renders the question form and sends/displays JSON results from `POST /api/ask`. | U1–U4 |
| `static/style.css` | Exists | Styles the page cleanly for desktop and mobile browsers. | U1 |
| `.env` | Exists | Stores secret environment variables (such as `GEMINI_API_KEY`) locally only. | U3 (`R5`) |
| `.gitignore` | Exists | Prevents `.env` and local artifacts from being tracked or pushed to GitHub. | U3 (`R5`) |

Earlier standalone learning scripts (`hello.py`, `basics.py`, `rules_bot.py`, `ml_fruit.py`, `agent_demo.py`, `ask_gemini.py`) remain untouched and are not imported by the web app.

---

## 3. Three web routes

| Route | Purpose | Response | Requirements |
|---|---|---|---|
| `GET /` | Show the question page (English, no login, desktop and mobile friendly). | HTML (`templates/index.html`) | U1 |
| `POST /api/ask` | Receive the question as JSON and return the answer or validation message as JSON. | JSON containing either a validation error (`R1`), the unknown message (`R3`), or the answer with matching FAQ heading/source (`R2`, `R4`) | U1–U4 (`R1`–`R4`) |
| `GET /health` | Confirm the app is running. | HTTP `200` with `{"status": "ok"}` | U1 (`R6`) |

---

## 4. Design decisions

- **No database:** `data/faq.md` is small, easy for college staff to review/update, and avoids extra setup, cost, or accidental storage of student questions.
- **One job per file:** Splitting reading (`faq_reader.py`), searching (`faq_search.py`), AI calls (`ai_helper.py`), and web routing (`app.py`) keeps every file short, beginner-friendly, and easy to test unit by unit.
- **Separate JSON endpoint (`POST /api/ask`):** Keeps the web page simple while letting automated tests check `R1`–`R4` directly against JSON responses.
- **Grounded single-section prompts (`R2`):** Sending only the matched FAQ section wrapped in `<faq>...</faq>` tags reduces cost, speeds up replies (within the 10-second target), and prevents guessing from unrelated sections.
- **Safe AI fallback (`R4`):** Any AI failure (missing key, network error, timeout, HTTP error, rate limit `429`, or unexpected reply format) falls back to showing the matched FAQ heading and exact FAQ text rather than crashing or exposing errors.
- **Exact unknown response (`R3`):** When no FAQ section matches (or the AI determines the section does not answer the question), the app always returns `"I do not know. Please contact the office."`.
- **Privacy and secret safety (`R5`):** API keys live only in `.env` (listed in `.gitignore`, never in code or GitHub), AI requests disable prompt storage, and student questions are never intentionally saved.
- **No unapproved features:** No login, no database, no admin panel, no multi-language support, and no extra routes beyond `GET /`, `POST /api/ask`, and `GET /health`.

---

## 5. Build order (aligned with `docs/units.md`)

1. **U1 (Day 17) – `R1`, `R6`:** Web page (`GET /`), `POST /api/ask` input validation (empty and >300 characters), and `GET /health` returning `{"status": "ok"}`.
2. **U2 (Day 18) – `R2`:** `faq_search.py` to find the right FAQ section heading and text from `data/faq.md`.
3. **U3 (Day 19) – `R2`, `R5`:** `ai_helper.py` to generate a short answer from only the matched FAQ section using the key safely from `.env`, showing the matching heading/source.
4. **U4 (Day 20) – `R3`, `R4`:** Exact `"I do not know. Please contact the office."` response for unknown questions and safe fallback to the matched FAQ text when AI fails or hits limits.

---

Approved by: User (chat approval)

Date: 2026-12-30
