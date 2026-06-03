"""Application entry point for the restaurant recommendation agent."""

from agent import RestaurantAgent


TEST_PROMPTS = [
    "전주 객사 근처에서 친구랑 저녁 먹기 좋은 맛집을 찾아줘. 너무 비싸지 않고, 리뷰가 좋은 곳 위주로 3곳 추천해줘.",
    "친구랑 저녁 먹기 좋은 곳 추천해줘.",
    "화성 기지 근처 맛집 추천해줘.",
    "전주 객사 근처에서 맛있는 거 추천해줘.",
    "전주 객사 근처에서 저렴한 프랑스 코스요리 맛집 추천해줘.",
]


def main() -> None:
    for index, prompt in enumerate(TEST_PROMPTS, start=1):
        agent = RestaurantAgent()
        trace_output = agent.run(prompt)

        print("=" * 40)
        print(f"Test Case {index}")
        print("=" * 40)
        print(trace_output)
        print()


if __name__ == "__main__":
    main()
