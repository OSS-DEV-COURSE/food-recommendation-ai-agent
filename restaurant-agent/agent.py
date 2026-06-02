"""Minimal agent implementation exposing planned agentic patterns."""

from __future__ import annotations

from tools import (
    filter_by_category,
    filter_by_price,
    filter_by_purpose,
    limit_results,
    search_restaurants_by_location,
    sort_by_review_score,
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

    def _trace_tool_call(
        self,
        action_name: str,
        action_input: dict[str, object],
        tool_result: dict[str, object],
    ) -> dict[str, object]:
        self.add_trace("Action", action_name)
        self.add_trace("Action Input", action_input)
        self.add_trace("Observation", tool_result["message"])
        return tool_result

    def generate_final_answer(
        self, restaurants: list[object], conditions: dict[str, object]
    ) -> str:
        if not restaurants:
            return (
                "조건에 맞는 맛집을 찾지 못했습니다. "
                "지역이나 음식 종류, 가격 조건을 조금 완화해서 다시 요청해 주세요."
            )

        lines = ["조건에 맞는 맛집을 추천해드릴게요."]

        if len(restaurants) < int(conditions["top_k"]):
            lines.append(
                f"요청하신 {conditions['top_k']}곳보다 후보가 적어 가능한 후보만 추천해드립니다."
            )

        if conditions["is_ambiguous_category"]:
            lines.append(
                "음식 종류가 명확하지 않아 전체 카테고리에서 리뷰가 좋은 곳을 우선 추천했습니다."
            )

        for index, restaurant in enumerate(restaurants, start=1):
            purpose_phrase_map = {
                "친구": "친구와 함께",
                "데이트": "데이트로",
                "혼밥": "혼밥하기에",
                "저녁": "저녁 식사로",
            }
            purpose_phrase = purpose_phrase_map.get(conditions["purpose"], "방문하기에")

            if conditions["category"] is not None and conditions["purpose"] is not None:
                recommendation_reason = (
                    f"{restaurant.location} 근처에서 "
                    f"{purpose_phrase} {restaurant.category}을 즐기기 좋은 곳입니다."
                )
            elif conditions["category"] is not None:
                recommendation_reason = (
                    f"{restaurant.location} 근처에서 "
                    f"{restaurant.category}을 편하게 즐기기 좋은 곳입니다."
                )
            elif conditions["purpose"] is not None:
                recommendation_reason = (
                    f"{restaurant.location} 근처에서 "
                    f"{conditions['purpose']} 목적으로 방문하기 좋은 곳입니다."
                )
            else:
                recommendation_reason = (
                    f"{restaurant.location} 근처에서 리뷰와 평점이 좋아 우선 추천할 만한 곳입니다."
                )

            lines.extend(
                [
                    "",
                    f"{index}. {restaurant.name}",
                    f"- 종류: {restaurant.category}",
                    f"- 평점: {restaurant.rating}",
                    f"- 리뷰 수: {restaurant.review_count}개",
                    f"- 거리: 약 {restaurant.distance_m}m",
                    f"- 가격대: {restaurant.price_level}",
                    f"- 추천 이유: {recommendation_reason}",
                ]
            )

        return "\n".join(lines)

    def run(self, user_input: str) -> str:
        self.trace = []
        self.add_trace("User Input", user_input)
        self.add_trace(
            "Thought",
            "사용자의 요청에서 지역, 음식 종류, 방문 목적, 가격대, 추천 개수를 추출해야 한다.",
        )

        analysis = analyze_user_request(user_input)
        self.add_trace("Observation", analysis)

        if analysis["location"] is None:
            self.add_trace(
                "Final Answer",
                (
                    "지역 정보가 필요합니다. 전주 객사 또는 서울 홍대처럼 지역을 포함해서 다시 요청해 주세요. "
                    "예: 전주 객사에서 친구랑 저녁 먹기 좋은 한식 3곳 추천해줘"
                ),
            )
            return self.format_trace()

        self.add_trace(
            "Thought",
            (
                "검색 → 음식 종류 필터링 → 방문 목적 필터링 → 가격 필터링 → "
                "리뷰 기준 정렬 → 최종 추천 순서로 진행한다."
            ),
        )

        if analysis["is_ambiguous_category"]:
            self.add_trace(
                "Thought",
                "음식 종류 표현이 모호하므로 카테고리 필터는 적용하지 않고 다른 조건을 우선 사용한다.",
            )

        location_result = self._trace_tool_call(
            "search_restaurants_by_location",
            {"location": analysis["location"]},
            search_restaurants_by_location(analysis["location"]),
        )
        if location_result["status"] == "error":
            self.add_trace(
                "Final Answer",
                (
                    f"{location_result['message']} "
                    "대신 전주 객사나 서울 홍대처럼 현재 데이터셋에 있는 지역으로 요청해 주세요."
                ),
            )
            return self.format_trace()

        candidates = location_result["data"]

        if analysis["category"] is not None:
            category_result = self._trace_tool_call(
                "filter_by_category",
                {
                    "candidate_count": len(candidates),
                    "category": analysis["category"],
                },
                filter_by_category(candidates, analysis["category"]),
            )
            if category_result["status"] == "success":
                candidates = category_result["data"]
            else:
                self.add_trace(
                    "Thought",
                    "음식 종류 조건이 너무 강해 결과가 사라졌으므로 해당 조건을 완화하고 기존 후보를 유지한다.",
                )

        if analysis["purpose"] is not None:
            purpose_result = self._trace_tool_call(
                "filter_by_purpose",
                {
                    "candidate_count": len(candidates),
                    "purpose": analysis["purpose"],
                },
                filter_by_purpose(candidates, analysis["purpose"]),
            )
            if purpose_result["status"] == "success":
                candidates = purpose_result["data"]
            else:
                self.add_trace(
                    "Thought",
                    "방문 목적 조건이 너무 강해 결과가 사라졌으므로 해당 조건을 완화하고 기존 후보를 유지한다.",
                )

        price_result = self._trace_tool_call(
            "filter_by_price",
            {
                "candidate_count": len(candidates),
                "max_price_level": analysis["max_price_level"],
            },
            filter_by_price(candidates, analysis["max_price_level"]),
        )
        if price_result["status"] == "success":
            candidates = price_result["data"]
        else:
            self.add_trace(
                "Thought",
                "가격 조건이 너무 강해 결과가 사라졌으므로 가격 제한을 완화하고 기존 후보를 유지한다.",
            )

        sort_result = self._trace_tool_call(
            "sort_by_review_score",
            {"candidate_count": len(candidates)},
            sort_by_review_score(candidates),
        )
        if sort_result["status"] == "error":
            self.add_trace(
                "Final Answer",
                "추천 후보를 정렬하지 못했습니다. 조건을 조금 더 넓히거나 지역과 목적만으로 다시 요청해 주세요.",
            )
            return self.format_trace()
        candidates = sort_result["data"]

        limit_result = self._trace_tool_call(
            "limit_results",
            {
                "candidate_count": len(candidates),
                "top_k": analysis["top_k"],
            },
            limit_results(candidates, analysis["top_k"]),
        )
        if limit_result["status"] == "error":
            self.add_trace(
                "Final Answer",
                "추천 개수를 확정하지 못했습니다. 2곳, 3곳, 5곳처럼 다시 요청해 주세요.",
            )
            return self.format_trace()

        final_candidates = limit_result["data"]
        self.add_trace(
            "Thought",
            "현재 추천 결과를 점검했다. 조건 완화가 적용된 경우에도 사용자의 핵심 의도인 지역과 목적이 최대한 유지되도록 했다.",
        )

        if not final_candidates:
            self.add_trace(
                "Final Answer",
                "최종 추천 결과가 비어 있습니다. 음식 종류나 가격 조건을 빼고 다시 요청하면 더 많은 후보를 찾을 수 있습니다.",
            )
            return self.format_trace()

        final_answer = self.generate_final_answer(final_candidates, analysis)
        self.add_trace("Final Answer", final_answer)
        return self.format_trace()
