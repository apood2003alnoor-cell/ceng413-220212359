"""HTML screens for projects, epics, requirements, and test cases.

Login is optional in the course brief and is not part of this phase. Each page
is labeled with the role that uses it.
"""

from datetime import date, datetime, timezone

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import delete, or_, select
from sqlalchemy.orm import Session, selectinload

from app.db import session_factory
from app.models import (
    Epic, Project, Requirement, TestCase, TestStep,
    Sprint, SprintRequirement, SPRINT_STATUSES,
    TestRun, TestStepResult, TEST_RUN_STATUSES, STEP_RESULT_STATUSES,
)
from app.render import ROLE_ANALYST, ROLE_MANAGER, ROLE_QA, page
from app.validation import FormError, clean_priority, clean_steps, clean_text, clean_title, copy_title     

router = APIRouter()


def get_session():
    try:
        factory = session_factory()
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail="DATABASE_URL is not set") from exc
    db = factory()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def now() -> datetime:
    return datetime.now(timezone.utc)


def like_pattern(term: str) -> str:
    escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def project_or_404(db: Session, project_id: int) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


def epic_or_404(db: Session, epic_id: int) -> Epic:
    epic = db.get(Epic, epic_id)
    if epic is None:
        raise HTTPException(status_code=404, detail="Epic not found")
    return epic


def requirement_or_404(db: Session, requirement_id: int) -> Requirement:
    requirement = db.scalar(
        select(Requirement)
        .where(Requirement.id == requirement_id)
        .options(selectinload(Requirement.epic), selectinload(Requirement.test_cases))
    )
    if requirement is None:
        raise HTTPException(status_code=404, detail="Requirement not found")
    return requirement


def test_case_or_404(db: Session, test_case_id: int) -> TestCase:
    test_case = db.scalar(
        select(TestCase)
        .where(TestCase.id == test_case_id)
        .options(selectinload(TestCase.steps), selectinload(TestCase.requirement))
    )
    if test_case is None:
        raise HTTPException(status_code=404, detail="Test case not found")
    return test_case


def replace_steps(db: Session, test_case: TestCase, instructions: list[str]) -> None:
    db.execute(delete(TestStep).where(TestStep.test_case_id == test_case.id))
    db.expire(test_case, ["steps"])
    db.flush()
    for position, instruction in enumerate(instructions, start=1):
        db.add(TestStep(test_case_id=test_case.id, position=position, instruction=instruction))


@router.get("/")
def home(request: Request):
    return page(request, "home.html", ROLE_MANAGER)


@router.get("/projects")
def list_projects(request: Request, show_archived: int = 0, db: Session = Depends(get_session)):
    stmt = select(Project).order_by(Project.id)
    if not show_archived:
        stmt = stmt.where(Project.archived.is_(False))
    projects = db.scalars(stmt).all()
    return page(request, "projects.html", ROLE_MANAGER, projects=projects, show_archived=show_archived)    


@router.get("/projects/new")
def new_project_form(request: Request):
    return page(request, "project_form.html", ROLE_MANAGER, action="/projects", title="", description="", error="")


@router.post("/projects")
def create_project(
    request: Request,
    title: str = Form(""),
    description: str = Form(""),
    db: Session = Depends(get_session),
):
    try:
        project = Project(title=clean_title(title), description=clean_text(description, "description"))    
    except FormError as exc:
        return page(
            request,
            "project_form.html",
            ROLE_MANAGER,
            status_code=400,
            action="/projects",
            title=title,
            description=description,
            error=exc.message,
        )
    db.add(project)
    db.flush()
    return RedirectResponse(f"/projects/{project.id}", status_code=303)


@router.get("/projects/{project_id}")
def project_detail(request: Request, project_id: int, show_archived: int = 0, db: Session = Depends(get_session)):
    project = project_or_404(db, project_id)
    stmt = select(Epic).where(Epic.project_id == project.id).order_by(Epic.id)
    if not show_archived:
        stmt = stmt.where(Epic.archived.is_(False))
    epics = db.scalars(stmt).all()
    return page(
        request,
        "project_detail.html",
        ROLE_MANAGER,
        project=project,
        epics=epics,
        show_archived=show_archived,
    )


