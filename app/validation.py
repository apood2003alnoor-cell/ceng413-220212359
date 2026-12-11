"""Small checks shared by the HTML forms. Limits match the SQL constraints."""

from app.models import PRIORITIES

TITLE_MAX = 200
TEXT_MAX = 5000
STEP_MAX = 2000


class FormError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


def clean_title(value: str) -> str:
    title = " ".join(value.split())
    if not title:
        raise FormError("Enter a title.")
    if len(title) > TITLE_MAX:
        raise FormError(f"Use {TITLE_MAX} characters or fewer for the title.")
    return title


def clean_text(value: str, label: str) -> str:
    text = value.replace("\r\n", "\n").strip()
    if len(text) > TEXT_MAX:
        raise FormError(f"Use {TEXT_MAX} characters or fewer for the {label}.")
    return text


def clean_priority(value: str) -> str:
    priority = value.strip().lower()
    if priority not in PRIORITIES:
        raise FormError("Choose a priority of high, medium, or low.")
    return priority


def clean_steps(values: list[str]) -> list[str]:
    steps: list[str] = []
    for value in values:
        instruction = " ".join(value.split())
        if not instruction:
            continue
        if len(instruction) > STEP_MAX:
            raise FormError(f"Use {STEP_MAX} characters or fewer for each step.")
        steps.append(instruction)
    return steps


def copy_title(title: str) -> str:
    combined = f"Copy of {title}"
    if len(combined) <= TITLE_MAX:
        return combined
    return combined[:TITLE_MAX].rstrip()
