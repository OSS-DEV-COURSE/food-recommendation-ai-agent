"""Utility tools used by the agent."""

from __future__ import annotations

from data import RESTAURANTS
from models import Restaurant


ToolResult = dict[str, object]
PRICE_LEVEL_ORDER = {"저렴": 0, "보통": 1, "비쌈": 2}


def _build_result(status: str, message: str, data: object) -> ToolResult:
    return {
        "status": status,
        "message": message,
        "data": data,
    }


def _restaurant_name_list(restaurants: list[Restaurant], preview_limit: int = 5) -> str:
    if not restaurants:
        return "없음"

    names = [restaurant.name for restaurant in restaurants[:preview_limit]]
    if len(restaurants) > preview_limit:
        names.append("...")
    return ", ".join(names)


def search_restaurants_by_location(location: str) -> ToolResult:
    normalized_location = location.strip().lower()
    matched = [
        restaurant
        for restaurant in RESTAURANTS
        if normalized_location and normalized_location in restaurant.location.lower()
    ]

    if not matched:
        available_locations = sorted({restaurant.location for restaurant in RESTAURANTS})
        return _build_result(
            "error",
            (
                f"지역 검색 실패. 입력한 지역 '{location}'과 일치하는 맛집을 찾지 못했습니다. "
                f"현재 데이터셋에서 검색 가능한 주요 지역은 {', '.join(available_locations)} 입니다."
            ),
            [],
        )

    return _build_result(
        "success",
        (
            f"지역 검색 성공. '{location}' 조건으로 {len(matched)}개의 맛집 후보를 찾았습니다. "
            f"후보 예시는 {_restaurant_name_list(matched)} 입니다."
        ),
        matched,
    )


def filter_by_category(restaurants: list[Restaurant], category: str | None) -> ToolResult:
    if category is None:
        return _build_result(
            "success",
            f"음식 종류 조건이 없어 기존 후보 {len(restaurants)}개를 그대로 유지했습니다.",
            restaurants,
        )

    normalized_category = category.strip().lower()
    matched = [
        restaurant
        for restaurant in restaurants
        if restaurant.category.lower() == normalized_category
    ]

    if not matched:
        available_categories = sorted({restaurant.category for restaurant in restaurants})
        return _build_result(
            "error",
            (
                f"음식 종류 필터 실패. '{category}'에 해당하는 후보가 없습니다. "
                f"현재 후보군에서 선택 가능한 음식 종류는 {', '.join(available_categories)} 입니다."
            ),
            [],
        )

    return _build_result(
        "success",
        (
            f"음식 종류 필터 성공. '{category}' 조건 적용 후 {len(matched)}개가 남았습니다. "
            f"후보 예시는 {_restaurant_name_list(matched)} 입니다."
        ),
        matched,
    )


def filter_by_purpose(restaurants: list[Restaurant], purpose: str | None) -> ToolResult:
    if purpose is None:
        return _build_result(
            "success",
            f"방문 목적 조건이 없어 기존 후보 {len(restaurants)}개를 그대로 유지했습니다.",
            restaurants,
        )

    normalized_purpose = purpose.strip().lower()
    matched = [
        restaurant
        for restaurant in restaurants
        if any(tag.lower() == normalized_purpose for tag in restaurant.suitable_for)
    ]

    if not matched:
        available_purposes = sorted(
            {purpose_tag for restaurant in restaurants for purpose_tag in restaurant.suitable_for}
        )
        return _build_result(
            "error",
            (
                f"방문 목적 필터 실패. '{purpose}' 목적에 맞는 후보가 없습니다. "
                f"현재 후보군에서 사용할 수 있는 방문 목적 태그는 {', '.join(available_purposes)} 입니다."
            ),
            [],
        )

    return _build_result(
        "success",
        (
            f"방문 목적 필터 성공. '{purpose}' 조건 적용 후 {len(matched)}개가 남았습니다. "
            f"후보 예시는 {_restaurant_name_list(matched)} 입니다."
        ),
        matched,
    )


def filter_by_price(restaurants: list[Restaurant], max_price_level: str) -> ToolResult:
    if max_price_level not in PRICE_LEVEL_ORDER:
        return _build_result(
            "error",
            (
                f"가격 필터 실패. '{max_price_level}'은 지원하지 않는 가격대입니다. "
                "허용 값은 저렴, 보통, 비쌈 입니다."
            ),
            [],
        )

    max_order = PRICE_LEVEL_ORDER[max_price_level]
    allowed_levels = [
        price_level
        for price_level, order in PRICE_LEVEL_ORDER.items()
        if order <= max_order
    ]
    matched = [
        restaurant
        for restaurant in restaurants
        if PRICE_LEVEL_ORDER[restaurant.price_level] <= max_order
    ]

    if not matched:
        return _build_result(
            "error",
            (
                f"가격 필터 실패. 최대 가격대 '{max_price_level}' 이하 조건을 적용했지만 결과가 없습니다. "
                f"현재 허용된 가격대는 {', '.join(allowed_levels)} 입니다."
            ),
            [],
        )

    return _build_result(
        "success",
        (
            f"가격 필터 성공. 최대 가격대 '{max_price_level}' 이하 조건으로 {len(matched)}개가 남았습니다. "
            f"허용 가격대는 {', '.join(allowed_levels)} 입니다."
        ),
        matched,
    )


def sort_by_review_score(restaurants: list[Restaurant]) -> ToolResult:
    sorted_restaurants = sorted(
        restaurants,
        key=lambda restaurant: (restaurant.rating, restaurant.review_count),
        reverse=True,
    )

    if not sorted_restaurants:
        return _build_result(
            "error",
            "정렬 실패. 정렬할 후보가 비어 있습니다.",
            [],
        )

    top_restaurant = sorted_restaurants[0]
    return _build_result(
        "success",
        (
            f"정렬 성공. 평점 내림차순, 리뷰 수 내림차순 기준으로 후보를 정렬했습니다. "
            f"현재 1순위는 {top_restaurant.name}(평점 {top_restaurant.rating}, 리뷰 {top_restaurant.review_count}개) 입니다."
        ),
        sorted_restaurants,
    )


def limit_results(restaurants: list[Restaurant], top_k: int) -> ToolResult:
    if top_k <= 0:
        return _build_result(
            "error",
            f"결과 제한 실패. top_k는 1 이상의 정수여야 하지만 현재 값은 {top_k} 입니다.",
            [],
        )

    limited = restaurants[:top_k]
    return _build_result(
        "success",
        (
            f"결과 제한 성공. 상위 {top_k}개 중 실제로 {len(limited)}개를 반환합니다. "
            f"반환 후보는 {_restaurant_name_list(limited)} 입니다."
        ),
        limited,
    )


def summarize_restaurant(restaurant: Restaurant) -> str:
    return (
        f"{restaurant.name} 추천. "
        f"위치: {restaurant.location}, 카테고리: {restaurant.category}, "
        f"평점: {restaurant.rating}, 리뷰 수: {restaurant.review_count}, "
        f"거리: {restaurant.distance_m}m, 가격대: {restaurant.price_level}, "
        f"추천 상황: {', '.join(restaurant.suitable_for)}, 설명: {restaurant.description}"
    )