@router.get("/projects/{project_id}/edit")
def edit_project_form(request: Request, project_id: int, db: Session = Depends(get_session)):
    project = project_or_404(db, project_id)
    return page(
        request,
        "project_form.html",
        ROLE_MANAGER,
        action=f"/projects/{project.id}",
        title=project.title,
        description=project.description,
        error="",
    )


@router.post("/projects/{project_id}")
def update_project(
    request: Request,
    project_id: int,
    title: str = Form(""),
    description: str = Form(""),
    db: Session = Depends(get_session),
):
    project = project_or_404(db, project_id)
    try:
        validated_title = clean_title(title)
        validated_description = clean_text(description, "description")
        project.title = validated_title
        project.description = validated_description
    except FormError as exc:
        return page(
            request,
            "project_form.html",
            ROLE_MANAGER,
            status_code=400,
            action=f"/projects/{project.id}",
            title=title,
            description=description,
            error=exc.message,
        )
    project.updated_at = now()
    return RedirectResponse(f"/projects/{project.id}", status_code=303)


@router.post("/projects/{project_id}/archive")
def archive_project(project_id: int, db: Session = Depends(get_session)):
    project = project_or_404(db, project_id)
    project.archived = True
    project.updated_at = now()
    return RedirectResponse("/projects", status_code=303)


@router.post("/projects/{project_id}/restore")
def restore_project(project_id: int, db: Session = Depends(get_session)):
    project = project_or_404(db, project_id)
    project.archived = False
    project.updated_at = now()
    return RedirectResponse(f"/projects/{project.id}", status_code=303)


@router.get("/projects/{project_id}/epics/new")
def new_epic_form(request: Request, project_id: int, db: Session = Depends(get_session)):
    project = project_or_404(db, project_id)
    return page(
        request,
        "epic_form.html",
        ROLE_MANAGER,
        action=f"/projects/{project.id}/epics",
        project=project,
        title="",
        description="",
        priority="medium",
        error="",
    )


@router.post("/projects/{project_id}/epics")
def create_epic(
    request: Request,
    project_id: int,
    title: str = Form(""),
    description: str = Form(""),
    priority: str = Form("medium"),
    db: Session = Depends(get_session),
):
    project = project_or_404(db, project_id)
    try:
        epic = Epic(
            project_id=project.id,
            title=clean_title(title),
            description=clean_text(description, "description"),
            priority=clean_priority(priority),
        )
    except FormError as exc:
        return page(
            request,
            "epic_form.html",
            ROLE_MANAGER,
            status_code=400,
            action=f"/projects/{project.id}/epics",
            project=project,
            title=title,
            description=description,
            priority=priority,
            error=exc.message,
        )
    db.add(epic)
    db.flush()
    return RedirectResponse(f"/projects/{project.id}", status_code=303)


@router.get("/epics/{epic_id}/edit")
def edit_epic_form(request: Request, epic_id: int, db: Session = Depends(get_session)):
    epic = epic_or_404(db, epic_id)
    project = project_or_404(db, epic.project_id)
    return page(
        request,
        "epic_form.html",
        ROLE_MANAGER,
        action=f"/epics/{epic.id}",
        project=project,
        title=epic.title,
        description=epic.description,
        priority=epic.priority,
        error="",
    )


