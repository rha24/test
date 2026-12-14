# DB 이관 절차 — 중간 판을 거치는 2단계

작성일: 2026-12-14 · 근거: 복사본 DB 시험(스크래치 `mid/`) · 관련 문제: `notes/problems.md` PB-4 · PB-12, `notes/gap.md` DB-01~DB-03

## 결론

실제 DB(`bakerydemodb`)는 **한 번에 8.1로 올리면 안 된다.** Wagtail 5.2 + Django 4.2를 한 번 거친 뒤 8.1 + Django 6.1로 올린다.
이 절차는 복사본 DB에서만 시험했다. **실제 DB에는 아직 적용하지 않았다**(사람이 지시한 뒤에 한다).

## 한 번에 올릴 때(1단계 없이) 생긴 문제

| 문제 | 증상 | 근거 |
|---|---|---|
| 권한 이름 충돌 | `migrate`가 끝에 `RuntimeError: 4 permission rename conflict(s) detected.`로 종료(`pagerevision`→`revision`) | 복사본에서 재현. 마이그레이션 자체는 전부 적용됨 |
| 검색 기록 손실 | 검색 기록 3건 → 0건 | Wagtail 6.0이 `wagtailsearchpromotions.0004_copy_queries`를 빈 동작으로 바꿨다(그 파일의 주석). 5.x에서 한 번 거쳐야 복사된다 |
| StreamField 변환 | 본문 7개 열을 JSON으로 바꾸는 마이그레이션이 필요 | 5.2에서 `use_json_field=True`로 `makemigrations`하면 생성됨 |

## 저장소에 반영된 마이그레이션 4개 (5.2에서 만든 것)

| 파일 | 내용 | 앞선 마이그레이션 |
|---|---|---|
| `bakerydemo/base/migrations/0007_alter_formfield_choices_and_more.py` | 문의 폼 필드 속성 + 본문 4곳(`formpage` · `gallerypage` · `homepage` · `standardpage`) JSON 변환 | `base.0006_char_field_remove_null` |
| `bakerydemo/blog/migrations/0004_alter_blogpage_body_alter_blogpagetag_tag.py` | 블로그 본문 JSON 변환 + 태그 연결 | `blog.0003` · `taggit.0005` |
| `bakerydemo/breads/migrations/0004_alter_breadpage_body.py` | 빵 본문 JSON 변환 | `breads.0003` |
| `bakerydemo/locations/migrations/0005_alter_locationpage_body.py` | 매장 본문 JSON 변환 | `locations.0004` |

- 이 4개는 **5.2 환경에서 만들어야 의존 관계가 맞다.** 8.1에서 `makemigrations`로 만든 것(`taggit.0006` 의존)은 중간 판에서 못 돈다. 그래서 8.1에서 만든 `base/0007` · `blog/0004_alter_blogpagetag_tag`는 지우고 이 4개로 바꿨다.
- 저장소의 모델 코드에는 `use_json_field`를 쓰지 않는다(8.1은 기본이 JSON). 마이그레이션 안의 `use_json_field=True`는 8.1에서도 적용됐고 `makemigrations --check`는 `No changes detected`다(확인).

## 순서 (복사본 먼저, 실제 DB는 사람이 지시할 때)

0. **백업:** `bakerydemodb`를 복사해 둔다(원본 해시: `b49b4fff97593736777acb7b260f92f9`).
1. **중간 판 환경 만들기** (저장소 밖 폴더 또는 `.venv-mid`, `.venv*/`는 git이 무시함). 키트 Python 3.12.16으로:
   - `python -m venv <폴더>`
   - 설치: `Django>=4.2,<4.3` · `wagtail>=5.2,<5.3` · `django-dotenv` · `django-debug-toolbar` · `wagtail-modeladmin` · `setuptools==81.0.0`(시험에서 쓴 목록. 판: Django 4.2.30 · Wagtail 5.2.8 · wagtail-modeladmin 2.2.0 · django-taggit 4.0.0)
2. **1단계 코드 상태:** 저장소 코드에서 아래만 다르게 둔 사본으로 `migrate`한다(복사본 DB 경로는 설정 파일 한 줄로 지정 — `DATABASES['default']['NAME']`).
   - `search/views.py`의 검색 기록 import는 `from wagtail.search.models import Query`(5.2 위치)로.
   - 모델의 `StreamField(...)`에는 `use_json_field=True`를 둔다(4개 마이그레이션을 만든 상태. 이미 만들어 둔 파일을 쓰면 모델 쪽은 5.2에서 `use_json_field=True`여야 `makemigrations --check`가 깨끗하다).
   - `manage.py migrate` → 오류 없이 끝나는지, 검색 기록이 새 테이블 `wagtailsearchpromotions_query`에 3건으로 복사됐는지 확인.
