"""Utility tools used by the agent."""

from models import Restaurant


def filter_restaurants(restaurants: list[Restaurant], query: str) -> list[Restaurant]:
    keywords = query.lower().split()
    if not keywords:
        return restaurants

    matched: list[Restaurant] = []
    for restaurant in restaurants:
        haystack = " ".join(
            [restaurant.name, restaurant.category, restaurant.menu, restaurant.description]
        ).lower()
        if any(keyword in haystack for keyword in keywords):
            matched.append(restaurant)

    return matched or restaurants


def summarize_restaurant(restaurant: Restaurant) -> str:
    return (
        f"{restaurant.name} 추천. "
        f"카테고리: {restaurant.category}, 대표 메뉴: {restaurant.menu}, "
        f"설명: {restaurant.description}"
    )
