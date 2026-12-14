# 올리기 차이 분석 (gap)

목표: Wagtail 8.1 · Django 6 · Python 3.12. 지금: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22(`setup\lock-2022.txt`의 38개).
이 문서는 **분석만** 한다. 고치지도 설치하지도 않았다. 지킬 기능 목록은 `FEATURE_CHECKLIST.md`(이 저장소에 `notes/keep.md`는 없어 대신 쓴다).
작성일: 2026-12-14

## 근거 표기

| 표기 | 뜻 |
|---|---|
| **확인** | 이 저장소의 파일 · 실행 출력으로 직접 확인 (`파일:줄`) |
| **문서** | 공식 문서의 검색 결과로 알게 됨. 페이지를 직접 열어 보지 못함 |
| **추측** | 직접 확인하지 못함. 아는 바 · 일반적인 변경 흐름에서 짐작. 올릴 때 공식 릴리스 노트로 확인할 것 |

- 이번에 못 한 것: Wagtail · Django 공식 릴리스 노트의 본문을 한 줄씩 읽는 일. (검색 결과에 나온 요약과 지원 표만 썼다.) 그래서 「제거된 시점」은 대부분 **추측**이다.
- 실행하지 않은 명령: `py -3.12 ..\setup\kituv.py pip list -p .venv` (설치 목록은 `setup\lock-2022.txt`와 `requirements/` 파일로 대신 읽었다).

## 지원 표 (올릴 수 있는 조합)

| 항목 | 값 | 근거 |
|---|---|---|
| Wagtail 8.1이 지원하는 Django | 5.2 · 6.0 · 6.1 | 문서(endoflife.date 2차 자료). **공식 「Upgrading Wagtail」은 직접 못 열었다** |
| Wagtail 8.1이 지원하는 Python | 3.11 ~ 3.15 | 문서(같은 출처) |
| Django 6.0이 지원하는 Python | 3.12 · 3.13 · 3.14 | 문서(Django 6.0 릴리스 노트 검색 결과) |
| Pillow의 Python 3.12 지원 | 10.1.0부터 | 문서(Pillow 10.1.0 릴리스 노트) |
| 지금 설치된 Pillow | 9.5.0 | 확인 `setup\lock-2022.txt` |
| 목표 조합(Wagtail 8.1 + Django 6 + Python 3.12) | 지원 표 안 | 문서 |

---

## 1. 패키지

