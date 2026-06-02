"""Minimal agent implementation exposing planned agentic patterns."""

from data import SAMPLE_RESTAURANTS
from models import AgentResult
from tools import filter_restaurants, summarize_restaurant


class RestaurantAgent:
    """Simple agent skeleton showing ReAct, Plan-and-Solve, Reflection hooks."""

    def plan(self, query: str) -> str:
        return f"사용자 요청을 분석하고 조건에 맞는 식당을 찾는다: {query}"

    def act(self, query: str) -> str:
        candidates = filter_restaurants(SAMPLE_RESTAURANTS, query)
        if not candidates:
            return "조건에 맞는 식당을 찾지 못했습니다."
        return summarize_restaurant(candidates[0])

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