@router.post("/epics/{epic_id}")
def update_epic(
    request: Request,
    epic_id: int,
    title: str = Form(""),
    description: str = Form(""),
    priority: str = Form("medium"),
    db: Session = Depends(get_session),
):
    epic = epic_or_404(db, epic_id)
    project = project_or_404(db, epic.project_id)
    try:
        validated_title = clean_title(title)
        validated_description = clean_text(description, "description")
        validated_priority = clean_priority(priority)
        epic.title = validated_title
        epic.description = validated_description
        epic.priority = validated_priority
    except FormError as exc:
        return page(
            request,
            "epic_form.html",
            ROLE_MANAGER,
            status_code=400,
            action=f"/epics/{epic.id}",
            project=project,
            title=title,
            description=description,
            priority=priority,
            error=exc.message,
        )
    epic.updated_at = now()
    return RedirectResponse(f"/projects/{project.id}", status_code=303)


@router.post("/epics/{epic_id}/archive")
def archive_epic(epic_id: int, db: Session = Depends(get_session)):
    epic = epic_or_404(db, epic_id)
    epic.archived = True
    epic.updated_at = now()
    return RedirectResponse(f"/projects/{epic.project_id}", status_code=303)


@router.post("/epics/{epic_id}/restore")
def restore_epic(epic_id: int, db: Session = Depends(get_session)):
    epic = epic_or_404(db, epic_id)
    epic.archived = False
    epic.updated_at = now()
    return RedirectResponse(f"/projects/{epic.project_id}?show_archived=1", status_code=303)


@router.get("/projects/{project_id}/requirements")
def list_requirements(
    request: Request,
    project_id: int,
    q: str = "",
    epic_id: int = 0,
    show_archived: int = 0,
    db: Session = Depends(get_session),
):
    project = project_or_404(db, project_id)
    epics = db.scalars(select(Epic).where(Epic.project_id == project.id).order_by(Epic.id)).all()
    stmt = (
        select(Requirement)
        .join(Epic)
        .where(Epic.project_id == project.id)
        .options(selectinload(Requirement.epic), selectinload(Requirement.test_cases))
        .order_by(Requirement.id)
    )
    if not show_archived:
        stmt = stmt.where(Epic.archived.is_(False))
    if epic_id:
        stmt = stmt.where(Requirement.epic_id == epic_id)
    term = q.strip()
    if term:
        pattern = like_pattern(term)
        stmt = stmt.where(
            or_(
                Requirement.title.ilike(pattern, escape="\\"),
                Requirement.acceptance_criteria.ilike(pattern, escape="\\"),
            )
        )
    requirements = db.scalars(stmt).all()
    return page(
        request,
        "requirements.html",
        ROLE_ANALYST,
        project=project,
        epics=epics,
        requirements=requirements,
        q=q,
        epic_id=epic_id,
        show_archived=show_archived,
    )


@router.get("/epics/{epic_id}/requirements/new")
def new_requirement_form(request: Request, epic_id: int, db: Session = Depends(get_session)):
    epic = epic_or_404(db, epic_id)
    return page(
        request,
        "requirement_form.html",
        ROLE_ANALYST,
        action=f"/epics/{epic.id}/requirements",
        epic=epic,
        title="",
        acceptance_criteria="",
        error="",
    )


@router.post("/epics/{epic_id}/requirements")
def create_requirement(
    request: Request,
    epic_id: int,
    title: str = Form(""),
    acceptance_criteria: str = Form(""),
    db: Session = Depends(get_session),
):
    epic = epic_or_404(db, epic_id)
    try:
        requirement = Requirement(
            epic_id=epic.id,
            title=clean_title(title),
            acceptance_criteria=clean_text(acceptance_criteria, "acceptance criteria"),
        )
    except FormError as exc:
        return page(
            request,
            "requirement_form.html",
            ROLE_ANALYST,
            status_code=400,
            action=f"/epics/{epic.id}/requirements",
            epic=epic,
            title=title,
            acceptance_criteria=acceptance_criteria,
            error=exc.message,
        )
    db.add(requirement)
    db.flush()
    return RedirectResponse(f"/requirements/{requirement.id}", status_code=303)


@router.get("/requirements/{requirement_id}")
def requirement_detail(request: Request, requirement_id: int, db: Session = Depends(get_session)):
    requirement = requirement_or_404(db, requirement_id)
    cases = sorted(requirement.test_cases, key=lambda item: item.id)
    return page(
        request,
        "requirement_detail.html",
        ROLE_ANALYST,
        requirement=requirement,
        test_cases=cases,
    )


