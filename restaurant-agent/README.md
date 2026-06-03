# 맛집 추천 AI Agent

## 1. 프로젝트 소개

이 프로젝트는 Agentic Design Pattern을 활용한 맛집 추천 AI Agent입니다.  
Agent는 단순히 고정된 결과를 출력하지 않고, 사용자 요청을 분석한 뒤 필요한 Tool을 호출하고, 각 Tool의 Observation을 확인한 다음, 최종 추천 답변을 생성합니다.

현재 구현은 두 가지 검색 흐름을 지원합니다.

- 1차: 네이버 검색 API 기반 실제 검색
- 2차: 네이버 API 사용이 불가능할 때 샘플 데이터셋 기반 fallback 검색

즉, API Key가 설정되어 있으면 실제 검색 결과를 활용하고, API Key가 없거나 API 호출이 실패하면 기존 샘플 데이터셋을 이용해 추천을 이어갑니다.

## 2. 실행 환경

- Python 3.11 이상

## 3. 실행 방법

`restaurant-agent` 디렉터리에서 아래 명령으로 실행합니다.

```bash
python main.py
```

## 4. 프로젝트 구조

- [main.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/main.py): 테스트 프롬프트를 실행하고 Trace를 콘솔 및 로그 파일에 저장합니다.
- [agent.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/agent.py): 사용자 요청 분석, 네이버 검색어 생성, ReAct Trace 관리, 네이버 검색 우선 실행, fallback 추천, 최종 답변 생성을 담당합니다.
- [tools.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/tools.py): 네이버 지역/블로그 검색, 검색 결과 정규화, 샘플 데이터셋 기반 검색 Tool을 제공합니다.
- [data.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/data.py): 샘플 맛집 데이터셋 `RESTAURANTS`를 정의합니다.
- [models.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/models.py): `Restaurant` 데이터 모델을 정의합니다.
- [exceptions.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/exceptions.py): 커스텀 예외 클래스를 정의합니다.
- [requirements.txt](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/requirements.txt): 실행에 필요한 외부 라이브러리를 정의합니다.
- [.env.example](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/.env.example): 네이버 API 환경변수 예시 파일입니다.
- [.gitignore](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/.gitignore): `.env` 등 민감/불필요 파일이 커밋되지 않도록 설정합니다.
- [logs/sample_trace.txt](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/logs/sample_trace.txt): 정상 시나리오 Trace를 저장합니다.
- [logs/all_test_traces.txt](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/logs/all_test_traces.txt): 전체 테스트 Trace를 저장합니다.

## 5. 주요 기능

- 사용자 요청에서 지역, 음식 종류, 방문 목적, 가격대, 추천 개수 추출
- 네이버 지역 검색 API 호출
- 네이버 블로그 검색 API fallback
- 샘플 데이터셋 기반 fallback 추천
- 지역 기반 맛집 검색
- 음식 종류 기반 필터링
- 방문 목적 기반 필터링
- 가격대 필터링
- 평점 및 리뷰 수 기반 정렬
- ReAct Trace 출력
- API Key 누락, 인증 실패, 검색 결과 없음 등 예외 상황 대응

## 6. 사용한 Agentic Design Pattern

이 프로젝트에서 사용한 Agentic Design Pattern은 아래 3가지입니다.

### ReAct Pattern

Agent는 `Thought -> Action -> Action Input -> Observation -> Final Answer` 순서로 동작합니다.  
예를 들어, 먼저 사용자 요청을 분석한 뒤 `search_restaurants_with_naver` Tool을 호출하고, 그 결과를 Observation으로 확인합니다. 이후 네이버 결과를 바로 사용할지, 샘플 데이터셋 fallback으로 전환할지를 판단한 뒤 최종 답변을 생성합니다.

### Plan-and-Solve Pattern

