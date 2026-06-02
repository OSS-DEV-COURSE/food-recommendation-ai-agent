"""Minimal agent implementation exposing planned agentic patterns."""

from __future__ import annotations

from models import AgentResult
from tools import (
    filter_by_category,
    filter_by_price,
    filter_by_purpose,
    limit_results,
    search_restaurants_by_location,
    sort_by_review_score,
    summarize_restaurant,
)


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
    """Simple agent skeleton showing ReAct, Plan-and-Solve, Reflection hooks."""

    def plan(self, query: str) -> str:
        return f"사용자 요청을 분석하고 조건에 맞는 식당을 찾는다: {query}"

    def act(self, query: str) -> str:
        analysis = analyze_user_request(query)

        if analysis["location"] is None:
            return "지역 정보를 찾지 못했습니다. 예: 전주 객사, 서울 홍대"

        location_result = search_restaurants_by_location(analysis["location"])
        if location_result["status"] == "error":
            return str(location_result["message"])

        category_result = filter_by_category(location_result["data"], analysis["category"])
        if category_result["status"] == "error":
            return str(category_result["message"])

        purpose_result = filter_by_purpose(category_result["data"], analysis["purpose"])
        if purpose_result["status"] == "error":
            return str(purpose_result["message"])

        price_result = filter_by_price(purpose_result["data"], analysis["max_price_level"])
        if price_result["status"] == "error":
            return str(price_result["message"])

        sorted_result = sort_by_review_score(price_result["data"])
        if sorted_result["status"] == "error":
            return str(sorted_result["message"])

        limited_result = limit_results(sorted_result["data"], top_k=analysis["top_k"])
        if limited_result["status"] == "error":
            return str(limited_result["message"])

        recommendations = [
            summarize_restaurant(restaurant) for restaurant in limited_result["data"]
        ]
        return "\n".join(recommendations)

    def reflect(self, recommendation: str) -> str:
        return f"현재 결과를 점검했습니다. 다음 단계에서는 추천 근거를 더 구조화할 수 있습니다. 결과: {recommendation}"

    def run(self, query: str) -> AgentResult:
        plan = self.plan(query)
        recommendation = self.act(query)
        reflection = self.reflect(recommendation)
        return AgentResult(
            query=query,
            plan=plan,
            recommendation=recommendation,
            reflection=reflection,
        )