@router.get("/requirements/{requirement_id}/edit")
def edit_requirement_form(request: Request, requirement_id: int, db: Session = Depends(get_session)):      
    requirement = requirement_or_404(db, requirement_id)
    return page(
        request,
        "requirement_form.html",
        ROLE_ANALYST,
        action=f"/requirements/{requirement.id}",
        epic=requirement.epic,
        title=requirement.title,
        acceptance_criteria=requirement.acceptance_criteria,
        error="",
    )


@router.post("/requirements/{requirement_id}")
def update_requirement(
    request: Request,
    requirement_id: int,
    title: str = Form(""),
    acceptance_criteria: str = Form(""),
    db: Session = Depends(get_session),
):
    requirement = requirement_or_404(db, requirement_id)
    try:
        validated_title = clean_title(title)
        validated_acceptance_criteria = clean_text(acceptance_criteria, "acceptance criteria")
        requirement.title = validated_title
        requirement.acceptance_criteria = validated_acceptance_criteria
    except FormError as exc:
        return page(
            request,
            "requirement_form.html",
            ROLE_ANALYST,
            status_code=400,
            action=f"/requirements/{requirement.id}",
            epic=requirement.epic,
            title=title,
            acceptance_criteria=acceptance_criteria,
            error=exc.message,
        )
    requirement.updated_at = now()
    return RedirectResponse(f"/requirements/{requirement.id}", status_code=303)


@router.get("/requirements/{requirement_id}/test-cases/new")
def new_test_case_form(request: Request, requirement_id: int, db: Session = Depends(get_session)):
    requirement = requirement_or_404(db, requirement_id)
    return page(
        request,
        "test_case_form.html",
        ROLE_QA,
        action=f"/requirements/{requirement.id}/test-cases",
        requirement=requirement,
        title="",
        steps=[""],
        error="",
    )


@router.post("/requirements/{requirement_id}/test-cases")
async def create_test_case(request: Request, requirement_id: int, db: Session = Depends(get_session)):     
    requirement = requirement_or_404(db, requirement_id)
    form = await request.form()
    title = str(form.get("title") or "")
    submitted = [str(value) for value in form.getlist("step")]
    try:
        test_case = TestCase(requirement_id=requirement.id, title=clean_title(title))
        instructions = clean_steps(submitted)
    except FormError as exc:
        return page(
            request,
            "test_case_form.html",
            ROLE_QA,
            status_code=400,
            action=f"/requirements/{requirement.id}/test-cases",
            requirement=requirement,
            title=title,
            steps=submitted or [""],
            error=exc.message,
        )
    db.add(test_case)
    db.flush()
    replace_steps(db, test_case, instructions)
    return RedirectResponse(f"/test-cases/{test_case.id}/edit", status_code=303)


@router.get("/test-cases/{test_case_id}/edit")
def edit_test_case_form(request: Request, test_case_id: int, db: Session = Depends(get_session)):
    test_case = test_case_or_404(db, test_case_id)
    requirement = requirement_or_404(db, test_case.requirement_id)
    steps = [step.instruction for step in test_case.steps] or [""]
    return page(
        request,
        "test_case_form.html",
        ROLE_QA,
        action=f"/test-cases/{test_case.id}",
        requirement=requirement,
        title=test_case.title,
        steps=steps,
        error="",
        test_case=test_case,
    )


