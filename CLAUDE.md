# bakerydemo 현행화 — 늘 지킬 규칙

2022년에 멈춘 Wagtail 사이트를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 유저가 쓰는 기능은 그대로여야 한다(지킬 것은 `notes/request.md`). 문제 목록은 `notes/problems.md`.
이 파일은 늘 읽히므로 규칙만 짧게 둔다. 상세(ID · 테스트 표준 · 매핑 · 스킬 규칙)는 `AGENTS.md` · `TEST_STANDARD.md` · `MAPPING_DESIGN.md`를 따른다.

## 실행 명령

앱 Python은 가상환경의 것을 직접 부른다(활성화하지 않는다). 아래는 Windows PowerShell 표기다.

| 하는 일 | 명령 |
|---|---|
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |
| 일부 테스트 | `.\.venv\Scripts\python.exe manage.py test <라벨>` |
| 점검 | `.\.venv\Scripts\python.exe manage.py check` |

- 명령은 한 줄에 하나씩 실행한다(`;` · `&&`로 잇지 않고, 앞에 `cd`도 붙이지 않는다).
- 설치(`pip install`)와 가상환경 만들기는 실행 전에 묻는다.

## 폴더 규칙

| 폴더 | 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 (`notes/request.md`는 사람이 쓴 요청 원문이라 고치지 않는다) |
| `tests/expected/` | **고치지 않는다** (원본이 낸 기대값) |
| `requirements/` · `.claude/` | 고칠 때마다 묻는다 |

## 공통 규칙

- **목표 판으로 한 번에 올린다.** 새 가상환경에 목표 판을 설치하고 테스트가 통과할 때까지 앱 코드를 고친다. 막히면 임의로 우회하지 말고 막힌 곳과 선택지를 알린다.
- **테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다.** 앱 코드를 고치기 전에 어느 테스트가 어떻게 깨졌는지 알린다.
- **커밋과 태그는 사람이 한다.** 요청받지 않으면 `git commit` · `git tag` · `git push`를 하지 않는다.
- 모호하거나 지시가 충돌하면 추측하지 말고 먼저 묻는다.
- 요청하지 않은 리팩터링 · 기능 추가는 하지 않는다. 기존 코드의 스타일을 따른다.
- 답과 보고는 한국어로, 결론 먼저 간결하게 쓴다. 코드 · 명령어 · 경로 · 에러 메시지는 원문 그대로 둔다.
- 커밋 메시지는 한국어로 쓰고 `Co-Authored-By` 줄을 쓰지 않는다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표 (구분 · 항목 · 결과 · 근거: 파일:줄 또는 명령 출력)
3. 내가 판단할 것 (1~3줄)

- 테스트 결과는 명령 출력의 요약 줄을 그대로 옮긴다.
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
