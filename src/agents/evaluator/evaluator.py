"""Evaluator-Optimizer: evaluate against explicit criteria, optimize, repeat within a limit."""

from common import tools

CRITERIA = ["academic_eligibility", "completion_status", "credit_hour_limit", "course_availability", "program_relevance"]


def evaluate(plan: list[str], record: dict) -> dict:
    program = tools.get_program(record["program"])
    completed = tools.identify_completed_courses(record)
    feedback = []

    for code in plan:
        if code in completed:
            feedback.append(("completion_status", code, "already completed"))
        if tools.missing_prerequisites(code, completed):
            feedback.append(("academic_eligibility", code, "prerequisites not satisfied"))
        if not tools.COURSES[code]["offered"]:
            feedback.append(("course_availability", code, "not offered"))
        if code not in program["required"] + program["electives"]:
            feedback.append(("program_relevance", code, "not part of the program"))

    credits = sum(tools.COURSES[c]["credits"] for c in plan)
    if credits > program["max_credit_hours_per_semester"]:
        feedback.append(("credit_hour_limit", None, f"{credits} > {program['max_credit_hours_per_semester']}"))

    failed = {criterion for criterion, _, _ in feedback}
    return {
        "passed": not feedback,
        "score": f"{len(CRITERIA) - len(failed)}/{len(CRITERIA)} criteria met",
        "feedback": feedback,
    }


def optimize(plan: list[str], evaluation: dict, record: dict) -> list[str]:
    """Apply the evaluator's feedback: drop violating courses, then trim to the credit limit."""
    bad = {code for _, code, _ in evaluation["feedback"] if code}
    revised = [c for c in plan if c not in bad]
    limit = tools.get_program(record["program"])["max_credit_hours_per_semester"]
    while sum(tools.COURSES[c]["credits"] for c in revised) > limit:
        revised.pop()
    return revised


def evaluator_optimizer(plan: list[str], record: dict, max_iterations: int = 3) -> dict:
    history = []
    for iteration in range(1, max_iterations + 1):
        evaluation = evaluate(plan, record)
        history.append({"iteration": iteration, "plan": list(plan), "evaluation": evaluation})
        if evaluation["passed"]:
            return {"plan": plan, "passed": True, "iterations": iteration, "history": history}
        plan = optimize(plan, evaluation, record)
    return {"plan": plan, "passed": False, "iterations": max_iterations, "history": history}
