"""Sample restaurant dataset for local development."""

from models import Restaurant


SAMPLE_RESTAURANTS: list[Restaurant] = [
    Restaurant(
        name="홍매운식당",
        location="서울 성수동",
        category="한식",
        rating=4.6,
        review_count=128,
        distance_m=320,
        price_level="보통",
        suitable_for=["친구", "저녁", "혼밥"],
        description="매콤한 한식 메뉴가 강점인 식당",
    ),
    Restaurant(
        name="담백라멘",
        location="서울 건대입구",
        category="일식",
        rating=4.4,
        review_count=96,
        distance_m=540,
        price_level="보통",
        suitable_for=["점심", "혼밥", "친구"],
        description="진한 국물과 차분한 분위기가 특징인 라멘집",
    ),
    Restaurant(
        name="그린볼",
        location="서울 잠실",
        category="샐러드",
        rating=4.5,
        review_count=73,
        distance_m=210,
        price_level="저렴",
        suitable_for=["점심", "데이트", "혼밥"],
        description="가볍고 신선한 한 끼를 찾을 때 적합한 곳",
    ),
]
