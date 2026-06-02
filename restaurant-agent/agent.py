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


class RestaurantAgent:
    """Simple agent skeleton showing ReAct, Plan-and-Solve, Reflection hooks."""

    def plan(self, query: str) -> str:
        return f"사용자 요청을 분석하고 조건에 맞는 식당을 찾는다: {query}"

    def _extract_location(self, query: str) -> str:
        if "홍대" in query:
            return "서울 홍대"
        if "전주" in query or "객사" in query:
            return "전주 객사"
        return "전주 객사"

    def _extract_category(self, query: str) -> str | None:
        for category in ["한식", "양식", "일식", "분식", "카페"]:
            if category in query:
                return category
        return None

    def _extract_purpose(self, query: str) -> str | None:
        for purpose in ["친구", "저녁", "데이트", "혼밥", "점심", "술자리"]:
            if purpose in query:
                return purpose
        return None

    def _extract_max_price_level(self, query: str) -> str:
        for price_level in ["저렴", "보통", "비쌈"]:
            if price_level in query:
                return price_level
        return "비쌈"

    def act(self, query: str) -> str:
        location_result = search_restaurants_by_location(self._extract_location(query))
        if location_result["status"] == "error":
            return str(location_result["message"])

        category_result = filter_by_category(
            location_result["data"], self._extract_category(query)
        )
        if category_result["status"] == "error":
            return str(category_result["message"])

        purpose_result = filter_by_purpose(
            category_result["data"], self._extract_purpose(query)
        )
        if purpose_result["status"] == "error":
            return str(purpose_result["message"])

        price_result = filter_by_price(
            purpose_result["data"], self._extract_max_price_level(query)
        )
        if price_result["status"] == "error":
            return str(price_result["message"])

        sorted_result = sort_by_review_score(price_result["data"])
        if sorted_result["status"] == "error":
            return str(sorted_result["message"])

        limited_result = limit_results(sorted_result["data"], top_k=1)
        if limited_result["status"] == "error":
            return str(limited_result["message"])

        top_restaurant = limited_result["data"][0]
        return summarize_restaurant(top_restaurant)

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