| # | 줄 | 막는 것 · 위험 | 근거 | 위험 받는 기능 | 상태 |
|---|---|---|---|---|---|
| P-01 | `wagtail>=2.16,<2.17` | **올리기를 막는다.** 이 범위가 Wagtail 8.1 설치를 거절한다 | `requirements/base.txt:3` | 전부 | 확인 |
| P-02 | `Django>=4.0,<4.1` | **올리기를 막는다.** 범위가 Django 6을 거절한다. 또 Wagtail 5.0부터 Django 4.0을 지원하지 않는다 | `requirements/base.txt:1` · 문서 | 전부 | 확인(줄) · 문서(지원 표) |
| P-03 | `django-debug-toolbar>=3.2,<4` | **올리기를 막는다.** 상한 `<4`가 새 Django용 판을 거절한다. 게다가 앱이 이 패키지에 걸려 있다: `import debug_toolbar`(urls 맨 위)와 `INSTALLED_APPS` · 미들웨어. 설치되지 않거나 호환되지 않으면 **서버가 아예 뜨지 않는다** | `requirements/base.txt:5` · `bakerydemo/urls.py:5,24` · `bakerydemo/settings/base.py:66,78` | 전부(앱 시작) | 확인(줄) · 추측(새 판 호환 범위) |
| P-04 | `wagtailfontawesome>=1.1.3,<1.2` | **올리기를 막는다 + 깨질 위험.** 이 패키지가 Wagtail 2.x용이라 새 Wagtail과 맞는지 미확인. 또 이 패키지가 `pkg_resources`를 쓴다(서버 로그 경고 `wagtailfontawesome\wagtail_hooks.py:2`). Python 3.12 가상환경에는 setuptools가 기본으로 없어 `pkg_resources`가 없다 | `requirements/base.txt:4` · 서버 로그 확인 · `setup\lock-2022.txt:2`(「setuptools==81.0.0이 있어야 원본 서버가 뜬다」) | 전부(앱 시작) · 아이콘 있는 화면 | 확인(경고 · 주석) · 추측(새 판 호환) |
| P-05 | Pillow 9.5.0 ↔ Python 3.12 | **올리기를 막는다(문서의 「묶인 의존성」).** Wagtail 2.16이 Pillow를 10 아래로 묶고, 9.5에는 3.12용 설치 파일이 없다 | `setup\lock-2022.txt` `pillow==9.5.0` · 문서(Pillow 10.1.0) | 이미지가 있는 모든 화면(F-PAGE-010) | 확인(판) · 문서(3.12 지원 시점) |
| P-06 | `django-dotenv==1.4.1` | 고정 판. 앱이 `dotenv.read_dotenv()`로 시작한다. 새 Python · Django에서 동작은 미확인 | `requirements/base.txt:2` · `manage.py:5,10` | 앱 시작 | 확인(줄) · 추측(동작) |
| P-07 | 안 적힌 하위 패키지(`django-modelcluster 5.3`, `django-taggit 2.1.0`, `django-treebeard 4.7.1`, `willow 1.4.1`, `draftjs-exporter 2.1.7`, `telepath 0.3.1`, `django-filter 21.1`, `djangorestframework 3.15.1`) | 직접 지정은 없고 Wagtail 2.16이 끌어온 것. 새 Wagtail이 다른 판을 요구하면 같이 올라가고, 그때 `ClusterTaggableManager` · `ParentalKey` 같은 쓰임이 맞는지 | `setup\lock-2022.txt` · `bakerydemo/blog/models.py:7-10` | 블로그 태그 · 저자(F-BLOG-*) · 빵 재료(F-BREAD-003) | 확인(판) · 추측(변경) |
| P-08 | 루트 `requirements.txt`가 `-r requirements/production.txt`로 시작 | 루트 파일로 설치하면 production 목록이 같이 들어온다: `elasticsearch==5.5.3` · `dj-database-url==0.4.1` · `whitenoise>=5.0,<5.1` · `boto3==1.9.189` · `django-storages<1.9` · `botocore<1.13` · `psycopg2<3` · `uwsgi<2.1` … 이 상한들이 새 Python에서 설치되지 않을 수 있다 | `requirements.txt:1` · `requirements/production.txt` | (환경) 설치 | 확인(줄) · 추측(설치 실패) |
| P-09 | `runtime.txt`: `python-3.10.2` | 배포 환경 파일이 Python 3.10을 못박음. 이번 테스트 · 개발 환경과는 별개 | `runtime.txt` | (배포) | 확인 |
| P-10 | `setuptools==81.0.0` | 원본이 이 판이 있어야 뜬다는 메모. 새 가상환경에서도 `pkg_resources`가 필요하면 같은 문제가 생긴다 | `setup\lock-2022.txt:2` | 앱 시작 | 확인 |

## 2. 코드 (파이썬)