@router.post("/test-cases/{test_case_id}")
async def update_test_case(request: Request, test_case_id: int, db: Session = Depends(get_session)):       
    test_case = test_case_or_404(db, test_case_id)
    requirement = requirement_or_404(db, test_case.requirement_id)
    form = await request.form()
    title = str(form.get("title") or "")
    submitted = [str(value) for value in form.getlist("step")]
    try:
        validated_title = clean_title(title)
        instructions = clean_steps(submitted)
        test_case.title = validated_title
    except FormError as exc:
        return page(
            request,
            "test_case_form.html",
            ROLE_QA,
            status_code=400,
            action=f"/test-cases/{test_case.id}",
            requirement=requirement,
            title=title,
            steps=submitted or [""],
            error=exc.message,
            test_case=test_case,
        )
    replace_steps(db, test_case, instructions)
    test_case.updated_at = now()
    return RedirectResponse(f"/test-cases/{test_case.id}/edit", status_code=303)


@router.post("/test-cases/{test_case_id}/copy")
def copy_test_case(test_case_id: int, db: Session = Depends(get_session)):
    source = test_case_or_404(db, test_case_id)
    clone = TestCase(
        requirement_id=source.requirement_id,
        title=copy_title(source.title),
        copied_from_id=source.id,
    )
    db.add(clone)
    db.flush()
    for step in source.steps:
        db.add(
            TestStep(
                test_case_id=clone.id,
                position=step.position,
                instruction=step.instruction,
            )
        )
    return RedirectResponse(f"/test-cases/{clone.id}/edit", status_code=303)

# Sprint management

def sprint_or_404(db: Session, sprint_id: int) -> Sprint:
    sprint = db.get(Sprint, sprint_id)
    if sprint is None:
        raise HTTPException(status_code=404, detail="Sprint not found")
    return sprint


def sprint_values(title, goal, start_date, end_date, status):
    title = clean_title(title)
    goal = clean_text(goal, "goal")
    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except ValueError:
        raise ValueError("Enter valid start and end dates.")
    if end < start:
        raise ValueError("End date must not precede start date.")
    if status not in SPRINT_STATUSES:
        raise ValueError("Invalid sprint status.")
    return dict(title=title, goal=goal, start_date=start, end_date=end, status=status)


def sprint_form(request, project, action, values, error="", status_code=200):
    return page(request, "sprint_form.html", ROLE_MANAGER,
                project=project, action=action, error=error,
                statuses=SPRINT_STATUSES, status_code=status_code, **values)


@router.get("/projects/{project_id}/sprints")
def list_sprints(request: Request, project_id: int, db: Session = Depends(get_session)):
    project = project_or_404(db, project_id)
    sprints = db.scalars(select(Sprint).where(Sprint.project_id == project.id)
                         .order_by(Sprint.id)).all()
    return page(request, "sprints.html", ROLE_MANAGER, project=project, sprints=sprints)


@router.get("/projects/{project_id}/sprints/new")
def new_sprint(request: Request, project_id: int, db: Session = Depends(get_session)):
    project = project_or_404(db, project_id)
    return sprint_form(request, project, f"/projects/{project.id}/sprints",
                       dict(title="", goal="", start_date="", end_date="", status="planned"))


@router.post("/projects/{project_id}/sprints")
def create_sprint(request: Request, project_id: int, title: str = Form(""),
                  goal: str = Form(""), start_date: str = Form(""),
                  end_date: str = Form(""), status: str = Form("planned"),
                  db: Session = Depends(get_session)):
    project = project_or_404(db, project_id)
    raw = dict(title=title, goal=goal, start_date=start_date, end_date=end_date, status=status)
    try:
        values = sprint_values(**raw)
    except (FormError, ValueError) as exc:
        return sprint_form(request, project, f"/projects/{project.id}/sprints", raw,
                           getattr(exc, "message", str(exc)), 400)
    sprint = Sprint(project_id=project.id, **values)
    db.add(sprint)
    db.flush()
    return RedirectResponse(f"/sprints/{sprint.id}", status_code=303)


