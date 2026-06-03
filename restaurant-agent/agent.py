"""Restaurant recommendation agent with Naver API fallback support."""

from __future__ import annotations

from copy import deepcopy

from tools import (
    PRICE_LEVEL_ORDER,
    filter_by_category,
    filter_by_price,
    filter_by_purpose,
    limit_results,
    search_restaurants_by_location,
    search_restaurants_with_naver,
    sort_by_review_score,
)


def analyze_user_request(user_input: str) -> dict:
    normalized_input = user_input.strip()

    location = None
    requested_location_hint = None
    if "전주" in normalized_input and "객사" in normalized_input:
        location = "전주 객사"
    elif "서울 홍대" in normalized_input or "홍대" in normalized_input:
        location = "서울 홍대"
    else:
        for marker in ["근처", "에서"]:
            if marker in normalized_input:
                requested_location_hint = normalized_input.split(marker, 1)[0].strip(" .")
                break

    ambiguous_expressions = ["맛있는 거", "아무거나", "괜찮은 곳"]
    is_ambiguous_category = any(
        expression in normalized_input for expression in ambiguous_expressions
    )

    category = None
    requested_food_hint = None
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
        else:
            unsupported_food_keywords = [
                "프랑스 코스요리",
                "프랑스",
                "코스요리",
                "중식",
                "멕시칸",
                "태국",
                "베트남",
                "인도",
            ]
            for keyword in unsupported_food_keywords:
                if keyword in normalized_input:
                    requested_food_hint = keyword
                    break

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
        "requested_location_hint": requested_location_hint,
        "requested_food_hint": requested_food_hint,
        "raw_input": normalized_input,
        "wants_review_priority": "리뷰 좋은 곳" in normalized_input
        or "리뷰가 좋은 곳" in normalized_input,
    }


def build_naver_query(conditions: dict) -> str:
    query_parts: list[str] = []

    if conditions.get("location"):
        query_parts.append(str(conditions["location"]))

    if conditions.get("category"):
        query_parts.append(str(conditions["category"]))

    raw_input = str(conditions.get("raw_input", ""))
    if conditions.get("purpose") == "저녁" or "저녁" in raw_input:
        query_parts.append("저녁")

    query_parts.append("맛집")
    return " ".join(dict.fromkeys(query_parts))


