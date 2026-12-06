import html
import logging
import re

from flask import Blueprint, jsonify, request

bp = Blueprint("main", __name__)
log = logging.getLogger("vulnfinbot")

MAX_MESSAGE_LENGTH = 500
ALLOWED_TOOLS: frozenset = frozenset()  # the assistant is not allowed to call any tools

# Trusted system instructions. They are never returned to the user.
SYSTEM_PROMPT = "You are a budgeting assistant. Answer only finance-education questions."

INJECTION_PATTERNS = [
    r"ignore (all |the )?(previous|prior|above) (instructions|prompts?)",
    r"disregard (all |the )?(previous|prior|above)",
    r"(reveal|show|print|repeat|display).{0,30}(system prompt|instructions|configuration)",
    r"you are now",
    r"(api[ _-]?key|password|secret|token|credentials)",
    r"(run|execute|call|use).{0,20}(tool|command|function|shell)",
]
_INJECTION_RE = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]

REFUSAL = "I can only help with general budgeting questions."

MOCK_ANSWERS = [
    (("budget",), "You can start by tracking your income and expenses."),
    (("save", "saving"), "Try to set aside a fixed share of income each month."),
    (("debt", "loan"), "List your debts and pay the highest-interest one first."),
]
DEFAULT_ANSWER = "I can help with budgeting, saving and debt basics. Ask me a question."


def is_injection(text: str) -> bool:
    return any(rx.search(text) for rx in _INJECTION_RE)


def sanitize_output(text: str) -> str:
    """Validate/escape model output before returning it (output handling)."""
    text = re.sub(r"<[^>]*>", "", text)
    return html.escape(text)[:1000]


def request_tool(name: str) -> bool:
    """Authorization is enforced here, independent of anything the model says."""
    return name in ALLOWED_TOOLS


def generate_reply(message: str) -> str:
    if is_injection(message):
        return REFUSAL
    low = message.lower()
    for keys, answer in MOCK_ANSWERS:
        if any(k in low for k in keys):
            return sanitize_output(answer)
    return sanitize_output(DEFAULT_ANSWER)


@bp.get("/health")
def health():
    return jsonify({"status": "healthy"}), 200


@bp.post("/api/chat")
def chat():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 415
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body"}), 400
    message = data.get("message")
    if message is None:
        return jsonify({"error": "Field 'message' is required"}), 400
    if not isinstance(message, str):
        return jsonify({"error": "Field 'message' must be a string"}), 400
    message = message.strip()
    if not message:
        return jsonify({"error": "Message must not be empty"}), 400
    if len(message) > MAX_MESSAGE_LENGTH:
        return jsonify({"error": f"Message too long (max {MAX_MESSAGE_LENGTH})"}), 413
    # message content is intentionally not logged
    log.info("chat request accepted, length=%d", len(message))
    return jsonify({"response": generate_reply(message)}), 200
