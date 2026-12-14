# 기능 – 코드 – 테스트 매핑 설계 (MAPPING_DESIGN)

기능 ID · 소스 코드 · 테스트를 다대다로 잇고, **git diff로 바뀐 코드에서 영향받는 기능을 찾아 관련 테스트만 고르는** 구조다.
규칙의 한 줄 요약은 `AGENTS.md` 「6. 테스트 표준화」, 스킬 단계는 `.claude/skills/feature-tests/SKILL.md`에 있고, 이 문서는 그 **상세 설계 · 유지 방법**이다.
기능을 더하거나 테스트 · 코드가 늘면 **이 문서도 함께 고친다**(아래 7절).

## 1. 구성

| 파일 | 역할 | 누가 쓰나 |
|---|---|---|
| `notes/feature_map.json` | **원본 데이터**. 기능 · 코드 · 테스트 · 전체 실행 규칙. 기계가 읽는다 | 사람 · 에이전트가 고친다(`tests` 칸은 `sync`가 쓴다) |
| `tests/featuremap.py` | 조회 · 선별 · 점검 도구. 표준 라이브러리만 쓴다(Django를 import하지 않는다) | 고칠 일이 거의 없다 |
| `notes/FEATURE_MAP.md` | 사람이 읽는 표. `render`가 만든다 | **직접 고치지 않는다** |
| `FEATURE_CHECKLIST.md` | 기능 목록의 이름 · 기대 결과(근거) | 기능 이름은 JSON과 같아야 한다(G-12) |
| `tests/cases/catalog.py` | 테스트 사례(`Case`)의 기능 ID 목록 | 테스트와 함께 고친다 |

## 2. 데이터 구조 (`notes/feature_map.json`)

| 칸 | 내용 |
|---|---|
| `domains` | 도메인 약어 → 이름(`NAV` · `PAGE` · `BLOG` · `BREAD` · `LOC` · `SEARCH` · `CONTACT` · `API` · `DATA`) |
| `features[F-…]` | `name`(체크리스트와 같게) · `domain` · `star`(이관에서 깨지기 쉬움) · `status`(`active`/`retired`) · `code`(**직접 코드**: 파일 또는 glob 목록) · `follow`(`false`면 간접 코드를 풀지 않음) · `planned_module` |
| `tests[T-…]` | `features`(다대다) · `file` · `label`(`manage.py test` 라벨) · `kind` · `status`. `sync`가 `tests/cases/catalog.py`에서 만든다 |
| `rules.ordered` | 패턴 → `all`(전체 실행) 또는 `ignore`(영향 없음) + 이유. **위에서 아래로 처음 맞는 것** |
| `rules.all_threshold` | 파일을 실행하는 기능이 활성 기능의 이 비율(기본 0.5) 이상이면 「공용 파일」 = 전체 실행 |
| `retired_ids` | 삭제한 기능 · 테스트 ID. **다시 쓰지 않는다**(G-09) |

- 직접 코드만 사람이 적는다. **간접 코드는 도구가 자동으로 푼다**(아래 3절). 그래서 코드가 import · include하는 파일이 늘어도 목록을 매번 고치지 않는다.
- 테스트 → 기능은 `Case.features`가 원본이다(한 테스트가 여러 기능을 지킬 수 있다).

## 3. 의존성 풀이 (직접 + 간접)

| 파일 종류 | 따라가는 것 |
|---|---|
| `.py` | `import` · `from … import …`(`bakerydemo.*`만), 문자열 `"….html"`이 `bakerydemo/templates/`에 있으면 그 템플릿 |
| `.html` | `{% extends "…" %}` · `{% include "…" %}` · `{% load 이름 %}`(→ `templatetags/이름.py`) |

