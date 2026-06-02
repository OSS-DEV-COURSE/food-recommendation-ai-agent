"""Data models for the restaurant agent."""

from dataclasses import dataclass


@dataclass
class Restaurant:
    name: str
    location: str
    category: str
    rating: float
    review_count: int
    distance_m: int
    price_level: str  # "저렴", "보통", "비쌈" 중 하나를 사용
    suitable_for: list[str]  # 예: "친구", "저녁", "데이트", "혼밥", "점심", "술자리"
    description: str


@dataclass
class AgentResult:
    query: str
    plan: str
    recommendation: str
    reflection: str
