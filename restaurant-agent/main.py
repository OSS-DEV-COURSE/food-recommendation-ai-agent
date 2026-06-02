"""Application entry point for the restaurant recommendation agent."""

from agent import RestaurantAgent


def main() -> None:
    agent = RestaurantAgent()
    query = "전주 객사에서 친구와 저녁 먹기 좋은 한식 3곳 추천해줘"
    result = agent.run(query)

    print("=== Restaurant Agent Demo ===")
    print(f"Query: {query}")
    print(f"Plan: {result.plan}")
    print(f"Recommendation: {result.recommendation}")
    print("Reflection:")
    print(result.reflection)


if __name__ == "__main__":
    main()
