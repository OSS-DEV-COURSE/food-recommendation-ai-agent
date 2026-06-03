# 제출 안내

## 1. ZIP 파일명 형식

제출 압축 파일명은 아래 형식을 사용합니다.

```text
[이름]_[학번]_실습4.zip
```

예시:

```text
홍길동_20241234_실습4.zip
```

## 2. 제출 파일 목록

아래 파일을 포함해서 제출합니다.

- `restaurant-agent/main.py`
- `restaurant-agent/agent.py`
- `restaurant-agent/tools.py`
- `restaurant-agent/data.py`
- `restaurant-agent/models.py`
- `restaurant-agent/exceptions.py`
- `restaurant-agent/requirements.txt`
- `restaurant-agent/README.md`
- `.gitignore`
- `restaurant-agent/logs/sample_trace.txt`
- `restaurant-agent/logs/all_test_traces.txt`

## 3. 제외할 파일 및 폴더

아래 항목은 제출 파일에 포함하지 않습니다.

- `.venv/`
- `__pycache__/`
- `node_modules/`
- `.env`
- API Key가 포함된 파일

## 4. 제출 전 최종 확인 사항

- `python main.py` 실행이 정상 동작하는지 확인합니다.
- `logs/sample_trace.txt`가 생성되어 있는지 확인합니다.
- `logs/all_test_traces.txt`가 생성되어 있는지 확인합니다.
- `README.md`가 과제 설명과 실행 방법을 포함하는지 확인합니다.
- `.gitignore`가 제출 제외 대상 파일을 무시하도록 작성되어 있는지 확인합니다.

## 5. 구현 방식 안내

이 프로젝트는 외부 API 없이 직접 만든 샘플 맛집 데이터셋 기반으로 동작합니다.  
따라서 API Key가 필요하지 않습니다.