- 따라가기는 파일이 끝날 때까지 반복해 **닫힌 집합**(기능의 모든 코드)을 만든다. 이 집합의 역색인(파일 → 기능)이 선별의 기준이다.
- **풀지 못하는 것**: 변수로 쓴 `extends` · `include`(`{% include variable %}`), 설정 문자열로 가리키는 클래스, 데이터가 만드는 의존. 변수 참조는 `G-06`으로 보고하고, 나머지는 `rules`의 `all`로 둔다.
- 데이터 의존(초기 데이터 · 마이그레이션 · 설정)은 모든 기능이 기대므로 파일 규칙으로 「전체 실행」에 둔다.

## 4. git diff 기반 선별

명령: `.\.venv312\Scripts\python.exe tests\featuremap.py impact [--base <기준>]` (기본 `HEAD` = 커밋 안 된 변경 전부). 예: `--base legacy-start`.

1. `git diff --name-status -M <기준>`과 추적 안 된 새 파일을 읽는다. 이름 바꾼 파일은 「옛 경로 삭제 + 새 경로 추가」로 본다.
2. 파일마다 처음 맞는 것으로 분류한다.
   - `ignore` 규칙 → 영향 없음(이유를 출력).
   - `all` 규칙 → **전체 실행**.
   - `tests/test_*.py` · `tests/cases/*.py`로 정해진 도메인 → 그 도메인 테스트.
   - 역색인에 있음 → 영향 기능을 모은다. 영향 기능이 활성 기능의 `all_threshold` 이상이면 공용 파일이므로 전체 실행.
   - 어디에도 없음 → **영향 확정 불가 = 전체 실행** + 누락 보고(G-01 · 새 파일은 G-08).
   - 삭제된 파일이 기능의 코드 목록에 있음 → 그 기능을 영향에 넣고 G-02(목록 갱신 필요).
3. 영향 기능 → 그 기능을 지키는 테스트(다대다)의 `label`을 모아 `manage.py test <라벨…>` 명령을 출력한다. 영향 기능에 테스트가 없으면 G-03으로 알리고 전체 실행한다.
4. 선별은 **빠른 확인용**이다. 아래 5절의 전체 회귀는 대신하지 않는다.

## 5. 전체 회귀를 돌리는 때

| 때 | 이유 |
|---|---|
| 영향 범위를 확정할 수 없을 때(G-01 · G-03 · G-08 · 도구 오류) | 선별이 틀릴 수 있다 |
| `all` 규칙 · 공용 파일이 바뀔 때(`settings` · `urls.py` · 공용 템플릿 · 모델 · 마이그레이션 · `requirements` · `tests/support/`) | 모든 화면에 닿는다 |
| 단계 끝, 판을 올린 직후, **최종 병합 전에는 항상** | 선별로 놓친 연결을 잡는다 |

## 6. 누락 보고 (`featuremap.py check` · `impact`)

공백은 **발견하는 즉시 사람에게 보고**하고 고치기를 미루지 않는다. 추측으로 채우지 않는다(묻는다).

| 코드 | 뜻 | 고치는 곳 |
|---|---|---|
| G-01 | 매핑에도 규칙에도 없는 파일 | 기능 `code`에 넣거나 `rules`에 이유와 함께 넣는다 |
| G-02 | 기능에 묶인 파일이 삭제 · 이동됨 | 그 기능의 `code` 갱신 |
| G-03 | 테스트가 없는 기능 | 테스트를 만들거나 「사람 확인」으로 정하고 이유를 기록 |
| G-04 | 없는 기능을 가리키는 테스트 | `Case.features` 수정 |
| G-05 | 기능의 코드 경로가 없음 | `code` 수정 |
| G-06 | 정적으로 못 푸는 템플릿 참조 | 직접 코드에 넣거나 `rules`로 |
| G-07 | 코드가 비어 있는 기능 | `code` 채우기 |
| G-08 | 새 파일이 어느 기능에도 안 묶임 | 기능에 묶거나 규칙으로 |
| G-09 | ID 형식 위반 · 중복 · 삭제한 ID 재사용 | ID 수정 |
| G-10 | 테스트 파일이 없음 | 파일 확인 |
| G-11 | `notes/FEATURE_MAP.md`가 원본과 다름 | `render` |
| G-12 | 체크리스트와 매핑의 기능 목록 · 이름이 다름 | 둘을 맞춘다 |
| G-13 | 화면 템플릿이 있는데 어느 기능에도 없음 | 기능에 묶는다 |

