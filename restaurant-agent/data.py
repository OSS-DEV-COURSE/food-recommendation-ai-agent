"""Sample restaurant dataset for local development."""

from models import Restaurant


SAMPLE_RESTAURANTS: list[Restaurant] = [
    Restaurant(
        name="홍매운식당",
        category="한식",
        menu="제육볶음",
        description="매콤한 한식 메뉴가 강점인 식당",
    ),
    Restaurant(
        name="담백라멘",
        category="일식",
        menu="돈코츠 라멘",
        description="진한 국물과 차분한 분위기가 특징인 라멘집",
    ),
    Restaurant(
        name="그린볼",
        category="샐러드",
        menu="치킨 아보카도 볼",
        description="가볍고 신선한 한 끼를 찾을 때 적합한 곳",
    ),
]