3. **2단계 (8.1):** `.venv312`(Wagtail 8.1.1 · Django 6.1.4)로 저장소 코드 그대로 `manage.py migrate`. 종료 코드 0과 `makemigrations --check --dry-run` → `No changes detected`를 확인한다.
4. **대조:** 원본 DB와 최종 DB를 읽기 전용으로 비교한다(아래 표).

## 복사본 시험 결과 (2026-12-14)

| 대상 | 원본 | 최종 | 결과 |
|---|---|---|---|
| 페이지(제목 · 슬러그 · 주소 · 공개) | 31 | 31 | 행 단위 일치 |
| 이미지 | 37 | 37 | 일치 |
| 문의 제출(`form_data` JSON 값) | 1 | 1 | 일치 |
| 빵 · 블로그 · 매장 · 영업시간 · 태그 · 블로그태그 · 원산지 | 11 · 6 · 6 · 42 · 13 · 12 · 25 | 같음 | 일치 |
| 본문(StreamField) 7개 테이블 | — | — | `type` · `value` JSON 값 일치 |
| 검색 기록 | 3건(`chocolate` · `london` · `circus`) | 3건 | 일치 |
| `migrate` 종료 코드 | — | 0 | 오류 없음 |
| `makemigrations --check --dry-run` | — | `No changes detected` | 모델 차이 없음 |

- 남는 것(확인): 편집 권한 `add/change/delete/view_pagerevision` 4개가 최종 DB에 옛 이름으로 남는다. 앱 동작에는 영향이 없다(편집 화면은 범위 밖). 지울지는 사람이 정한다.

## 아직 안 한 것 · 추측

- **실제 `bakerydemodb`에는 적용하지 않았다.** 한 번 적용하면 되돌리려면 백업 복사본이 필요하다.
- 중간 판을 5.2로 고른 것은 「Wagtail 5.2가 Django 4.2 · Python 3.12를 지원한다」는 기억과 설치 성공에 기댄 것이다. 공식 「Upgrading Wagtail」로 권장 경로를 다시 확인하지 못했다(**추측**).
- 1단계 사본의 `search/views.py`와 모델 수정은 스크래치 사본에만 있었다. 저장소에는 8.1 기준 코드(`StreamField`에 `use_json_field` 없음, `Query` import는 `wagtail.contrib.search_promotions.models`)가 그대로 있다. 실제 이관 때 1단계 사본을 만들어야 하는 번거로움이 남는다.
- 실제 이관 후에는 DB를 다시 대조하고 `manage.py test`를 돌려 완료 기준 2 · 3을 확인한다.

## 실제 DB 이관 결과 (2026-12-14)

- 백업: `..\bakerydemodb.2022-backup`(저장소 밖). 원본 해시 `b49b4fff97593736777acb7b260f92f9`와 같다(이관 후에도 그대로).
- 1단계: Wagtail 5.2.8 + Django 4.2.30 환경(스크래치 `mid/`)에서 `migrate` → 종료 코드 0.
- 2단계: `.venv312`(Python 3.12.16 · Django 6.1.4 · Wagtail 8.1.1)에서 `migrate` → 종료 코드 0. 미적용 마이그레이션 0개, `makemigrations --check` → `No changes detected`.
- 대조(백업 ↔ 이관 후 DB, 읽기 전용): 페이지 31 · 이미지 37 · 빵 11 · 블로그 6 · 매장 6 · 영업시간 42 · 태그 13 · 원산지 25 · 빵종류 18 · 재료 5 · 사람 4 · 사이트 1 · 사용자 1 · 문의필드 5 · 문의제출 1과 본문 7개 테이블이 모두 일치. 검색 기록 3건 보존. 검색 색인 72건 그대로.
- 화면 확인(테스트 클라이언트, 읽기만): `/` · `/breads/` · `/breads/bagel/` · `/blog/` · `/blog/tags/yeast/` · `/locations/` · `/locations/reykjavik/` · `/gallery/` · `/about/` · `/contact-us/` · `/sitemap.xml` 모두 200. API 페이지 총수 30 · 이미지 총수 37.
- 검색 화면은 검색 기록이 쌓이므로 이 확인에서 열지 않았다(모델 검색은 조회만 해서 동작 확인).
