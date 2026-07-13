# Engineering Colleges Backend (be-ouroboros)

Backend service for managing and reviewing engineering colleges in India with JWT authentication, verified reviews, and admin approval system.

## Features

- **Institution Rankings Management** - Manage engineering college rankings by state, district, and course
- **Dual Review System**:
  - Verified reviews (with document verification from official college issued documents)
  - Anonymous reviews (unrestricted)
- **User Authentication** - JWT-based authentication with secure password hashing
- **Review Verification** - Admin approval workflow for verified user reviews
- **Search & Filtering** - Advanced search, filtering, and sorting of institutions
- **Swagger Documentation** - Interactive API documentation

## Technology Stack

- **Framework**: FastAPI
- **Database**: MySQL 8.0
- **Authentication**: JWT (RS256)
- **Documentation**: Swagger/OpenAPI
- **Containerization**: Docker & Docker Compose
- **Testing**: Pytest with async support

## Project Structure

```
app/
├── api/              # API routes (auth, institutions, reviews, admin)
├── services/         # Business logic layer
├── repositories/     # Data access layer (repository pattern)
├── models/           # Pydantic request/response schemas
├── middleware/       # JWT authentication, CORS, logging
├── security/         # JWT utilities, token management
├── core/             # Database connection pool, logging config
└── utils/            # Helper functions, validators

migrations/           # SQL migration files
tests/               # Unit and integration tests
.github/workflows/   # CI/CD pipeline
scripts/             # Database migration, seeding scripts
```

## Prerequisites

- Python 3.11+
- MySQL 8.0+
- Git
- Docker & Docker Compose (optional, for containerized setup)

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repo-url>
cd be-ouroboros
```

### 2. Create Virtual Environment

```bash
# Linux/macOS
python -m venv venv
source venv/bin/activate

# Windows PowerShell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements-dev.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
# Edit .env with your database credentials and JWT keys
```

### 5. Generate JWT Keys

```bash
# Install OpenSSL if needed, then:
openssl genrsa -out private.pem 2048
openssl rsa -in private.pem -pubout -out public.pem

# Copy the contents into .env:
# JWT_PRIVATE_KEY=<content of private.pem>
# JWT_PUBLIC_KEY=<content of public.pem>
```

### 6. Set Up MySQL Database

```bash
# Create database manually
mysql -u root -p -e "CREATE DATABASE engineering_colleges_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# Or use Docker Compose
docker-compose up -d mysql
```

### 7. Run Database Migrations

```bash
mysql -u root -p engineering_colleges_db < migrations/001_init.sql
mysql -u root -p engineering_colleges_db < migrations/002_populate_courses.sql
mysql -u root -p engineering_colleges_db < migrations/003_populate_states.sql
```

### 8. Start the Server

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Server will be available at: http://localhost:8000

### Swagger Documentation

Interactive API documentation: http://localhost:8000/docs

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DB_HOST` | MySQL host | localhost |
| `DB_PORT` | MySQL port | 3306 |
| `DB_NAME` | Database name | engineering_colleges_db |
| `DB_USERNAME` | MySQL username | root |
| `DB_PASSWORD` | MySQL password | (empty) |
| `JWT_PRIVATE_KEY` | RS256 private key | (required) |
| `JWT_PUBLIC_KEY` | RS256 public key | (required) |
| `JWT_ACCESS_TOKEN_EXP_SECONDS` | Access token expiry | 900 (15 min) |
| `JWT_REFRESH_TOKEN_EXP_SECONDS` | Refresh token expiry | 604800 (7 days) |
| `LOG_LEVEL` | Logging level | INFO |
| `CORS_ORIGINS` | Allowed CORS origins | http://localhost:3000,... |

## Database Schema (Overview)

### Core Tables

- **users** - User accounts with authentication
- **institutions** - Engineering colleges with rankings
- **courses** - Engineering courses offered
- **states** - Indian states
- **college_states** - M2M relationship between colleges and states
- **college_courses** - M2M relationship between colleges and courses
- **reviews** - User reviews (both verified and anonymous)
- **review_verifications** - Document verification records for verified reviews
- **verification_status** - Track approval status of documents

## API Endpoints

### Authentication
```
POST   /auth/login              - Login and get JWT token
POST   /auth/logout             - Logout (optional, client-side token removal)
GET    /auth/me                 - Get current user profile
```

### Institutions
```
GET    /institutions             - List institutions (paginated, filterable, sortable)
GET    /institutions/{id}        - Get institution details with reviews
POST   /institutions             - Create institution (admin only)
PUT    /institutions/{id}        - Update institution (admin only)
DELETE /institutions/{id}        - Delete institution (admin only)
```

### Reviews
```
GET    /institutions/{id}/reviews           - Get reviews for an institution
POST   /institutions/{id}/reviews           - Submit anonymous review
POST   /institutions/{id}/reviews/verified  - Submit verified review with document
GET    /reviews/{id}                        - Get review details
PUT    /reviews/{id}                        - Update own review
DELETE /reviews/{id}                        - Delete own review
```

### Admin
```
GET    /admin/verifications                           - List pending verifications
PATCH  /admin/verifications/{id}/approve              - Approve verification
PATCH  /admin/verifications/{id}/reject               - Reject with reason
GET    /admin/verifications/stats                     - Verification statistics
```

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/unit/test_auth.py

# Run tests in verbose mode
pytest -v

# Run integration tests only
pytest tests/integration/
```

## Docker Setup

```bash
# Start all services (MySQL + Backend)
docker-compose up -d

# View logs
docker-compose logs -f backend
docker-compose logs -f mysql

# Stop services
docker-compose down

# Remove volumes (WARNING: deletes data)
docker-compose down -v
```

## Code Quality & Pre-commit

```bash
# Format code with Black
black app tests

# Sort imports
isort app tests

# Type checking
mypy app

# Linting
pylint app

# Run all checks (as in pre-commit)
bash pre-commit-check.sh
```

## Development Workflow

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make changes and test: `pytest`
3. Format code: `black app tests && isort app tests`
4. Commit: `git commit -m "feat: your feature description"`
5. Push: `git push origin feature/your-feature`
6. Create a pull request

## Deployment

The project includes a CI/CD pipeline configured in `.github/workflows/`.

### Building for Production

```bash
# Build Docker image
docker build -t engineering-colleges-backend:latest .

# Run production container
docker run -d \
  --name engineering-colleges \
  -e DB_HOST=your-db-host \
  -e DB_NAME=engineering_colleges_db \
  -e JWT_PRIVATE_KEY=your-key \
  -e JWT_PUBLIC_KEY=your-key \
  -p 8000:8000 \
  engineering-colleges-backend:latest
```

## Troubleshooting

### Database Connection Issues
```bash
# Test MySQL connection
mysql -h localhost -u root -p -e "SELECT 1"

# Check if service is running
docker ps  # if using Docker
```

### JWT Errors
- Ensure JWT_PRIVATE_KEY and JWT_PUBLIC_KEY are set correctly in .env
- Keys must be in PEM format (RSA 2048 or 4096)

### CORS Issues
- Check CORS_ORIGINS environment variable includes your frontend URL
- Verify frontend is making requests to correct backend URL

## Contributing

1. Follow the existing code structure and patterns
2. Write tests for new features
3. Ensure all tests pass: `pytest`
4. Format code before committing: `black . && isort .`
5. Update README if adding new features

## License

Proprietary

## Support

For issues or questions, please create an issue in the repository or contact the development team.
