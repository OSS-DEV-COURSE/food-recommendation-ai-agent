# 맛집 추천 AI Agent

## 1. 프로젝트 소개

이 프로젝트는 Agentic Design Pattern을 활용해 구현한 맛집 추천 AI Agent입니다.  
단순히 정적인 추천 결과만 반환하는 것이 아니라, Agent가 사용자 요청을 분석하고, 필요한 Tool을 순차적으로 호출하며, 각 Tool의 Observation을 확인한 뒤 최종 추천 결과를 생성하도록 구성했습니다.

현재 구현은 외부 API 없이 직접 만든 샘플 맛집 데이터셋을 기반으로 동작하며, 전주 객사와 서울 홍대 지역의 맛집 정보를 이용해 검색, 필터링, 정렬, 추천 Trace를 수행합니다.

## 2. 실행 환경

- Python 3.11 이상

## 3. 실행 방법

프로젝트 실행은 `restaurant-agent` 디렉터리에서 진행합니다.

```bash
python main.py
```

## 4. 프로젝트 구조

- [main.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/main.py): 여러 테스트 시나리오를 실행하고 콘솔 출력 및 로그 파일 저장을 담당합니다.
- [agent.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/agent.py): 사용자 요청 분석, ReAct Trace 기록, Tool 호출 흐름, 최종 답변 생성, Reflection 검토를 담당합니다.
- [tools.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/tools.py): 지역 검색, 카테고리 필터링, 방문 목적 필터링, 가격 필터링, 정렬, 결과 제한 등 Agent가 사용하는 Tool 함수들을 제공합니다.
- [data.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/data.py): 샘플 맛집 데이터셋 `RESTAURANTS`를 정의합니다.
- [models.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/models.py): `Restaurant` 데이터 모델을 정의합니다.
- [exceptions.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/exceptions.py): 프로젝트에서 사용할 커스텀 예외 클래스를 정의합니다.
- [requirements.txt](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/requirements.txt): 현재 외부 라이브러리를 사용하지 않음을 명시합니다.
- [logs/sample_trace.txt](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/logs/sample_trace.txt): 정상 시나리오의 실행 Trace를 저장합니다.
- [logs/all_test_traces.txt](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/logs/all_test_traces.txt): 전체 테스트 시나리오 실행 Trace를 저장합니다.

## 5. 주요 기능

- 지역 기반 맛집 검색
- 음식 종류 기반 필터링
- 방문 목적 기반 필터링
- 가격대 필터링
- 평점 및 리뷰 수 기반 정렬
- ReAct Trace 출력
- 예외 상황 대응

## 6. 사용한 Agentic Design Pattern

### ReAct Pattern

이 프로젝트의 Agent는 `Thought -> Action -> Action Input -> Observation -> Final Answer` 흐름으로 동작합니다.  
예를 들어, 먼저 사용자의 요청을 해석한 뒤 지역 검색 Tool을 호출하고, 그 결과를 Observation으로 확인한 다음, 필요하면 카테고리 필터와 가격 필터를 추가로 적용합니다. 이 과정을 `trace`에 모두 기록하므로 Agent가 어떤 판단을 했는지 확인할 수 있습니다.

### Plan-and-Solve Pattern

Agent는 추천을 시작하기 전에 전체 문제 해결 순서를 먼저 계획합니다.  
현재 구현에서는 `검색 -> 음식 종류 필터링 -> 방문 목적 필터링 -> 가격 필터링 -> 리뷰 기준 정렬 -> 최종 추천` 순서를 Thought로 명시하고, 그 계획에 따라 단계적으로 문제를 해결합니다. 즉, 한 번에 답을 내는 방식이 아니라 조건을 분해하고 순서대로 해결하는 구조입니다.

### Reflection Pattern

최종 답변 직전에는 Reflection 단계에서 최종 후보가 실제로 사용자의 조건을 만족하는지 다시 검토합니다.  
구체적으로 지역 조건, 가격 조건, 방문 목적 조건, 추천 개수 부족 여부를 점검하고, 사용자가 `리뷰 좋은 곳`을 요청한 경우 정렬 기준이 평점과 리뷰 수였음을 Thought에 남깁니다. 만약 모든 조건을 완전히 만족하는 후보가 부족하면 조건 완화 사실을 Observation과 Final Answer에 명시합니다.