Agent는 문제를 한 번에 해결하지 않고, 먼저 어떤 순서로 해결할지 계획합니다.  
네이버 API가 실패하면 `검색 -> 음식 종류 필터링 -> 방문 목적 필터링 -> 가격 필터링 -> 리뷰 기준 정렬 -> 최종 추천` 순서로 fallback 흐름을 실행합니다. 이렇게 전체 문제를 단계로 분해하고 순서대로 해결하는 구조를 사용했습니다.

### Reflection Pattern

최종 추천 직전에는 후보가 실제 조건을 만족하는지 다시 검토합니다.  
샘플 데이터셋 fallback에서는 지역, 가격, 방문 목적 조건 충족 여부를 점검하고, 추천 개수가 부족하면 그 사실을 Observation에 남깁니다. 사용자가 `리뷰 좋은 곳`을 요청한 경우에는 평점과 리뷰 수 정렬 기준을 유지했다는 Thought를 추가합니다.

### Agentic Design Pattern 적용 요약

- ReAct Pattern: `Thought`, `Action`, `Action Input`, `Observation`, `Final Answer`를 Trace로 남기며 도구 호출 기반으로 문제를 해결합니다.
- Plan-and-Solve Pattern: 검색, 필터링, 정렬, 추천 단계를 미리 계획하고 순차적으로 실행합니다.
- Reflection Pattern: 최종 후보가 사용자의 지역, 가격, 방문 목적 조건에 맞는지 재검토한 뒤 답변을 생성합니다.

## 7. 사용한 Tool

| Tool 이름 | 역할 |
| --- | --- |
| `search_naver_local` | 네이버 지역 검색 API를 호출해 실제 맛집 후보를 찾습니다. |
| `search_naver_blog` | 지역 검색 실패 시 네이버 블로그 검색 API를 호출합니다. |
| `normalize_naver_results` | 네이버 API 응답에서 HTML 태그를 제거하고 Agent가 쓰기 좋은 구조로 변환합니다. |
| `search_restaurants_with_naver` | 지역 검색을 우선 시도하고, 실패 시 블로그 검색으로 fallback 합니다. |
| `search_restaurants_by_location` | 샘플 데이터셋에서 지역 조건에 맞는 맛집 후보를 찾습니다. |
| `filter_by_category` | 샘플 데이터셋 후보를 음식 종류 기준으로 필터링합니다. |
| `filter_by_purpose` | 샘플 데이터셋 후보를 방문 목적 기준으로 필터링합니다. |
| `filter_by_price` | 샘플 데이터셋 후보를 최대 가격대 기준으로 필터링합니다. |
| `sort_by_review_score` | 샘플 데이터셋 후보를 평점, 리뷰 수 기준으로 정렬합니다. |
| `limit_results` | 최종 추천 개수를 제한합니다. |

## 8. 예외 처리

### 1. `.env`에 API Key가 없는 경우

Observation에 `네이버 API Key가 설정되어 있지 않습니다.`를 기록합니다.  
이후 Agent는 `API 검색 실패로 샘플 데이터셋 기반 검색으로 대체한다.`는 Thought를 남기고 fallback 검색을 수행합니다.

### 2. 네이버 API 인증 실패

Observation에 `네이버 API 인증에 실패했습니다.`를 기록하고, 샘플 데이터셋 기반 fallback 검색으로 전환합니다.

### 3. 네이버 API 호출 실패

Observation에 `네이버 API 호출에 실패했습니다.`를 기록하고, 샘플 데이터셋 기반 fallback 검색으로 전환합니다.

### 4. 네이버 검색 결과 없음

Observation에 `네이버 검색 결과가 없습니다.`를 기록하고, 샘플 데이터셋 기반 fallback 검색으로 전환합니다.

### 5. 지역 조건 없음

Final Answer에서 추천을 위해 지역 정보가 필요하다고 안내합니다.

### 6. 존재하지 않는 지역

예를 들어 `화성 기지 근처 맛집`처럼 현재 지원하지 않는 지역을 입력하면, 해당 지역은 데이터셋에 없다고 명시하고 지원 지역 예시를 함께 안내합니다.

### 7. 음식 종류가 모호한 경우

