"""Utility tools used by the agent."""

from __future__ import annotations

from html import unescape
from os import getenv
from pathlib import Path
import re

from data import RESTAURANTS
from models import Restaurant

try:
    import requests
except ImportError:  # pragma: no cover - dependency may be absent in local check env
    requests = None

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dependency may be absent in local check env
    load_dotenv = None


ToolResult = dict[str, object]
PRICE_LEVEL_ORDER = {"저렴": 0, "보통": 1, "비쌈": 2}
NAVER_LOCAL_ENDPOINT = "https://openapi.naver.com/v1/search/local.json"
NAVER_BLOG_ENDPOINT = "https://openapi.naver.com/v1/search/blog.json"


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


def _load_naver_credentials() -> tuple[str | None, str | None]:
    env_path = Path(__file__).with_name(".env")
    if load_dotenv is not None:
        load_dotenv(env_path)

    client_id = getenv("NAVER_CLIENT_ID")
    client_secret = getenv("NAVER_CLIENT_SECRET")
    return client_id, client_secret


def _strip_html_tags(text: str) -> str:
    no_tags = re.sub(r"<[^>]+>", "", text or "")
    return unescape(no_tags).strip()


def _request_naver_search(endpoint: str, query: str, display: int) -> ToolResult:
    client_id, client_secret = _load_naver_credentials()
    if not client_id or not client_secret:
        return _build_result(
            "error",
            "네이버 API Key가 설정되어 있지 않습니다.",
            [],
        )

    if requests is None:
        return _build_result(
            "error",
            "네이버 API 호출에 필요한 requests 라이브러리가 설치되어 있지 않습니다.",
            [],
        )

    headers = {
        "X-Naver-Client-Id": client_id,
        "X-Naver-Client-Secret": client_secret,
    }
    params = {
        "query": query,
        "display": display,
    }

    try:
        response = requests.get(endpoint, headers=headers, params=params, timeout=10)
    except requests.RequestException:
        return _build_result(
            "error",
            "네이버 API 호출에 실패했습니다.",
            [],
        )

    if response.status_code in {401, 403}:
        return _build_result(
            "error",
            "네이버 API 인증에 실패했습니다.",
            [],
        )

    if response.status_code != 200:
        return _build_result(
            "error",
            "네이버 API 호출에 실패했습니다.",
            [],
        )

    payload = response.json()
    items = payload.get("items", [])
    if not items:
        return _build_result(
            "error",
            "네이버 검색 결과가 없습니다.",
            [],
        )

    return _build_result("success", "OK", items)


def search_naver_local(query: str, display: int = 5) -> ToolResult:
    response = _request_naver_search(NAVER_LOCAL_ENDPOINT, query, display)
    if response["status"] == "error":
        return response

    items = response["data"]
    return _build_result(
        "success",
        f"네이버 지역 검색 결과 {len(items)}개를 찾았습니다.",
        items,
    )


def search_naver_blog(query: str, display: int = 5) -> ToolResult:
    response = _request_naver_search(NAVER_BLOG_ENDPOINT, query, display)
    if response["status"] == "error":
        return response

    items = response["data"]
    return _build_result(
        "success",
        f"네이버 블로그 검색 결과 {len(items)}개를 찾았습니다.",
        items,
    )


def normalize_naver_results(items: list[dict]) -> list[dict]:
    normalized_items: list[dict] = []

    for item in items:
        if "category" in item or "roadAddress" in item:
            normalized_items.append(
                {
                    "source": "local",
                    "title": _strip_html_tags(item.get("title", "")),
                    "category": _strip_html_tags(item.get("category", "")),
                    "address": _strip_html_tags(item.get("address", "")),
                    "road_address": _strip_html_tags(item.get("roadAddress", "")),
                    "telephone": _strip_html_tags(item.get("telephone", "")),
                    "link": item.get("link", "").strip(),
                    "description": _strip_html_tags(item.get("description", "")),
                }
            )
            continue

        normalized_items.append(
            {
                "source": "blog",
                "title": _strip_html_tags(item.get("title", "")),
                "link": item.get("link", "").strip(),
                "description": _strip_html_tags(item.get("description", "")),
                "blogger_name": _strip_html_tags(item.get("bloggername", "")),
                "post_date": _strip_html_tags(item.get("postdate", "")),
            }
        )

    return normalized_items


def search_restaurants_with_naver(query: str, display: int = 5) -> ToolResult:
    local_result = search_naver_local(query, display)
    if local_result["status"] == "success":
        return _build_result(
            "success",
            local_result["message"],
            normalize_naver_results(local_result["data"]),
        )

    blog_result = search_naver_blog(query, display)
    if blog_result["status"] == "success":
        normalized = normalize_naver_results(blog_result["data"])
        return _build_result(
            "success",
            f"지역 검색 실패로 네이버 블로그 검색 결과 {len(normalized)}개를 사용합니다.",
            normalized,
        )

    if local_result["message"] == "네이버 API Key가 설정되어 있지 않습니다.":
        return local_result
    if local_result["message"] == "네이버 API 인증에 실패했습니다.":
        return local_result
    if local_result["message"] == "네이버 API 호출에 실패했습니다.":
        return local_result
    if blog_result["message"] == "네이버 API 인증에 실패했습니다.":
        return blog_result
    if blog_result["message"] == "네이버 API 호출에 실패했습니다.":
        return blog_result

    return _build_result("error", "네이버 검색 결과가 없습니다.", [])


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
