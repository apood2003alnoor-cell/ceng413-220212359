
import os
from uuid import uuid4

import pytest
import psycopg
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.main import app
from app.db import dispose_engine, session_factory
from app.migrate import apply_migrations
from app.models import (
    Project,
    Epic,
    Requirement,
    TestCase as Case,
    TestRun as Run,
    TestStepResult as StepResult,
)


@pytest.fixture
def client(monkeypatch):
    url = os.environ.get("TEST_DATABASE_URL")

    if not url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    with psycopg.connect(url) as conn:
        database = conn.execute(
            "SELECT current_database()"
        ).fetchone()[0]

        assert database == "tracker_test"

    dispose_engine()
    monkeypatch.setenv("DATABASE_URL", url)
    apply_migrations()

    with TestClient(app) as test_client:
        yield test_client

    dispose_engine()


def submit(client, path, data=None):
    response = client.post(
        path,
        data=data or {},
        follow_redirects=False
    )

    assert response.status_code == 303, response.text
    return response


def test_database_readiness(client):
    response = client.get("/readyz")
    assert response.status_code == 200
    assert response.text == "ok"


def test_invalid_project(client):
    response = client.post(
        "/projects",
        data={
            "title": "",
            "description": ""
        }
    )

    assert response.status_code == 400


@pytest.mark.parametrize(
    "path",
    [
        "/projects/2147483647",
        "/requirements/2147483647",
        "/sprints/2147483647",
        "/test-runs/2147483647",
    ]
)
def test_missing_resources(client, path):
    response = client.get(path)
    assert response.status_code == 404


def test_complete_workflow(client):
    name = "Integration Test " + uuid4().hex

    submit(client, "/projects", {
        "title": name,
        "description": "Automated integration test"
    })

    with session_factory()() as db:
        project_id = db.scalar(
            select(Project.id).where(
                Project.title == name
            )
        )

    assert project_id is not None

    submit(client, f"/projects/{project_id}/epics", {
        "title": "Registration",
        "description": "Registration functionality",
        "priority": "high"
    })

    with session_factory()() as db:
        epic_id = db.scalar(
            select(Epic.id).where(
                Epic.project_id == project_id
            )
        )

    assert epic_id is not None

    submit(client, f"/epics/{epic_id}/requirements", {
        "title": "Register Student",
        "acceptance_criteria": "Valid student can register"
    })

    with session_factory()() as db:
        requirement_id = db.scalar(
            select(Requirement.id).where(
                Requirement.epic_id == epic_id
            )
        )

    assert requirement_id is not None

    submit(
        client,
        f"/requirements/{requirement_id}/test-cases",
        {
            "title": "Verify Registration",
            "step": [
                "Open registration page",
                "Submit valid student details"
            ]
        }
    )

    with session_factory()() as db:
        case = db.scalar(
            select(Case).where(
                Case.requirement_id == requirement_id
            )
        )

        assert case is not None
        case_id = case.id

        assert len(case.steps) == 2
        assert [s.position for s in case.steps] == [1, 2]

    response = submit(
        client,
        f"/projects/{project_id}/sprints",
        {
            "title": "Integration Sprint",
            "goal": "Verify complete workflow",
            "start_date": "2026-12-10",
            "end_date": "2026-12-20",
            "status": "active"
        }
    )

    sprint_id = int(
        response.headers["location"]
        .rstrip("/")
        .split("/")[-1]
    )

    submit(
        client,
        f"/sprints/{sprint_id}/requirements",
        {
            "requirement_id": requirement_id
        }
    )

    board_url = f"/sprints/{sprint_id}/board"

    response = client.get(board_url)

    assert response.status_code == 200
    assert response.context["waiting"] == 1

    for expected_status in ["failed", "passed"]:

        response = submit(
            client,
            f"/test-cases/{case_id}/runs",
            {
                "sprint_id": sprint_id,
                "executed_by": "Automated QA",
                "notes": "Integration test"
            }
        )

        run_id = int(
            response.headers["location"]
            .rstrip("/")
            .split("/")[-1]
        )

        response = client.post(
            f"/test-runs/{run_id}/complete"
        )

        assert response.status_code == 400

        with session_factory()() as db:
            result_ids = db.scalars(
                select(StepResult.id)
                .where(StepResult.test_run_id == run_id)
                .order_by(StepResult.position)
            ).all()

        assert len(result_ids) == 2

        for index, result_id in enumerate(result_ids):

            status = "passed"

            if expected_status == "failed" and index == 0:
                status = "failed"

            submit(
                client,
                f"/test-runs/{run_id}/steps/{result_id}",
                {
                    "status": status,
                    "actual_result": "Automated result",
                    "notes": ""
                }
            )

        submit(
            client,
            f"/test-runs/{run_id}/complete"
        )

        with session_factory()() as db:
            run = db.get(Run, run_id)

            assert run.status == expected_status
            assert run.completed_at is not None

        response = client.get(board_url)

        assert response.status_code == 200

        if expected_status == "failed":
            assert response.context["failed"] == 1
            assert response.context["progress"] == 0
            assert response.context["board"][0]["status"] == "failed"

        else:
            assert response.context["passed"] == 1
            assert response.context["progress"] == 100
            assert response.context["board"][0]["status"] == "verified"

    response = client.get(
        f"/test-cases/{case_id}/runs"
    )

    assert response.status_code == 200
    assert len(response.context["runs"]) == 2

    response = client.get(
        f"/projects/{project_id}/traceability"
    )

    assert response.status_code == 200
    assert "Register Student" in response.text
    assert "Verify Registration" in response.text