## 7. 사용한 Tool

| Tool 이름 | 역할 |
| --- | --- |
| `search_restaurants_by_location` | 사용자가 요청한 지역에 해당하는 맛집 후보를 검색합니다. |
| `filter_by_category` | 음식 종류 조건이 있을 때 해당 카테고리만 남깁니다. |
| `filter_by_purpose` | 방문 목적 태그가 일치하는 맛집만 남깁니다. |
| `filter_by_price` | 최대 허용 가격대 이하의 맛집만 남깁니다. |
| `sort_by_review_score` | 평점이 높은 순, 리뷰 수가 많은 순으로 정렬합니다. |
| `limit_results` | 최종 추천 개수를 `top_k`에 맞게 제한합니다. |

## 8. 예외 처리

### 존재하지 않는 지역

현재 Agent는 `전주 객사`, `서울 홍대`만 데이터셋에서 인식합니다.  
요청한 지역을 해석할 수 없거나 데이터셋에 없는 경우, 바로 종료하지 않고 지역 정보가 필요하다는 안내 또는 사용 가능한 지역 예시를 포함한 최종 답변을 생성합니다.

### 검색 결과 없음

Tool 실행 결과가 비어 있으면 `status: error`와 상세 `message`를 반환합니다.  
Agent는 이를 Observation으로 기록한 뒤, 가능하면 조건을 완화하거나 다시 요청할 수 있는 대안을 Final Answer에 포함합니다.

### 음식 종류가 모호한 경우

`맛있는 거`, `아무거나`, `괜찮은 곳` 같은 표현은 모호한 요청으로 해석합니다.  
이 경우 `is_ambiguous_category = True`로 표시하고, 카테고리 필터를 적용하지 않은 채 전체 후보에서 리뷰와 평점이 좋은 곳을 우선 추천합니다.

### 사용자의 조건이 부족한 경우

지역 정보가 없으면 추천을 강행하지 않고, 지역 조건이 필요하다는 안내 메시지를 반환합니다.  
예를 들어 `친구랑 저녁 먹기 좋은 곳 추천해줘`처럼 지역이 없는 요청은 Final Answer에서 `전주 객사`, `서울 홍대` 예시와 함께 다시 입력하도록 안내합니다.

### API 호출 실패

현재 구현은 샘플 데이터셋 기반이므로 실제 외부 API 호출은 수행하지 않습니다.  
다만 향후 확장을 위해 `ExternalApiError` 예외 클래스를 미리 정의해 두었으며, 추후 지도 API나 리뷰 API를 연동할 때 사용할 수 있도록 구조를 준비했습니다.

## 9. 테스트 프롬프트

현재 [main.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/main.py)에서는 아래 테스트 프롬프트를 실행합니다.

1. 정상 케이스  
   `전주 객사 근처에서 친구랑 저녁 먹기 좋은 맛집을 찾아줘. 너무 비싸지 않고, 리뷰가 좋은 곳 위주로 3곳 추천해줘.`
2. 지역 조건 부족  
   `친구랑 저녁 먹기 좋은 곳 추천해줘.`
3. 존재하지 않는 지역  
   `화성 기지 근처 맛집 추천해줘.`
4. 음식 종류가 모호한 경우  
   `전주 객사 근처에서 맛있는 거 추천해줘.`
5. 검색 결과가 부족한 경우  
   `전주 객사 근처에서 저렴한 프랑스 코스요리 맛집 추천해줘.`

## 10. 실행 Trace

정상 테스트 시나리오의 실행 결과는 [logs/sample_trace.txt](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/logs/sample_trace.txt)에 저장됩니다.  
전체 테스트 시나리오 실행 결과는 [logs/all_test_traces.txt](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/logs/all_test_traces.txt)에 저장됩니다.

Trace에는 `User Input`, `Thought`, `Action`, `Action Input`, `Observation`, `Final Answer`가 순서대로 기록되어 Agent의 의사결정 흐름을 확인할 수 있습니다.

## 11. 외부 API 사용 여부

이번 구현은 외부 API를 사용하지 않고, 직접 만든 샘플 맛집 데이터셋을 사용했습니다.  
따라서 API Key가 필요하지 않습니다.
