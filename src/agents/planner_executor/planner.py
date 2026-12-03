"""Planner: decide WHAT tasks are needed, in which order, with which dependencies."""

from common.llm import LLMError

ALLOWED_TOOLS = {
    "get_student_record",
    "identify_completed_courses",
    "identify_outstanding_courses",
    "check_prerequisites",
    "get_available_courses",
    "generate_recommendations",
    "validate_recommendations",
}


def create_plan(goal: str) -> list[dict]:
    """Deterministic plan for semester planning (T5 has no dependencies)."""
    return [
        {"task_id": "T1", "description": "Retrieve student academic record", "tool": "get_student_record", "depends_on": [], "expected_output": "student_academic_record"},
        {"task_id": "T2", "description": "Identify completed courses", "tool": "identify_completed_courses", "depends_on": ["T1"], "expected_output": "completed_courses"},
        {"task_id": "T3", "description": "Identify outstanding courses", "tool": "identify_outstanding_courses", "depends_on": ["T2"], "expected_output": "outstanding_course_list"},
        {"task_id": "T4", "description": "Check prerequisites", "tool": "check_prerequisites", "depends_on": ["T3"], "expected_output": "eligible_courses"},
        {"task_id": "T5", "description": "Check available courses", "tool": "get_available_courses", "depends_on": [], "expected_output": "available_courses"},
        {"task_id": "T6", "description": "Generate semester recommendations", "tool": "generate_recommendations", "depends_on": ["T4", "T5"], "expected_output": "recommendations"},
        {"task_id": "T7", "description": "Validate recommendations", "tool": "validate_recommendations", "depends_on": ["T6"], "expected_output": "validation_result"},
    ]


def validate_plan(plan: list[dict]) -> list[str]:
    """Reject plans with unknown tools, unknown dependencies or cycles."""
    problems = []
    ids = {task.get("task_id") for task in plan}
    for task in plan:
        if task.get("tool") not in ALLOWED_TOOLS:
            problems.append(f"{task.get('task_id')}: tool '{task.get('tool')}' is not allowed")
        for dep in task.get("depends_on", []):
            if dep not in ids:
                problems.append(f"{task.get('task_id')}: unknown dependency {dep}")

    # cycle check (depth-first search)
    graph = {t.get("task_id"): t.get("depends_on", []) for t in plan}
    visiting, done = set(), set()

    def visit(node):
        if node in done:
            return False
        if node in visiting:
            return True
        visiting.add(node)
        cyclic = any(visit(dep) for dep in graph.get(node, []) if dep in graph)
        visiting.discard(node)
        done.add(node)
        return cyclic

    if any(visit(node) for node in graph):
        problems.append("plan contains a dependency cycle")
    return problems


PLANNER_PROMPT = f"""You plan tasks for an academic support system.
Allowed tools: {', '.join(sorted(ALLOWED_TOOLS))}.
Return ONLY JSON: {{"tasks": [{{"task_id": "T1", "description": "...", "tool": "<allowed tool>",
"depends_on": [], "expected_output": "..."}}]}}"""


def create_llm_plan(goal: str, llm) -> list[dict]:
    """LLM proposes a plan; fall back to the deterministic plan if it is invalid."""
    try:
        plan = llm.chat_json(PLANNER_PROMPT, goal).get("tasks", [])
    except LLMError:
        return create_plan(goal)
    if not plan or validate_plan(plan):
        return create_plan(goal)
    return plan