`check`는 공백이 있으면 종료 코드 1을 낸다.

## 7. 유지 · 확장 절차 (바뀔 때마다)

| 바뀌는 것 | 할 일 |
|---|---|
| **새 기능** | ① `FEATURE_CHECKLIST.md`에 기능을 더한다(ID는 새 번호) ② `feature_map.json`의 `features`에 `name` · `domain` · `code`를 더한다 ③ 테스트를 만든다 ④ `sync` → `render` → `check` |
| **새 테스트** | `tests/cases/catalog.py`의 `Case.features`에 기능 ID를 적는다(여러 기능이면 모두) → `sync` → `render` → `check` |
| **새 · 바뀐 코드 파일** | `impact`로 영향을 보고, 새 파일이면 기능의 `code`에 넣거나 `rules`에 이유와 함께 넣는다 → `render` → `check` |
| **파일 삭제 · 이동** | 기능의 `code`에서 고친다(G-02가 알려 준다) |
| **기능 삭제** | `status: "retired"`로 바꾸고 ID를 `retired_ids`에 적는다. ID를 지우거나 다시 쓰지 않는다 |
| **새 도메인** | `domains`에 더하고 **`AGENTS.md`의 용어 사전도 같이 확장한다**(사람 승인) |
| **이 설계가 바뀜**(새 규칙 · 새 G-코드 · 도구 명령) | **이 문서와 `AGENTS.md` · `feature-tests` 스킬 문구를 함께 고친다** |

- 끝 점검은 늘 같다: `sync` → `render` → `check`. 공백이 남으면 보고에 적는다.
- 매핑 수정은 코드 · 테스트 수정과 **같은 변경 묶음**에 넣는다(따로 두면 어긋난다).

## 8. 명령 요약 (저장소 루트, 표준 라이브러리만 쓰므로 어느 Python이든 된다)

| 하는 일 | 명령 |
|---|---|
| 점검(공백 보고) | `.\.venv312\Scripts\python.exe tests\featuremap.py check` |
| 영향 · 선별 | `.\.venv312\Scripts\python.exe tests\featuremap.py impact [--base <기준>] [--files a b] [--json]` |
| 기능 하나 보기 | `.\.venv312\Scripts\python.exe tests\featuremap.py show F-BLOG-003` |
| 테스트 칸 다시 쓰기 | `.\.venv312\Scripts\python.exe tests\featuremap.py sync` |
| 사람용 표 다시 쓰기 | `.\.venv312\Scripts\python.exe tests\featuremap.py render` |

## 9. 현황과 한계 (2026-12-14)

- 기능 50 · 테스트 41 · 추적 파일 242 · 공용 파일 17.
- `check`의 공백: G-03 두 건 — `F-NAV-005`(☰ 메뉴 열림 동작: 브라우저에서 사람이 확인함)와 `F-DATA-005`(마이그레이션 후 보존: 복사본 · 실제 DB 대조로 확인함, `notes/migration_procedure.md`). 서버 테스트로 지킬 수 없는 기능이다.
- 한계: `code` 목록(직접 코드)은 사람이 적은 판단이라 틀릴 수 있다. 선별은 빠른 확인용이고, 병합 전에는 늘 전체 회귀를 돌린다. 런타임 · 데이터로만 이어진 의존은 도구가 못 본다.
- 이 도구의 선별 정확도(놓친 연결 · 불필요한 실행)를 재 본 적은 없다(**미확인**).
