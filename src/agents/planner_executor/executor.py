"""Executor: carry out the planner's tasks in dependency order."""

from common import tools
from common.state import WorkflowState


def execution_stages(plan: list[dict]) -> list[list[str]]:
    """Group tasks into stages; tasks in the same stage can run in parallel."""
    remaining = {t["task_id"]: set(t["depends_on"]) for t in plan}
    stages, finished = [], set()
    while remaining:
        ready = sorted(tid for tid, deps in remaining.items() if deps <= finished)
        if not ready:
            raise ValueError("plan cannot be executed (cycle or missing dependency)")
        stages.append(ready)
        finished.update(ready)
        for tid in ready:
            del remaining[tid]
    return stages


def execute(plan: list[dict], student_id: str) -> WorkflowState:
    state = WorkflowState(request=f"Execute plan for {student_id}")
    results: dict[str, object] = {}
    tasks = {t["task_id"]: t for t in plan}

    def run_task(task):
        tool = task["tool"]
        if tool == "get_student_record":
            record = tools.get_student_record(student_id)
            if record is None:
                raise LookupError(f"no record for {student_id}")
            return record
        record = results["T1"]
        if tool == "identify_completed_courses":
            return tools.identify_completed_courses(record)
        if tool == "identify_outstanding_courses":
            return tools.identify_outstanding_courses(tools.get_program(record["program"]), results["T2"])
        if tool == "check_prerequisites":
            return [c for c in results["T3"] if not tools.missing_prerequisites(c, results["T2"])]
        if tool == "get_available_courses":
            return tools.get_available_courses()
        if tool == "generate_recommendations":
            return [c for c in results["T4"] if c in results["T5"]][:3]
        if tool == "validate_recommendations":
            recs = results["T6"]
            return {"valid": all(c not in results["T2"] for c in recs) and len(recs) * 3 <= 9, "courses": recs}
        raise ValueError(f"tool {tool} is not permitted")

    for stage in execution_stages(plan):
        state.record(f"Stage {stage}" + (" (independent tasks)" if len(stage) > 1 else ""))
        for task_id in stage:
            task = tasks[task_id]
            if task["tool"] != "get_student_record" and "T1" not in results:
                return state.fail("T1 record missing")
            try:
                results[task_id] = run_task(task)
            except (LookupError, KeyError, ValueError) as exc:
                return state.fail(f"{task_id} ({task['description']}): {exc}")
            state.record(f"  {task_id} {task['description']}: done")

    state.data = results
    state.status = "completed"
    return state
