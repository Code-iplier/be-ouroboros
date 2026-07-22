# Engineering Colleges Backend (be-ouroboros)

Backend REST API for managing and reviewing engineering colleges in India. Powers the [engineering-colleges.ai](https://engineering-colleges.ai) platform with institution rankings, a dual review system (verified + anonymous), JEE Main cutoff data, and an admin verification workflow.

## Features

- **Institution Management** — CRUD for engineering colleges with statistics and university metadata
- **Institution Rankings** — NIRF, QS World, and Times of India rankings per institution per year
- **Dual Review System** — Verified reviews (backed by document proof) and anonymous reviews
- **JEE Main Cutoff Data** — Round-wise, category-wise cutoff ranks per college+course, with nullable rounds for colleges that don't participate in all rounds
- **User Authentication** — JWT RS256 with access/refresh token flow, bcrypt password hashing
- **Admin Verification Workflow** — Document-based review verification with approve/reject lifecycle
- **Search & Filtering** — Full-text search, state-based filtering, pagination, and sorting
- **Structured Logging** — JSON logs in production, colored console in development (structlog)
- **CI/CD Pipeline** — 5-stage GitHub Actions pipeline with linting, type-checking, security scanning, and Docker builds

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| Web Framework | FastAPI (async) |
| Database | MySQL 8.0 |
| DB Driver | aiomysql (async connection pool, raw SQL — no ORM) |
| Authentication | JWT RS256 (PyJWT + cryptography) |
| Password Hashing | bcrypt (12 salt rounds) |
| Validation | Pydantic v2 + pydantic-settings |
| Logging | structlog |
| Testing | pytest + pytest-asyncio + pytest-cov |
| Linting | Black, isort, mypy, pylint, bandit, flake8 |
| Containerization | Docker + Docker Compose |
| CI/CD | GitHub Actions |

## Project Structure

```
be-ouroboros/
├── app/
│   ├── main.py                 # FastAPI app factory, lifespan, middleware, routers
│   ├── config.py               # Pydantic Settings (all env vars)
│   │
│   ├── api/                    # Route handlers (presentation layer)
│   │   ├── auth.py             # POST /auth/signup, /auth/login, /auth/refresh, GET /auth/me
│   │   ├── institutions.py     # CRUD /institutions/*
│   │   ├── reviews.py          # CRUD /reviews/*
│   │   ├── admin.py            # PATCH /admin/verifications/*
│   │   ├── cutoffs.py          # CRUD /cutoffs/*
│   │   ├── rankings.py         # CRUD /rankings/*
│   │   └── health.py           # GET /health, GET /
│   │
│   ├── services/               # Business logic layer
│   │   ├── auth_service.py
│   │   ├── institution_service.py
│   │   ├── review_service.py
│   │   ├── admin_service.py
│   │   ├── cutoff_service.py
│   │   └── ranking_service.py
│   │
│   ├── repositories/           # Data access layer (Repository Pattern, raw SQL)
│   │   ├── user_repo.py
│   │   ├── institution_repo.py
│   │   ├── review_repo.py
│   │   ├── verification_repo.py
│   │   ├── cutoff_repo.py
│   │   └── ranking_repo.py
│   │
│   ├── models/                 # Pydantic request/response schemas
│   │   ├── auth.py
│   │   ├── common.py
│   │   ├── institution.py
│   │   ├── review.py
│   │   ├── cutoff.py
│   │   └── ranking.py
│   │
│   ├── middleware/
│   │   ├── auth_middleware.py   # JWT Bearer extraction, get_current_user dependencies
│   │   └── logging_middleware.py
│   │
│   ├── security/
│   │   ├── jwt_util.py         # RS256 token generation/validation
│   │   └── password_util.py    # bcrypt hash/verify
│   │
│   ├── core/
│   │   ├── database.py         # aiomysql async connection pool (singleton)
│   │   └── logging.py          # structlog configuration
│   │
│   └── utils/
│       ├── helpers.py          # UUID gen, email validation, pagination, masking
│       └── exceptions.py       # Custom exception hierarchy
│
├── migrations/                 # SQL migration files (run in order)
│   ├── 001_init.sql            # Schema: all tables + indexes
│   ├── 002_populate_courses.sql
│   ├── 003_populate_states.sql
│   ├── 004_add_cutoffs_and_university.sql
│   └── 005_move_rankings.sql
│
├── scripts/
│   ├── run_migrations.py       # Async migration runner
│   ├── seed_database.py        # Sample institution data
│   └── generate_jwt_keys.py    # RSA key pair generator
│
├── tests/
│   ├── conftest.py             # Fixtures: client, auth_headers, test data
│   ├── unit/                   # Password, JWT, helper tests
│   └── integration/            # Auth endpoint tests
│
├── .github/workflows/
│   └── deploy.yml              # 5-stage CI/CD pipeline
│
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
└── requirements-dev.txt
```

## Architecture

The project follows a **4-layer architecture** with clear separation of concerns:

```
API Layer (routes)  -->  Service Layer (business logic)  -->  Repository Layer (raw SQL)  -->  MySQL
```

- **API Layer** — FastAPI route handlers, request/response parsing, HTTP status codes
- **Service Layer** — Business logic, validation rules, orchestration
- **Repository Layer** — Direct SQL queries via aiomysql, connection pool management
- **Core Layer** — Infrastructure (database pool, logging)

Key design decisions:
- **No ORM** — Raw SQL with aiomysql for full query control
- **Singleton connection pool** — Stored in a class variable, shared across all requests
- **Soft deletes** — All entities use `is_active`/`is_deleted`/`deleted_at` instead of hard deletes
- **Denormalized aggregates** — `review_count`, `avg_rating`, `verified_review_count` on institutions for read performance
- **Custom exception hierarchy** — `ApplicationError` base with typed subclasses, global JSON error handler

## Database Schema

### Table: `users`

User accounts with profile data for verified reviews.

| Column | Type | Notes |
|---|---|---|
| `id` | VARCHAR(36) PK | UUID v4 |
| `email` | VARCHAR(255) UNIQUE NOT NULL | |
| `password_hash` | TEXT NOT NULL | bcrypt |
| `full_name` | VARCHAR(100) NOT NULL | |
| `college_id` | VARCHAR(36) FK -> institutions | For verified reviews |
| `graduation_year` | INT NULL | YYYY |
| `degree_type` | ENUM | B.Tech, M.Tech, B.E, ME, Diploma, Other |
| `is_active` | BOOLEAN DEFAULT TRUE | Soft delete |
| `email_verified` | BOOLEAN DEFAULT FALSE | |
| `created_at` | DATETIME | UTC |
| `updated_at` | DATETIME | UTC, auto-updates |

### Table: `courses`

Engineering courses offered across institutions.

| Column | Type | Notes |
|---|---|---|
| `id` | VARCHAR(36) PK | UUID v4 |
| `name` | VARCHAR(100) UNIQUE NOT NULL | e.g. "Computer Science & Engineering" |
| `code` | VARCHAR(10) UNIQUE NOT NULL | e.g. "CSE" |
| `description` | TEXT NULL | |
| `is_active` | BOOLEAN DEFAULT TRUE | |
| `created_at` | DATETIME | |
| `updated_at` | DATETIME | |

**Seed data:** 20 courses (CSE, IT, ECE, EE, ME, CE, AE, AI, IoT, etc.)

### Table: `states`

Indian states and union territories.

| Column | Type | Notes |
|---|---|---|
| `id` | VARCHAR(36) PK | UUID v4 |
| `name` | VARCHAR(50) UNIQUE NOT NULL | |
| `state_code` | VARCHAR(2) UNIQUE NOT NULL | ISO 3166-2 |
| `region` | VARCHAR(50) NULL | North, South, East, West, Northeast |
| `is_active` | BOOLEAN DEFAULT TRUE | |
| `created_at` | DATETIME | |
| `updated_at` | DATETIME | |

**Seed data:** 36 Indian states and UTs across 6 regions.

### Table: `institutions`

Engineering colleges — the core table.

| Column | Type | Notes |
|---|---|---|
| `id` | VARCHAR(36) PK | UUID v4 |
| `name` | VARCHAR(255) NOT NULL | |
| `acronym` | VARCHAR(50) NULL | e.g. "IIT-B" |
| `state_id` | VARCHAR(36) FK -> states NOT NULL | |
| `district` | VARCHAR(100) NOT NULL | |
| `city` | VARCHAR(100) NOT NULL | |
| `established_year` | INT NOT NULL | YYYY |
| `website` | VARCHAR(255) NULL | Official college website |
| `ranking_score` | DECIMAL(5,2) DEFAULT 0.0 | 0-100 |
| `rank_position` | INT DEFAULT 999999 | |
| `college_type` | ENUM NOT NULL | Government, Private, Deemed, Central |
| `affiliation` | VARCHAR(100) NULL | University/board affiliation |
| `university_name` | VARCHAR(255) NULL | Parent/granting university |
| `placement_rate` | DECIMAL(5,2) NULL | Percentage |
| `average_package` | DECIMAL(8,2) NULL | LPA |
| `student_count` | INT NULL | |
| `faculty_count` | INT NULL | |
| `course_count` | INT UNSIGNED DEFAULT 0 | Denormalized |
| `review_count` | INT UNSIGNED DEFAULT 0 | Denormalized |
| `verified_review_count` | INT UNSIGNED DEFAULT 0 | Denormalized |
| `avg_rating` | DECIMAL(3,2) DEFAULT 0.0 | Denormalized (0-5) |
| `is_active` | BOOLEAN DEFAULT TRUE | |
| `deleted_at` | DATETIME NULL | Soft delete marker |
| `created_at` | DATETIME | |
| `updated_at` | DATETIME | |

### Table: `college_courses`

Many-to-many: institutions <-> courses, with per-course ranking data.

| Column | Type | Notes |
|---|---|---|
| `id` | VARCHAR(36) PK | UUID v4 |
| `college_id` | VARCHAR(36) FK -> institutions NOT NULL | |
| `course_id` | VARCHAR(36) FK -> courses NOT NULL | |
| `course_rank_score` | DECIMAL(5,2) DEFAULT 0.0 | Per-college course rank |
| `placement_rate` | DECIMAL(5,2) NULL | Per-course placement rate |
| `average_package` | DECIMAL(8,2) NULL | Per-course average package |
| `jee_main_cutoff` | INT NULL | General JEE Main rank cutoff |
| `year` | INT NULL | Admission year (YYYY) |
| `is_active` | BOOLEAN DEFAULT TRUE | |
| `created_at` | DATETIME | |
| `updated_at` | DATETIME | |

**Unique constraint:** `(college_id, course_id, year)`

### Table: `reviews`

User reviews for institutions (both verified and anonymous).

| Column | Type | Notes |
|---|---|---|
| `id` | VARCHAR(36) PK | UUID v4 |
| `college_id` | VARCHAR(36) FK -> institutions NOT NULL | |
| `user_id` | VARCHAR(36) FK -> users NULL | NULL for anonymous |
| `is_anonymous` | BOOLEAN DEFAULT FALSE | |
| `is_verified` | BOOLEAN DEFAULT FALSE | TRUE if document verified |
| `title` | VARCHAR(200) NOT NULL | |
| `content` | TEXT NOT NULL | |
| `rating` | DECIMAL(3,2) NOT NULL | 1.0 - 5.0 |
| `academics_rating` | DECIMAL(3,2) NULL | 1-5 |
| `infrastructure_rating` | DECIMAL(3,2) NULL | 1-5 |
| `placement_rating` | DECIMAL(3,2) NULL | 1-5 |
| `campus_life_rating` | DECIMAL(3,2) NULL | 1-5 |
| `fees_rating` | DECIMAL(3,2) NULL | 1-5 |
| `course_id` | VARCHAR(36) FK -> courses NULL | Course being reviewed |
| `batch_year` | INT NULL | Graduation year |
| `helpful_count` | INT UNSIGNED DEFAULT 0 | |
| `status` | ENUM DEFAULT 'approved' | pending, approved, rejected |
| `rejection_reason` | TEXT NULL | |
| `is_deleted` | BOOLEAN DEFAULT FALSE | Soft delete |
| `deleted_at` | DATETIME NULL | |
| `created_at` | DATETIME(6) | Microsecond precision |
| `updated_at` | DATETIME(6) | |

### Table: `review_verifications`

Document verification workflow for verified reviews.

| Column | Type | Notes |
|---|---|---|
| `id` | VARCHAR(36) PK | UUID v4 |
| `review_id` | VARCHAR(36) UNIQUE FK -> reviews NOT NULL | One verification per review |
| `user_id` | VARCHAR(36) FK -> users NOT NULL | |
| `document_type` | ENUM NOT NULL | ID_Card, Admit_Card, Degree_Certificate, Mark_Sheet, Official_Letter |
| `document_url` | VARCHAR(500) NOT NULL | URL to uploaded document |
| `verification_status` | ENUM DEFAULT 'pending' | pending, approved, rejected |
| `verified_by_admin` | VARCHAR(36) NULL | Admin user ID |
| `verification_date` | DATETIME NULL | |
| `rejection_reason` | TEXT NULL | |
| `created_at` | DATETIME | |
| `updated_at` | DATETIME | |

### Table: `cutoff_rounds`

Round-wise JEE Main cutoff data. Each row = one round for one college+course+year. Columns are nullable because not all colleges participate in all rounds (e.g. some colleges only have Round 1 + Round 2 and never touch CSAB or Spot rounds).

| Column | Type | Notes |
|---|---|---|
| `id` | VARCHAR(36) PK | UUID v4 |
| `college_course_id` | VARCHAR(36) FK -> college_courses NOT NULL | |
| `year` | INT NOT NULL | Admission year (YYYY) |
| `round_number` | INT NOT NULL | Sequence (1, 2, 3...) |
| `round_name` | VARCHAR(50) NOT NULL | e.g. "Round 1", "CSAB Special Round" |
| `rank_open` | INT NULL | Opening rank |
| `rank_close` | INT NULL | Closing rank |
| `rank_open_general` | INT NULL | General category opening |
| `rank_close_general` | INT NULL | General category closing |
| `rank_open_obc` | INT NULL | OBC opening |
| `rank_close_obc` | INT NULL | OBC closing |
| `rank_open_sc` | INT NULL | SC opening |
| `rank_close_sc` | INT NULL | SC closing |
| `rank_open_st` | INT NULL | ST opening |
| `rank_close_st` | INT NULL | ST closing |
| `rank_open_ews` | INT NULL | EWS opening |
| `rank_close_ews` | INT NULL | EWS closing |
| `source` | VARCHAR(100) NULL | e.g. "JoSAA", "CSAB", "College Website" |
| `last_verified_at` | DATETIME NULL | |
| `is_active` | BOOLEAN DEFAULT TRUE | |
| `created_at` | DATETIME | |
| `updated_at` | DATETIME | |

**Unique constraint:** `(college_course_id, year, round_number)`

### Table: `institution_rankings`

External ranking data (NIRF, QS World, Times of India) per institution per year. Extracted from `institutions` in migration 005.

| Column | Type | Notes |
|---|---|---|
| `id` | VARCHAR(36) PK | UUID v4 |
| `institution_id` | VARCHAR(36) FK -> institutions NOT NULL | |
| `year` | INT NOT NULL | Ranking year (YYYY) |
| `nirf_ranking` | INT NULL | NIRF ranking position |
| `qs_world_ranking` | INT NULL | QS World University ranking |
| `toi_ranking` | INT NULL | Times of India ranking |
| `is_active` | BOOLEAN DEFAULT TRUE | |
| `created_at` | DATETIME | |
| `updated_at` | DATETIME | |

**Unique constraint:** `(institution_id, year)`

## API Endpoints

### Health

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/` | None | App info + docs link |
| GET | `/health` | None | Health check with DB status |

### Authentication

| Method | Path | Auth | Description |
|---|---|---|---|
| POST | `/auth/signup` | None | Register (email + password + name) |
| POST | `/auth/login` | None | Login, returns access + refresh tokens |
| POST | `/auth/refresh` | None | Refresh access token |
| GET | `/auth/me` | Bearer | Current user profile |

### Institutions

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/institutions` | None | List/filter (by `state_id` or `search`, paginated, sortable) |
| GET | `/institutions/{id}` | None | Institution details |
| POST | `/institutions` | Bearer | Create (admin only) |
| PUT | `/institutions/{id}` | Bearer | Update (admin only) |
| DELETE | `/institutions/{id}` | Bearer | Soft delete (admin only) |

### Reviews

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/reviews/{college_id}` | None | List reviews for a college (paginated) |
| GET | `/reviews/user/{user_id}` | None | List reviews by a user |
| POST | `/reviews/{college_id}` | Optional Bearer | Submit review (anonymous or authenticated) |
| DELETE | `/reviews/{review_id}` | Bearer | Delete own review |

### Cutoffs

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/cutoffs/college/{college_id}` | None | All cutoff rounds for a college (optionally filter by `year`) |
| GET | `/cutoffs/college-course/{cc_id}` | None | Cutoff rounds for a specific college+course |
| GET | `/cutoffs/{cutoff_id}` | None | Single cutoff round |
| POST | `/cutoffs` | Bearer | Create cutoff round (admin) |
| PATCH | `/cutoffs/{cutoff_id}` | Bearer | Update cutoff round (admin) |
| DELETE | `/cutoffs/{cutoff_id}` | Bearer | Delete cutoff round (admin) |

### Admin

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/admin/verifications` | Bearer | List pending verification documents |
| PATCH | `/admin/verifications/{id}/approve` | Bearer | Approve a verification |
| PATCH | `/admin/verifications/{id}/reject` | Bearer | Reject with reason (min 10 chars) |

### Rankings

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/rankings/institution/{institution_id}` | None | All rankings for an institution |
| GET | `/rankings/institution/{institution_id}/year/{year}` | None | Ranking for a specific year |
| GET | `/rankings` | None | List all rankings (filter by `year`, paginated) |
| POST | `/rankings` | Bearer | Create ranking entry (admin) |
| PATCH | `/rankings/{ranking_id}` | Bearer | Update ranking entry (admin) |
| DELETE | `/rankings/{ranking_id}` | Bearer | Soft delete ranking entry (admin) |

## Setup

### Prerequisites

- Python 3.11+
- MySQL 8.0+
- Git
- Docker & Docker Compose (optional)

### Local Development

```bash
# 1. Clone
git clone <repo-url>
cd be-ouroboros

# 2. Virtual environment
python -m venv venv
source venv/bin/activate        # Linux/macOS
# .\venv\Scripts\Activate.ps1  # Windows

# 3. Install dependencies
pip install -r requirements-dev.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with DB credentials and JWT keys

# 5. Generate JWT keys
python scripts/generate_jwt_keys.py
# Copy output into .env

# 6. Create database
mysql -u root -p -e "CREATE DATABASE engineering_colleges_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 7. Run migrations
mysql -u root -p engineering_colleges_db < migrations/001_init.sql
mysql -u root -p engineering_colleges_db < migrations/002_populate_courses.sql
mysql -u root -p engineering_colleges_db < migrations/003_populate_states.sql
mysql -u root -p engineering_colleges_db < migrations/004_add_cutoffs_and_university.sql
mysql -u root -p engineering_colleges_db < migrations/005_move_rankings.sql

# 8. (Optional) Seed sample data (10 institutions, 20 rankings, 5 users, 25 reviews)
python scripts/seed_database.py
# Windows: set PYTHONPATH first
# $env:PYTHONPATH="."; python scripts\seed_database.py

# 9. Start server
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Server: http://localhost:8000
Swagger docs: http://localhost:8000/docs

### Docker

```bash
# Start everything (MySQL + backend, migrations auto-run)
docker-compose up -d

# Logs
docker-compose logs -f backend
docker-compose logs -f mysql

# Stop
docker-compose down

# Stop + delete data
docker-compose down -v
```

## Seed Data

Running `python scripts/seed_database.py` populates the database with realistic sample data:

- **10 institutions** — IITs (Bombay, Delhi, Madras, Kanpur, Kharagpur, Roorkee), NIT Trichy, BITS Pilani, VIT, IIIT Hyderabad
- **20 rankings** — NIRF, QS World, and Times of India rankings for 2024 and 2025
- **5 users** — seed accounts with password `Password123!` (rahul@, priya@, arjun@, sneha@, amit@)
- **25 reviews** — mix of authenticated (linked to seed users, marked verified) and anonymous reviews with category ratings

All seed queries are idempotent (`WHERE NOT EXISTS`) — safe to re-run.

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DB_HOST` | MySQL host | localhost |
| `DB_PORT` | MySQL port | 3306 |
| `DB_NAME` | Database name | engineering_colleges_db |
| `DB_USERNAME` | MySQL username | root |
| `DB_PASSWORD` | MySQL password | (empty) |
| `DB_POOL_SIZE` | Connection pool size | 10 |
| `JWT_PRIVATE_KEY` | RS256 private key (PEM) | (required) |
| `JWT_PUBLIC_KEY` | RS256 public key (PEM) | (required) |
| `JWT_ACCESS_TOKEN_EXP_SECONDS` | Access token TTL | 900 (15 min) |
| `JWT_REFRESH_TOKEN_EXP_SECONDS` | Refresh token TTL | 604800 (7 days) |
| `JWT_ISSUER` | Token issuer claim | engineering-colleges.ai/auth |
| `JWT_AUDIENCE` | Token audience claim | engineering-colleges-api |
| `LOG_LEVEL` | Logging level | INFO |
| `USE_MOCK_DATA` | Skip DB in tests | false |
| `ALLOW_DB_FAILURE` | Start without DB | false |
| `CORS_ORIGINS` | Comma-separated origins | http://localhost:8080,... |
| `ADMIN_EMAIL` | Admin account email | admin@example.com |

## Testing

```bash
# All tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# Unit tests only
pytest tests/unit/

# Integration tests only
pytest tests/integration/

# Specific file
pytest tests/unit/test_jwt_util.py -v
```

## Code Quality

```bash
# Format
black app tests scripts
isort app tests scripts

# Type check
mypy app

# Lint
pylint app

# Security scan
bandit -r app

# All checks at once
bash pre-commit-check.sh
```

Configuration is in `pyproject.toml`:
- Black: line-length 120, target py311
- isort: profile "black", line_length 120

## CI/CD Pipeline

`.github/workflows/deploy.yml` runs 5 stages:

1. **Format + Lint + Unit Tests** (parallel)
2. **Type Check + Integration Tests + Security Scan** (parallel, depends on stage 1)
3. **Docker Build** (main branch only)
4. **Trivy Container Scan** (main branch only)
5. **Reports Summary** (always)

## Contributing

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make changes and test: `pytest`
3. Format code: `black app tests && isort app tests`
4. Commit: `git commit -m "feat: your feature description"`
5. Push and create a pull request

## License

Proprietary