@router.get("/sprints/{sprint_id}")
def sprint_detail(request: Request, sprint_id: int, db: Session = Depends(get_session)):
    sprint = sprint_or_404(db, sprint_id)
    links = db.scalars(select(SprintRequirement).where(SprintRequirement.sprint_id == sprint.id)
                       .options(selectinload(SprintRequirement.requirement))
                       .order_by(SprintRequirement.requirement_id)).all()
    assigned = [link.requirement for link in links]
    available = db.scalars(select(Requirement).join(Epic)
                           .where(Epic.project_id == sprint.project_id, Epic.archived.is_(False),
                                  Requirement.id.not_in([r.id for r in assigned]))
                           .order_by(Requirement.id)).all()
    return page(request, "sprint_detail.html", ROLE_MANAGER, sprint=sprint,
                project=sprint.project, requirements=assigned, available=available,
                statuses=SPRINT_STATUSES)


@router.get("/sprints/{sprint_id}/edit")
def edit_sprint(request: Request, sprint_id: int, db: Session = Depends(get_session)):
    sprint = sprint_or_404(db, sprint_id)
    values = dict(title=sprint.title, goal=sprint.goal, start_date=sprint.start_date.isoformat(),
                  end_date=sprint.end_date.isoformat(), status=sprint.status)
    return sprint_form(request, sprint.project, f"/sprints/{sprint.id}", values)


@router.post("/sprints/{sprint_id}")
def update_sprint(request: Request, sprint_id: int, title: str = Form(""),
                  goal: str = Form(""), start_date: str = Form(""),
                  end_date: str = Form(""), status: str = Form("planned"),
                  db: Session = Depends(get_session)):
    sprint = sprint_or_404(db, sprint_id)
    raw = dict(title=title, goal=goal, start_date=start_date, end_date=end_date, status=status)
    try:
        values = sprint_values(**raw)
    except (FormError, ValueError) as exc:
        return sprint_form(request, sprint.project, f"/sprints/{sprint.id}", raw,
                           getattr(exc, "message", str(exc)), 400)
    for key, value in values.items():
        setattr(sprint, key, value)
    sprint.updated_at = now()
    return RedirectResponse(f"/sprints/{sprint.id}", status_code=303)


@router.post("/sprints/{sprint_id}/status")
def update_sprint_status(sprint_id: int, status: str = Form(...), db: Session = Depends(get_session)):     
    sprint = sprint_or_404(db, sprint_id)
    if status not in SPRINT_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid sprint status")
    sprint.status = status
    sprint.updated_at = now()
    return RedirectResponse(f"/sprints/{sprint.id}", status_code=303)


@router.post("/sprints/{sprint_id}/requirements")
def add_sprint_requirement(sprint_id: int, requirement_id: int = Form(...),
                           db: Session = Depends(get_session)):
    sprint = sprint_or_404(db, sprint_id)
    requirement = requirement_or_404(db, requirement_id)
    if requirement.epic.project_id != sprint.project_id or requirement.epic.archived:
        raise HTTPException(status_code=400, detail="Requirement is not available for this project")       
    if db.get(SprintRequirement, (sprint.id, requirement.id)) is None:
        db.add(SprintRequirement(sprint_id=sprint.id, requirement_id=requirement.id))
    return RedirectResponse(f"/sprints/{sprint.id}", status_code=303)


@router.post("/sprints/{sprint_id}/requirements/{requirement_id}/remove")
def remove_sprint_requirement(sprint_id: int, requirement_id: int,
                              db: Session = Depends(get_session)):
    sprint = sprint_or_404(db, sprint_id)
    link = db.get(SprintRequirement, (sprint.id, requirement_id))
    if link is not None:
        db.delete(link)
    return RedirectResponse(f"/sprints/{sprint.id}", status_code=303)

# Test execution

def test_run_or_404(db: Session, test_run_id: int) -> TestRun:
    test_run = db.scalar(
        select(TestRun)
        .where(TestRun.id == test_run_id)
        .options(
            selectinload(TestRun.test_case).selectinload(TestCase.requirement),
            selectinload(TestRun.step_results).selectinload(TestStepResult.test_step),
        )
    )
    if test_run is None:
        raise HTTPException(status_code=404, detail="Test run not found")
    return test_run


