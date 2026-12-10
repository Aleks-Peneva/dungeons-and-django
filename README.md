# Dungeons and Django — a West Marches D&D 5e Campaign Manager for Dungeon Masters

A Django web application built for Dungeon Masters running **West Marches** style Dungeons & Dragons 5th Edition campaigns. Because West Marches campaigns rely on a large, rotating roster of adventurers rather than a fixed weekly party, **The Guild Ledger** centralises character dossiers, equipment satchels, magic item attunement rules, and open frontier quests—all accessible directly through the public web interface with the Django admin panel disabled.

# TO BE UPDATED

---

## Project Architecture

# TO BE UPDATED

---

## Key Features & Technical Highlights

# TO BE UPDATED

---

## Local Installation & Setup

### Prerequisites
- Python 3.10 or higher
- `pip` and `venv`

### Step-by-Step Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com<your-username>/<your-repo-name>.git
   cd <your-repo-name>
   ```

2. **Create and activate a virtual environment:**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. *(Optional)* **Create a `.env` file from `.env.example`:**
   ```bash
   cp .env.example .env
   ```
   *(If skipped, `settings.py` automatically falls back to safe local defaults and SQLite.)*

5. **Apply database migrations:**
   ```bash
   python manage.py migrate
   ```

6. **Start the development server:**
   ```bash
   python manage.py runserver
   ```

7. **Open the application:**
   Visit `http://127.0.0` in your web browser.

---

## Environment Variables (`.env.example`)

`DungeonsAndDjango/settings.py` automatically loads variables from a root `.env` file via `python-dotenv` while providing built-in defaults so the project starts immediately after cloning. An **`.env.example`** template is included in the repository root:

```env
# Django Core Configuration
SECRET_KEY=replace-with-your-own-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

# Database Engine ('sqlite3' by default, or 'postgresql')
DB_ENGINE=sqlite3

# Optional PostgreSQL Settings (Only required if DB_ENGINE=postgresql)
DB_NAME=dungeons_and_django_db
DB_USER=postgres
DB_PASSWORD=your_database_password
DB_HOST=127.0.0.1
DB_PORT=5432
```

### Testing the Custom 404 Page Locally
Django serves `templates/404.html` automatically for unknown URLs whenever `DEBUG=False`. To verify it locally:
1. Set `DEBUG=False` in `.env` (or temporarily in `DungeonsAndDjango/settings.py`) and ensure `ALLOWED_HOSTS` includes `127.0.0.1` and `localhost`.
2. Start the server with `--insecure` so local `static/` assets continue loading:
   ```bash
   python manage.py runserver --insecure
   ```
3. Visit `http://127.0.0uncharted-hex/` (or preview `/404-preview/` while `DEBUG=True`).
4. Set `DEBUG=True` back before committing.

---

## Site Navigation Map

All pages are reachable via the top navigation bar, footer, or in-page action buttons:

- **Guildhall (`/`)**: Campaign dashboard displaying live telemetry, active quests, highest-level adventurers with D&D 5e Tiers of Play, and recently acquired loot.
- **Adventurers (`/character/`)**: Character roster with status/level/name filters, character dossiers (`/character/<id>/`), creation (`/character/new/`), editing (`/character/<id>/edit/`), and deletion (`/character/<id>/delete/`).
- **Guild Vault (`/character/items/`)**: Global inventory registry with attunement filtering, item logging (`/character/items/new/`), editing (`/character/items/<id>/edit/`), and deletion (`/character/items/<id>/delete/`).
- **Quest Board (`/quest/`)**: Frontier quest notices with status/level filters, quest notices (`/quest/<id>/`), creation (`/quest/new/`), editing (`/quest/<id>/edit/`), and deletion (`/quest/<id>/delete/`).
- **West Marches Rules (`/rules/`)**: Standing campaign charter and ledger regulations.

## License
MIT © 2026 Aleksandra Peneva