# 테스트 구축 기준 (TEST_STANDARD)

Fixture · Factory · Parameterized Testing의 공통 설계 기준이다. `FEATURE_CHECKLIST.md`(기능 50개)를 테스트로 옮길 때 이 기준을 따른다.
작성일: 2026-12-14 · 이 단계에서는 기준 문서만 만들었다(테스트 코드 · 테스트 데이터 · 소스 변경 없음).

## 0. 이 기준이 서 있는 사실

| 항목 | 값 | 근거 |
|---|---|---|
| 지금 판 | Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3 | `.venv` 실행 확인 |
| 이관 목표 | Python 3.12 · Django 6 · Wagtail 8.1 | `notes/request.md` |
| 테스트 실행기 | Django 기본(`manage.py test`, unittest 기반). 설정 `bakerydemo.settings.dev`, DB는 SQLite | `manage.py` |
| 설치된 테스트 도구 | **없다.** pytest · factory_boy · parameterized · freezegun · Faker · Playwright 모두 미설치 | import 시도로 확인 |
| 기존 테스트 | **0개.** 재사용할 기존 Fixture · Factory가 없다. 이 문서가 기준 구조를 처음 정한다 | 저장소 검색 |
| 재사용할 기존 자산 | `load_initial_data` 명령 · `base/fixtures/bakerydemo.json`(페이지 31개 · 이미지 37개) · `base/fixtures/media/`(이미지 39개) · Django `TestCase` · `mail.outbox` | 코드 읽기 |
| Wagtail 테스트 도구 경로 | 2.16: `wagtail.tests.utils`(`WagtailPageTests`) → 8.1에서는 `wagtail.test.utils`(`WagtailPageTestCase`)로 바뀐 것으로 안내됨 | 설치본 확인 + 공식 문서 검색 결과(8.1 경로는 **직접 확인 필요**) |

### 이 기준이 풀어야 하는 핵심 문제 두 가지

1. **같은 테스트가 두 판에서 그대로 돌아야 한다.** 이관 전(2.16)에 만든 테스트와 기대값을 이관 후(8.1)에 고치지 않는 것이 이 프로젝트의 약속이다(`AGENTS.md` 1절). 그런데 Wagtail은 import 경로가 판마다 바뀐다. → 판에 따라 달라지는 import를 **한 파일(`compat.py`)에만** 가둔다.
2. **새 의존성을 늘리지 않는다.** 이 프로젝트의 문제가 「묶인 의존성」이다. 테스트 도구를 새로 깔면 그 도구의 판 제약이 또 묶인다. → 표준 라이브러리 + Django만으로 만든다. factory_boy · freezegun 등은 쓰지 않는다(「10. 판단 필요」에서 바꿀 수 있다).

---

## 1. 폴더 구조

```
tests/
├─ __init__.py
├─ support/                  # 공통 부품. 테스트는 여기서만 가져다 쓴다
│  ├─ __init__.py            #   공개 이름만 다시 내보낸다 (tests는 `from tests.support import …`만 한다)
│  ├─ compat.py              #   판에 따라 달라지는 import를 모으는 유일한 곳
│  ├─ environment.py         #   Fixture: 기본 TestCase 클래스 · S0 · S1 · 임시 미디어 · 시계
│  ├─ factories.py           #   Factory: 도메인별 데이터 생성 (make_* / ensure_*)
│  ├─ scenes.py              #   케이스의 「Given」 데이터를 Factory 호출로 바꾼다
│  ├─ cases.py               #   Case 데이터 구조 · 형식 검증
│  └─ checks.py              #   공통 검증: 화면 글자 · JSON · 스냅샷 · 「Then」 검증기
├─ cases/                    # 케이스 데이터 (데이터만. 도메인당 파일 1개)
│  └─ nav.py · page.py · blog.py · bread.py · loc.py · search.py · contact.py · api.py · data.py
├─ test_nav.py … test_data.py   # 흐름(Given–When–Then)만 있다. 도메인당 1개
├─ check_ids.py              # 하네스 ①: ID 검증
└─ check_standard.py         # 하네스 ②: 이 기준 위반 · 중복 검증
```

- 파일 이름: 테스트 파일만 `test_*.py`로 시작한다. 부품 파일은 `test`로 시작하지 않는다(Django가 테스트로 읽지 않게).
- 케이스 데이터(`cases/*.py`)는 **Django를 import하지 않는다**. 그래야 하네스가 DB 없이 읽고 검증한다.
- 선별 실행: 도메인 파일 단위 `manage.py test tests.test_blog`. 기능 하나만은 `manage.py test tests.test_blog.BlogTagTests.test_blog_tag_filter`.