@router.get("/test-cases/{test_case_id}/runs/new")
def new_test_run_form(
    request: Request,
    test_case_id: int,
    db: Session = Depends(get_session),
):
    test_case = test_case_or_404(db, test_case_id)
    project_id = test_case.requirement.epic.project_id
    sprints = db.scalars(
        select(Sprint)
        .join(SprintRequirement, SprintRequirement.sprint_id == Sprint.id)
        .where(
            Sprint.project_id == project_id,
            SprintRequirement.requirement_id == test_case.requirement_id,
        )
        .order_by(Sprint.id.desc())
    ).all()
    return page(
        request,
        "test_run_form.html",
        ROLE_QA,
        test_case=test_case,
        requirement=test_case.requirement,
        sprints=sprints,
        error="",
    )


@router.post("/test-cases/{test_case_id}/runs")
def create_test_run(
    test_case_id: int,
    sprint_id: int = Form(...),
    executed_by: str = Form(""),
    notes: str = Form(""),
    db: Session = Depends(get_session),
):
    test_case = test_case_or_404(db, test_case_id)
    if not test_case.steps:
        raise HTTPException(
            status_code=400,
            detail="A test case must have at least one step before execution.",
        )

    sprint = sprint_or_404(db, sprint_id)
    if sprint.project_id != test_case.requirement.epic.project_id:
        raise HTTPException(status_code=400, detail="Sprint does not belong to this project's test case.")
    if db.get(SprintRequirement, (sprint.id, test_case.requirement_id)) is None:
        raise HTTPException(status_code=400, detail="The test case requirement must be assigned to this sprint.")

    test_run = TestRun(
        sprint_id=sprint.id,
        test_case_id=test_case.id,
        test_case_title=test_case.title,
        status="in_progress",
        executed_by=clean_text(executed_by, "executed by"),
        notes=clean_text(notes, "notes"),
    )
    db.add(test_run)
    db.flush()

    for step in test_case.steps:
        db.add(
            TestStepResult(
                test_run_id=test_run.id,
                test_step_id=step.id,
                position=step.position,
                instruction=step.instruction,
                status="not_run",
            )
        )

    db.flush()
    return RedirectResponse(f"/test-runs/{test_run.id}", status_code=303)


@router.get("/test-runs/{test_run_id}")
def test_run_detail(
    request: Request,
    test_run_id: int,
    db: Session = Depends(get_session),
):
    test_run = test_run_or_404(db, test_run_id)
    steps = sorted(test_run.step_results, key=lambda result: result.position)
    return page(
        request,
        "test_run_detail.html",
        ROLE_QA,
        test_run=test_run,
        test_case=test_run.test_case,
        requirement=test_run.test_case.requirement,
        steps=steps,
        step_statuses=STEP_RESULT_STATUSES,
        error="",
    )