| # | 줄 | 깨질 위험 | 근거 | 위험 받는 기능 | 상태 |
|---|---|---|---|---|---|
| C-01 | `from wagtail.core …` 14곳 | `wagtail.core`가 새 판에서 `wagtail`로 바뀐 것으로 알고 있다. 그대로면 import 오류로 앱이 안 뜬다 | `base/blocks.py:3` · `base/management/commands/load_initial_data.py:8` · `base/models.py:16,17` · `base/templatetags/navigation_tags.py:3` · `blog/models.py:14,15` · `breads/models.py:10,11` · `locations/models.py:9,11` · `search/views.py:5` · `settings/base.py:60` · `urls.py:9` | 전부 | 확인(위치) · 추측(제거 시점: 5.0) |
| C-02 | `wagtail.admin.edit_handlers` · `…images.edit_handlers` · `…snippets.edit_handlers`와 `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` · `PageChooserPanel` | 편집 패널 클래스 이름이 바뀐 것으로 알고 있다(대부분 `FieldPanel` 하나로 합쳐짐). 그대로면 모델 파일이 import 오류 | `base/models.py:8-19` · `blog/models.py:13,16,18` · `breads/models.py:7-14` · `locations/models.py:10,13` | 전부(모델이 안 뜸) | 확인(위치) · 추측(변경 내용) |
| C-03 | `StreamField(...)`에 `use_json_field` 없음 7곳 | StreamField 저장 방식이 JSON으로 바뀌었고, 중간 판에서 옮기라는 안내가 있는 것으로 알고 있다. 새 판에서 이 인자가 필수가 되었는지 · 마이그레이션 필요 여부는 미확인 | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` | 본문이 있는 화면: F-BLOG-005 · F-BREAD-003 · F-PAGE-004/009 · F-LOC-002 · F-CONTACT-001 · 데이터(DB-01) | 확인(위치) · 추측(요구) |
| C-04 | `wagtail.contrib.modeladmin` | 새 Wagtail에서 별도 패키지로 분리된 것으로 알고 있다. 편집 화면(범위 밖) 설정이지만 `INSTALLED_APPS`에 올라 있어 **없으면 앱이 안 뜬다** | `base/wagtail_hooks.py:1-2,71-72` · `settings/base.py:57` | (앱 시작) | 확인(위치) · 추측(분리) |
| C-05 | `get_context(self, request)` · `serve_preview(self, request, mode_name)` | 새 Wagtail이 이 메서드에 추가 인자를 넘기면 `TypeError`가 난다(라우터블 페이지에서 특히). 서명이 달라졌는지는 미확인 | `blog/models.py:170,200` · `breads/models.py:208` · `locations/models.py:114,201` | F-BLOG-001/003/004 · F-BREAD-001/002 · F-LOC-001/002 | 확인(위치) · 추측(서명) |
| C-06 | `RoutablePageMixin` · `@route` 두 개 | 태그 주소 규칙 `^tags/([\w-]+)/$`. 새 판에서 라우팅 방식 · 정규식 처리가 바뀌었는지 미확인 | `blog/models.py:133,181-182` | F-BLOG-003/004 | 확인(위치) · 추측(변경) |
| C-07 | 데이터베이스 검색 + 이름 하드코딩(블로그 · 빵 · 매장) | 새 Wagtail의 SQLite 검색 방식이 바뀌어 결과 · 순서 · 부분 일치(`bre`가 안 맞는 지금 동작)가 달라질 수 있다 | `search/views.py:17-37` · `settings/base.py:179-184` · 체크리스트 S-09 | F-SEARCH-002/003/004 ★ | 확인(위치 · 지금 동작) · 추측(새 동작) |
| C-08 | `InlinePanel('blog_person_relationship', …, panels=None, min_num=1)` | `panels=None` 같은 옛 인자 형식이 새 패널 체계에서 받아들여지는지 | `blog/models.py:85-87` | (편집 화면 → 범위 밖이나 모델 로딩에 걸림) | 확인(위치) · 추측 |
| C-09 | `INSTALLED_APPS`의 `wagtail.core` · `wagtail.contrib.search_promotions` · `wagtail.contrib.simple_translation` · `wagtail.locales` | 앱 이름 변경(`wagtail.core`→`wagtail`) · 일부 앱의 존속 여부 미확인 | `settings/base.py:44,56,59,60` | 앱 시작 | 확인(위치) · 추측 |
| C-10 | `USE_L10N = True` | Django 5.0에서 제거된 설정으로 알고 있다. 동작은 이미 켜진 것과 같아 보이나 미확인 | `settings/base.py:152` | 날짜 표시(F-BLOG-001/005) | 확인(줄) · 추측 |
| C-11 | `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` (production) | Django 5.1에서 제거로 알고 있다. production 설정에만 있어 개발 · 테스트에는 영향 없음 | `settings/production.py:92,101,110` | (production) | 확인(줄) · 추측(제거) |
| C-12 | `wagtail.search.backends.elasticsearch5` (production) | 이 백엔드 이름이 새 판에 없다고 알고 있다. production에만 | `settings/production.py:54` · `search/views.py:17` | (production 검색) | 확인(줄) · 추측 |
| C-13 | 영업 상태 `datetime.now()` 시각 계산 | Python · Django 판과 무관하게 같은 동작이어야 함. 이번 올림에서 위험은 낮다(버그 S-01도 그대로 지킨다) | `locations/models.py:185-197` | F-LOC-004 ★ | 확인(코드) |
| C-14 | 초기 데이터 적재: 기본 「Welcome」 페이지 · `localhost` 사이트를 이름으로 찾아 지움 | 새 Wagtail의 기본 페이지 제목 · 로캘이 다르면 지우지 못하고 충돌할 수 있다. 테스트의 S1 준비가 이 명령에 기댄다 | `base/management/commands/load_initial_data.py:34-40` | 데이터 · 모든 S1 테스트 | 확인(코드) · 추측(새 기본값) |
| C-15 | `wagtail.api.v2` 라우터 · `PagesAPIViewSet` | 응답에 새 필드가 더해지거나 오류 문구가 바뀌면 「항목 이름과 값이 그대로」 조건을 깬다. 확인한 지금 응답은 체크리스트 F-API-* | `bakerydemo/api.py:1-15` | F-API-001~006 ★ | 확인(지금 응답) · 추측(새 응답) |

## 3. 템플릿

| # | 줄 | 깨질 위험 | 근거 | 위험 받는 기능 | 상태 |
|---|---|---|---|---|---|
| T-01 | `self` 변수 사용(`self.title` · `self.seo_title` · `calling_page=self` · `{% image self.image %}`) | Wagtail이 템플릿에 넣는 `self`가 새 판에서 없어졌거나 바뀐 것으로 알고 있다. 사라지면 제목 · 메뉴 강조 · 브레드크럼 · 블로그/매장 히어로 이미지가 비게 된다 | `templates/base.html:7,12` · `includes/head.html:16,17,19,23` · `blog/blog_page.html:6` · `locations/location_page.html:14` · `base/gallery_page.html:5` | F-NAV-003/006 · F-PAGE-011 · F-BLOG-005 · F-LOC-002 · 거의 전부 | 확인(위치) · 추측(제거 여부) |
| T-02 | `{% load wagtailfontawesome %}{% fontawesome_css %}` | P-04와 한 묶음. 패키지가 새 판에서 안 되면 모든 화면이 열리지 않는다 | `templates/includes/head.html:30-31` | 전부 | 확인(위치) |
| T-03 | `{% image … %}` 크기 변환 14곳 | Pillow · Willow 판이 바뀌면 변환 결과(파일 이름 `fill-200x200-c100` · 크기)가 달라질 수 있다. 이미지가 없는 페이지에서 `{% image None %}`의 동작도 미확인(S-12) | 체크리스트 F-PAGE-010 ★ · `templates/base/home_page.html:6` · `breads/bread_page.html:11` 외 | F-PAGE-010 ★ · 이미지 있는 모든 화면 | 확인(위치 · 지금 파일 이름) · 추측(새 동작) |
| T-04 | 문의 폼 필드를 직접 그림 | Django 5.0부터 폼 기본 출력이 바뀌었으나 이 템플릿은 필드를 하나씩 그려 영향이 작아 보인다 | `templates/base/form_page.html:29-45` | F-CONTACT-001~003 | 확인(위치) · 추측(영향) |
| T-05 | 템플릿 컨텍스트 이름(`page` · `self` · `posts` · `breads` 등)과 `{% pageurl %}` · `{% richtext %}` | 새 판에서 이름 · 동작 변경 여부 미확인 | `templates/blog/blog_index_page.html:28` · `tags/top_menu.html:9` · `includes/footer.html` | 전부 | 추측 |

## 4. 프런트(브라우저)

| # | 줄 | 위험 | 근거 | 위험 받는 기능 | 상태 |
|---|---|---|---|---|---|
| FE-01 | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond | 이 파일들은 **저장소 안**(`static/js`)에 있어 Wagtail을 올려도 사라지지 않는다 → 올리기를 막지는 않는다. 단 지원이 끝난 JS(보안)이고 ☰ 메뉴가 여기에 기댄다 | `templates/base.html:42-43` · `includes/head.html:46-47` · `static/js/` 4개 | F-NAV-004/005 ★ | 확인 |
| FE-02 | ☰ 단추 `data-toggle="collapse"` · `data-target="#main-navigation"` | bootstrap 3 방식. JS를 바꾸면 이 약속(속성 이름 · id)이 같이 바뀌어야 한다. 실제 열림 동작은 브라우저 필요 → 미확인(U-01) | `templates/includes/header.html:8,23` | F-NAV-004/005 ★ | 확인(마크업) · 미확인(동작) |
| FE-03 | FontAwesome 글꼴 아이콘(푸터 `fa-github` · 브레드크럼 `fa-home`) | 아이콘 CSS는 `wagtailfontawesome`가 공급(P-04). 그 패키지가 바뀌면 클래스 이름이 달라 아이콘이 안 나올 수 있다 | `templates/includes/footer.html` · `tags/breadcrumbs.html:11` | F-PAGE-006 · F-NAV-006 | 확인(위치) · 추측 |
| FE-04 | Google 지도 스크립트 + 키가 소스에 있음 | 올림과 무관한 기존 사항(보안). 외부 호출이라 테스트 제외 | `locations/location_page.html:109` · `settings/base.py:176` | F-LOC-002 | 확인 |

## 5. 데이터

| # | 줄 | 위험 | 근거 | 위험 받는 기능 | 상태 |
|---|---|---|---|---|---|
| DB-01 | StreamField 본문 7개 열의 저장 형식 | 새 Wagtail은 JSON 저장으로 옮겨야 하고, 중간 판을 거쳐야 하는지 미확인. 잘못하면 본문이 비거나 오류 | `base/models.py:124,174,306,350` 외(C-03) | 본문 있는 페이지(블로그 6 · 빵 11 · 매장 6 · 소개 · 홈 · 갤러리 · 문의) | 추측 |
| DB-02 | **옛 마이그레이션 파일이 `wagtail.core.blocks`를 import** (170곳) | `wagtail.core`가 없어지면 `migrate` 자체가 import 오류로 멈춘다. 이 파일들을 고치면(재작성 · 합치기) 마이그레이션 이력이 바뀌므로 데이터 보존을 증명해야 한다 | `base/migrations/0001_initial.py` · `0002_auto_20170329_0055.py` · `blog/migrations/0001,0003` · `breads/migrations/0001,0003` · `locations/migrations/0001,0003` (확인: `grep -c wagtail.core.blocks` 170) | 데이터 전부(F-DATA-005) | 확인(import) · 추측(제거 시점) |
| DB-03 | Wagtail 자체 마이그레이션의 2.16 → 8.1 이동 | 한 번에 가능한지, 중간 판을 거치라는 안내가 있는지 공식 「Upgrading」에서 확인 못 함 | — | 데이터 전부 | 추측 |
| DB-04 | 지금 DB(`bakerydemodb`, git 무시): 페이지 31 · 이미지 37 · 검색 색인 72 · 검색 기록 3 · 문의 제출 1 · Site 1(`127.0.0.1:8000`) | 이 값이 이관 후에도 같아야 한다(F-DATA-001~005). 복사본으로만 `migrate`를 시험해야 한다 | 확인: 원본 DB를 읽기 전용으로 센 값 | F-DATA-* | 확인 |
| DB-05 | 검색 색인 72건 | 새 검색 방식이 색인을 다시 만들어야 할 수 있다(`update_index`) | `base/management/commands/load_initial_data.py:42` | F-SEARCH-* | 추측 |
| DB-06 | 초기 데이터 파일 `bakerydemo.json` 안의 모델 목록(예: `wagtailcore.grouppagepermission` 6 · `wagtailsearch.query` 3 · `wagtailforms.formsubmission` 1) | 새 판에서 모델 필드가 달라지면 이 파일을 로드하지 못할 수 있다(S1) | 확인: 파일의 모델 개수 | 테스트 준비 · F-DATA-004 | 확인(목록) · 추측(호환) |

---

## 6. 기능별 위험 (체크리스트 50개)

「높음」은 이 분석에서 막는 줄 · 깨질 줄과 직접 닿는 것. 「중간」은 공통 틀을 거쳐 닿는 것. 「낮음」은 이 분석에서 닿는 줄이 없다.

| 위험 | 기능 | 닿는 줄 |
|---|---|---|
| 높음 (앱이 안 뜸 → 전부) | NAV-001~006 · PAGE-001~012 · BLOG-* · BREAD-* · LOC-* · SEARCH-* · CONTACT-* · API-* · DATA-* | P-01~P-05 · C-01~C-04 · C-09 · T-02 |
| 높음 (개별) | NAV-004 · NAV-005 | FE-01 · FE-02 |
| 높음 (개별) | PAGE-010 | P-05 · T-03 |
| 높음 (개별) | SEARCH-002 · SEARCH-003 · SEARCH-004 | C-07 · DB-05 |
| 높음 (개별) | API-001 ~ API-006 | C-15 |
| 높음 (개별) | DATA-001 ~ DATA-005 | DB-01 ~ DB-06 · C-14 |
| 중간 | BLOG-001 · 003 · 004 · BREAD-001 · 002 · LOC-001 · 002 | C-05 · C-06 |
| 중간 | NAV-003 · NAV-006 · PAGE-011 · BLOG-005 · LOC-002 | T-01 |
| 중간 | PAGE-004 · PAGE-009 · BLOG-005 · BREAD-003 · CONTACT-001 | C-03 · DB-01 |
| 중간 | PAGE-006 · NAV-006 | FE-03 |
| 낮음 | LOC-003 · LOC-004 | C-13 (판과 무관) |
| 낮음 | PAGE-007 · PAGE-008 · CONTACT-002 · CONTACT-003 | 공통 틀 외에 닿는 줄 없음 |

## 7. 올리지 않은(이 문서가 위험으로 안 본) 줄

| 줄 | 이유 |
|---|---|
| `.travis.yml` · `Dockerfile` · `Procfile` · `docker-compose.yml` · `app.json` · `vagrant/` | 배포 · 개발 환경 파일. 이번 이관의 테스트는 개발 설정으로 돈다. Python 판 표기는 사람이 따로 본다 |
| `bakerydemo/templates/search/search_box.html` · `tags/sidebar_menu.html` · `tags/table_of_contents_menu.html` | 어디에서도 쓰이지 않는 템플릿(`grep` 확인) |
| 편집 화면(`/admin/`) 관련 | 사람이 범위 밖으로 정함. 다만 C-04 · C-08은 앱 로딩에 걸려 있어 올렸다 |
| `static/css` · `static/fonts` · `static/img` | 서버 응답 테스트가 보지 못하는 정적 자원 |

## 8. 이 분석의 한계

1. 공식 「Upgrading Wagtail」 · 릴리스 노트 본문을 한 줄씩 읽지 못했다. 「제거」 · 「이름 변경」 표현은 **추측**이다.
2. Wagtail 8.1이 이미 릴리스되었는지(일부 문서 색인이 「IN DEVELOPMENT」)는 미확정이다.
3. 실행해 본 것은 지금 판(2.16)의 동작뿐이다. 새 판에서 실제로 돌려 보지 않았다.
