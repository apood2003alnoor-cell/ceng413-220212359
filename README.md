# Requirements, Sprints and Tests Tracker

## 1. Project Information

- **Developer:** Abdulrahman Alnoor
- **Student ID:** 220212359
- **University:** Istanbul Okan University
- **Course:** CENG413
- **Academic Year:** 2026-2027

## 2. Project Overview

The Requirements, Sprints and Tests Tracker is a web application developed to help manage software projects and their development process.

The application allows users to manage projects, epics, functional requirements, sprints, test cases and test execution results.

The main focus is requirement traceability and automatic status calculation based on recorded test results.

The application tracks software development and testing activities. It does not develop or automatically test external applications.

## 3. Main Features

- Create, edit, archive and restore projects.
- Create, edit and manage epics.
- Manage functional requirements and acceptance criteria.
- Search and filter requirements.
- Create, edit and copy test cases.
- Add and manage ordered test steps.
- Create and manage sprints.
- Add and remove requirements from sprints.
- Change sprint status.
- Execute test cases and record individual step results.
- Calculate test and requirement statuses automatically.
- View sprint progress and execution history.
- View requirement traceability.

## 4. User Roles

The application includes three role descriptions:

- **Project Manager:** Manages projects, epics and sprints.
- **Business Analyst:** Manages requirements and acceptance criteria.
- **QA Analyst:** Manages test cases and execution results.

These roles describe responsibilities within the project. Authentication and role-based access control have not been implemented.

## 5. Technologies Used

- Python 3.12
- FastAPI
- PostgreSQL
- SQLAlchemy
- Jinja2
- HTML
- CSS
- JavaScript
- Docker
- Pytest
- GitHub Actions
- VibeHub
- Gitleaks
- pip-audit

## 6. Project Structure

The main project files and directories include:

- `app/` - Application source code.
- `app/main.py` - FastAPI application entry point.
- `app/models.py` - Database models.
- `app/routes.py` - Application routes.
- `app/status.py` - Automatic status and progress calculation.
- `app/db.py` - Database connection and session management.
- `app/migrate.py` - Database migration execution.
- `app/templates/` - HTML templates.
- `app/static/` - CSS and JavaScript files.
- `migrations/` - Database migration files.
- `tests/` - Automated tests.
- `.github/workflows/ci.yml` - GitHub Actions CI workflow.
- `Dockerfile` - Application container configuration.
- `docker-compose.yml` - Local PostgreSQL configuration.
- `requirements.txt` - Pinned Python dependencies.
- `requirements.in` - Application dependencies.
- `requirements-dev.in` - Development dependencies.
- `pytest.ini` - Automated testing configuration.
- `.env.example` - Example environment variables.
- `.gitignore` - Git file exclusion configuration.
- `.dockerignore` - Docker build file exclusion configuration.

## 7. Local Setup

### Start PostgreSQL

```bash
docker compose up -d --wait
```

### Build the Docker Image

```bash
docker build -t ceng413-tracker .
```

### Run the Application

```bash
docker run -d --name tracker-app --network ceng413-tracker_default -p 127.0.0.1:8001:8000 --memory 512m --cpus 1 -e "DATABASE_URL=postgresql://tracker:tracker@postgres:5432/tracker" ceng413-tracker
```

Open the application:

[http://localhost:8001](http://localhost:8001/)

If the container already exists, start it using:

```bash
docker start tracker-app
```

### Stop the Application

```bash
docker stop tracker-app
docker compose stop
```

## 8. Environment Variables

| **Variable** | **Description** |
|---|---|
| DATABASE_URL | PostgreSQL connection URL |
| PORT | Application port, default 8000 |
| TEST_DATABASE_URL | Separate testing database URL |

The database credentials used in the local setup are development-only examples. Production configuration is provided through environment variables.

## 9. Health Checks

The application provides two health endpoints:

- `GET /healthz` - Checks whether the application is running.
- `GET /readyz` - Checks database connectivity.

Both endpoints returned HTTP 200 during local testing.

The VibeHub application logs also showed successful responses from these endpoints.

## 10. Status Calculation

The application calculates test and requirement statuses based on test execution results.

- A test case fails when at least one step fails.
- A test case passes when all its steps pass.
- A test case remains waiting when testing is incomplete and no step has failed.
- A requirement fails when any linked test case fails.
- A requirement is verified when all linked test cases pass.
- Otherwise, the requirement remains waiting.

Sprint testing progress is calculated using the percentage of passed test cases.

**Testing Progress = (Passed Test Cases / Total Test Cases) × 100**

The sprint board uses the latest execution result of each test case.

Previous executions remain available in the execution history.

Testing progress represents the percentage of passed test cases, not the percentage of software development completed.

## 11. Automated Testing

The project uses Pytest for automated testing.

### Install Development Dependencies

```bash
python -m pip install -r requirements-dev.in
```

### Create the Testing Database

```bash
docker compose exec postgres psql -U tracker -d postgres -c "CREATE DATABASE tracker_test;"
```

### Configure the Testing Environment

```powershell
$env:DATABASE_URL="postgresql://tracker:tracker@localhost:54329/tracker_test"
$env:TEST_DATABASE_URL=$env:DATABASE_URL
python -m pytest -v
```

### Recorded Test Results

The latest recorded local test result was:

**33 passed, 1 warning.**

The warning was related to a Starlette TestClient deprecation notice.

Automated tests also completed successfully through the verified GitHub Actions pipeline.

## 12. Manual Testing

Manual testing was performed using a separate demonstration project to avoid changing the main project data.

The following workflows were tested:

### Project Management

- Project creation.
- Project editing.
- Project archiving.
- Project restoration.

### Epic Management

- Epic creation.
- Epic editing.
- Priority changes.
- Epic archiving and restoration.

### Requirements Management

- Requirement creation.
- Requirement editing.
- Requirement searching.
- Filtering requirements by epic.
- Clearing filters.
- Viewing requirement details.

### Test Case Management

- Test case creation.
- Test case editing.
- Test case duplication.
- Test step management.

### Sprint Management

- Sprint creation.
- Requirement assignment.
- Requirement removal and reassignment.
- Sprint status changes.
- Sprint board review.

### Test Execution

- Test execution creation.
- Individual step result recording.
- Passed and failed test results.
- Execution history.
- Automatic requirement status calculation.
- Sprint testing progress.

### Requirement Traceability

The traceability matrix was reviewed to verify the relationships between:

- Epics.
- Requirements.
- Test cases.
- Test steps.
- Test execution results.

These manual tests covered selected application workflows. They do not represent a separate formal verification of every individual FR-01 to FR-24 requirement.

### Recorded Manual Test Results

**Test date:** 12 December 2026.

**Demonstration project:** Demo Project Updated.

**Requirement:** REQ-27 - User Login Updated.

**Sprint:** SPR-3 - Sprint 1 - User Management.

| **Test Case** | **Execution ID** | **Recorded Result** |
|---|---|---|
| TC-4 - Verify Login with Valid Credentials | RUN-8 | PASSED |
| TC-5 - Verify Login with Invalid Credentials | RUN-9 | FAILED |

These test results were simulated to verify the application's test management and execution features.

They do not represent testing of a real authentication system, because authentication has not been implemented.

The first test was recorded as passed, and the requirement status changed to VERIFIED.

The second test included a deliberately failed step. The requirement status then changed to FAILED.

Sprint testing progress changed from 100% to 50% after the failed execution.

The results confirmed that the application's status calculation and execution tracking features worked as expected in this demonstration.

## 13. Security

The application includes the following security measures:

- Non-root Docker runtime user.
- Docker base image pinned by digest.
- Pinned Python dependencies.
- Environment-based configuration.
- CPU and memory resource limits.
- Multi-stage Docker build.
- Dependency vulnerability scanning using pip-audit.
- Secret scanning using Gitleaks.
- Removal of pip from the final runtime image.

### Local Security Checks

Recorded local results:

- **pip-audit:** No known vulnerabilities found.
- **Gitleaks:** No leaks found.

### VibeHub Security Checks

The initial container image scan identified several dependency vulnerabilities.

The Dockerfile was subsequently updated. The final runtime image was modified to remove pip, reducing unnecessary software in the runtime environment.

The updated image was built successfully and tested locally.

The VibeHub release security checks were subsequently completed successfully for release `20261211.3`.

### Recorded Container Security Results

| **Severity** | **Detected Vulnerabilities** |
|---|---|
| Critical | 0 |
| High | 0 |
| Medium | 0 |

The Software Bill of Materials (SBOM) listed 109 components.

These results describe the recorded security scan and do not guarantee the absence of all security risks.

## 14. Docker Configuration

The project uses a multi-stage Docker build.

The builder stage installs the application dependencies.

The runtime stage:

- Uses the pinned Python base image.
- Copies the installed application dependencies.
- Uses a non-root application user.
- Excludes pip from the final runtime image.
- Copies the application source code and migrations.
- Exposes port 8000.
- Includes a health check for `/healthz`.

The Docker image was successfully built locally.

The application container also passed local health and readiness checks.

Persistent application data is stored in PostgreSQL rather than inside the application container.

## 15. CI/CD

The GitHub Actions workflow is configured in:

`.github/workflows/ci.yml`

The pipeline includes:

- PostgreSQL service initialization.
- Repository checkout.
- Python environment setup.
- Dependency installation.
- Automated testing.
- Dependency vulnerability auditing.
- Docker image building.
- Secret scanning.

### Recorded CI Pipeline Verification

- **Platform:** GitHub Actions.
- **Workflow:** CENG413 CI Pipeline.
- **Job:** Tests and Security.
- **Branch:** main.
- **Latest recorded successful run:** #6.
- **Execution date:** 12 December 2026.
- **Status:** Success.
- **Duration:** 56 seconds.
- **Recorded successful runs:** 6.

The configured automated tests, dependency audit, Docker build and secret scan completed successfully in the recorded pipeline.

A non-blocking warning related to deprecated Node.js action runtimes was previously reported.

Subsequent commits should be checked through GitHub Actions.

[View GitHub Actions](https://github.com/apood2003alnoor-cell/ceng413-220212359/actions)

## 16. VibeHub Deployment

The application was built and deployed through VibeHub.

### Deployment Information

- **Project:** CENG413 - 220212359.
- **Image release:** 20261211.3.
- **Verified live deployment:** 20261211.3.1.
- **Database:** PostgreSQL 16.6.
- **Application port:** 8000.
- **Cluster status:** Running.
- **Release status:** Live.
- **Internal health:** Healthy.

### Resource Configuration

| **Resource** | **Request** | **Limit** |
|---|---|---|
| CPU | 10m | 300m |
| Memory | 175Mi | 350Mi |

The application logs confirmed successful server startup.

The application also returned HTTP 200 responses to internal health and readiness checks.

### Public Application URL

[https://ceng413-220212359.okan-uni.atptech.services](https://ceng413-220212359.okan-uni.atptech.services/)

### Deployment Verification

During the initial deployment, the external gateway returned HTTP 503 despite successful internal health checks.

Public access was restored after a redeployment by the course instructor. The exact underlying cause was not confirmed.

The public application was subsequently opened and its core workflow was manually verified on 12 December 2026.

The cloud demonstration recorded one passed and one failed test case, producing 50% testing progress and a FAILED requirement status as expected.

### VibeHub Market

The application was successfully published on VibeHub Market with tenant-only visibility.

These statements reflect the recorded deployment verification.

## 17. AI Usage Log

AI tools were used as development assistants during the project.

| **Tool** | **Purpose** |
|---|---|
| Grok Build | Assistance with the initial application structure and core features. |
| ChatGPT | Assistance with development, debugging, testing, configuration and documentation. |

### AI Assistance and Corrections

AI suggestions were reviewed and tested during development.

An incorrect test model import alias introduced during AI-assisted development caused automated test errors. The import and its references were corrected, and the test suite subsequently passed all 33 tests.

The specific AI tool responsible for the incorrect import was not recorded.

An initial Docker security improvement attempt did not resolve the reported container vulnerabilities. The Dockerfile was later modified to remove pip from the final runtime image.

The revised Docker image was built, tested and scanned successfully.

The application was also manually tested during development to verify its main workflows.

Production credentials are managed through environment variables rather than committed to the repository.

AI-assisted code is subject to the same automated tests, security checks and Docker build checks as other code.

AI tools were used for assistance, while implementation decisions, testing and corrections were reviewed during the project.

## 18. Current Limitations

The following limitations remain:

- Authentication is not implemented.
- Role-based access control is not implemented.
- Evidence attachments are not implemented.
- The sprint board updates when the page is loaded or refreshed.
- Test results are recorded manually.
- External applications are not tested automatically.
- A separate formal verification of every individual FR-01 to FR-24 requirement is not available.
- A measured automated test coverage report is not available.

## 19. Demonstration Workflow

The following workflow can be used during the project presentation:

1. Create a project.
2. Create an epic.
3. Create a functional requirement with acceptance criteria.
4. Create a test case with ordered test steps.
5. Create a sprint.
6. Assign the requirement to the sprint.
7. Execute the test case.
8. Record passed and failed step results.
9. Review the automatic requirement status.
10. Open the sprint board and review testing progress.
11. Open the traceability matrix and review execution history.

## 20. GitHub Repository

Project repository:

[https://github.com/apood2003alnoor-cell/ceng413-220212359](https://github.com/apood2003alnoor-cell/ceng413-220212359)

Main development branch: `main`.

## 21. Conclusion

The Requirements, Sprints and Tests Tracker was developed to support the main activities involved in software requirements management, sprint planning and software testing.

The project includes project and epic management, requirements management, test case management, sprint planning, test execution and requirement traceability.

The main focus is linking requirements to test cases and automatically calculating requirement status and testing progress based on recorded test results.

Local functionality, selected manual workflows, automated testing, Docker image building and the recorded GitHub Actions pipeline executions were successfully verified.

The application was also deployed to VibeHub, and its internal health and readiness checks were successful.

The public application was subsequently verified through a manual demonstration, and the application was published on VibeHub Market.

The recorded automated tests, CI checks and security scan support the technical readiness of the demonstrated workflows.
