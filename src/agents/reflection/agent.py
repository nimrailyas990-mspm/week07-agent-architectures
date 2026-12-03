"""Reflection: review the first answer before returning it, and revise if needed."""

from common import tools


def initial_recommendation(record: dict) -> list[str]:
    """A naive first draft: every required course plus an elective (may contain mistakes)."""
    program = tools.get_program(record["program"])
    return program["required"][:3] + ["CS601"]


def review(recommendation: list[str], record: dict) -> list[str]:
    """Self-review against the academic record. Returns a list of problems."""
    completed = tools.identify_completed_courses(record)
    problems = []
    for code in recommendation:
        if code in completed:
            problems.append(f"{code} ({tools.course_title(code)}) is already completed")
        elif missing := tools.missing_prerequisites(code, completed):
            problems.append(f"{code} ({tools.course_title(code)}) is missing prerequisites {missing}")
        elif not tools.COURSES[code]["offered"]:
            problems.append(f"{code} ({tools.course_title(code)}) is not offered")
    return problems


def revise(recommendation: list[str], record: dict) -> list[str]:
    completed = tools.identify_completed_courses(record)
    return [
        c
        for c in recommendation
        if c not in completed and not tools.missing_prerequisites(c, completed) and tools.COURSES[c]["offered"]
    ]


def run_reflection(record: dict) -> dict:
    draft = initial_recommendation(record)
    problems = review(draft, record)
    final = revise(draft, record) if problems else draft
    return {"draft": draft, "problems": problems, "final": final}
