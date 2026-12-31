# Touchline — Football Simulator

Touchline is a football management and match-simulation project. It combines a Django/DRF backend that owns the football world and simulation logic with a React/TypeScript frontend for the simulator and manager career experience.

This README is both the project guide and the development handover. It records the architecture, the important rules that are easy to miss, the features visible in the current branch, and the latest work completed.

> **Working branch:** `feature/full-spatial-match-engine`  
> **Default branch:** `prod`  
> **Repository:** https://github.com/keganXi/league

---

## Contents

- [Project at a glance](#project-at-a-glance)
- [Technology](#technology)
- [Repository layout](#repository-layout)
- [Features](#features)
- [Important domain rules](#important-domain-rules)
- [Dynamic player market value](#dynamic-player-market-value)
- [Backend API map](#backend-api-map)
- [Frontend map](#frontend-map)
- [Local development](#local-development)
- [Data and management commands](#data-and-management-commands)
- [Tests and validation](#tests-and-validation)
- [Latest implementation handover](#latest-implementation-handover)
- [Working agreements for future changes](#working-agreements-for-future-changes)

---

## Project at a glance

The application currently has two main ways to use it:

1. **Simulator mode** — browse the football world, view leagues and fixtures, run matches, and watch match events and analysis.
2. **Manager career mode** — create a manager, choose an eligible club, manage the squad and tactics, view the career dashboard, and scout players.

The backend is the source of truth for football data, player attributes, fixture state, match simulation, manager careers, scouting recommendations, and market valuation. The frontend presents those systems and calls the API.

## Technology

| Area | Technology |
|---|---|
| Backend | Python, Django 4.0.6, Django REST Framework |
| Database | PostgreSQL |
| Frontend | React 18, TypeScript, Create React App |
| Styling | Tailwind CSS |
| Client state | Zustand, React state/hooks |
| Browser persistence | localStorage and localForage |
| API communication | Fetch API |

The frontend dependencies and scripts are defined in `frontend/package.json`. Backend pinned packages are in `backend/football/requirements.txt`.

**Dependency setup note:** the current backend settings import `rest_framework` and `environ`, but the checked-in requirements file does not list the corresponding Django REST Framework and django-environ packages. A clean environment may therefore need those packages installed and the requirements file brought up to date before the server starts.

## Repository layout

```text
league/
├── backend/
│   └── football/
│       ├── football/          # Django project settings and root URLs
│       ├── clubs/             # Clubs, leagues, fixtures, tables, simulation APIs
│       ├── players/           # Players, attributes, form, transfers, scouting
│       ├── managers/          # Managers, career saves, tactics and career APIs
│       ├── game/              # Match engine, fixtures, squads and schemas
│       ├── news/              # Generated football news and analysis
│       ├── utilities/         # Shared season/date and token helpers
│       ├── requirements.txt
│       ├── Makefile
│       └── manage.py
└── frontend/
    ├── src/
    │   ├── api/               # Backend API clients and response types
    │   ├── components/
    │   │   ├── main-screens/  # Simulator screens
    │   │   ├── manager/       # Manager career screens
    │   │   ├── onboarding/    # Game mode and career setup
    │   │   └── watch-screens/ # Match viewing and analysis screens
    │   ├── routes/            # Match viewing routes
    │   ├── store/             # Zustand stores
    │   ├── storage/           # Browser persistence helpers
    │   └── utils/             # Frontend helpers and API URL config
    └── package.json
```

There is currently no root README on this branch; this file is intended to be the main project entry point.

## Features

The following features are represented in the current branch. Some areas have deeper backend logic than the frontend currently exposes; check the relevant component and API before assuming a feature is fully wired end-to-end.

### Simulator

- Game-mode selection: simulator or manager career.
- League tables and club overview screens, including Champions League qualification markers for the Premier League, La Liga and Bundesliga.
- Fixture creation, fixture lists, gameweek fixtures and results.
- Exhibition matches.
- Match simulation and the ability to skip simulation.
- Match viewing through a watch token.
- Match commentary, timeline, statistics, goal highlights and match report.
- Tactical setup and tactical/spatial replay views.
- League promotion and world reset endpoints.
- Season objectives and league-title/trophy handling.
- News and league analysis.
- Player awards, including player-of-the-month and Ballon d'Or endpoints.

### Manager career

- Manager profile creation, including optional profile image.
- Manager attributes: man management, game management, player development, tactical awareness, recruitment and influence.
- Club selection based on manager influence, with Championship and Bundesliga career clubs.
- Career creation and saved-career listing/deletion.
- Career dashboard with league position, fixtures, results and leaderboards.
- Squad screen with player attributes, traits, alternate positions, morale and fitness.
- Editable tactical draft with formation, starting XI, substitutes and team instructions.
- Scouting database with league, club, position, search, age and minimum-overall filters.
- Newsroom with separate Sky Sports analysis, talkSPORT debate coverage and X-style transfer journalist posts, driven by the simulated career world.
- Player style badges in the scouting results.
- Scouting results show the calculated market value rather than the legacy stored player value.
- Board trust and transfer-budget access are represented on the career model and updated by season review logic.
- Managerial Security Engine evaluates every club after completed league matches, escalates job pressure and rumours, performs mid-season/end-season reviews, and appoints replacements using manager quality, club influence (1–5), attraction and season-objective suitability.

### Managerial security and recruitment

- Every club's manager is assessed against the current season objective and league position after completed league matches.
- Three consecutive defeats trigger scrutiny, four trigger dismissal rumours, and six can trigger dismissal before a formal review.
- Mid-season reviews can dismiss managers for significant underperformance; end-season reviews tolerate a narrow six-point miss but penalise larger failures.
- Replacement candidates are ranked by overall quality (preferring a rating within ±0.2 of the outgoing manager), objective fit and willingness to join. Club influence uses the game's 1–5 scale and is translated into a manager-influence expectation rather than compared as if both values shared a scale.
- Simulated rumours and announcements are published through the existing News feed.

### Player and recruitment systems

- Attribute ratings with current rating and improvement values.
- Position and alternate-position data.
- Player traits and recent form.
- Transfer status and transfer records.
- Scouting runs, shortlists and position-specific recommendations.
- Position-fit, squad-need, age, form, potential proxy, affordability and club-influence logic in recruitment.
- Player style badges shared between the player model and scouting UI.

## Important domain rules

These rules affect calculations across the codebase. Preserve them when modifying related features.

### Player age is stored as a birth year

The `Player.age` database field is treated as a birth year in the existing player data, not a current age.

Use the current season start year to derive a player's age:

```python
current_age = max(15, season_year()["start"] - int(player.age))
```

The manager scouting endpoint converts requested age filters into birth-year bounds before querying. Do not compare the stored field directly with a requested age.

### Season dates come from the football world

Use `utilities.utils.season_year()` for the current simulation season. It reads the latest fixture season when fixtures exist and falls back to the calendar season when they do not.

Avoid independently deriving season years in feature code unless the feature explicitly requires calendar time.

### Player ratings are attribute relations

Player attributes are represented by related `AttributeRating` records. The effective rating is generally:

```python
attribute.overall()  # rating + improved
```

Position-specific overall calculations are not necessarily the same as a simple average of every attribute. Reuse the established position profiles or the player queryset's overall annotation when a feature needs a consistent player rating.

### Career tactics are drafts

`ManagerTacticsDraft` stores the manager's editable formation, starting XI, substitutes and team tactics. The API validates selected player IDs against the career club's current squad. Do not treat a saved draft as proof that a match has already been played using those tactics; inspect the match setup/simulation flow before changing that connection.

### Manager influence controls initial club access

The manager career club-options API currently offers English Championship clubs and calculates an eligibility threshold from the influence range of those clubs. The selected club is validated again when the career is started.

---

## Dynamic player market value

**This is the authoritative market valuation logic. Do not use `Player.value` as the current market value in UI/API features.**

Primary implementation:

- `backend/football/players/scouting.py`
  - `estimated_potential()`
  - `base_market_value()`
  - `_valuation_adjustments()`
  - `_market_valuation()`
  - `_estimated_upfront()`

Existing integration points include the recruitment/scouting recommendation engine, shortlist serialization, and club squad responses (`attach_market_valuations()` in `backend/football/clubs/views.py`).

### How the calculation works

1. **Ability** — use the player's position-appropriate overall rating, on the 0–10 scale.
2. **Estimated potential** — estimate development room from age. The default development room is 1.6 for age 18 or younger, 1.3 through age 20, 0.9 through age 22, 0.45 through age 24, and zero after that. This is a proxy; there is no requirement to treat it as a stored potential attribute.
3. **Priced ability** — include 20% of the estimated gap between current ability and potential.
4. **Base value** — apply an exponential ability curve:
   `£1,000,000 × 3.2^(priced ability − 5)`.
5. **Age multiplier** — apply the age bands in `base_market_value()`, followed by the market-wide age adjustment. A minimum baseline of £25,000 is enforced.
6. **Recent form adjustment** — use the average of the latest five form records; if no form exists, use 6.5.
7. **Ability adjustment** — add the ability premium for the player's current overall.
8. **Final value** — apply the combined form and ability multiplier, clamped between 0.70 and 1.50.

The calculation returns:

- `market_value` — current calculated value in GBP.
- `value_change_amount` — difference from the baseline.
- `value_change_percent` — percentage difference from the baseline.

The separate estimated upfront payment rate is **65%** of market value. This is used in recruitment/transfer estimates; it is not the same thing as the asking-price premium. A player marked `NOT_FOR_SALE` can receive a separate £20m premium in the scouting fee calculation.

### Important implementation guidance

- Reuse `_market_valuation()`; do not copy its formula into another view or component.
- Calculate age with `_age()` or the same season-aware rule.
- Use the latest five form records, ordered by descending gameweek. The default form is 6.5 if no records exist.
- For the shared recruitment valuation profile, use `_role_overall()` and `POSITION_GROUPS` from `players/scouting.py`.
- The manager scouting API returns `market_value` (and keeps `value` as a compatibility alias). The frontend should render `market_value`.
- The stored `Player.value` field is legacy/persisted data and must not be substituted for the dynamic calculation.

---

## Backend API map

The root URL configuration mounts these API groups:

| Prefix | Main responsibility |
|---|---|
| `/api/clubs/` | Clubs, tables, fixtures, match simulation, promotion and world reset |
| `/api/players/` | Player lists, player tables, updates, transfers, shortlists and awards |
| `/api/managers/` | Manager profiles and manager career workflow |
| `/api/news/` | News data |

### Manager career endpoints

Defined in `backend/football/managers/urls.py`:

| Endpoint | Purpose |
|---|---|
| `GET /api/managers/` | List/query managers |
| `POST /api/managers/create/` | Create a manager profile |
| `GET /api/managers/career/clubs/` | Return clubs eligible for a manager |
| `POST /api/managers/career/start/` | Start a career with a manager and club |
| `GET /api/managers/career/saves/` | List career saves |
| `DELETE /api/managers/career/saves/<id>/` | Delete a career save |
| `GET /api/managers/career/squad/` | Return the current career squad |
| `GET /api/managers/career/dashboard-data/` | Return career dashboard data |
| `GET /api/managers/career/scouting/` | Search the player database |
| `GET /api/managers/career/next-fixture/` | Return the next unplayed career-club fixture |
| `GET/PUT /api/managers/career/tactics/` | Read/save the tactical draft |

The manager scouting API accepts filters including `league`, `club_id`, `search`, `position`, `min_age`, `max_age` and `min_overall`.

---

## Frontend map

### Application entry and navigation

- `frontend/src/App.tsx` — selects simulator or manager career mode, restores the active manager session from localStorage, and switches between major screens.
- `frontend/src/components/Navbar.tsx` — simulator navigation.
- `frontend/src/routes/watch.tsx` and `watch-fixtures.tsx` — match-watch routes.

### Onboarding

- `GameStart.tsx` — choose a game mode or open saved careers.
- `ManagerSetup.tsx` — create the manager profile.
- `ClubSelection.tsx` — select an eligible club and start the career.
- `CareerSaves.tsx` — resume or delete saved careers.

### Manager screens

- `ManagerHome.tsx` — career overview/dashboard.
- `ManagerSquad.tsx` — squad information.
- `ManagerTactics.tsx` — formation, team selection and tactical draft.
- `ManagerScouting.tsx` — player search and market values.
- `ManagerNews.tsx` — career newsroom with Sky Sports, talkSPORT and X transfer-feed views.
- `PlayerStyleBadges.tsx` — shared player-style badge display.

### Simulator and match-watch screens

- `components/main-screens/` — overview, exhibition, fixtures, settings, shortlists and skip simulation.
- `components/watch-screens/` — commentary, highlights, match report, statistics, tactical setup/replay, spatial replay and timeline.

### API and state

- `frontend/src/api/` contains the API clients. Manager career API types and calls are in `api/manager.ts`.
- `frontend/src/store/` contains Zustand stores for clubs, fixtures, managers, matches, news, players, shortlists and tables.
- `frontend/src/storage/` contains browser storage helpers.
- `frontend/src/utils/utils.ts` contains shared frontend URL and presentation helpers.

---

## Local development

### Backend

The Django project is in `backend/football/`.

1. Create and activate a Python virtual environment.
2. Install the backend requirements, and ensure the missing settings dependencies noted above are installed.
3. Create `backend/football/.env` with the database and secret settings.
4. Create/configure a PostgreSQL database and apply migrations.
5. Start Django from the backend project directory.

Environment variables read by `football/settings.py`:

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DB_NAME` | PostgreSQL database name |
| `DB_HOST` | PostgreSQL host |
| `DB_PORT` | PostgreSQL port |
| `DB_USER` | PostgreSQL user |
| `DB_PASSWORD` | PostgreSQL password |
| `CORS_ALLOWED_ORIGINS` | Allowed frontend origin; defaults to localhost:3000 |
| `CSRF_TRUSTED_ORIGINS` | Trusted frontend origin; defaults to localhost:3000 |

Example commands (run from `backend/football/`):

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

The settings file currently sets `DEBUG = True` and allows localhost hosts. Review those settings before deploying.

### Frontend

Run from `frontend/`:

```bash
npm install
npm start
```

The Create React App development server normally serves the frontend at http://localhost:3000. The API base URL is configured through `frontend/src/utils/utils.ts`; check that file when connecting the frontend to a different backend host.

Useful scripts:

```bash
npm start
npm test
npm run build
```

---

## Data and management commands

Backend management commands are in each app's `management/commands/` directory.

Commands visible in the current codebase include:

- `club_data` — load/create club data.
- `player_data` — load/create player data.
- `manager_data` — load/create manager data.
- `create_exhibition` — create an exhibition match.
- `create_fixtures_data` — create fixture data for the Premier League, Championship, La Liga and Bundesliga.
- `objective` — generate/update season objectives.
- `play_all` — run the configured match simulation batch.
- `clear_news` — clear generated news.

The backend Makefile includes shortcuts such as `make runserver`, `make test`, `make shell`, `make create_clubs`, `make match` and `make fixtures`. Check the Makefile before relying on a shortcut; some commands invoke `python3` directly rather than the configured virtualenv interpreter.

---

## Tests and validation

Backend tests are distributed across the Django apps, including:

- `players/tests/test_scouting.py`
- `players/tests/tests_models.py`
- `clubs/tests/tests_api.py`
- `clubs/tests/tests_models.py`
- `game/match_engine/test_*.py`
- `game/test_*.py`

Frontend tests use the Create React App/Jest test runner.

Run backend tests from `backend/football/`:

```bash
python manage.py test
```

Run frontend tests from `frontend/`:

```bash
npm test
```

Build the frontend with:

```bash
npm run build
```

**Validation status for the latest changes:** GitHub files were inspected after each update, but the backend test suite and frontend build have not been run in this working session. Do not assume they pass until executed.

---

## Latest implementation handover

**Branch:** `feature/full-spatial-match-engine`

### Work already completed before the market-value update

1. **Scouting age correction**
   - The stored player age is a birth year.
   - The manager scouting endpoint now converts age filters to birth-year ranges and returns calculated player age.
   - Commit: `00f1909a822f953617e33504c1a132521a1f67bc`.

2. **Developer diagnostics removed from scouting**
   - Removed temporary backend diagnostic helpers, SQL/debug payloads and diagnostic logging.
   - Removed frontend console diagnostics and the visible diagnostics panel.
   - Kept the scouting filters, player count and player results.
   - Commits: `c6513da0732a23a1aa4d8249352a31aff9b977f1`, `0c42b83d0a3d8632bba4a6f366fbc24fea881f40`, `fc27c10b094966aaffce6b3377040570b38c6485`.

3. **Player-style badges added to scouting**
   - Reused `players/style_badges.py` for backend badge rules.
   - Reused `PlayerStyleBadges.tsx` for the frontend display.
   - Badges are shown beside player names. Club logos were not the requested badges and the temporary club-logo change was reverted.
   - Commits: `559d3b375c9ff67add2d65e00290ab1c889cbe35`, `8fe324d131420cd22d777a59e9b2f614ae3d122e`, `cf9a6c3c16d8b78fd6ec72b0f7d579501ab4c5f9`.

### Latest changes in this handover

4. **Manager scouting now uses dynamic market value**
   - Found the shared valuation model in `players/scouting.py`.
   - Changed `CareerScoutingAPI` to calculate market value using the shared role-based valuation, the player's current age and the latest five form records.
   - The endpoint returns `market_value`, `value_change_amount`, `value_change_percent` and `form_rating`. The legacy `value` response key remains as an alias for compatibility; it no longer reads `player.value`.
   - Updated the TypeScript scouting player type.
   - Updated the scouting table to render `player.market_value`.
   - Commits:
     - `926e543cd3baf50dc41b249c9e2ff2527802bd35` — calculate dynamic market valuation in the manager scouting API.
     - `c1341c0cafc6865895788f7e26ff319f91710f8d` — align the form window with the shared latest-five-form valuation rule.
     - `ac372d9c1008a9b24f7fd0e77fd9353af6a48cf6` — update TypeScript response types.
     - `440b57517ad669107e4773fb656dc8804c3d357a` — render the calculated market value in the scouting table.

### Where to continue

- Start with the current branch head and inspect the relevant files before editing; do not assume this README is newer than the source code.
- For market valuation changes, start at `backend/football/players/scouting.py`, then check all API consumers.
- For manager scouting UI changes, inspect `backend/football/managers/views.py`, `frontend/src/api/manager.ts` and `frontend/src/components/manager/ManagerScouting.tsx`.
- For player style badges, keep the backend rules in `players/style_badges.py` and the frontend rendering in `PlayerStyleBadges.tsx`.
- The last verified code change before this README was commit `440b57517ad669107e4773fb656dc8804c3d357a`. This README is being added after it.

---

## Current branch handover — Bundesliga and Champions League integration

**Working branch:** `feature/full-spatial-match-engine`

### Bundesliga career integration

The seeded Bundesliga dataset contains exactly 18 active clubs.

- Added Bundesliga to initial fixture seeding and the in-game create-all-fixtures endpoint. The latter validates the 18-club competition size.
- The double round-robin scheduler generates 34 gameweeks and 306 domestic fixtures.
- Added Bundesliga to career club eligibility alongside the existing Championship pool.
- Added Bundesliga to the match/player Pydantic schemas so Bundesliga club and player names validate during match simulation.
- Added Bundesliga league-title honours, Player of the Month and Manager of the Month processing, and the 34-gameweek match-importance scale.
- Exposed Bundesliga in the fixture browser and marked positions 1–5 as Champions League places in both simulator and career league tables.
- AI transfer and loan market processing is invoked for Bundesliga rounds; the existing global listing/buyer logic supports cross-league activity.

### Champions League career integration

- Starting a career creates one shared Champions League season with five entrants each from the Premier League, La Liga and Bundesliga. Selection weighs squad strength, league objective rank and club influence/reputation.
- The league phase has 15 clubs, 60 fixtures, eight different opponents per club, and a balanced four home/four away schedule. Nine matchdays are used because the 15-team field is odd. Each matchday is split across Tuesday and Wednesday (four fixtures Tuesday/three Wednesday for the eight seven-game rounds; two/two for the final four-game round).
- The top eight qualify directly for the quarter-finals; there is no playoff round.
- Quarter-finals and semi-finals are two-legged ties. Quarter-final legs are scheduled in February; semi-final legs in May; the single-match final is scheduled for late May.
- Aggregate ties level after both legs are resolved by the better league-phase seed. This is a deterministic fallback rather than a penalty shootout.
- Match completion advances the knockout rounds and records the winner/manager in the existing league-trophy honours system.
- FA Cup and Carabao Cup rounds are distributed across Tuesday and Wednesday. Each tie is assigned to the less-loaded day where possible, and the scheduler checks existing fixtures for both clubs across league and cup competitions before placing it. All ties in a round stay within the same Tuesday/Wednesday pair; if either day cannot accommodate every tie, the round moves to the next pair.
- Added a career Champions League API and calendar/next-fixture integration. The career overview shows a compact European campaign summary and upcoming European fixtures, not the full league-phase table. The calendar has an independent `Champions League` filter so UCL fixture dates can be toggled on/off alongside domestic leagues and cup fixtures. The Competition Centre `Select league` dropdown includes UEFA Champions League when the season has UCL fixtures; choosing it loads the shared 15-club league-phase table, with the top eight highlighted for direct quarter-final qualification. UCL remains excluded from domestic league calculations and transfer-hub filters.

### Career competition statistics
- xG and xA are averages rather than cumulative totals: player values are divided by appearances, and team values by matches played. Goals, assists and other counting statistics remain cumulative.

- Added a competition analytics panel to Career Dashboard → League & fixtures, separate from the single-match statistics shown in live watch.
- The competition dropdown includes the manager's league, the Champions League when available, and cup competitions in which the career club participates (including the FA Cup, Carabao Cup and selected pre-season cups).
- Team rankings and player rankings aggregate completed-fixture PlayerMatchPerformance records for the selected competition. Rankings include goals, assists, xG, xA, shots, passing accuracy, possession, chances created, progressive passes/carries, tackles, interceptions and saves.
- Competition stats remain scoped to the selected competition; cup fixtures are not mixed into domestic league tables or league player rankings.
### Career match statistics

- Added a collapsible match-statistics panel to the shared match-watch route, so it is available in both career and standalone simulator matches.
- It reuses the existing match payload and displays possession (the same pass-share calculation used by MatchReport), xG, xA, shots, shots on target, passing/crossing accuracy, chances created, corners, saves, tackles, interceptions, progressive passes/carries and successful dribbles.

### Validation status

- Added a schedule test covering the 15-team, 60-fixture, eight-opponent and 4-home/4-away invariants.
- Source files were re-fetched after edits, but the Django test suite and frontend build have **not** been run in this session.
- Added migration `clubs/0011_alter_leaguetrophy_league_choices.py` for Champions League/Bundesliga trophy choices and `players/0023_alter_playerawards_title.py` for the Bundesliga Player of the Month choice.

### Next steps

- Run `python manage.py makemigrations --check` to confirm migration state, then run `python manage.py migrate`.
- Run the backend tests and frontend build.
- Validate a fresh career locally: Bundesliga has 18 clubs/306 fixtures; all three UCL entrant pools have five clubs; the league phase has 60 fixtures; knockout progression and trophy recording work; career match statistics render correctly.
- Check live cross-league transfer and loan negotiations in a running career.

### Player of the Month coverage across career leagues

- The career dashboard's player-award history includes Player of the Month records for the Premier League, Championship, La Liga and Bundesliga, matching the four leagues supported by the monthly award processor.
- The league shown on each award-history item is taken from the award's title, so it remains tied to the competition in which the award was won even if the player's club changes later.

### Academy prospect portraits

- The backend academy API includes an `image` URL for every prospect, built from Django's configured static URL.
- The frontend renders the returned `prospect.image` value; it does not hardcode the backend host or portrait path.
- Django serves the shared pre-generated portrait at `/static/players/images/pre_gen_faces/pre-gen.png`. Academy prospect records remain unchanged, so no image field or database migration is required.

### Competition xG and xA averages

- Competition player xG and xA rankings now show per-appearance averages, dividing each player's competition totals by their appearances.
- Team xG and xA rankings show per-match averages, dividing each team's totals by the number of competition fixtures represented in its match-performance records.
- Goals, assists, shots and other counting metrics remain cumulative totals.
- Dashboard labels explicitly identify xG as an average per match and xA as an average per appearance.

## Working agreements for future changes

- Work on `feature/full-spatial-match-engine` unless the user explicitly chooses another branch.
- Inspect the current branch version of every relevant file before making changes.
- Prefer reusing existing domain logic over introducing duplicate calculations.
- Treat the backend as the source of truth; keep TypeScript API interfaces aligned with backend response shapes.
- Avoid reintroducing temporary developer diagnostics, raw SQL output, console logging or debug panels into normal user-facing screens.
- Preserve existing features and data contracts unless the requested change requires altering them.
- After editing, re-fetch the changed GitHub files and verify the expected code is present.
- Be explicit about whether tests/builds were actually run. Never report a passing test or build without running it.
- Keep this README's feature list and latest handover section updated when significant features or architectural decisions change.

### Live match management — resumable simulation foundation

- Added serializable engine checkpoints at safe action boundaries. Checkpoints retain the match minute, possession-side orientation, ball target, through-ball state, pass context, manager review state, spatial/assist context and player fatigue clocks so later requests can resume the same match without resetting those systems.
- Added `advance_match_engine()` to advance a match in bounded chunks while retaining the existing action-resolution engine.
- Added persisted live-session fields to `SeasonFixture` and migrations `0004_live_match_session` and `0005_live_match_career`; each session is bound to its career save.
- Career live matches advance in approximately one in-game-minute chunks. Existing full-time accounting runs after the final chunk.
- Reopening a career fixture restores the saved match session and timeline.
- Added a manager-action endpoint for substitutions, formation changes, team tactics and individual player roles. It validates career/fixture ownership, substitution limits, re-entry and positional eligibility.
- Human-controlled teams are excluded from autonomous manager reviews and AI substitutions; the opposing team remains AI-managed.
- Connected the match-watch screen to the chunk endpoint and added editable controls to the responsive matchday modal. Changes are stored against the next safe engine checkpoint.
- Added unit tests for checkpoint creation and restoration of possession/action context.
- The matchday modal is constrained to the viewport and scrolls internally on smaller screens.

**Validation status:** the changes have been committed, but backend tests and the frontend production build have not yet been run in this environment. Apply the new migration before testing live career matches.


### Career newsroom

- Added a News entry to the manager workspace sidebar and a dedicated newsroom screen.
- Sky Sports displays season-aware league analysis with the requested pundit panel and includes generated transfer stories.
- talkSPORT presents the same career-world storylines in a more conversational debate layout with the requested panel roster.
- The X-style feed turns generated transfer news into short journalist posts attributed in rotation to Fabrizio Romano, Samuel Luckhurst, David Ornstein and Florian Plettenberg.
- These are simulated career-world media items, not live external feeds or real statements from the named journalists and pundits. The workspace uses the existing `/api/news/all/` and `/api/news/league-analysis/` endpoints; no external social/news API credentials are required.

### Global football-world reset

- Added a destructive **Reset entire football world** action to the manager dashboard.
- The dashboard opens a confirmation dialog and requires the exact phrase `RESET WORLD` before submitting.
- While the reset request runs, a full-screen Touchline loading view blocks further interaction and shows an indeterminate animated progress bar; it does not display a fabricated completion percentage because the endpoint does not report incremental progress.
- The existing backend reset service deletes generated football-world data and regenerates clubs, players, managers, fixtures and league objectives from the checked-in datasets, inside a database transaction.
- Career saves, tactical drafts, manager match records, manager awards, transfers, scouting records, player form/stat records, news, fixtures, tokens and season objectives are cleared through their model relationships and explicit cleanup.
- Django users, authentication/session data, migrations and application configuration are preserved.
- The reset endpoint remains protected by Django session authentication and `IsAdminUser`; the browser request sends session credentials and the CSRF token. A Django staff account is required.
- After a successful reset, the dashboard displays the regenerated record counts and returns the user to the start screen.
- Commits: `2f0bd3d1bbc22ae9fa493289b90b27ad6fc7e05b` (API client) and `ac1c2434207bf250cace741aed9ce83ce32c3725` (dashboard action).
- Validation status: GitHub files were re-fetched after editing. Frontend build and backend tests have not been run.


### Roaming attacking midfielders and movement fatigue

- CAM, LAM and RAM players default to the `roam` attacking-movement instruction unless an individual tactical instruction explicitly overrides it.
- While in possession, roaming attacking midfielders evaluate open pockets across both half-spaces and wide channels, as well as deeper support and advanced positions. Their vision, positioning, passing, dribbling, shooting and speed influence the quality and direction of their movement.
- Roaming CAMs receive a modest additional priority as passing options, strengthened by their movement intent and vision/positioning attributes.
- Spatial movement now consumes stamina in proportion to distance and movement intensity, with fitness reducing the cost. Sub-tick precision is retained so small costs accumulate instead of disappearing through per-tick rounding.
- Added spatial tests for lateral roaming, the default CAM movement instruction and off-ball movement fatigue.
- Validation status: source and test changes were pushed, but Django tests have not been run in this environment.

### AI academy promotion age guard

- Fixed AI squad-depth recruitment selecting academy prospects using `age__gte=16`. The academy model stores `age` as a birth year, so that filter incorrectly admitted U15 players and caused `promote_academy_prospect()` to raise a `ValueError` during calendar market processing.
- AI recruitment now filters for birth years at or before `season_start - 16`, allowing U16-U18 prospects only. U15 prospects remain in the academy.
- Commit: `e38f935462401fc86f2f08064fdf9438f7c70492`.
- Validation: source was updated on the working branch; the Django test suite and a live AI market/calendar simulation have not been run.

### Post-match statistics tab

- Removed the expandable Match statistics panel from the live watch screen so the pitch, scoreboard and commentary remain the focus during play.
- Moved its full team comparison into a dedicated **Stats** tab in the full-time Match report, alongside the existing Report tab. It is only available after the match is completed.
- Preserved possession, xG, xA, assists, shots, shots on target, passes and accuracy, crosses and accuracy, chances created, corners, saves, tackles, interceptions, progressive passes/carries and successful dribbles.
- Commits: `9740816b3f54085643d6152dd5f218ab5966c747` (remove live panel), `000790bd26b529ac00eabddb2c3554891142c633` (add post-match Stats tab).
- Validation: changed files were re-fetched and checked for the expected component references. The frontend production build and tests have not been run.

### Manager honours lookup correction

- Fixed the manager API's filtered queryset so manager-ID and club-ID filters are mutually exclusive. Previously, requesting a manager by ID also included every manager whose club was null, which could cause the trophy cabinet to select the wrong manager and display an empty or unrelated honours history.
- The trophy cabinet now explicitly selects the returned record whose ID matches the requested manager ID instead of blindly using the first result.
- Added backend regression tests for manager-ID and club-ID filtering.
- Validation: source files were re-fetched after editing. The Django test suite and frontend build have **not** been run in this session.

### Monthly honours calendar-year display correction

- Manager of the Month records store `start` and `end` as the season's start/end years (for example, 2026/2027), while `month` stores the actual calendar month.
- The trophy cabinet previously displayed `end` as though it were the award's calendar year. This made July–December awards appear one year too late (for example, September 2026 appeared as September 2027).
- The cabinet now derives the calendar year from the month: July–December use the season start year; January–June use the season end year. Monthly honours are also sorted by their actual calendar month.

### Career dashboard query-efficiency pass

- The career dashboard previously prefetched every season's player career-stat and form records, then filtered historical records in Python for the active season.
- The dashboard now prefetches only `PlayerSeasonStats` and `PlayerForm` records belonging to the active simulation season. The latest five current-season form records are read from that filtered prefetch.
- The competition-statistics query now materializes the selected competition's completed fixture IDs once and reuses that list, rather than evaluating the fixture queryset again for the response count.
- Competition performance rows are streamed in batches of 500 instead of retaining the full queryset's model instances in memory. The unnecessary database ordering was removed because the returned leaderboards apply their own explicit rankings.
- Removed unused home/away joins from the played-fixture query used only to calculate league standings.
- These changes preserve the existing response structure and statistical calculations; they reduce historical data loaded, unnecessary database work, and peak memory during competition-stat aggregation.
- Commit: `22a912625ff77afc7a024dde5a4382da6524aa3f`.
- Validation: changed backend source was re-fetched and inspected. Django tests, query-count measurements and a frontend build have **not** been run. Benchmark before and after with representative career data before claiming a measured speed-up.
- The simulator-wide `LeagueTableAPI` also previously called `Club.table()` separately for every club. That method issued repeated fixture aggregates/counts and season lookups per club. The API now loads the clubs once, streams the selected season's played league fixtures once, and calculates both sides' standings in one pass; points deductions are fetched in one grouped lookup. This removes the per-club query pattern without changing the table's points/goal-difference ordering.
- Commit: `667bb9ac952029a7c6b20ce0dc0c0a01c0ec8adc`.



### Dashboard league-table and fixture query optimisation

- The manager dashboard's domestic league standings now use database-side grouped aggregates for home and away results instead of loading every played fixture into Python. The database calculates games played, wins, draws, losses, goals for/against and points; the API combines the two compact grouped result sets and retains the existing points-deduction and tie-break rules.
- Fixture querysets now select only the fields displayed by the dashboard (fixture identifiers/gameweek/scores/status, club names and images, and watch token), while retaining the existing related-object joins. This avoids fetching unused columns from fixture, club and watch-token rows.
- These changes use Django's ORM aggregation/projection, which compiles to SQL and remains compatible with the project's configured database. Raw handwritten SQL was not necessary for these two query paths.
- Competition-wide player/team statistics are still calculated by the existing dashboard endpoint, and changing the statistics competition still triggers that endpoint. Separating that workload into its own endpoint remains a follow-up optimisation; this change does not claim to have removed that cost.
- Commits: `7df5959138a36a51e7bd1349ac26a0ce638918d3` (SQL-side standings aggregation), `f33c717a9afdfb4d1b438d1371273abdcd84c26d` (fixture field projection).
- Validation: source changes were re-fetched and inspected. Django tests, query-count checks, execution-time benchmarks and a frontend build have not been run. Compare dashboard response time and SQL query plans using representative career data before claiming a measured speed-up.

### Completed-match player performance popups

- The manager matchday squad's player-name popup now receives an explicit completed-match flag from the full-time clock.
- Once full time is reached, the popup adds that player's actual match rating, minutes, goals, assists, shots, passes, tackles and interceptions. Goalkeepers also see their saves.
- These figures use the per-player match statistics already populated by the match engine (`*_stat` fields); they are not confused with the player's underlying attribute ratings. Before full time, the popup retains its existing live/pre-match attribute view and does not show incomplete final statistics.
- Commit: `1aa61e672a299a44f0fa20f8617fb986fb635b7e`.
- Validation: source was re-fetched and checked. TypeScript build and manual completed-match verification have not been run.

 
### Match form — defenders beaten by dribbles

- A successful dribble awards the attacker their position-weighted dribbling form and deducts `0.025` form from the defender who was beaten (previously `0.015`). This makes the defensive failure visible in the defender's match form rather than penalising the attacker for the defender losing the duel.
- A successful tackle continues to reward the defender and apply the existing `0.025` penalty to the attacker who loses possession.
- Added a focused regression test covering a striker completing a dribble against a centre-back.
- Validation: source and test changes were committed; the Django test suite has not been run in this session.
