"""Mock university environment shared by all architecture patterns.

Every pattern uses these deterministic tools, so results can be tested and
the system never invents academic information.
"""

PASSING_GRADES = {"A", "A-", "B+", "B", "B-", "C+", "C"}

COURSES = {
    "CS501": {"title": "Advanced Algorithms", "credits": 3, "prerequisites": [], "offered": True},
    "CS502": {"title": "Machine Learning", "credits": 3, "prerequisites": [], "offered": True},
    "CS503": {"title": "Software Architecture", "credits": 3, "prerequisites": [], "offered": True},
    "CS504": {"title": "Research Methods", "credits": 3, "prerequisites": [], "offered": True},
    "CS601": {"title": "Deep Learning", "credits": 3, "prerequisites": ["CS502", "CS501"], "offered": True},
    "CS602": {"title": "Data Mining", "credits": 3, "prerequisites": ["CS502"], "offered": True},
    "CS603": {"title": "Cloud Computing", "credits": 3, "prerequisites": [], "offered": False},
}

PROGRAMS = {
    "MSCS": {
        "required": ["CS501", "CS502", "CS503", "CS504"],
        "electives": ["CS601", "CS602", "CS603"],
        "max_credit_hours_per_semester": 9,
    }
}

STUDENTS = {
    "STU-101": {
        "name": "Ayesha",
        "program": "MSCS",
        "transcript": [
            {"course": "CS502", "grade": "A"},
            {"course": "CS504", "grade": "B+"},
            {"course": "CS501", "grade": "F"},
            {"course": "CS603", "grade": "W"},
        ],
    }
}


def get_student_record(student_id: str) -> dict | None:
    return STUDENTS.get(student_id)


def get_program(program: str) -> dict | None:
    return PROGRAMS.get(program)


def identify_completed_courses(record: dict) -> list[str]:
    return [row["course"] for row in record["transcript"] if row["grade"] in PASSING_GRADES]


def calculate_completed_credits(record: dict) -> int:
    return sum(COURSES[c]["credits"] for c in identify_completed_courses(record))


def identify_failed_or_withdrawn(record: dict) -> list[dict]:
    return [row for row in record["transcript"] if row["grade"] in {"F", "W"}]


def identify_outstanding_courses(program: dict, completed: list[str]) -> list[str]:
    return [c for c in program["required"] if c not in completed]


def missing_prerequisites(course: str, completed: list[str]) -> list[str]:
    return [p for p in COURSES[course]["prerequisites"] if p not in completed]


def get_available_courses() -> list[str]:
    return [code for code, info in COURSES.items() if info["offered"]]


def course_title(code: str) -> str:
    return COURSES[code]["title"]
