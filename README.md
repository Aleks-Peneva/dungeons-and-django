# Dungeons and Django — The Guild Ledger

A full-stack **Django 6.1** and **Django REST Framework** web application designed for Dungeon Masters and players running **West Marches** style Dungeons & Dragons 5th Edition campaigns. Because West Marches campaigns rely on a large, rotating roster of adventurers rather than a fixed weekly party, **The Guild Ledger** centralizes character dossiers, equipment satchels, magic item attunement enforcement, frontier quests, session chronicles, background task processing, and a RESTful API.

- **Live Deployment:** https://dungeons-and-django.onrender.com/
- **Repository:** https://github.com/Aleks-Peneva/dungeons-and-django

---

## Project Architecture

The application is built with **Django 6.1.3** and **Django REST Framework 3.18.3**, organized into **six modular apps** following Object-Oriented Programming (OOP), strong cohesion, and loose coupling principles:

1. **`campaign_manager`**: Site-wide orchestration layer providing the Frontier Guildhall dashboard (`/`), the West Marches Charter rules overview (`/rules/`), shared permission mixins (`DungeonMasterRequiredMixin`, `OwnerOrDungeonMasterRequiredMixin`), background `asyncio` task runners (`campaign_manager/tasks.py`), custom template tags and filters (`campaign_manager/templatetags/guild_extras.py`), and custom error handlers (`404.html`, `500.html`).
2. **`accounts`**: Custom email-based authentication system extending Django's auth framework (`GuildUser` + `PlayerProfile` one-to-one extension), registration/login/logout flows, profile editing with avatar uploads, and automatic `post_save` / `post_migrate` signals configuring distinct **`Players`** and **`DungeonMasters`** permission groups.
3. **`character`**: Manages `PlayerCharacter` dossiers and `InventoryItem` satchels (`Many-to-One` relationship to `PlayerCharacter` and `GuildUser`). Enforces D&D 5e rules including 13 official classes, 10 races, level boundaries (`1–20`), attunement eligibility (`requires_attunement`), and the maximum 3-item magic attunement cap.
4. **`quest`**: Manages the Frontier Quest Board (`Quest` model), featuring a `Many-to-Many` relationship linking quests to `involved_characters`, a `ForeignKey` to `created_by`, status and XP reward filtering/sorting, and party validation rules.
5. **`chronicles`**: Manages post-expedition session logs (`GameSession` model), linking sessions to `dungeon_master` (`ForeignKey`), `featured_quest` (`ForeignKey`), and `attendees` (`Many-to-Many` with `PlayerCharacter`), with automated background processing upon creation.
6. **`api`**: Exposes RESTful JSON endpoints via Django REST Framework generic views, nested serializers, query optimizations (`select_related` / `prefetch_related`), and role-based API permissions (`IsDungeonMasterOrReadOnly`, `IsOwnerOrDungeonMasterOrReadOnly`).

---

## Database Schema & Relationships

The relational schema comprises **6 core models** (5 logical domain entities counting `GuildUser` + `PlayerProfile` as a 1:1 user extension) with **5 Many-to-One (ForeignKey)** and **2 Many-to-Many** relationships:

- **`GuildUser` <-> `PlayerProfile` (`OneToOneField`)**: Custom `AbstractBaseUser` + `PermissionsMixin` authenticating via unique `email`, paired with a `PlayerProfile` storing `display_name`, `bio`, `discord_tag`, and `avatar` (`ImageField`).
- **`PlayerCharacter` -> `GuildUser` (`ForeignKey`)**: Links each character dossier to its owning player (`related_name='characters'`).
- **`InventoryItem` -> `PlayerCharacter` (`ForeignKey`)**: Links equipment and magic items to a character's satchel (`related_name='inventory'`).
- **`Quest` -> `GuildUser` (`ForeignKey`) & `PlayerCharacter` (`ManyToManyField`)**: Tracks the Dungeon Master who posted the quest (`created_by`) and the active adventuring party (`involved_characters`).
- **`GameSession` -> `GuildUser` (`ForeignKey`), `Quest` (`ForeignKey`), & `PlayerCharacter` (`ManyToManyField`)**: Records the hosting `dungeon_master`, optional `featured_quest`, and participating `attendees`.

