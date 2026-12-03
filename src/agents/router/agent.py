"""Routing: choose which handler should process a helpdesk request."""

from common.llm import LLMError

ALLOWED_INTENTS = {
    "admission": "admission_handler",
    "course_registration": "registration_handler",
    "fee": "fee_handler",
    "academic": "academic_handler",
}
CONFIDENCE_THRESHOLD = 0.7

HANDLERS = {
    "admission_handler": lambda q: "Admission office: deadlines and application steps.",
    "registration_handler": lambda q: "Registration desk: checking course registration status.",
    "fee_handler": lambda q: "Finance office: fee status and payment deadlines.",
    "academic_handler": lambda q: "Academic office: program and degree requirements.",
    "clarification": lambda q: "Could you tell me whether this is about admission, registration, fees or degree requirements?",
}

ROUTER_PROMPT = f"""Classify the student's request into exactly one intent from:
{', '.join(ALLOWED_INTENTS)}.
Return ONLY JSON: {{"intent": "<intent>", "confidence": <0.0-1.0>}}"""


def rule_based_route(request: str) -> str:
    """Predictable but limited keyword routing."""
    text = request.lower()
    if "admission" in text:
        return "admission_handler"
    if "register" in text or "registration" in text:
        return "registration_handler"
    if "fee" in text or "payment" in text:
        return "fee_handler"
    if "degree" in text or "required" in text or "requirement" in text:
        return "academic_handler"
    return "clarification"


def llm_route(request: str, llm) -> dict:
    """LLM interprets intent; the application validates the result before using it."""
    try:
        result = llm.chat_json(ROUTER_PROMPT, request)
    except LLMError as exc:
        return {"handler": rule_based_route(request), "reason": f"LLM unavailable, used rules ({exc})"}

    intent = result.get("intent")
    try:
        confidence = float(result.get("confidence", 0))
    except (TypeError, ValueError):
        confidence = 0.0

    if intent not in ALLOWED_INTENTS:
        return {"handler": "clarification", "reason": f"intent '{intent}' not allowed"}
    if confidence < CONFIDENCE_THRESHOLD:
        return {"handler": "clarification", "reason": f"low confidence {confidence:.2f}"}
    return {"handler": ALLOWED_INTENTS[intent], "intent": intent, "confidence": confidence}


def handle(request: str, llm=None) -> str:
    handler = llm_route(request, llm)["handler"] if llm else rule_based_route(request)
    return HANDLERS[handler](request)
