
# Requirements, Sprints and Tests Tracker

## Project Information

- Developer: Abdulrahman Alnoor
- University: Istanbul Okan University
- Course: CENG413
- Academic Year: 2026-2027

## Overview

A web application for managing projects, epics, functional requirements, sprints, test cases, test execution and requirement verification.

## Features

- Create, edit and archive projects and epics.
- Manage functional requirements and acceptance criteria.
- Search and filter requirements.
- Create and copy test cases with ordered test steps.
- Create and manage sprints.
- Add and remove requirements from sprints.
- Execute test cases and record step results.
- Calculate test and requirement statuses automatically.
- View sprint progress and test execution history.
- View requirement traceability.

## User Roles

- Project Manager: manages projects, epics and sprints.
- Business Analyst: manages requirements and acceptance criteria.
- QA Analyst: manages test cases and execution results.

These roles describe responsibilities. Authentication and role-based access control are not implemented.

## Technologies

- Python 3.12
- FastAPI
- PostgreSQL
- SQLAlchemy
- Jinja2
- HTML, CSS and JavaScript
- Docker
- Pytest
- GitHub Actions

## Local Setup

Start PostgreSQL:

```bash
docker compose up -d --wait
```

Build the application:

```bash
docker build -t ceng413-tracker .
```

Run the application:

```bash
docker run -d --name tracker-app --network ceng413-tracker_default -p 127.0.0.1:8001:8000 --memory 512m --cpus 1 -e "DATABASE_URL=postgresql://tracker:tracker@postgres:5432/tracker" ceng413-tracker
```

Open http://localhost:8001

If tracker-app already exists, remove that container before running the command again.

## Environment Variables

| Variable | Description |
| --- | --- |
| DATABASE_URL | PostgreSQL connection URL |
| PORT | Application port, default 8000 |
| TEST_DATABASE_URL | Separate testing database URL |

The database credentials in the local setup are development-only examples.

## Health Checks

- GET /healthz: application health.
- GET /readyz: database connectivity.

## Status Calculation

- A test fails when any step fails.
- A test passes when all steps pass.
- A requirement fails when any linked test fails.
- A requirement is verified when all linked tests pass.
- Otherwise, the status is waiting.

Sprint progress is calculated using the percentage of passed test cases.

## Automated Testing

Install development dependencies:

```powershell
python -m pip install -r requirements-dev.in
```

Create the testing database once:

```powershell
docker compose exec postgres psql -U tracker -d postgres -c "CREATE DATABASE tracker_test;"
```

Configure the testing environment:

```powershell
$env:DATABASE_URL="postgresql://tracker:tracker@localhost:54329/tracker_test"
$env:TEST_DATABASE_URL=$env:DATABASE_URL
python -m pytest -v
```

Latest recorded result: 33 passed, 1 warning.

## Security

- Non-root Docker user.
- Docker base image pinned by digest.
- Pinned Python runtime dependencies.
- Environment-based configuration.
- Local CPU and memory limits.
- Dependency vulnerability scanning with pip-audit.
- Secret scanning with Gitleaks.

Local security scan results:

- pip-audit: No known vulnerabilities found.
- Gitleaks: No leaks found.

## CI/CD

The GitHub Actions workflow includes automated tests, dependency auditing and Docker image building.

Remote pipeline execution and VibeHub deployment verification are pending.

## AI Usage Log

| Tool | Task | Changes |
| --- | --- | --- |
| Grok Build | Initial project development | Generated the initial application structure and core features. |
| ChatGPT | Development assistance | Assisted with sprint management, test execution, traceability, Docker configuration, testing and documentation. |

### AI Mistake and Correction

An incorrect test model import alias caused automated test errors. The import and its references were corrected, and the test suite subsequently passed all 33 tests.

The application was manually tested during development.

## Current Limitations

- Authentication and role-based permissions are not implemented.
- Evidence attachments are not implemented.
- The sprint board updates when the page is loaded or refreshed.
- VibeHub database integration and deployment are pending.
- Market publication is pending.

## Conclusion

The application supports the core requirements management, sprint planning and test execution workflows. Local functionality, automated testing and security checks have been completed, with platform deployment verification remaining.