---

## Key Features & Technical Highlights

### Authentication, Roles & Access Control
- **Public vs. Private Sections**: Anonymous visitors can browse the Guildhall dashboard, adventurer roster, Guild Vault, Quest Board, Chronicles, rules, and read-only REST API endpoints. Creating, editing, or deleting records and viewing/editing user profiles require authentication.
- **Automated Permission Groups (`accounts/signals.py`)**: A `post_migrate` signal automatically provisions two groups with distinct permissions:
  - **`Players`**: Automatically assigned to new users upon registration (`post_save` signal). Grants full CRUD permissions on `PlayerCharacter` and `InventoryItem` (scoped to records they own) and read-only access to `Quest` and `GameSession`.
  - **`DungeonMasters`**: Grants full CRUD permissions across `Quest` and `GameSession`, plus oversight permissions across characters and items.

### Class-Based Views & Custom Mixins
- Over 90% of views are implemented as **Class-Based Views** (`ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`, `TemplateView`, `LoginView`, `LogoutView`, and DRF `generics.*` views).
- Custom `UserPassesTestMixin` subclasses (`DungeonMasterRequiredMixin` and `OwnerOrDungeonMasterRequiredMixin` in `campaign_manager/mixins.py`) enforce object-level and role-level authorization consistently.

### Forms & Multi-Layer Validations
- **10 Custom Forms** (`GuildUserCreationForm`, `GuildUserLoginForm`, `ProfileUpdateForm`, `PlayerCharacterCreateForm`, `PlayerCharacterUpdateForm`, `InventoryItemForm`, `QuestForm`, `QuestFilterForm`, `GameSessionCreateForm`, `GameSessionUpdateForm`) with tailored labels, placeholders, help text, and user-friendly error messages.
- **Disabled Fields**: `ProfileUpdateForm` locks `email`, `PlayerCharacterUpdateForm` locks `name`, and `GameSessionUpdateForm` locks `session_date` once created.
- **Model & Form `clean()` Rules**:
  - Prevents attuning items where `requires_attunement=False` and caps attuned items at **3 per character** (accounting for item quantities).
  - Scopes `InventoryItemForm`'s `character` dropdown to the logged-in player's own characters (while allowing DMs to manage any character's satchel).
  - Prevents setting a quest to `In Progress` without assigned characters and blocks assigning fallen characters (`alive=False`) to active quests or session rosters.
  - Prevents logging sessions in the future or against `FAILED` quests, and enforces a 2 MB size cap on uploaded profile avatars.
- **Delete Confirmation**: Every deletable entity (`PlayerCharacter`, `InventoryItem`, `Quest`, `GameSession`) routes through a dedicated confirmation template before deletion.

### Asynchronous Background Processing (`campaign_manager/tasks.py`)
- Uses Python's `asyncio` + background daemon threads (`run_async_task` + `asyncio.to_thread`) so HTTP responses return immediately without blocking:
  - **`send_welcome_email_async`**: Dispatches a personalized welcome email upon new user registration.
  - **`process_session_chronicles_async`**: Automatically transitions a linked `DISCOVERED` quest to `IN_PROGRESS` and logs session XP/gold awards and party rosters in the background when a new `GameSession` is recorded.

### RESTful API (`api/`)
- Built with **Django REST Framework**, featuring nested serialization (`InventoryItemSerializer` nested inside `PlayerCharacterSerializer`), computed fields (`attuned_count`), query optimizations (`select_related` and `prefetch_related`), and custom permission classes (`IsDungeonMasterOrReadOnly`, `IsOwnerOrDungeonMasterOrReadOnly`).

| Endpoint | Methods | Permissions | Description |
| :--- | :--- | :--- | :--- |
| `/api/characters/` | `GET`, `POST` | `IsAuthenticatedOrReadOnly` | List all characters with nested inventory or create a new character |
| `/api/characters/<pk>` | `GET`, `PUT`, `PATCH`, `DELETE` | `IsOwnerOrDungeonMasterOrReadOnly` | Retrieve, update, or delete a character dossier |
| `/api/quests/` | `GET`, `POST` | `IsDungeonMasterOrReadOnly` | List all quests or post a new quest (DMs only) |
| `/api/quests/<pk>` | `GET`, `PUT`, `PATCH`, `DELETE` | `IsOwnerOrDungeonMasterOrReadOnly` | Retrieve, update, or delete a quest |
| `/api/sessions/` | `GET` | `AllowAny` | List all logged campaign sessions |

### Static & Media File Handling
- **Static Files**: Local offline-ready **Bootstrap 5** and custom stylesheets reside in `static/` (`STATICFILES_DIRS`), are collected into `staticfiles/` (`STATIC_ROOT`) during build via `collectstatic`, and are served in production via **WhiteNoise** (`CompressedStaticFilesStorage`).
- **Media Files (`MEDIA_URL` & `MEDIA_ROOT`)**: User-uploaded profile avatars (`media/avatars/`) and character portraits (`media/characters/`) use Django's `FileSystemStorage` (`MEDIA_ROOT = BASE_DIR / 'media'`, `MEDIA_URL = '/media/'`).
  - **Local Development (`DEBUG=True`)**: Served directly via `django.conf.urls.static.static()`.
  - **Production / Render (`DEBUG=False`)**: Routed explicitly in `DungeonsAndDjango/urls.py` via `django.views.static.serve` (`re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT})`) so uploaded images render during active sessions without requiring external object storage.
  - **Render Ephemeral Storage Caveat**: Because Render's free tier uses an ephemeral local disk, uploaded files in `media/` persist during an active container session and can be tested immediately after upload, but reset whenever the Render service redeploys or spins down after inactivity.

### Automated Test Suite
- Includes **24 automated unit and integration tests** (`python manage.py test`):
  - **`accounts/tests.py` (6 tests)**: Profile auto-creation signal, `Players` vs. `DungeonMasters` group permissions, authenticated profile access, disabled email field, case-insensitive duplicate email rejection, and async welcome email dispatch.
  - **`character/tests.py` (7 tests)**: Disabled character name on update, unattunable item rejection, 3-attuned-items cap enforcement, anonymous create redirect, owner vs. DM permissions, `level_tier` filter, and player-scoped character dropdowns.
  - **`quest/tests.py` (3 tests)**: Blocking fallen characters on active quests, DM-only quest creation, and blocking `In Progress` status with zero characters.
  - **`chronicles/tests.py` (4 tests)**: Excluding fallen characters from session attendees, rejecting future session dates, DM-only session creation, and disabled `session_date` on edit.
  - **`api/tests.py` (4 tests)**: Public `GET` character listing, DM-only `POST` quest creation, owner-only `DELETE` character protection, and anonymous write rejection.

---

## Template Inventory (25 Templates + Base)

Excluding `templates/base.html`, the project contains **25 templates** (including **21 full pages**—of which **15+ render dynamic database content**—plus **2 reusable partials** and **2 custom error pages**). All pages inherit from `base.html`, include `partials/_navbar.html` and `partials/_footer.html`, dynamically adapt links for anonymous vs. authenticated/DM users, and contain **zero orphan pages** (every route is reachable via the top navigation bar, footer, or in-page action buttons):

| App / Folder | Template | Route / Usage | Dynamic DB Data | How Reachable |
| :--- | :--- | :--- | :--- | :--- |
| **`campaign_manager`** | `campaign_manager/home.html` | `/` | Yes | Navbar brand, Home / Dashboard |
| **`campaign_manager`** | `campaign_manager/about.html` | `/rules/` | No (Static Charter) | Navbar **About**, Footer **About West Marches** |
| **`accounts`** | `accounts/register.html` | `/accounts/register/` | Form / User creation | Navbar & Footer **Register** (anonymous) |
| **`accounts`** | `accounts/login.html` | `/accounts/login/` | Form / Auth | Navbar & Footer **Log In** (anonymous) |
| **`accounts`** | `accounts/profile_detail.html` | `/accounts/profile/` | Yes | Navbar **Profile** (authenticated) |
| **`accounts`** | `accounts/profile_edit.html` | `/accounts/profile/edit/` | Yes | **Edit Profile** button on Profile Detail |
| **`character`** | `character/list.html` | `/character/` | Yes | Navbar & Footer **Adventurers**, Dashboard **Full Roster** |
| **`character`** | `character/detail.html` | `/character/<pk>/` | Yes | Clicking any character card on Dashboard or Roster |
| **`character`** | `character/playercharacter_form.html` | `/character/new/`, `/character/<pk>/edit/` | Yes (Create & Update) | Dashboard **Recruit Adventurer**, Roster **Create**, Detail **Edit** |
| **`character`** | `character/confirm_delete.html` | `/character/<pk>/delete/` | Yes | Detail **Delete** button (Owner / DM) |
| **`character`** | `character/item_list.html` | `/character/items/` | Yes | Navbar & Footer **Inventory Vault**, Dashboard **Guild Vault** |
| **`character`** | `character/item_form.html` | `/character/items/new/`, `/character/items/<pk>/edit/` | Yes (Create & Update) | Dashboard **Log Treasure**, Vault **Log Item**, Item **Edit** |
| **`character`** | `character/item_confirm_delete.html` | `/character/items/<pk>/delete/` | Yes | Item **Delete** button on Vault or Character Detail |
| **`quest`** | `quest/list.html` | `/quest/` | Yes | Navbar & Footer **Quest Board**, Dashboard **View All** |
| **`quest`** | `quest/detail.html` | `/quest/<pk>/` | Yes | Clicking any quest on Dashboard or Quest Board |
| **`quest`** | `quest/quest_form.html` | `/quest/new/`, `/quest/<pk>/edit/` | Yes (Create & Update) | Dashboard **Create New Quest**, Quest Board **Create**, Detail **Edit** |
| **`quest`** | `quest/quest_confirm_delete.html` | `/quest/<pk>/delete/` | Yes | Quest Detail **Delete** button (Creator / DM) |
| **`chronicles`** | `chronicles/session_list.html` | `/chronicles/` | Yes | Navbar & Footer **Chronicles** |
| **`chronicles`** | `chronicles/session_detail.html` | `/chronicles/<pk>/` | Yes | Clicking any session on Chronicles list or Dashboard |
| **`chronicles`** | `chronicles/session_form.html` | `/chronicles/new/`, `/chronicles/<pk>/edit/` | Yes (Create & Update) | Chronicles **Log Session**, Detail **Edit** (DM) |
| **`chronicles`** | `chronicles/session_confirm_delete.html` | `/chronicles/<pk>/delete/` | Yes | Session Detail **Delete** button (Host DM / DM) |
| **`partials`** | `partials/_navbar.html` | Included in `base.html` | Yes (`user`, groups) | Rendered on every page |
| **`partials`** | `partials/_footer.html` | Included in `base.html` | Yes (`user`) | Rendered on every page |
| **Root (`templates/`)** | `404.html` | `/404-preview/` & unmatched URLs | Error handler | Direct preview link / invalid URLs when `DEBUG=False` |
| **Root (`templates/`)** | `500.html` | `handler500` | Error handler | Server error fallback |

---

## Local Installation & Setup

### Prerequisites
- Python 3.10 or higher
- `pip` and `venv`

### Step-by-Step Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Aleks-Peneva/dungeons-and-django
   cd dungeons-and-django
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

4. *(Optional)* **Configure environment variables:**
   ```bash
   cp .env.example .env
   ```
   *(If skipped, `DungeonsAndDjango/settings.py` automatically falls back to safe local defaults and SQLite so the app starts without modifications.)*

5. **Apply database migrations:**
   ```bash
   python manage.py migrate
   ```
   *(This also triggers the `post_migrate` signal to automatically create the `Players` and `DungeonMasters` permission groups.)*

6. *(Optional)* **Create a superuser / Dungeon Master account:**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the test suite:**
   ```bash
   python manage.py test
   ```

8. **Start the development server:**
   ```bash
   python manage.py runserver
   ```
   Visit `http://127.0.0` in your web browser.

---

## Testing Directly on the Live Deployment

You can evaluate the live application immediately without local installation at **https://dungeons-and-django.onrender.com/**:

1. **Free-Tier Cold Start Note:** Because the app is hosted on Render's free tier, the first request after a period of inactivity may take **30–50 seconds** while the container spins up. Subsequent requests load normally.
2. **Pre-Populated Campaign Data:** The live PostgreSQL database comes pre-loaded with sample West Marches adventurers (alive and fallen), magic items, active/completed quests, and session chronicles so you can test filtering, sorting, detail views, and the browsable REST API (`/api/characters/`, `/api/quests/`, `/api/sessions/`) right away.
3. **Testing Player Workflows (`Players` Group):** Click **Register** (`/accounts/register/`) to create a new player account—this automatically creates a `PlayerProfile` and assigns you to the **`Players`** group so you can create characters, manage equipment, and test attunement validation rules.
4. **Testing Dungeon Master Workflows (`DungeonMasters` Group):** Use the dedicated evaluator DM account below (assigned to the `DungeonMasters` group without admin panel privileges) to test creating quests (`/quest/new/`), logging sessions (`/chronicles/new/`), background quest status transitions, and DM-level API endpoints:
   - **Email:** `dm.evaluator@westmarches.local`
   - **Password:** `SoftUniDjangoAdvanced123!`
5. **Testing Media Uploads on Render:** You can upload profile avatars (`/accounts/profile/edit/`) and character portraits (`/character/new/` or `/character/<pk>/edit/`) and view them immediately via `/media/...`. Because Render's free tier uses an ephemeral filesystem, uploaded media files reset upon container spin-down or redeployment.
6. **Testing Custom Error Pages:** Visit any non-existent path on the live site (for example, `https://dungeons-and-django.onrender.com/unicorns/`) to verify the custom `404.html` error page in production (`DEBUG=False`).

---

## End-to-End Manual Testing Scenarios

Use the walkthroughs below to verify public access, player ownership rules, Dungeon Master privileges, form validations, and background tasks either locally (`http://127.0.0`) or on the live deployment (`https://onrender.com`).

### 1. Anonymous (Unregistered) Visitor Scenario
1. **Browse Public Pages:** Open `/` (Guildhall Dashboard), `/character/` (Adventurers), `/character/items/` (Inventory Vault), `/quest/` (Quest Board), `/chronicles/` (Chronicles), and `/rules/` (About West Marches). Confirm all pages render cleanly with live data and consistent navigation/footer links.
2. **Test Filtering & Sorting:**
   - On `/character/`, filter by **Alive** vs. **Fallen** and sort by **Level** or **Name**.
   - On `/character/items/`, filter by **Attuned Magic Items Only**.
   - On `/quest/`, filter by quest status and sort by XP reward.
3. **Verify Write Protection:**
   - Attempt to visit `/character/new/` or `/accounts/profile/` directly—confirm you are redirected (`302`) to `/accounts/login/`.
   - Confirm **Edit** and **Delete** action buttons are hidden on character, item, quest, and chronicle detail pages.
4. **Verify Public Read-Only REST API:**
   - Visit `/api/characters/`, `/api/quests/`, and `/api/sessions/` in the browser—confirm `GET` requests return `200 OK` JSON payloads, while unauthenticated `POST` requests return `403 Forbidden`.

### 2. Player Scenario (`Players` Group)
1. **Register & Trigger Async Welcome Email:**
   - Navigate to `/accounts/register/`, enter a unique email and password, and submit.
   - Verify you are logged in automatically, assigned to the **`Players`** group, and a `PlayerProfile` is created. *(Locally, check your terminal console output for the background welcome email generated by `send_welcome_email_async`.)*
2. **Edit Player Profile & Verify Disabled Email:**
   - Go to `/accounts/profile/edit/`. Confirm the **Account Email** field is disabled (`read-only`). Update your **Guild Alias**, **Discord Handle**, **Bio**, or upload an avatar (`<= 2 MB`) and save.
3. **Create & Edit a Character (`PlayerCharacter`):**
   - Navigate to `/character/new/`, create a living hero (e.g., Level 5 Ranger), and save.
   - Open your character's detail page (`/character/<id>/`) and click **Edit** (`/character/<id>/edit/`). Confirm the **Character Name** field is disabled while other attributes can be updated.
4. **Manage Inventory & Test D&D 5e Attunement Rules:**
   - Go to `/character/items/new/`. Confirm the **Character** dropdown only lists characters owned by your account.
   - Try saving an item with `is_attuned=True` and `requires_attunement=False`—confirm a friendly validation error blocks saving.
   - Add 3 attuned magic items to your character, then attempt to attune a 4th—confirm the **3-attuned-items limit** validation error triggers.
5. **Verify Ownership & Role Boundaries:**
   - Open a character owned by another user—confirm **Edit** and **Delete** buttons are hidden and navigating to `/character/<other_id>/edit/` returns `403 Forbidden`.
   - Attempt to access `/quest/new/` or `/chronicles/new/`—confirm `403 Forbidden` is returned because only Dungeon Masters can post quests and session logs.

### 3. Dungeon Master Scenario (`DungeonMasters` Group / Superuser)
1. **Log in as a Dungeon Master:**
   - On the live site, log in using the evaluator **`DungeonMasters`** account listed above (`dm.evaluator@westmarches.local` / `SoftUniDjangoAdvanced123!`), or locally add a user to the `DungeonMasters` group via `/admin/` or log in as a superuser.
2. **Post a Frontier Quest & Test Party Rules:**
   - Navigate to `/quest/new/`.
   - Try setting **Status** to `In Progress` with zero characters selected—confirm validation blocks saving an active quest without a party.
   - Try assigning a **Fallen** (`alive=False`) character to a `Discovered` or `In Progress` quest—confirm validation rejects fallen adventurers.
   - Save a valid quest with status **`Discovered`** and at least one living character.
3. **Log a Game Session & Trigger Async Chronicle Processing:**
   - Navigate to `/chronicles/new/`.
   - Try entering a future date—confirm validation rejects future session dates.
   - Select your newly created **`Discovered`** quest as the **Featured Quest**, select living attendees, enter XP/Gold rewards, and save.
   - Open the featured quest's detail page (`/quest/<id>/`)—confirm the background task (`process_session_chronicles_async`) automatically transitioned the quest status from **`Discovered`** to **`In Progress`**.
   - Click **Edit** on the session (`/chronicles/<id>/edit/`)—confirm **Session Date** is disabled.
4. **Verify Cross-Campaign Oversight & API Write Access:**
   - Confirm Dungeon Masters can edit/delete any character, inventory item, quest, or chronicle via both the web UI and authenticated `/api/quests/` (`POST`, `PUT`, `DELETE`) endpoints.
   - Test delete confirmation pages (e.g., `/quest/<id>/delete/`) to confirm records are only removed after explicit confirmation.

---

## Environment Variables (`.env.example`)

`DungeonsAndDjango/settings.py` loads variables from a root `.env` file via `python-dotenv` while providing built-in local fallbacks:

```env
# Django Core Configuration
SECRET_KEY=replace-with-your-own-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=http://127.0.0.1:8000,http://localhost:8000

# Database (Leave DATABASE_URL empty locally to use SQLite automatically; set on Render for PostgreSQL)
DATABASE_URL=

# Email Backend (Defaults to console output locally)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DEFAULT_FROM_EMAIL=guildmaster@westmarches.local
```

---

## Cloud Deployment (Render)

The project is configured for production deployment on **Render** using PostgreSQL, **Gunicorn**, and **WhiteNoise**:

- **Live URL:** https://dungeons-and-django.onrender.com/
- **Build Command (`build.sh`):**
  ```bash
  #!/usr/bin/env bash
  set -o errexit

  pip install -r requirements.txt
  python manage.py collectstatic --no-input
  python manage.py migrate
  ```
- **Start Command:**
  ```bash
  gunicorn DungeonsAndDjango.wsgi:application
  ```
- **Production Security:** When `DEBUG=False`, `settings.py` automatically configures `RENDER_EXTERNAL_HOSTNAME` in `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`, enables `SECURE_PROXY_SSL_HEADER`, and enforces `SESSION_COOKIE_SECURE` and `CSRF_COOKIE_SECURE`.

---

## License

MIT © 2026 Aleksandra Peneva