---

## 2. Fixture 기준 — 환경 준비 · 초기화 · 정리

### 2-1. 기본 클래스 (모든 테스트가 상속)

| 클래스 | 만드는 상태 | 쓰는 기능 |
|---|---|---|
| `SiteTestCase` | **S0** 뼈대 | 경계값 · 비정상 · 상태별 검증(필요한 데이터를 Factory로 더한다) |
| `BakeryDataTestCase` | **S1** 기준점 실데이터 | 「지금 사이트가 내는 값」 검증 · DATA 기능 |
| `BrowserTestCase` | (이번 단계에서는 정의만) | F-NAV-005처럼 브라우저가 필요한 기능. 도구는 사람이 정한다 |

테스트가 `django.test.TestCase`나 `Client()`를 직접 쓰지 않는다. 기본 클래스를 상속한다(하네스 검사 대상).

### 2-2. S0 · S1 만드는 법

| 상태 | 만드는 법 | 이유 |
|---|---|---|
| **S0** | 마이그레이션이 만든 기본 「Welcome」 페이지와 `localhost` 사이트를 지우고 → 루트 아래에 `HomePage` 1개 → Site(`127.0.0.1:8000`, 기본 사이트)를 홈에 연결 | 실데이터와 같은 호스트 값을 써야 API · 사이트맵 주소가 실데이터와 같다 |
| **S1** | 기존 명령 `load_initial_data`를 **그대로 호출**한다(재구현 금지). 임시 미디어 폴더 위에서 | 이 명령이 이미 「기본 페이지 삭제 → 이미지 복사 → 데이터 로드 → 색인 생성」을 한다. 재사용이 우선이다 |

- 이유(S1이 S0 위에서 못 도는 까닭): 초기 데이터의 홈 경로가 기본 「Welcome」 페이지와 겹쳐서, 명령이 먼저 지운다. 그래서 S1은 S0를 거치지 않고 명령 순서를 따른다.
- 호스트 · 포트 상수 `SITE_HOST="127.0.0.1"`, `SITE_PORT=8000`은 `environment.py` 한 곳에만 둔다.
- 테스트 클라이언트의 기본 호스트(`testserver`)는 Site와 맞지 않지만, Wagtail이 「기본 사이트」로 되돌려 찾는다. S0도 기본 사이트로 만든다.

### 2-3. 독립성 · 재현성 규칙 (한 줄씩 하네스 또는 리뷰에서 확인)

