"""Minimal agent implementation exposing planned agentic patterns."""

from __future__ import annotations

def analyze_user_request(user_input: str) -> dict:
    normalized_input = user_input.strip()

    location = None
    if "전주" in normalized_input and "객사" in normalized_input:
        location = "전주 객사"
    elif "서울 홍대" in normalized_input or "홍대" in normalized_input:
        location = "서울 홍대"

    ambiguous_expressions = ["맛있는 거", "아무거나", "괜찮은 곳"]
    is_ambiguous_category = any(
        expression in normalized_input for expression in ambiguous_expressions
    )

    category = None
    if not is_ambiguous_category:
        if "한식" in normalized_input:
            category = "한식"
        elif any(keyword in normalized_input for keyword in ["일식", "초밥", "라멘"]):
            category = "일식"
        elif any(keyword in normalized_input for keyword in ["양식", "파스타", "스테이크"]):
            category = "양식"
        elif any(keyword in normalized_input for keyword in ["분식", "떡볶이"]):
            category = "분식"
        elif any(keyword in normalized_input for keyword in ["카페", "디저트"]):
            category = "카페"

    purpose = None
    if "데이트" in normalized_input:
        purpose = "데이트"
    elif "혼밥" in normalized_input:
        purpose = "혼밥"
    elif "친구" in normalized_input:
        purpose = "친구"
    elif "저녁" in normalized_input:
        purpose = "저녁"

    max_price_level = "보통"
    if any(keyword in normalized_input for keyword in ["저렴", "싼", "가성비"]):
        max_price_level = "저렴"
    elif any(
        keyword in normalized_input
        for keyword in ["비싸지 않고", "너무 비싸지", "부담스럽지"]
    ):
        max_price_level = "보통"

    top_k = 3
    if any(keyword in normalized_input for keyword in ["5곳", "5개", "다섯 곳", "다섯곳"]):
        top_k = 5
    elif any(keyword in normalized_input for keyword in ["2곳", "2개", "두 곳", "두곳"]):
        top_k = 2
    elif any(keyword in normalized_input for keyword in ["3곳", "3개", "세 곳", "세곳"]):
        top_k = 3

    return {
        "location": location,
        "category": category,
        "purpose": purpose,
        "max_price_level": max_price_level,
        "top_k": top_k,
        "is_ambiguous_category": is_ambiguous_category,
    }


class RestaurantAgent:
    """Minimal ReAct-style agent skeleton with trace storage."""

    ALLOWED_STEP_TYPES = {
        "User Input",
        "Thought",
        "Action",
        "Action Input",
        "Observation",
        "Final Answer",
    }

    def __init__(self) -> None:
        self.trace: list[dict[str, object]] = []

    def add_trace(self, step_type: str, content: object) -> None:
        if step_type not in self.ALLOWED_STEP_TYPES:
            raise ValueError(f"Unsupported trace step_type: {step_type}")
        self.trace.append({"step_type": step_type, "content": content})

    def format_trace(self) -> str:
        sections: list[str] = []
        for step in self.trace:
            sections.append(f"[{step['step_type']}]\n{step['content']}")
        return "\n\n".join(sections)

    def run(self, user_input: str) -> str:
        self.trace = []
        self.add_trace("User Input", user_input)
        return self.format_trace()
