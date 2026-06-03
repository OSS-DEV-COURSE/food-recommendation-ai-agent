"""Application entry point for the restaurant recommendation agent."""

from pathlib import Path

from agent import RestaurantAgent


TEST_PROMPTS = [
    "전주 객사 근처에서 친구랑 저녁 먹기 좋은 맛집을 찾아줘. 너무 비싸지 않고, 리뷰가 좋은 곳 위주로 3곳 추천해줘.",
    "친구랑 저녁 먹기 좋은 곳 추천해줘.",
    "화성 기지 근처 맛집 추천해줘.",
    "전주 객사 근처에서 맛있는 거 추천해줘.",
    "전주 객사 근처에서 저렴한 프랑스 코스요리 맛집 추천해줘.",
]


def main() -> None:
    logs_dir = Path("logs")
    logs_dir.mkdir(parents=True, exist_ok=True)

    all_outputs: list[str] = []

    for index, prompt in enumerate(TEST_PROMPTS, start=1):
        agent = RestaurantAgent()
        trace_output = agent.run(prompt)
        section = "\n".join(
            [
                "=" * 40,
                f"Test Case {index}",
                "=" * 40,
                trace_output,
                "",
            ]
        )

        print(section)
        all_outputs.append(section)

        if index == 1:
            (logs_dir / "sample_trace.txt").write_text(trace_output, encoding="utf-8")

    (logs_dir / "all_test_traces.txt").write_text(
        "\n".join(all_outputs),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
