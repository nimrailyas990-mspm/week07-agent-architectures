from agents.evaluator.evaluator import evaluate, evaluator_optimizer
from agents.human_in_the_loop.agent import approve, submit_registration
from agents.parallel.agent import run_parallel
from agents.planner_executor.executor import execute, execution_stages
from agents.planner_executor.planner import create_llm_plan, create_plan, validate_plan
from agents.reflection.agent import run_reflection
from agents.router.agent import llm_route, rule_based_route
from agents.sequential.agent import run_sequential
from common import tools
from common.llm import LLMError

RECORD = tools.get_student_record("STU-101")


class FakeLLM:
    def __init__(self, response):
        self.response = response

    def chat_json(self, system, user):
        if isinstance(self.response, Exception):
            raise self.response
        return self.response


# --- Sequential -------------------------------------------------------------
def test_sequential_recommends_outstanding_courses():
    state = run_sequential("STU-101")
    assert state.status == "completed"
    assert state.data["completed"] == ["CS502", "CS504"]
    assert state.data["recommendations"] == ["CS501", "CS503"]


def test_sequential_stops_without_record():
    state = run_sequential("STU-999")
    assert state.status == "failed"
    assert "recommendations" not in state.data  # nothing invented


# --- Parallel ---------------------------------------------------------------
def test_parallel_combines_results_and_is_faster():
    result = run_parallel(RECORD, delays=(0.2, 0.2, 0.2))
    assert result["results"]["completed_credits"] == 6
    assert len(result["results"]["failed_or_withdrawn"]) == 2
    assert result["parallel_seconds"] < result["sequential_estimate_seconds"]


# --- Routing ----------------------------------------------------------------
def test_rule_based_routing():
    assert rule_based_route("What is the admission deadline?") == "admission_handler"
    assert rule_based_route("I cannot register for CS701.") == "registration_handler"
    assert rule_based_route("Hello") == "clarification"


def test_rule_based_routing_limitation():
    # the word "admission" misleads the keyword router
    text = "I have completed my admission process, but the portal does not allow me to select my courses."
    assert rule_based_route(text) == "admission_handler"


def test_llm_route_validated():
    good = llm_route("x", FakeLLM({"intent": "course_registration", "confidence": 0.94}))
    assert good["handler"] == "registration_handler"
    assert llm_route("x", FakeLLM({"intent": "hack", "confidence": 0.99}))["handler"] == "clarification"
    assert llm_route("x", FakeLLM({"intent": "fee", "confidence": 0.3}))["handler"] == "clarification"


def test_llm_route_falls_back_when_unavailable():
    result = llm_route("What is my fee?", FakeLLM(LLMError("down")))
    assert result["handler"] == "fee_handler"


# --- Planner-Executor -------------------------------------------------------
def test_plan_is_valid_and_t5_is_independent():
    plan = create_plan("semester plan")
    assert validate_plan(plan) == []
    assert execution_stages(plan)[0] == ["T1", "T5"]


def test_invalid_llm_plan_rejected():
    bad_plan = {"tasks": [{"task_id": "T1", "tool": "delete_records", "depends_on": []}]}
    assert validate_plan(bad_plan["tasks"])
    assert create_llm_plan("goal", FakeLLM(bad_plan)) == create_plan("goal")


def test_cycle_detected():
    plan = [
        {"task_id": "A", "tool": "get_student_record", "depends_on": ["B"]},
        {"task_id": "B", "tool": "get_available_courses", "depends_on": ["A"]},
    ]
    assert "plan contains a dependency cycle" in validate_plan(plan)


def test_executor_runs_plan():
    state = execute(create_plan(""), "STU-101")
    assert state.status == "completed"
    assert state.data["T6"] == ["CS501", "CS503"]
    assert state.data["T7"]["valid"] is True


# --- Reflection -------------------------------------------------------------
def test_reflection_removes_completed_and_ineligible():
    result = run_reflection(RECORD)
    assert "CS502" in result["draft"]
    assert any("already completed" in p for p in result["problems"])
    assert result["final"] == ["CS501", "CS503"]


# --- Evaluator-Optimizer ----------------------------------------------------
def test_evaluator_flags_violations():
    evaluation = evaluate(["CS502", "CS603", "CS601", "CS501"], RECORD)
    criteria = {c for c, _, _ in evaluation["feedback"]}
    assert {"completion_status", "course_availability", "academic_eligibility", "credit_hour_limit"} <= criteria


def test_evaluator_optimizer_converges():
    outcome = evaluator_optimizer(["CS501", "CS502", "CS503", "CS601", "CS603"], RECORD)
    assert outcome["passed"] is True
    assert outcome["plan"] == ["CS501", "CS503"]
    assert outcome["iterations"] <= 3


# --- Human-in-the-loop ------------------------------------------------------
def test_registration_requires_approval():
    request = {"student_id": "STU-101", "courses": ["CS501"]}
    assert submit_registration(request, None)["status"] == "awaiting_approval"
    approval = approve(request, "Coordinator")
    assert submit_registration(request, approval)["status"] == "submitted"


def test_changed_request_needs_new_approval():
    request = {"student_id": "STU-101", "courses": ["CS501"]}
    approval = approve(request, "Coordinator")
    changed = {"student_id": "STU-101", "courses": ["CS501", "CS503"]}
    assert submit_registration(changed, approval)["status"] == "approval_invalid"
