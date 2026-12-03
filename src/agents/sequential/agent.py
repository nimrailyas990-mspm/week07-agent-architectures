"""Sequential workflow: dependent tasks in a fixed order; each output feeds the next."""

from common import tools
from common.state import WorkflowState


def run_sequential(student_id: str) -> WorkflowState:
    state = WorkflowState(request=f"Semester recommendation for {student_id}")

    # 1. Identify student
    record = tools.get_student_record(student_id)
    if record is None:
        # Do not continue with invented academic history.
        return state.fail(f"No academic record for {student_id}")
    state.data["record"] = record
    state.record(f"1. Student identified: {record['name']}")

    # 2. Identify program
    program = tools.get_program(record["program"])
    if program is None:
        return state.fail(f"Unknown program {record['program']}")
    state.data["program"] = program
    state.record(f"2. Program: {record['program']}")

    # 3. Analyze transcript
    completed = tools.identify_completed_courses(record)
    state.data["completed"] = completed
    state.record(f"3. Completed courses: {completed}")

    # 4. Identify outstanding courses
    outstanding = tools.identify_outstanding_courses(program, completed)
    state.data["outstanding"] = outstanding
    state.record(f"4. Outstanding required courses: {outstanding}")

    # 5. Generate recommendations (only offered courses whose prerequisites are met)
    available = tools.get_available_courses()
    recommendations = [
        c for c in outstanding if c in available and not tools.missing_prerequisites(c, completed)
    ][: program["max_credit_hours_per_semester"] // 3]
    state.data["recommendations"] = recommendations
    state.record(f"5. Recommendations: {recommendations}")

    # 6. Validate recommendations
    credits = sum(tools.COURSES[c]["credits"] for c in recommendations)
    valid = credits <= program["max_credit_hours_per_semester"] and all(
        c not in completed for c in recommendations
    )
    state.data["valid"] = valid
    state.record(f"6. Validation: {'passed' if valid else 'failed'} ({credits} credit hours)")

    state.status = "completed" if valid else "failed"
    return state
