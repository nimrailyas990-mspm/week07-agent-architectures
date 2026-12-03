"""Run every architecture pattern on the academic support scenario.

    python src/main.py            # deterministic demos (no LLM needed)
    python src/main.py --llm      # also try LLM routing and LLM planning with Ollama
"""

import sys

from agents.evaluator.evaluator import evaluator_optimizer
from agents.human_in_the_loop.agent import approve, submit_registration
from agents.parallel.agent import run_parallel
from agents.planner_executor.executor import execute, execution_stages
from agents.planner_executor.planner import create_llm_plan, create_plan
from agents.reflection.agent import run_reflection
from agents.router.agent import handle, llm_route, rule_based_route
from agents.sequential.agent import run_sequential
from common import tools

STUDENT = "STU-101"


def title(text):
    print(f"\n{'=' * 60}\n{text}\n{'=' * 60}")


def main():
    use_llm = "--llm" in sys.argv
    llm = None
    if use_llm:
        from common.llm import OllamaClient

        llm = OllamaClient()

    record = tools.get_student_record(STUDENT)

    title("1. Sequential workflow")
    state = run_sequential(STUDENT)
    print("\n".join(state.log))
    print("Missing student ->", run_sequential("STU-999").error)

    title("2. Parallel execution")
    result = run_parallel(record)
    print(result["results"])
    print(f"Parallel: {result['parallel_seconds']} s  (sequential estimate {result['sequential_estimate_seconds']} s)")

    title("3. Routing")
    for request in [
        "What is the admission deadline?",
        "I cannot register for CS701.",
        "What is my outstanding fee?",
        "Which courses are required for MSCS?",
        "I have completed my admission process, but the portal does not allow me to select my courses.",
    ]:
        line = f"{rule_based_route(request):<22} <- {request}"
        if llm:
            line += f"\n    LLM: {llm_route(request, llm)}"
        print(line)
    print("Handler reply:", handle("What is my outstanding fee?"))

    title("4. Planner-Executor")
    plan = create_llm_plan("Analyze my academic progress and recommend courses", llm) if llm else create_plan("")
    for task in plan:
        print(f"{task['task_id']} {task['description']:<38} depends on {task['depends_on']}")
    print("Execution stages:", execution_stages(plan))
    executed = execute(plan, STUDENT)
    print("Recommendations:", executed.data.get("T6"), "| Validation:", executed.data.get("T7"))

    title("5. Reflection")
    reflection = run_reflection(record)
    print("Draft:   ", reflection["draft"])
    for problem in reflection["problems"]:
        print("  review:", problem)
    print("Revised: ", reflection["final"])

    title("6. Evaluator-Optimizer")
    outcome = evaluator_optimizer(["CS501", "CS502", "CS503", "CS601", "CS603"], record)
    for item in outcome["history"]:
        print(f"Iteration {item['iteration']}: {item['plan']} -> {item['evaluation']['score']}")
        for criterion, code, message in item["evaluation"]["feedback"]:
            print(f"    {criterion}: {code or ''} {message}")
    print("Final plan:", outcome["plan"], "| passed:", outcome["passed"])

    title("7. Human-in-the-loop")
    request = {"student_id": STUDENT, "courses": outcome["plan"]}
    print(submit_registration(request, None))
    approval = approve(request, approver="Academic Coordinator")
    print(submit_registration(request, approval))
    changed = {"student_id": STUDENT, "courses": outcome["plan"] + ["CS602"]}
    print(submit_registration(changed, approval))


if __name__ == "__main__":
    main()