@router.post("/test-runs/{test_run_id}/steps/{result_id}")
def update_test_step_result(
    test_run_id: int,
    result_id: int,
    status: str = Form(...),
    actual_result: str = Form(""),
    notes: str = Form(""),
    db: Session = Depends(get_session),
):
    test_run = test_run_or_404(db, test_run_id)
    if test_run.status != "in_progress":
        raise HTTPException(
            status_code=409,
            detail="This test run is already completed and cannot be changed.",
        )
    if status not in STEP_RESULT_STATUSES:
        raise HTTPException(status_code=400, detail="Invalid step result status.")

    result = db.scalar(
        select(TestStepResult).where(
            TestStepResult.id == result_id,
            TestStepResult.test_run_id == test_run.id,
        )
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Step result not found for this test run.")

    result.status = status
    result.actual_result = clean_text(actual_result, "actual result")
    result.notes = clean_text(notes, "notes")
    result.executed_at = now() if status in ("passed", "failed") else None
    return RedirectResponse(f"/test-runs/{test_run.id}", status_code=303)


@router.post("/test-runs/{test_run_id}/complete")
def complete_test_run(
    test_run_id: int,
    db: Session = Depends(get_session),
):
    test_run = test_run_or_404(db, test_run_id)
    if test_run.status != "in_progress":
        raise HTTPException(
            status_code=409,
            detail="This test run has already been completed.",
        )
    if not test_run.step_results:
        raise HTTPException(status_code=400, detail="There are no test steps to complete.")
    if any(result.status == "not_run" for result in test_run.step_results):
        raise HTTPException(
            status_code=400,
            detail="Record a result for every test step before completing the run.",
        )

    test_run.status = (
        "failed"
        if any(result.status == "failed" for result in test_run.step_results)
        else "passed"
    )
    test_run.completed_at = now()
    return RedirectResponse(f"/test-runs/{test_run.id}", status_code=303)


@router.get("/test-cases/{test_case_id}/runs")
def list_test_runs(
    request: Request,
    test_case_id: int,
    db: Session = Depends(get_session),
):
    test_case = test_case_or_404(db, test_case_id)
    runs = db.scalars(
        select(TestRun)
        .where(TestRun.test_case_id == test_case.id)
        .order_by(TestRun.id.desc())
    ).all()
    return page(
        request,
        "test_runs.html",
        ROLE_QA,
        test_case=test_case,
        requirement=test_case.requirement,
        runs=runs,
    )
from app.status import (
    calculate_test_status,
    calculate_requirement_status,
    calculate_progress,
)


@router.get("/sprints/{sprint_id}/board")
def sprint_board(
    request: Request,
    sprint_id: int,
    db: Session = Depends(get_session),
):
    sprint = sprint_or_404(db, sprint_id)

    requirements = db.scalars(
        select(Requirement)
        .join(SprintRequirement)
        .where(SprintRequirement.sprint_id == sprint_id)
        .order_by(Requirement.id)
    ).all()

    board = []
    all_statuses = []

    for requirement in requirements:
        cases = []
        requirement_statuses = []

        for test_case in requirement.test_cases:
            latest_run = db.scalar(
                select(TestRun)
                .where(
                    TestRun.sprint_id == sprint_id,
                    TestRun.test_case_id == test_case.id,
                )
                .order_by(TestRun.id.desc())
                .limit(1)
            )

            status = "waiting"

            if latest_run:
                status = calculate_test_status(
                    result.status
                    for result in latest_run.step_results
                )

            cases.append({
                "test_case": test_case,
                "status": status,
                "latest_run": latest_run,
            })

            requirement_statuses.append(status)
            all_statuses.append(status)

        board.append({
            "requirement": requirement,
            "status": calculate_requirement_status(
                requirement_statuses
            ),
            "cases": cases,
        })

    return page(
        request,
        "sprint_board.html",
        ROLE_MANAGER,
        sprint=sprint,
        project=sprint.project,
        board=board,
        total=len(all_statuses),
        passed=all_statuses.count("passed"),
        failed=all_statuses.count("failed"),
        waiting=all_statuses.count("waiting"),
        progress=calculate_progress(all_statuses),
  
    )


@router.get("/projects/{project_id}/traceability")
def project_traceability(
    request: Request,
    project_id: int,
    db: Session = Depends(get_session),
):
    project = project_or_404(db, project_id)

    epics = db.scalars(
        select(Epic)
        .where(Epic.project_id == project_id)
        .order_by(Epic.id)
    ).all()

    traceability = []

    for epic in epics:
        for requirement in epic.requirements:
            for test_case in requirement.test_cases:

                runs = db.scalars(
                    select(TestRun)
                    .where(TestRun.test_case_id == test_case.id)
                    .order_by(TestRun.id.desc())
                ).all()

                traceability.append({
                    "epic": epic,
                    "requirement": requirement,
                    "test_case": test_case,
                    "steps": sorted(
                        test_case.steps,
                        key=lambda step: step.position,
                    ),
                    "runs": runs,
                })

    return page(
        request,
        "traceability.html",
        ROLE_MANAGER,
        project=project,
        traceability=traceability,
    )