`맛있는 거`, `아무거나`, `괜찮은 곳` 같은 요청은 모호한 카테고리로 처리합니다.  
이 경우 전체 카테고리에서 관련도 높은 후보를 우선 추천합니다.

## 9. 네이버 검색 API 사용 방법

1. 네이버 개발자센터에서 애플리케이션을 생성합니다.
2. 사용 API로 검색을 선택합니다.
3. 비로그인 오픈 API 서비스 환경은 `WEB` 설정을 선택합니다.
4. 서비스 URL은 로컬 테스트 기준으로 `http://localhost` 를 입력할 수 있습니다.
5. 발급받은 Client ID와 Client Secret을 `.env` 파일에 작성합니다.

`.env.example` 파일은 아래와 같습니다.

```bash
NAVER_CLIENT_ID=your_naver_client_id
NAVER_CLIENT_SECRET=your_naver_client_secret
```

실제 `.env` 파일은 사용자가 직접 만들어야 합니다.  
예시는 [`.env.example`](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/.env.example)를 참고하면 됩니다.

주의:

- `.env` 파일은 제출하거나 GitHub에 올리지 않습니다.
- `.gitignore`에 `.env`를 포함해야 합니다.
- 실제 키 값은 코드에 직접 작성하지 않습니다.

## 10. 테스트 프롬프트

현재 [main.py](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/main.py)에서는 아래 테스트 프롬프트를 실행합니다.

1. `전주 객사 근처에서 친구랑 저녁 먹기 좋은 맛집을 찾아줘. 너무 비싸지 않고, 리뷰가 좋은 곳 위주로 3곳 추천해줘.`
2. `친구랑 저녁 먹기 좋은 곳 추천해줘.`
3. `화성 기지 근처 맛집 추천해줘.`
4. `전주 객사 근처에서 맛있는 거 추천해줘.`
5. `전주 객사 근처에서 저렴한 프랑스 코스요리 맛집 추천해줘.`

## 11. 실행 Trace

정상 시나리오의 실행 결과는 [logs/sample_trace.txt](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/logs/sample_trace.txt)에 저장됩니다.  
전체 테스트 실행 결과는 [logs/all_test_traces.txt](/Users/leejinsun/Desktop/Develop/campus/oss/food-recommendation-ai-agent/restaurant-agent/logs/all_test_traces.txt)에 저장됩니다.

Trace에는 다음 단계가 드러납니다.

- `User Input`
- `Thought`
- `Action`
- `Action Input`
- `Observation`
- `Final Answer`

### ReAct Agent의 도구 호출 Trace

이 프로젝트의 ReAct Agent는 아래와 같은 형태로 도구 호출 Trace를 남깁니다.

```text
[Thought]
사용자의 요청에서 지역, 음식 종류, 방문 목적, 가격대, 추천 개수를 분석한다.

[Action]
search_restaurants_with_naver

[Action Input]
{'query': '전주 객사 저녁 맛집', 'display': 5}

[Observation]
네이버 지역 검색 결과 5개를 찾았습니다.

[Final Answer]
조건에 맞는 맛집 후보를 추천합니다.
```

## 12. 실행 화면 또는 실행 로그

아래는 가상환경에서 단일 질의를 실행했을 때의 예시입니다.

