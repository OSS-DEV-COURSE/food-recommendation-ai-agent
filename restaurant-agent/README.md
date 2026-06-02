# restaurant-agent

Python으로 구현하는 맛집 추천 AI Agent 과제의 최소 실행 예제입니다.
현재는 외부 API 없이 직접 만든 샘플 맛집 데이터셋을 사용하며, 이후 ReAct Pattern, Plan-and-Solve Pattern, Reflection Pattern이 드러나는 구조로 확장할 수 있도록 파일을 분리해 두었습니다.

## 실행 방법

```bash
cd restaurant-agent
python3 main.py
```

Python 3.11 이상을 기준으로 작성되었습니다.

## 구현 예정 기능

- 사용자 의도 분석 및 다단계 계획 수립
- 샘플 데이터셋 기반 조건 검색과 추천 근거 생성
- ReAct 스타일의 추론 및 도구 호출 흐름
- Reflection 기반 자기 점검과 응답 개선
- 추후 외부 API 및 실제 로그 추적 기능 연동
