
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Text,
    func,
)
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)

PRIORITIES = ("high", "medium", "low")
SPRINT_STATUSES = ("planned", "active", "completed")
TEST_RUN_STATUSES = ("in_progress", "passed", "failed")
STEP_RESULT_STATUSES = ("not_run", "passed", "failed")


class Base(DeclarativeBase):
    pass


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    description: Mapped[str] = mapped_column(Text, default="")
    archived: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    epics: Mapped[list["Epic"]] = relationship(
        back_populates="project"
    )

    sprints: Mapped[list["Sprint"]] = relationship(
        back_populates="project"
    )


class Epic(Base):
    __tablename__ = "epics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id")
    )

    title: Mapped[str] = mapped_column(Text)
    description: Mapped[str] = mapped_column(Text, default="")
    priority: Mapped[str] = mapped_column(Text, default="medium")
    archived: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    project: Mapped[Project] = relationship(
        back_populates="epics"
    )

    requirements: Mapped[list["Requirement"]] = relationship(
        back_populates="epic"
    )


class Requirement(Base):
    __tablename__ = "requirements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    epic_id: Mapped[int] = mapped_column(
        ForeignKey("epics.id")
    )

    title: Mapped[str] = mapped_column(Text)
    acceptance_criteria: Mapped[str] = mapped_column(Text, default="")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    epic: Mapped[Epic] = relationship(
        back_populates="requirements"
    )

    test_cases: Mapped[list["TestCase"]] = relationship(
        back_populates="requirement"
    )


class TestCase(Base):
    __tablename__ = "test_cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    requirement_id: Mapped[int] = mapped_column(
        ForeignKey("requirements.id")
    )

    title: Mapped[str] = mapped_column(Text)

    copied_from_id: Mapped[int | None] = mapped_column(
        ForeignKey("test_cases.id")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    requirement: Mapped[Requirement] = relationship(
        back_populates="test_cases"
    )

    steps: Mapped[list["TestStep"]] = relationship(
        back_populates="test_case",
        order_by="TestStep.position",
        cascade="all, delete-orphan",
    )

    runs: Mapped[list["TestRun"]] = relationship(
        back_populates="test_case",
        cascade="all, delete-orphan",
    )


class TestStep(Base):
    __tablename__ = "test_steps"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    test_case_id: Mapped[int] = mapped_column(
        ForeignKey("test_cases.id", ondelete="CASCADE")
    )

    position: Mapped[int] = mapped_column(Integer)
    instruction: Mapped[str] = mapped_column(Text)

    test_case: Mapped[TestCase] = relationship(
        back_populates="steps"
    )

    results: Mapped[list["TestStepResult"]] = relationship(
        back_populates="test_step",
        passive_deletes=True,
    )


class Sprint(Base):
    __tablename__ = "sprints"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE")
    )

    title: Mapped[str] = mapped_column(Text)
    goal: Mapped[str] = mapped_column(Text, default="")

    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)

    status: Mapped[str] = mapped_column(Text, default="planned")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    project: Mapped[Project] = relationship(
        back_populates="sprints"
    )

    sprint_requirements: Mapped[list["SprintRequirement"]] = relationship(
        back_populates="sprint",
        cascade="all, delete-orphan",
    )


class SprintRequirement(Base):
    __tablename__ = "sprint_requirements"

    sprint_id: Mapped[int] = mapped_column(
        ForeignKey("sprints.id", ondelete="CASCADE"),
        primary_key=True,
    )

    requirement_id: Mapped[int] = mapped_column(
        ForeignKey("requirements.id", ondelete="CASCADE"),
        primary_key=True,
    )

    added_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    sprint: Mapped[Sprint] = relationship(
        back_populates="sprint_requirements"
    )

    requirement: Mapped[Requirement] = relationship()


class TestRun(Base):
    __tablename__ = "test_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    sprint_id: Mapped[int] = mapped_column(
        ForeignKey("sprints.id", ondelete="CASCADE")
    )

    test_case_id: Mapped[int] = mapped_column(
        ForeignKey("test_cases.id", ondelete="CASCADE")
    )

    test_case_title: Mapped[str] = mapped_column(Text)

    status: Mapped[str] = mapped_column(
        Text, default="in_progress"
    )

    executed_by: Mapped[str] = mapped_column(Text, default="")
    notes: Mapped[str] = mapped_column(Text, default="")

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    sprint: Mapped[Sprint] = relationship()

    test_case: Mapped[TestCase] = relationship(
        back_populates="runs"
    )

    step_results: Mapped[list["TestStepResult"]] = relationship(
        back_populates="test_run",
        order_by="TestStepResult.position",
        cascade="all, delete-orphan",
    )


class TestStepResult(Base):
    __tablename__ = "test_step_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    test_run_id: Mapped[int] = mapped_column(
        ForeignKey("test_runs.id", ondelete="CASCADE")
    )

    test_step_id: Mapped[int | None] = mapped_column(
        ForeignKey("test_steps.id", ondelete="SET NULL"),
        nullable=True,
    )

    position: Mapped[int] = mapped_column(Integer)
    instruction: Mapped[str] = mapped_column(Text)

    status: Mapped[str] = mapped_column(
        Text, default="not_run"
    )

    actual_result: Mapped[str] = mapped_column(Text, default="")
    notes: Mapped[str] = mapped_column(Text, default="")

    executed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    test_run: Mapped[TestRun] = relationship(
        back_populates="step_results"
    )

    test_step: Mapped[TestStep | None] = relationship(
        back_populates="results"
    )