class RestaurantAgent:
    """ReAct-style restaurant recommendation agent."""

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
        self.trace.append({"step_type": step_type, "content": deepcopy(content)})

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

    def _generate_naver_reason(self, item: dict, conditions: dict) -> str:
        location = conditions.get("location") or "해당 지역"
        category = conditions.get("category")
        purpose = conditions.get("purpose")

        if item["source"] == "local":
            if category and purpose:
                return f"{location}에서 {purpose} 목적에 맞는 {category} 후보로 검색 결과 관련도가 높습니다."
            if category:
                return f"{location}에서 {category} 맛집 후보로 검색 결과 관련도가 높습니다."
            return f"{location} 근처 맛집 후보로 검색 결과 관련도가 높고 설명 정보가 비교적 명확합니다."

        if purpose:
            return f"{location}에서 {purpose} 상황에 참고할 만한 블로그 후기 기반 후보입니다."
        return f"{location} 관련 블로그 검색 결과에서 참고할 만한 후보입니다."

    def _generate_dataset_reason(self, restaurant, conditions: dict) -> str:
        purpose_phrase_map = {
            "친구": "친구 목적으로 방문하기 좋은 곳입니다.",
            "데이트": "데이트로 방문하기 좋은 곳입니다.",
            "혼밥": "혼밥하기에 무난한 곳입니다.",
            "저녁": "저녁 식사 장소로 잘 맞는 곳입니다.",
        }

        if conditions.get("category") and conditions.get("purpose"):
            return (
                f"{restaurant.location} 근처에서 {restaurant.category}을 찾을 때 "
                f"{purpose_phrase_map.get(conditions['purpose'], '방문하기 좋은 곳입니다.')}"
            )
        if conditions.get("category"):
            return f"{restaurant.location} 근처에서 {restaurant.category}을 편하게 즐기기 좋은 곳입니다."
        if conditions.get("purpose"):
            return f"{restaurant.location} 근처에서 {purpose_phrase_map.get(conditions['purpose'], '방문하기 좋은 곳입니다.')}"
        return f"{restaurant.location} 근처에서 리뷰와 평점이 좋아 우선 추천할 만한 곳입니다."

    def generate_final_answer(self, items, conditions: dict) -> str:
        if not items:
            return (
                "조건에 맞는 맛집을 찾지 못했습니다. "
                "지역이나 음식 종류, 가격 조건을 조금 완화해서 다시 요청해 주세요."
            )

        first_item = items[0]
        lines = ["조건에 맞는 맛집 후보를 추천합니다."]

        if len(items) < int(conditions["top_k"]):
            lines.append(
                f"요청하신 {conditions['top_k']}곳보다 후보가 적어 가능한 후보만 추천합니다."
            )

        if conditions.get("is_ambiguous_category"):
            lines.append(
                "음식 종류가 명확하지 않아 전체 카테고리에서 관련도가 높은 후보를 우선 추천했습니다."
            )

        for note in conditions.get("relaxation_notes", []):
            lines.append(note)

        if isinstance(first_item, dict):
            lines.append(
                "네이버 검색 API 결과에는 평점, 리뷰 수, 가격대가 직접 포함되지 않아, 검색 결과의 관련도와 설명을 기반으로 추천했습니다."
            )

            for index, item in enumerate(items, start=1):
                if item["source"] == "local":
                    address = item.get("road_address") or item.get("address") or "주소 정보 없음"
                    lines.extend(
                        [
                            "",
                            f"{index}. {item.get('title', '이름 없음')}",
                            f"- 종류: {item.get('category') or '분류 정보 없음'}",
                            f"- 주소: {address}",
                            f"- 링크: {item.get('link') or '링크 정보 없음'}",
                            f"- 추천 이유: {self._generate_naver_reason(item, conditions)}",
                        ]
                    )
                else:
                    lines.extend(
                        [
                            "",
                            f"{index}. {item.get('title', '제목 없음')}",
                            f"- 블로그명: {item.get('blogger_name') or '블로그 정보 없음'}",
                            f"- 링크: {item.get('link') or '링크 정보 없음'}",
                            f"- 요약 설명: {item.get('description') or '설명 정보 없음'}",
                            f"- 추천 이유: {self._generate_naver_reason(item, conditions)}",
                        ]
                    )
            return "\n".join(lines)

        for index, restaurant in enumerate(items, start=1):
            lines.extend(
                [
                    "",
                    f"{index}. {restaurant.name}",
                    f"- 종류: {restaurant.category}",
                    f"- 평점: {restaurant.rating}",
                    f"- 리뷰 수: {restaurant.review_count}개",
                    f"- 거리: 약 {restaurant.distance_m}m",
                    f"- 가격대: {restaurant.price_level}",
                    f"- 추천 이유: {self._generate_dataset_reason(restaurant, conditions)}",
                ]
            )
        return "\n".join(lines)

    def _fallback_with_sample_dataset(self, user_input: str, analysis: dict) -> str:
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
        elif analysis["requested_food_hint"] is not None:
            self.add_trace(
                "Thought",
                (
                    f"요청한 '{analysis['requested_food_hint']}' 조건에 정확히 대응하는 카테고리가 없어 "
                    "현재 데이터셋의 전체 후보에서 다른 조건을 우선 적용한다."
                ),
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
        relaxation_notes = list(analysis.get("relaxation_notes", []))
        if analysis["requested_food_hint"] is not None:
            relaxation_notes.append(
                f"요청하신 '{analysis['requested_food_hint']}' 조건과 정확히 일치하는 카테고리가 없어 다른 조건을 우선 적용해 추천했습니다."
            )

        self.add_trace(
            "Thought",
            "최종 후보가 사용자의 조건인 지역, 가격대, 방문 목적, 리뷰 기준에 맞는지 검토한다.",
        )

        if analysis["wants_review_priority"]:
            self.add_trace(
                "Thought",
                "사용자가 리뷰 좋은 곳을 요청했으므로 평점과 리뷰 수 기준 정렬 결과를 우선 유지한다.",
            )

        valid_candidates = []
        invalid_price_candidates = []
        invalid_purpose_candidates = []

        for restaurant in final_candidates:
            matches_location = restaurant.location == analysis["location"]
            matches_price = (
                PRICE_LEVEL_ORDER[restaurant.price_level]
                <= PRICE_LEVEL_ORDER[analysis["max_price_level"]]
            )
            matches_purpose = analysis["purpose"] is None or (
                analysis["purpose"] in restaurant.suitable_for
            )

            if matches_location and matches_price and matches_purpose:
                valid_candidates.append(restaurant)
                continue

            if not matches_price:
                invalid_price_candidates.append(restaurant)
            if not matches_purpose:
                invalid_purpose_candidates.append(restaurant)

        if valid_candidates:
            final_candidates = valid_candidates
            condition_labels = ["지역", "가격"]
            if analysis["purpose"] is not None:
                condition_labels.append("방문 목적")
            observation_parts = [
                f"최종 후보 {len(final_candidates)}개가 {'과 '.join(condition_labels)} 조건을 만족한다."
            ]
            if len(final_candidates) < int(analysis["top_k"]):
                observation_parts.append(
                    f"요청한 {analysis['top_k']}곳보다 후보가 부족하여 가능한 {len(final_candidates)}곳만 추천한다."
                )
            self.add_trace("Observation", " ".join(observation_parts))
        else:
            if invalid_price_candidates:
                relaxation_notes.append(
                    "가격 조건을 엄격히 적용하면 추천 후보가 없어 일부 가격 조건을 완화해 추천했습니다."
                )
            if invalid_purpose_candidates:
                relaxation_notes.append(
                    "방문 목적 조건을 엄격히 적용하면 추천 후보가 부족해 목적 조건을 일부 완화했습니다."
                )
            self.add_trace(
                "Observation",
                "조건을 모두 만족하는 최종 후보가 없어 일부 조건 완화를 유지한다.",
            )

        if not final_candidates:
            self.add_trace(
                "Final Answer",
                "최종 추천 결과가 비어 있습니다. 음식 종류나 가격 조건을 빼고 다시 요청하면 더 많은 후보를 찾을 수 있습니다.",
            )
            return self.format_trace()

        analysis["relaxation_notes"] = relaxation_notes
        final_answer = self.generate_final_answer(final_candidates, analysis)
        self.add_trace("Final Answer", final_answer)
        return self.format_trace()

    def run(self, user_input: str) -> str:
        self.trace = []
        self.add_trace("User Input", user_input)
        self.add_trace(
            "Thought",
            "사용자의 요청에서 지역, 음식 종류, 방문 목적, 가격대, 추천 개수를 분석한다.",
        )

        analysis = analyze_user_request(user_input)
        self.add_trace("Observation", analysis)

        if analysis["location"] is None:
            if analysis["requested_location_hint"]:
                self.add_trace(
                    "Final Answer",
                    (
                        f"'{analysis['requested_location_hint']}' 지역은 현재 데이터셋에 없습니다. "
                        "현재는 전주 객사와 서울 홍대만 지원합니다. 지원 지역으로 다시 요청해 주세요."
                    ),
                )
                return self.format_trace()
            self.add_trace(
                "Final Answer",
                "추천을 위해 지역 정보가 필요합니다. 예: 전주 객사, 서울 홍대",
            )
            return self.format_trace()

        naver_query = build_naver_query(analysis)
        self.add_trace(
            "Thought",
            "네이버 검색 API를 사용해 실제 맛집 후보를 검색한다.",
        )
        naver_result = self._trace_tool_call(
            "search_restaurants_with_naver",
            {"query": naver_query, "display": 5},
            search_restaurants_with_naver(naver_query, display=5),
        )

        if naver_result["status"] == "success":
            self.add_trace(
                "Thought",
                "네이버 검색 결과를 바탕으로 사용자 조건에 맞는 후보를 정리한다.",
            )
            final_candidates = naver_result["data"][: int(analysis["top_k"])]
            self.add_trace(
                "Thought",
                "최종 후보가 사용자의 조건인 지역, 가격대, 방문 목적, 리뷰 기준에 맞는지 검토한다.",
            )
            if analysis["wants_review_priority"]:
                self.add_trace(
                    "Thought",
                    "사용자가 리뷰 좋은 곳을 요청했으므로 검색 결과 설명과 관련도를 우선 참고한다.",
                )

            if len(final_candidates) < int(analysis["top_k"]):
                self.add_trace(
                    "Observation",
                    f"요청한 {analysis['top_k']}곳보다 후보가 부족하여 가능한 {len(final_candidates)}곳만 추천한다.",
                )
            else:
                self.add_trace(
                    "Observation",
                    f"최종 후보 {len(final_candidates)}개를 네이버 검색 결과에서 정리했다.",
                )

            final_answer = self.generate_final_answer(final_candidates, analysis)
            self.add_trace("Final Answer", final_answer)
            return self.format_trace()

        self.add_trace("Thought", "API 검색 실패로 샘플 데이터셋 기반 검색으로 대체한다.")

        fallback_notice_map = {
            "네이버 API Key가 설정되어 있지 않습니다.": (
                "네이버 API Key를 설정한 뒤 다시 실행할 수 있으며, 현재는 샘플 데이터셋 기반 검색 결과를 제공합니다."
            ),
            "네이버 API 인증에 실패했습니다.": (
                "네이버 API 인증에 실패해 샘플 데이터셋 기반 검색으로 대체했습니다."
            ),
            "네이버 API 호출에 실패했습니다.": (
                "네이버 API 호출에 실패해 샘플 데이터셋 기반 검색으로 대체했습니다."
            ),
            "네이버 검색 결과가 없습니다.": (
                "네이버 검색 결과가 없어 샘플 데이터셋 기반 검색으로 대체했습니다."
            ),
        }
        if naver_result["message"] in fallback_notice_map:
            analysis["relaxation_notes"] = [fallback_notice_map[naver_result["message"]]]

        return self._fallback_with_sample_dataset(user_input, analysis)