| # | 규칙 | 방법 |
|---|---|---|
| I-1 | **테스트끼리 DB를 공유하지 않는다** | `TestCase`는 테스트마다 트랜잭션을 되돌린다. 기본 클래스는 이것을 쓴다. 클래스 공통 데이터는 `setUpTestData`에서만 만든다(Django가 테스트마다 복사본을 준다) |
| I-2 | **같은 테스트 함수 안의 케이스 행끼리도 독립이다** | 행마다 `with self.subTest(case.test_id), self.isolated():` — `isolated()`는 저장점(savepoint)을 열고 행이 끝나면 되돌린다. 행 하나가 「비공개로 바꿈」 「제출」 같은 변경을 해도 다음 행에 남지 않는다 |
| I-3 | **실제 DB · 실제 미디어 폴더를 건드리지 않는다** | 테스트 DB는 Django가 따로 만든다(`bakerydemodb` 불변). 이미지 변환 파일은 요청할 때 만들어지므로(F-PAGE-010) **미디어 폴더를 임시 폴더로 바꾼다**: `tempfile` + `override_settings(MEDIA_ROOT=…)` + 클래스 종료 때 삭제. 실제 `bakerydemo/media/`에 파일이 생기면 위반이다 |
| I-4 | **시계를 고정한다** | 영업 상태(F-LOC-004)는 서버 시계를 읽는다. `fixed_clock(요일, 시, 분, 초)`를 `support/environment.py` 한 곳에 둔다. 테스트에서 `datetime.now()`를 직접 부르지 않는다 |
| I-5 | **무작위 · 대기 · 네트워크 없음** | `random` · `time.sleep` · 현재 시각 · 외부 요청 금지. Factory 기본값은 고정 상수와 호출 순번(I-6)으로만 만든다 |
| I-6 | **순번 초기화** | Factory의 순번(유일한 제목 · 슬러그용)은 테스트마다 0으로 되돌린다(`setUp`). 같은 테스트는 언제 돌려도 같은 이름을 만든다 |
| I-7 | **메일은 메모리로** | Django 테스트 실행기가 메일 백엔드를 메모리용으로 바꾼다. `mail.outbox`를 읽고, 테스트 시작 때 비운다 |
| I-8 | **정리는 등록한 곳에서** | 임시 폴더 · 시계 고정 같은 정리는 만든 자리에서 `addCleanup` / `addClassCleanup`으로 등록한다. 테스트 본문에서 정리하지 않는다 |
| I-9 | **보안 토큰 검사** | 기본 클라이언트는 CSRF 검사를 끈다. 검사를 켜야 하는 케이스(F-CONTACT-003)는 `self.client_with_csrf()`를 쓴다 |
| I-10 | **병렬 실행은 처음엔 쓰지 않는다** | 하위 시험(subTest)과 병렬 실행을 함께 쓸 때 실패 보고가 어긋난 Django 사례가 있다(#36308). 직렬로 시작하고, 필요하면 실측한 뒤 켠다 |

### 2-4. 실측해서 정할 것 (지금은 모름)

- S1 로드 시간. 클래스마다 로드하면 느릴 수 있다. 느리면 S1 읽기 테스트를 도메인당 클래스 1개로 묶는다. **[미확인]**

---

## 3. Factory 기준 — 도메인별 데이터 생성

### 3-1. 형태

- 일반 Python 함수 두 종류. 클래스 · 외부 라이브러리 없음.
  - `make_<무엇>(**재정의)` — 호출할 때마다 **새로** 만든다.
  - `ensure_<무엇>(**재정의)` — 이미 있으면 **있는 것을 돌려주고**, 없을 때만 만든다. 목록 페이지 · 기본 이미지처럼 하나면 되는 부모에 쓴다 → **중복 생성 방지**.
- 위치는 `support/factories.py` 한 곳. 파일이 길어지면 도메인별로 나누되 `support/factories/` 안에서만.
- 테스트 · 케이스 · 시나리오 코드에서 `add_child(` · `.objects.create(` · `Page(` · `Image(` · `Site(` 같은 직접 생성을 쓰지 않는다(하네스 검사).

### 3-2. 도메인별 목록 (`FEATURE_CHECKLIST.md` 2-3과 같은 이름)

| Factory | 만드는 것 | 기본값(고정 상수) | 부모 · 의존 |
|---|---|---|---|
| `ensure_image` / `make_image` | 이미지(작은 고정 JPEG, 1920×1080) | 제목 `Image {순번}`, 컬렉션 Root | — |
| `make_person` | 저자(People) | `First{순번} Last{순번}`, 직함 `Editor` | `ensure_image` |
| `ensure_blog_index` / `make_blog_post` | 블로그 목록 / 글 | 날짜 `2019-01-01`부터 순번만큼 하루씩, 저자 1명, 태그 없음, 공개 | S0, `make_person` |
| `ensure_bread_index` / `make_bread` | 빵 목록 / 빵 | `first_published_at` = 고정 기준 시각 + 순번분, 원산지 · 종류 없음 | S0, `ensure_image` |
| `make_country` · `make_bread_type` · `make_ingredient` | 빵 참조 데이터 | 제목 `{종류} {순번}` | — |
| `ensure_location_index` / `make_location` | 매장 목록 / 매장 | 주소 `Street {순번}`, 좌표 `64.1,-21.9`, 영업시간 없음 | S0, `ensure_image` |
| `make_hours` (함수 인자) | 영업시간 행 | `[(요일, 시작, 끝)]`, 휴무는 `(요일, None, None)` | `make_location` |
| `ensure_form_page` | 문의 페이지 | 입력 5개(Subject · Your Name · Your Email · Purpose · Body), 받는 사람 `us@example.com`, 보내는 사람 `you@example.com` | S0 |
| `ensure_gallery` · `ensure_about` | 갤러리 / 소개 | 컬렉션 없음 / 본문 없음 | S0 |
| `ensure_home` | 홈 구성 | 히어로 · 소개 · 추천 섹션 없음 | 목록 페이지(추천 연결 시) |
| `set_footer` | 푸터 문구 | 비어 있음 | — |
| `set_menu(페이지, 보임)` | 메뉴 노출 | 목록 페이지는 보임, 하위 페이지는 안 보임 | 대상 페이지 |
| `unpublish(페이지)` | 비공개로 바꿈 | — | 대상 페이지 |

기본값은 「실데이터의 평범한 값」이 아니라 **눈에 띄지 않는 중립 값**이다. 케이스가 보려는 값은 케이스가 명시한다. 그래야 기본값이 검증을 가리지 않는다.

### 3-3. 규칙

| # | 규칙 |
|---|---|
| F-1 | **기본값 + 재정의.** 기본값은 함수 맨 위 상수 한 곳에 둔다. 호출자는 바꿀 것만 키워드로 넘긴다. 모르는 키워드는 오류(오타로 값이 무시되는 것을 막는다) |
| F-2 | **의존 데이터는 Factory가 알아서 만든다.** 글을 만들면 목록 페이지(`ensure_blog_index`)와 저자 · 이미지가 없을 때만 자동으로 만든다. 호출자가 부모를 직접 챙기지 않는다. 이미 있으면 새로 만들지 않는다 |
| F-3 | **편집자가 만들 수 없는 데이터는 기본적으로 못 만든다.** 만든 뒤 모델 검증(`full_clean`)을 통과해야 한다. DB에 직접 넣어야만 생기는 비정상 데이터(예: 쉼표 없는 좌표, F-LOC-002)는 `raw=True`를 **명시**해야 하고, 케이스에 이유를 적는다 |
| F-4 | **공개 시각은 명시적으로.** 빵 목록은 `first_published_at`으로 정렬한다. 페이지를 만들 때 이 값을 Factory가 직접 정하고(기본: 고정 기준 + 순번), 케이스가 덮어쓸 수 있다 |
| F-5 | **관계는 이름으로 넘긴다.** `tags=["yeast", "grain"]`, `authors=[person]`, `hours=[("MON", "08:00", "18:00")]`. 호출자가 관계 모델(`BlogPeopleRelationship` 등)을 직접 만지지 않는다 |
| F-6 | **실데이터 이름의 묶음(preset)** 은 상수로 둔다(예: `HOF_HOURS`). 같은 값을 케이스마다 복사하지 않는다 |
| F-7 | **반환값은 모델 객체.** 요청 주소가 필요하면 `page.url`이 아니라 케이스에 적힌 주소를 쓴다(주소 자체가 검증 대상이므로) |
| F-8 | **검색 색인.** 페이지 저장 시 자동 색인된다고 가정하지 않는다. 검색 케이스는 Given 마지막에 `reindex()`를 명시한다 |
| F-9 | **판 의존 import 금지.** Factory가 쓰는 Wagtail 이름은 전부 `compat.py`에서 가져온다 |
| F-10 | **Factory 자체 점검.** Factory를 바꾸면 「Factory 점검」(스모크)을 돌린다: 각 Factory가 기본값으로 오류 없이 만들고 모델 검증을 통과하는지. 이 점검 테스트는 기능 테스트가 아니다 → 「10. 판단 필요」 D-3 |

---

## 4. Parameterized Testing 기준 — 한 흐름, 여러 데이터

### 4-1. 케이스 데이터 구조 (`support/cases.py`의 `Case`, 표준 라이브러리 `dataclass`)

| 필드 | 뜻 | 값의 규칙 |
|---|---|---|
| `test_id` | 테스트 ID | `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` · 저장소 전체에서 유일 · 삭제된 번호 재사용 금지 |
| `feature` | 검증하는 기능 ID | `F-{DOMAIN}-{NNN}` · `test_id`의 DOMAIN · 앞 `NNN`과 일치. 여러 기능이면 `features=(…)`(다대다 매핑) |
| `kind` | 케이스 종류 | `NORMAL`(정상) · `BELOW`(경계 직전) · `EDGE`(경계) · `ABOVE`(경계 직후) · `INVALID`(비정상) · `MISSING`(누락) · `STATE`(데이터 상태) |
| `evidence` | 기대값 근거 | `확인` · `코드` · `의심`. (`미확인`은 기준점 커밋 전에 실측해서 바꾼다 → 남아 있으면 하네스가 막는다) |
| `suspect` | 의심 번호 | `evidence="의심"`이면 `S-NN`(`FEATURE_CHECKLIST.md` 13절) |
| `given` | 초기 상태 + 사전 데이터 | `{"scene": "S0"|"S1", "make": [("factory이름", {재정의}), …], "clock": (요일, 시, 분, 초)?}` — 이름과 값만. 코드를 넣지 않는다 |
| `when` | 실행 행동 | `{"get": 주소, "params": {…}}` 또는 `{"post": 주소, "data": {…}}`, 필요하면 `{"csrf": True}` |
| `then` | 기대 결과 | 「Then 검증기」 이름 → 기대값. 예: `{"status": 200, "titles_in_order": […]}` |
| `note` | 선정 근거 | 한 줄. 체크리스트의 「선정 근거」를 옮긴다 |

- 모든 필드는 **데이터**다. 데이터 모듈(`tests/cases/*.py`)에는 함수 · 조건문이 없다.
- 케이스 한 줄 = 테스트 ID 한 개 = 체크리스트 예시 표의 한 줄. 기대 결과가 다른 입력이면 줄을 더한다(테스트 함수는 그대로).

### 4-2. Then 검증기 (모두 `support/checks.py`, 관찰 가능한 결과만)

| 이름 | 확인하는 것 |
|---|---|
| `status` | 응답 상태 코드 |
| `redirect` | 이동 주소(`Location`)와 상태(301/302) |
| `titles_in_order` | 화면에 보이는 항목 제목 목록(**순서 포함**) |
| `texts_contain` / `texts_absent` | 화면 글자에 있다 / 없다 |
| `menu_links` | 상단 메뉴의 (글자, 주소) 목록 |
| `json_equals` / `json_keys` | API 응답 전체 / 키 이름 집합 |
| `count` | 이름을 붙인 수(항목 수 · 제출 수 · 메일 수 등) |
| `snapshot_equals` | DATA 기능의 표 수치 |

- 새 검증기는 `checks.py`에만 추가한다. 테스트 파일에서 `assertEqual(response.content …)`처럼 직접 검증하지 않는다.
- 검증 대상은 화면 글자 · JSON · 저장된 수뿐이다. 쿼리 모양 · 함수 이름 · 내부 값은 검증하지 않는다(`AGENTS.md` 6절).
- 모르는 검증기 이름은 오류. 오타가 조용히 통과하지 않게 한다.

### 4-3. 테스트 함수의 모양 (이 모양만 쓴다)

```python
# tests/cases/blog.py — 데이터만 (Django import 없음)
from tests.support.cases import Case

BLOG_003_TAG_FILTER = [
    Case(test_id="T-BLOG-003-FUNC-001", feature="F-BLOG-003", kind="NORMAL", evidence="확인",
         given={"scene": "S1"},
         when={"get": "/blog/tags/yeast/"},
         then={"status": 200,
               "titles_in_order": ["Tracking Wild Yeast", "Bread and Circuses", "The Joy of (Baking) Soda"]},
         note="현재 화면 실측"),
    Case(test_id="T-BLOG-003-FUNC-002", feature="F-BLOG-003", kind="EDGE", evidence="확인",
         given={"scene": "S1"},
         when={"get": "/blog/tags/pineapple/"},
         then={"status": 200, "titles_in_order": [], "texts_contain": ["Viewing all blog posts by"]},
         note="태그는 있으나 글이 없다"),
    Case(test_id="T-BLOG-003-FUNC-003", feature="F-BLOG-003", kind="STATE", evidence="코드",
         given={"scene": "S0", "make": [("blog_post", {"title": "A", "tags": ["x"]}),
                                          ("blog_post", {"title": "B", "tags": ["x"], "live": False})]},
         when={"get": "/blog/tags/x/"},
         then={"titles_in_order": ["A"]},
         note="비공개 글은 태그 화면에서 빠진다"),
]
```

```python
# tests/test_blog.py — 흐름만
from tests.support import BakeryDataTestCase
from tests.cases.blog import BLOG_003_TAG_FILTER


class BlogTagTests(BakeryDataTestCase):

    # 기능: 태그를 누르면 그 태그의 글만 남는다 · F-BLOG-003 · 케이스: BLOG_003_TAG_FILTER
    def test_blog_tag_filter(self):
        for case in BLOG_003_TAG_FILTER:
            with self.subTest(case.test_id), self.isolated():
                # Given
                self.given(case)
                # When
                response = self.when(case)
                # Then
                self.then(case, response)
```

- `given` / `when` / `then`은 기본 클래스의 공통 메서드다. 도메인 파일은 흐름의 뼈대와 어떤 케이스 묶음을 쓸지만 정한다.
- 흐름이 다른 기능은 **다른 테스트 함수**로 나눈다(같은 함수 안에서 분기하지 않는다). 예: 「목록을 본다」와 「문의를 보낸다」는 흐름이 다르다.
- 하위 시험 이름이 곧 테스트 ID라서, 실패 출력에 `T-BLOG-003-FUNC-002`가 그대로 나온다.

### 4-4. 케이스 확장 방법

| 하고 싶은 일 | 하는 일 |
|---|---|
| 같은 기능에 경계값 추가 | `cases/*.py`의 목록에 `Case` 한 줄 추가. 테스트 함수 · 흐름은 건드리지 않는다 |
| 새 기능 추가 | 체크리스트에 기능 ID 추가 → 케이스 묶음 + 테스트 함수 1개 |
| 기대값이 달라짐 | 근거(`evidence`)와 함께 사람이 승인한 변경만. 기준점 뒤에는 고치지 않는다 |

### 4-5. 판 사이 이식성 (이 기준의 핵심 규칙)

- 테스트와 케이스 데이터는 `wagtail.*` · `bakerydemo.*` 모델을 **직접 import하지 않는다**. 필요한 것은 `tests.support`에서 가져온다.
- 판에 따라 달라지는 import는 `support/compat.py`에만 둔다. 예: 모델 이름 `Page` · `Site` · `Collection`, 테스트 도구, 폼 제출 모델.
- Python 문법은 3.10과 3.12에서 모두 되는 것만 쓴다. 판 전용 신기능(`match` 문은 3.10부터 OK, 3.12 전용 문법 금지)을 쓰지 않는다.
- 이관 중 앱 코드가 바뀌어도 **테스트 파일 · 케이스 · 기대값은 그대로**여야 한다. 깨지면 앱 코드를 고친다. `compat.py`는 예외 후보다(D-1).

---

## 5. 재사용 우선 · 중복 방지 · 하네스 검증

### 5-1. 새 테스트를 만들 때 순서 (재사용 우선)

1. 같은 일을 하는 부품이 `support/`에 있는지 **먼저 검색**한다(Fixture · Factory · 검증기 · 시나리오).
2. 있으면 쓴다. 약간 모자라면 **부품을 확장**한다(새로 만들지 않는다). 확장은 기존 사용처를 깨지 않아야 한다.
3. 없을 때만 새 부품을 `support/`에 만든다. 테스트 파일 안에 도우미 함수를 만들지 않는다.
4. 새로 만든 부품은 이 문서의 해당 표(3-2 · 4-2)에 한 줄 더한다.

### 5-2. 하네스 검증 — `tests/check_standard.py` (신규, 정적 검사)

소스를 실행하지 않고 코드 구조(`ast`)와 데이터를 읽어 검사한다. 위반이 있으면 실패로 끝난다.

| # | 검사 | 잡는 위반 |
|---|---|---|
| H-1 | 테스트 파일의 import는 표준 라이브러리 · `tests.support` · `tests.cases`뿐 | `wagtail.*` · `bakerydemo.*` 직접 import (이식성) |
| H-2 | `support/compat.py` 밖에서 판에 따라 달라지는 이름을 가져오지 않음 | import 경로가 여러 곳에 퍼짐 |
| H-3 | 테스트 · 케이스에 직접 생성 호출(`add_child(` · `.objects.create(` · `Page(` · `Image(` · `Site(`)이 없음 | Factory 우회 · 중복 생성 |
| H-4 | `make_*` · `ensure_*` · `set_*` 이름의 함수는 `support/factories`에만 있음. 같은 이름 중복 정의 없음 | 흩어진 Factory |
| H-5 | 테스트 클래스가 `SiteTestCase` / `BakeryDataTestCase` / `BrowserTestCase`를 상속. `django.test`를 직접 상속하거나 `Client(`를 직접 만들지 않음 | Fixture 우회 (독립성 · 재현성) |
| H-6 | 테스트 함수 위 주석에 기능 ID가 있고, 본문에 `# Given` `# When` `# Then` 주석이 순서대로 있음 | 구조 위반 |
| H-7 | 케이스를 도는 반복문은 `with self.subTest(case.test_id), self.isolated():` 안에서만 검증함 | 행 간 상태 누수 · 실패 위치 불명 |
| H-8 | 테스트 파일에 `assert*` 직접 호출이 없음(검증은 `self.then`) | 흩어진 검증 로직 |
| H-9 | `random` · `time.sleep` · `datetime.now` · `requests` · `urllib`이 `tests/` 안에 없음(시계는 `fixed_clock`만) | 재현성 · 네트워크 |
| H-10 | 케이스 데이터: 필수 필드 · `test_id` 형식 · DOMAIN/번호가 `feature`와 일치 · `kind`/`evidence` 허용값 · `evidence="의심"`이면 `suspect` 있음 · **`미확인` 없음(기준점 단계)** · `then` 키가 모두 등록된 검증기 · `given.make` 이름이 모두 등록된 Factory | 데이터 구조 위반 · 오타 |
| H-11 | 중복 탐지: ① 같은 `given`+`when`+`then`을 가진 케이스 쌍 ② 같은 본문(`ast` 정규화)을 가진 함수 쌍 | 불필요한 중복 구현 |
| H-12 | `tests/` 밖의 `bakerydemo/media/` · `bakerydemodb` 경로 문자열을 쓰지 않음 | 실제 데이터 접근 |

### 5-3. ID 하네스 — `tests/check_ids.py` (`AGENTS.md` 5절)

| 검사 | 내용 |
|---|---|
| 형식 | `F-`/`T-` 모양 · 승인된 DOMAIN · TYPE |
| 중복 | 기능 · 테스트 ID가 저장소에서 유일 |
| 누락 | 기능에 테스트 없음 / 테스트에 기능 없음 |
| 끊어진 참조 | 없는 ID를 가리킴 |
| 삭제 ID 재사용 | `notes/ID_REGISTRY.md`(발급한 ID의 등록부. 삭제 표시 포함)와 대조 |
| 매핑 동기화 | `notes/FEATURE_MAP.md`의 F↔T↔코드와 실제 케이스 · 코드가 일치 |

### 5-4. 코드 리뷰에서 보는 것 (사람 · `/code-review`)

| # | 질문 | 위반이면 |
|---|---|---|
| R-1 | `support/`에 이미 같은 일을 하는 부품이 있는가? | 기존 부품 사용으로 바꾼다 |
| R-2 | 새 부품이 꼭 필요한가? 기존 부품을 확장하면 되지 않는가? | 확장으로 바꾼다 |
| R-3 | 기본값이 검증하려는 값을 가리지 않는가? | 케이스가 값을 명시한다 |
| R-4 | 기대값의 근거(`evidence`)가 맞는가? 「지금 화면 값 베끼기」가 아니라 실측 · 코드 근거인가? | 근거를 보강한다 |
| R-5 | 테스트 데이터 값에 맞춘 분기 · 상수가 앱 코드에 들어가지 않았는가? | 일반적인 코드로 고친다 |
| R-6 | 이관 중 `tests/`(`compat.py` 제외)가 바뀌지 않았는가? | 되돌린다 |

---

## 6. 이 기준에서 정하지 않은 것

- 브라우저 테스트(F-NAV-005)의 도구 · 구조. 사람이 도구를 정한 뒤 `BrowserTestCase`를 채운다.
- 테스트 실행 속도 목표. S1 로드 시간을 잰 뒤 정한다(2-4).
- 테스트 ID 번호의 실제 배정. 케이스 데이터를 만들 때 `notes/ID_REGISTRY.md`에 기록하며 배정한다.

---

## 7. 다음 단계에서 만들 순서

| 순서 | 만드는 것 | 끝 조건 |
|---|---|---|
| 1 | `support/compat.py` + `environment.py`(S0 · S1 · 임시 미디어 · 시계 · `isolated`) | S0 · S1 상태가 서고, 실제 DB · 미디어를 안 건드림을 확인 |
| 2 | `support/factories.py` + Factory 점검 | 각 Factory가 모델 검증 통과 |
| 3 | `support/cases.py` · `checks.py` · `scenes.py` | 케이스 1개로 Given–When–Then 흐름이 끝까지 돈다 |
| 4 | 체크리스트의 `[확인]` 항목부터 `cases/*.py` + `test_*.py` | 지금 판에서 전부 통과(기대값 = 실측값) |
| 5 | `[코드]` · `[미확인]` 항목을 실측해 `확인`으로 바꾸고 케이스로 편입 | `미확인` 0개 |
| 6 | `check_ids.py` · `check_standard.py` | 둘 다 통과 |
| 7 | 사람이 테스트를 커밋하고 기준점 태그 · DB 복사 | `AGENTS.md` 단계 3 |

---

## 8. 기준 요약표 (요구 5개와의 대응)

| 요구 | 이 문서의 답 |
|---|---|
| ① 공통 설계 기준을 현 스택에 맞게 문서화 | 0절(스택 사실) · 새 의존성 없음 · 판 사이 이식(compat) |
| ② Fixture: 설정 · 초기화 · 정리 공통화, 독립성 · 재현성 | 2절: 기본 클래스 3종, S0 · S1, 규칙 I-1~I-10 |
| ③ Factory: 도메인별 공통화, 기본값 · 재정의 · 의존 · 중복 방지 | 3절: `make_*`/`ensure_*`, 규칙 F-1~F-10 |
| ④ Parameterized: 같은 흐름, 정상 · 경계 · 예외, 테스트 ID | 4절: `Case` 데이터 구조, 한 줄 = 한 테스트 ID |
| ⑤ 재사용 우선 · 중복 · 위반을 리뷰 · 하네스 대상으로 | 5절: 재사용 순서, 하네스 H-1~H-12, ID 하네스, 리뷰 질문 R-1~R-6 |

---

## 9. 근거로 확인한 것 · 확인하지 못한 것

| 구분 | 내용 |
|---|---|
| 확인 | 설치된 테스트 도구 없음 · 기존 테스트 0개 · 2.16의 Wagtail 테스트 도구 경로 · 초기 데이터가 기본 「Welcome」 페이지와 겹쳐서 `load_initial_data`가 먼저 지움 · 초기 데이터(페이지 31 · 이미지 37 · 미디어 39개) |
| 근거: 문서 | Django `TestCase`가 테스트마다 트랜잭션을 되돌림 · `setUpTestData` 복사본 제공 · 테스트 실행기가 메일 백엔드를 메모리용으로 바꿈 · Wagtail 8.1의 테스트 도구 경로 — 공식 문서 검색 결과로 알았고 페이지를 직접 열어 보지는 않았다 |
| **미확인** | Wagtail 8.1에서 `compat.py`가 가려야 할 import 전체 목록 · S1 로드 시간 · `isolated()` 저장점 방식이 Wagtail 페이지 트리(treebeard) 변경에서도 완전히 되돌려지는지 · 임시 미디어 폴더 설정이 이미지 저장소에 즉시 반영되는지 |

위 미확인은 「7. 순서 1~3」에서 가장 먼저 실측한다.

---

## 10. 판단 필요 (사람이 정해 주세요)

| # | 판단 | 추천 | 이유 |
|---|---|---|---|
| **D-1** | 이관 중 `support/compat.py`만 고쳐도 되는가 (「이관 중 `tests/` 불변」의 예외) | **허용**(이 파일 한 개만, 바뀐 줄은 보고) | Wagtail import 경로가 바뀌므로 이 한 곳 없이는 테스트를 안 고치고 두 판에서 돌릴 수 없다 |
| **D-2** | 시계 고정 방식 | **표준 라이브러리(`unittest.mock`)로 `fixed_clock` 한 곳에서** | 새 의존성 없음. 단 영업 상태 코드(`locations/models.py`의 `datetime`)를 이관 중 바꾸지 않는 것이 전제. 바꾸게 되면 `fixed_clock`도 고쳐야 한다(D-1과 같은 예외) |
| **D-3** | Factory 점검(스모크) 같은 「부품 자체 점검」 테스트에 기능 ID를 면제할지 | `tests/support_selftest/` 폴더에 한해 면제 | 기능이 아니라 부품을 점검하는 테스트라 기능 ID가 없다. 면제 구역을 하네스에 명시 |
| **D-4** | 테스트 ID 표기를 「케이스 행 1개 = 테스트 ID 1개」로 하고, `AGENTS.md`의 주석 예시(함수 위 한 줄에 T-ID 하나)를 「기능 ID + 케이스 묶음 이름」으로 고치는 것 | **그렇게 한다** | 파라미터화에서는 한 함수가 여러 케이스를 돈다. 행마다 ID가 있어야 실패 위치와 매핑이 정확하다. `AGENTS.md` 5절 규칙(고유 · 형식 · 다대다)은 그대로 지킨다 |
| **D-5** | 새 의존성(factory_boy · freezegun 등) 허용 여부 | **허용하지 않음** | 이 프로젝트의 문제가 묶인 의존성이다. 필요해지면 그때 따로 묻는다 |

D-1 ~ D-5를 승인하시면 `AGENTS.md`의 해당 문구(5절 ID 예시 · 6절 테스트 표준 · 4절 제약)에 반영하고 「7. 순서 1」부터 만들겠습니다.
