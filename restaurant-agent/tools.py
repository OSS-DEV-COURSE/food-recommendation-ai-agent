"""Utility tools used by the agent."""

from models import Restaurant


def filter_restaurants(restaurants: list[Restaurant], query: str) -> list[Restaurant]:
    keywords = query.lower().split()
    if not keywords:
        return restaurants

    matched: list[Restaurant] = []
    for restaurant in restaurants:
        purpose_tags = " ".join(restaurant.suitable_for)
        haystack = " ".join(
            [
                restaurant.name,
                restaurant.location,
                restaurant.category,
                restaurant.price_level,
                purpose_tags,
                restaurant.description,
            ]
        ).lower()
        if any(keyword in haystack for keyword in keywords):
            matched.append(restaurant)

    return matched or restaurants


def summarize_restaurant(restaurant: Restaurant) -> str:
    return (
        f"{restaurant.name} 추천. "
        f"위치: {restaurant.location}, 카테고리: {restaurant.category}, "
        f"평점: {restaurant.rating}, 리뷰 수: {restaurant.review_count}, "
        f"거리: {restaurant.distance_m}m, 가격대: {restaurant.price_level}, "
        f"추천 상황: {', '.join(restaurant.suitable_for)}, 설명: {restaurant.description}"
    )