```text
(.venv) leejinsun@leejinsuns-MacBook-Air restaurant-agent % python main.py --query '전주 객사 근처에서 친구랑 저녁 먹기 좋은 맛집을 찾아줘. 너무 비싸지 않고, 리뷰가 좋은 곳 위주로 3곳 추천해줘. '
[User Input]
전주 객사 근처에서 친구랑 저녁 먹기 좋은 맛집을 찾아줘. 너무 비싸지 않고, 리뷰가 좋은 곳 위주로 3곳 추천해줘. 

[Thought]
사용자의 요청에서 지역, 음식 종류, 방문 목적, 가격대, 추천 개수를 분석한다.

[Observation]
{'location': '전주 객사', 'category': None, 'purpose': '친구', 'max_price_level': '보통', 'top_k': 3, 'is_ambiguous_category': False, 'requested_location_hint': None, 'requested_food_hint': None, 'raw_input': '전주 객사 근처에서 친구랑 저녁 먹기 좋은 맛집을 찾아줘. 너무 비싸지 않고, 리뷰가 좋은 곳 위주로 3곳 추천해줘.', 'wants_review_priority': True}

[Thought]
네이버 검색 API를 사용해 실제 맛집 후보를 검색한다.

[Action]
search_restaurants_with_naver

[Action Input]
{'query': '전주 객사 저녁 맛집', 'display': 5}

[Observation]
네이버 지역 검색 결과 5개를 찾았습니다.

[Thought]
네이버 검색 결과를 바탕으로 사용자 조건에 맞는 후보를 정리한다.

[Thought]
최종 후보가 사용자의 조건인 지역, 가격대, 방문 목적, 리뷰 기준에 맞는지 검토한다.

[Thought]
사용자가 리뷰 좋은 곳을 요청했으므로 검색 결과 설명과 관련도를 우선 참고한다.

[Observation]
최종 후보 3개를 네이버 검색 결과에서 정리했다.

[Final Answer]
조건에 맞는 맛집 후보를 추천합니다.
네이버 검색 API 결과에는 평점, 리뷰 수, 가격대가 직접 포함되지 않아, 검색 결과의 관련도와 설명을 기반으로 추천했습니다.

1. 돈카츠흑심 본점
- 종류: 음식점>일식>돈가스
- 주소: 전북특별자치도 전주시 완산구 전라감영2길 27-1 1층
- 링크: 링크 정보 없음
- 추천 이유: 전주 객사 근처 맛집 후보로 검색 결과 관련도가 높고 설명 정보가 비교적 명확합니다.

2. 사거리포차
- 종류: 술집>포장마차
- 주소: 전북특별자치도 전주시 완산구 전주천동로 278 1층 사거리포차
- 링크: 링크 정보 없음
- 추천 이유: 전주 객사 근처 맛집 후보로 검색 결과 관련도가 높고 설명 정보가 비교적 명확합니다.

3. 코다리각시 꽃심호텔점
- 종류: 음식점>한식
- 주소: 전북특별자치도 전주시 완산구 팔달로 171
- 링크: 링크 정보 없음
- 추천 이유: 전주 객사 근처 맛집 후보로 검색 결과 관련도가 높고 설명 정보가 비교적 명확합니다.
```

## 13. 외부 API 사용 여부

이번 구현은 네이버 검색 API를 우선 사용하도록 작성되어 있습니다.  
다만 API Key가 없거나 API 호출이 실패하면, 기존에 직접 만든 샘플 맛집 데이터셋 기반으로 fallback 동작합니다.

즉, `.env`를 설정하지 않아도 샘플 데이터셋 기반으로 실행은 가능하지만, 실제 네이버 검색 결과를 사용하려면 사용자가 직접 API Key를 설정해야 합니다.

### 외부 API 사용 방법 설명

외부 API를 사용하는 경우에는 네이버 검색 API를 사용합니다.

1. 네이버 개발자센터에서 애플리케이션을 생성합니다.
2. 검색 API 사용 설정을 활성화합니다.
3. Client ID와 Client Secret을 발급받습니다.
4. 프로젝트 루트가 아닌 `restaurant-agent/.env` 파일에 아래와 같이 입력합니다.

```bash
NAVER_CLIENT_ID=your_naver_client_id
NAVER_CLIENT_SECRET=your_naver_client_secret
```

5. 가상환경 또는 로컬 Python 환경에서 `requirements.txt`를 설치한 뒤 실행합니다.

```bash
python -m pip install -r requirements.txt
python main.py --query '전주 객사 근처 맛집 추천해줘'
```

주의:

- `.env` 파일은 GitHub나 제출 파일에 포함하지 않습니다.
- 실제 API Key는 코드에 직접 작성하지 않습니다.
