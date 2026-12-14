# 기능–코드–테스트 매핑 (FEATURE_MAP)

> **자동 생성 파일이다. 직접 고치지 않는다.** 원본은 `notes/feature_map.json`, 다시 쓰는 명령은 `python tests/featuremap.py render`, 설계는 `MAPPING_DESIGN.md`.

원본 갱신일: 2026-12-14

## 1. 현황

| 항목 | 값 |
|---|---|
| 기능(활성) | 50개 |
| 테스트(활성) | 41개 |
| 테스트가 있는 기능 | 48개 |
| 공용 파일(기능의 50% 이상이 실행) | 17개 → 바뀌면 전체 실행 |

## 2. 기능 → 코드 · 테스트

- **직접 코드**: 사람이 적은 파일(기능을 구현하는 곳). **간접 코드**: 직접 코드가 import · include · extends · load · 템플릿 이름 문자열로 기대는 파일을 자동으로 푼 것(공용 파일 제외).
- ★ = 이관에서 판이 바뀌면 깨지기 쉬운 기능.

### NAV — 메뉴 · 화면 이동

| 기능 | 이름 | ★ | 직접 코드 | 간접 코드(자동) | 테스트 |
|---|---|---|---|---|---|
| F-NAV-001 | 로고로 홈 이동 |  | `bakerydemo/templates/includes/header.html` | — | T-NAV-001-FUNC-001 |
| F-NAV-002 | 상단 메뉴 구성 · 이동 |  | `bakerydemo/base/templatetags/navigation_tags.py`<br>`bakerydemo/templates/includes/header.html`<br>`bakerydemo/templates/tags/top_menu.html`<br>`bakerydemo/templates/tags/top_menu_children.html` | — | T-NAV-002-FUNC-001 |
| F-NAV-003 | 현재 위치 메뉴 강조 |  | `bakerydemo/base/templatetags/navigation_tags.py`<br>`bakerydemo/templates/includes/header.html`<br>`bakerydemo/templates/tags/top_menu.html`<br>`bakerydemo/templates/tags/top_menu_children.html` | — | T-NAV-002-FUNC-001 |
| F-NAV-004 | ☰ 단추 구조 (서버가 내보내는 마크업) | ★ | `bakerydemo/static/js/bootstrap.min.js`<br>`bakerydemo/static/js/html5shiv.min.js`<br>`bakerydemo/static/js/jquery-1.12.4.min.js`<br>`bakerydemo/static/js/respond.min.js`<br>`bakerydemo/templates/base.html`<br>`bakerydemo/templates/includes/header.html` | — | T-NAV-004-FUNC-001 |
| F-NAV-005 | ☰ 단추 동작 (브라우저) | ★ | `bakerydemo/static/css/bootstrap.min.css`<br>`bakerydemo/static/css/main.css`<br>`bakerydemo/static/js/bootstrap.min.js`<br>`bakerydemo/static/js/html5shiv.min.js`<br>`bakerydemo/static/js/jquery-1.12.4.min.js`<br>`bakerydemo/static/js/respond.min.js`<br>`bakerydemo/templates/base.html`<br>`bakerydemo/templates/includes/header.html` | — | (예정 `tests/test_nav.py`) |
| F-NAV-006 | 브레드크럼(현재 위치 경로) |  | `bakerydemo/base/templatetags/navigation_tags.py`<br>`bakerydemo/static/wagtailfontawesome/css/fontawesome.css`<br>`bakerydemo/static/wagtailfontawesome/fonts/FontAwesome.otf`<br>`bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.eot`<br>`bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.svg`<br>`bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.ttf`<br>`bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.woff`<br>`bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.woff2`<br>`bakerydemo/templates/tags/breadcrumbs.html` | — | T-NAV-002-FUNC-001<br>T-NAV-006-FUNC-001 |

### PAGE — 사이트 공통 화면

| 기능 | 이름 | ★ | 직접 코드 | 간접 코드(자동) | 테스트 |
|---|---|---|---|---|---|
| F-PAGE-001 | 홈 히어로 |  | `bakerydemo/base/models.py`<br>`bakerydemo/templates/base/home_page.html` | — | T-PAGE-001-FUNC-001 |
| F-PAGE-002 | 홈 소개(promo) 영역 |  | `bakerydemo/base/models.py`<br>`bakerydemo/templates/base/home_page.html` | — | T-PAGE-001-FUNC-001 |
| F-PAGE-003 | 홈 추천 섹션 3개 |  | `bakerydemo/base/models.py`<br>`bakerydemo/blog/models.py`<br>`bakerydemo/breads/models.py`<br>`bakerydemo/locations/models.py`<br>`bakerydemo/templates/base/home_page.html` | `bakerydemo/locations/choices.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html` | T-PAGE-001-FUNC-001 |
| F-PAGE-004 | 소개(About) 페이지 |  | `bakerydemo/base/models.py`<br>`bakerydemo/templates/base/include/header.html`<br>`bakerydemo/templates/base/standard_page.html` | — | T-PAGE-004-FUNC-001 |
| F-PAGE-005 | 갤러리 |  | `bakerydemo/base/models.py`<br>`bakerydemo/base/templatetags/gallery_tags.py`<br>`bakerydemo/templates/base/gallery_page.html`<br>`bakerydemo/templates/base/include/header-hero.html`<br>`bakerydemo/templates/tags/gallery.html` | — | T-PAGE-005-FUNC-001 |
| F-PAGE-006 | 푸터 |  | `bakerydemo/base/models.py`<br>`bakerydemo/base/templatetags/navigation_tags.py`<br>`bakerydemo/static/wagtailfontawesome/css/fontawesome.css`<br>`bakerydemo/static/wagtailfontawesome/fonts/FontAwesome.otf`<br>`bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.eot`<br>`bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.svg`<br>`bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.ttf`<br>`bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.woff`<br>`bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.woff2`<br>`bakerydemo/templates/base/include/footer_text.html`<br>`bakerydemo/templates/includes/footer.html` | — | T-PAGE-006-FUNC-001 |
| F-PAGE-007 | 사이트맵 | ★ | `bakerydemo/urls.py` | — | T-PAGE-007-FUNC-001 |
| F-PAGE-008 | 404 화면 |  | `bakerydemo/templates/404.html`<br>`bakerydemo/templates/500.html` | — | T-PAGE-008-FUNC-001 |
| F-PAGE-009 | 본문 블록(StreamField) 표시 |  | `bakerydemo/base/blocks.py`<br>`bakerydemo/base/models.py`<br>`bakerydemo/templates/blocks/blockquote.html`<br>`bakerydemo/templates/blocks/embed_block.html`<br>`bakerydemo/templates/blocks/heading_block.html`<br>`bakerydemo/templates/blocks/image_block.html`<br>`bakerydemo/templates/blocks/paragraph_block.html` | — | T-BLOG-005-FUNC-001<br>T-PAGE-004-FUNC-001 |
| F-PAGE-010 | 이미지 크기 변환 | ★ | `bakerydemo/templates/base/gallery_page.html`<br>`bakerydemo/templates/base/home_page.html`<br>`bakerydemo/templates/base/include/header-hero.html`<br>`bakerydemo/templates/base/include/header.html`<br>`bakerydemo/templates/blocks/image_block.html`<br>`bakerydemo/templates/blog/blog_index_page.html`<br>`bakerydemo/templates/blog/blog_page.html`<br>`bakerydemo/templates/breads/bread_page.html`<br>`bakerydemo/templates/breads/breads_index_page.html`<br>`bakerydemo/templates/locations/location_page.html`<br>`bakerydemo/templates/locations/locations_index_page.html`<br>`bakerydemo/templates/tags/gallery.html` | `bakerydemo/base/templatetags/gallery_tags.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/includes/pagination.html` | T-PAGE-005-FUNC-001<br>T-PAGE-010-FUNC-001 |
| F-PAGE-011 | 페이지 제목 · 메타 |  | `bakerydemo/templates/includes/head.html` | — | T-PAGE-004-FUNC-001 |
| F-PAGE-012 | 비공개 페이지 숨김 (연계 1) |  | `bakerydemo/api.py`<br>`bakerydemo/base/templatetags/navigation_tags.py`<br>`bakerydemo/blog/models.py`<br>`bakerydemo/breads/models.py`<br>`bakerydemo/locations/models.py`<br>`bakerydemo/search/views.py` | `bakerydemo/locations/choices.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html`<br>`bakerydemo/templates/search/search_results.html` | T-PAGE-012-STATE-001 |

### BLOG — 블로그

| 기능 | 이름 | ★ | 직접 코드 | 간접 코드(자동) | 테스트 |
|---|---|---|---|---|---|
| F-BLOG-001 | 글 목록 |  | `bakerydemo/blog/models.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html` | — | T-BLOG-001-FUNC-001 |
| F-BLOG-002 | 태그 모음 |  | `bakerydemo/blog/models.py`<br>`bakerydemo/templates/blog/blog_index_page.html` | `bakerydemo/templates/base/include/header-index.html` | T-BLOG-001-FUNC-001<br>T-BLOG-002-FUNC-001 |
| F-BLOG-003 | 태그별 글 |  | `bakerydemo/blog/models.py`<br>`bakerydemo/templates/blog/blog_index_page.html` | `bakerydemo/templates/base/include/header-index.html` | T-BLOG-003-FUNC-001 |
| F-BLOG-004 | 없는 태그 · 잘못된 태그 주소 |  | `bakerydemo/blog/models.py`<br>`bakerydemo/templates/includes/messages.html` | `bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html` | T-BLOG-004-MISSING-001 |
| F-BLOG-005 | 글 상세 |  | `bakerydemo/blog/models.py`<br>`bakerydemo/templates/base/include/header-hero.html`<br>`bakerydemo/templates/blog/blog_page.html` | `bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html` | T-BLOG-005-FUNC-001<br>T-DATA-004-FUNC-001 |

### BREAD — 빵

| 기능 | 이름 | ★ | 직접 코드 | 간접 코드(자동) | 테스트 |
|---|---|---|---|---|---|
| F-BREAD-001 | 빵 목록 |  | `bakerydemo/breads/models.py`<br>`bakerydemo/templates/breads/breads_index_page.html` | `bakerydemo/templates/includes/pagination.html` | T-BREAD-001-FUNC-001 |
| F-BREAD-002 | 목록 페이지 나눔 |  | `bakerydemo/breads/models.py`<br>`bakerydemo/templates/breads/breads_index_page.html`<br>`bakerydemo/templates/includes/pagination.html` | — | T-BREAD-002-EDGE-001 |
| F-BREAD-003 | 빵 상세 |  | `bakerydemo/breads/models.py`<br>`bakerydemo/templates/breads/bread_page.html` | — | T-BREAD-003-FUNC-001<br>T-DATA-004-FUNC-001 |

### LOC — 매장

| 기능 | 이름 | ★ | 직접 코드 | 간접 코드(자동) | 테스트 |
|---|---|---|---|---|---|
| F-LOC-001 | 매장 목록 |  | `bakerydemo/locations/models.py`<br>`bakerydemo/templates/locations/locations_index_page.html` | `bakerydemo/locations/choices.py` | T-LOC-001-FUNC-001<br>T-LOC-004-STATE-002 |
| F-LOC-002 | 매장 상세 |  | `bakerydemo/locations/models.py`<br>`bakerydemo/templates/locations/location_page.html` | `bakerydemo/locations/choices.py` | T-LOC-002-FUNC-001 |
| F-LOC-003 | 영업시간 표 |  | `bakerydemo/locations/choices.py`<br>`bakerydemo/locations/models.py`<br>`bakerydemo/templates/locations/location_page.html` | — | T-DATA-004-FUNC-001<br>T-LOC-002-FUNC-001 |
| F-LOC-004 | 영업 상태 문구 | ★ | `bakerydemo/locations/choices.py`<br>`bakerydemo/locations/models.py`<br>`bakerydemo/templates/locations/location_page.html` | — | T-LOC-004-STATE-001<br>T-LOC-004-STATE-002 |

### SEARCH — 검색

| 기능 | 이름 | ★ | 직접 코드 | 간접 코드(자동) | 테스트 |
|---|---|---|---|---|---|
| F-SEARCH-001 | 검색 입력 |  | `bakerydemo/search/views.py`<br>`bakerydemo/templates/includes/header.html` | `bakerydemo/blog/models.py`<br>`bakerydemo/breads/models.py`<br>`bakerydemo/locations/choices.py`<br>`bakerydemo/locations/models.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-001-FUNC-001 |
| F-SEARCH-002 | 결과 종류 · 표시 | ★ | `bakerydemo/blog/models.py`<br>`bakerydemo/breads/models.py`<br>`bakerydemo/locations/models.py`<br>`bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | `bakerydemo/locations/choices.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html` | T-PAGE-012-STATE-001<br>T-SEARCH-002-FUNC-001 |
| F-SEARCH-003 | 일치 규칙 | ★ | `bakerydemo/blog/models.py`<br>`bakerydemo/breads/models.py`<br>`bakerydemo/locations/models.py`<br>`bakerydemo/search/views.py` | `bakerydemo/locations/choices.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-002-FUNC-001<br>T-SEARCH-003-EDGE-001 |
| F-SEARCH-004 | 결과 없음 · 빈 검색 |  | `bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | `bakerydemo/blog/models.py`<br>`bakerydemo/breads/models.py`<br>`bakerydemo/locations/choices.py`<br>`bakerydemo/locations/models.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html` | T-SEARCH-004-MISSING-001 |
| F-SEARCH-005 | 결과 페이지 나눔 |  | `bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | `bakerydemo/blog/models.py`<br>`bakerydemo/breads/models.py`<br>`bakerydemo/locations/choices.py`<br>`bakerydemo/locations/models.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html` | T-SEARCH-005-EDGE-001 |
| F-SEARCH-006 | 검색 기록 |  | `bakerydemo/search/views.py` | `bakerydemo/blog/models.py`<br>`bakerydemo/breads/models.py`<br>`bakerydemo/locations/choices.py`<br>`bakerydemo/locations/models.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-006-STATE-001 |

### CONTACT — 문의

| 기능 | 이름 | ★ | 직접 코드 | 간접 코드(자동) | 테스트 |
|---|---|---|---|---|---|
| F-CONTACT-001 | 문의 화면 |  | `bakerydemo/base/models.py`<br>`bakerydemo/templates/base/form_page.html`<br>`bakerydemo/templates/base/include/header-hero.html` | — | T-CONTACT-001-FUNC-001 |
| F-CONTACT-002 | 문의 보내기 · 감사 화면 |  | `bakerydemo/base/models.py`<br>`bakerydemo/templates/base/form_page.html`<br>`bakerydemo/templates/base/form_page_landing.html` | `bakerydemo/templates/base/include/header-hero.html` | T-CONTACT-002-FUNC-001 |
| F-CONTACT-003 | 잘못된 제출 |  | `bakerydemo/base/models.py`<br>`bakerydemo/templates/base/form_page.html` | `bakerydemo/templates/base/include/header-hero.html` | T-CONTACT-003-INVALID-001 |

### API — 외부 연동 API

| 기능 | 이름 | ★ | 직접 코드 | 간접 코드(자동) | 테스트 |
|---|---|---|---|---|---|
| F-API-001 | 페이지 목록 | ★ | `bakerydemo/api.py` | — | T-API-001-FUNC-001<br>T-PAGE-012-STATE-001 |
| F-API-002 | 목록 질의 (필터 · 정렬 · 쪽수 · 검색) | ★ | `bakerydemo/api.py` | — | T-API-002-FUNC-001 |
| F-API-003 | 페이지 상세 | ★ | `bakerydemo/api.py` | — | T-API-003-FUNC-001 |
| F-API-004 | 오류 응답 | ★ | `bakerydemo/api.py`<br>`bakerydemo/base/models.py`<br>`bakerydemo/blog/models.py`<br>`bakerydemo/breads/models.py`<br>`bakerydemo/locations/models.py` | `bakerydemo/locations/choices.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html` | T-API-004-INVALID-001 |
| F-API-005 | 이미지 API | ★ | `bakerydemo/api.py` | — | T-API-005-FUNC-001 |
| F-API-006 | 문서 API |  | `bakerydemo/api.py` | — | T-API-006-FUNC-001 |

### DATA — 데이터

| 기능 | 이름 | ★ | 직접 코드 | 간접 코드(자동) | 테스트 |
|---|---|---|---|---|---|
| F-DATA-001 | 페이지 수 | ★ | `bakerydemo/base/fixtures/bakerydemo.json`<br>`bakerydemo/base/management/commands/load_initial_data.py` | — | T-DATA-001-FUNC-001 |
| F-DATA-002 | 이미지 수 | ★ | `bakerydemo/base/fixtures/bakerydemo.json`<br>`bakerydemo/base/fixtures/media/original_images/Akranes.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Anadama_bread_1.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Appam_served_with_Coconut_Milk_in_Tamil_Nadu.JPG`<br>`bakerydemo/base/fixtures/media/original_images/Arepa_asada.JPG`<br>`bakerydemo/base/fixtures/media/original_images/Bagel.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Baguette_de_pain_WikiCheese_Lausanne.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Bammies.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Bazin.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Bean-jam-bunanpankatori-cityjapan.JPG`<br>`bakerydemo/base/fixtures/media/original_images/Bedouins_making_bread.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Belgische_waffeln.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Bhakri_1.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Bolani_Afghan_bread_01.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Breads_1.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Capture_decran_2017-03-23_a_15.16.46.png`<br>`bakerydemo/base/fixtures/media/original_images/Hofn.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Olandshvedebrod_6082070226.jpg`<br>`bakerydemo/base/fixtures/media/original_images/Sourdough_rye_with_walnuts.jpg`<br>`bakerydemo/base/fixtures/media/original_images/aevar-gudmundsson-selfoss.jpg`<br>`bakerydemo/base/fixtures/media/original_images/bakingsoda.jpg`<br>`bakerydemo/base/fixtures/media/original_images/bostoncream.jpg`<br>`bakerydemo/base/fixtures/media/original_images/bread5.jpg`<br>`bakerydemo/base/fixtures/media/original_images/bread6.jpg`<br>`bakerydemo/base/fixtures/media/original_images/breads1.jpg`<br>`bakerydemo/base/fixtures/media/original_images/breads2.jpg`<br>`bakerydemo/base/fixtures/media/original_images/breads3.jpg`<br>`bakerydemo/base/fixtures/media/original_images/breads4.jpg`<br>`bakerydemo/base/fixtures/media/original_images/hof-cornell-university-filter.jpg`<br>`bakerydemo/base/fixtures/media/original_images/lightnin_hopkins.jpg`<br>`bakerydemo/base/fixtures/media/original_images/muddy_waters.jpg`<br>`bakerydemo/base/fixtures/media/original_images/muddy_waters_hUPkmSW.jpg`<br>`bakerydemo/base/fixtures/media/original_images/olivia_ava.jpeg`<br>`bakerydemo/base/fixtures/media/original_images/reykjavik-sverrir-thorolfsson.jpg`<br>`bakerydemo/base/fixtures/media/original_images/roberta_johnson.jpeg`<br>`bakerydemo/base/fixtures/media/original_images/sliced.jpg`<br>`bakerydemo/base/fixtures/media/original_images/soda_bread.jpg`<br>`bakerydemo/base/fixtures/media/original_images/sprint_crew.jpg`<br>`bakerydemo/base/fixtures/media/original_images/vik.jpg`<br>`bakerydemo/base/fixtures/media/original_images/yeast.jpg`<br>`bakerydemo/base/management/commands/load_initial_data.py` | — | T-DATA-001-FUNC-001 |
| F-DATA-003 | 참조 데이터 | ★ | `bakerydemo/base/fixtures/bakerydemo.json`<br>`bakerydemo/base/management/commands/load_initial_data.py` | — | T-BREAD-003-FUNC-001<br>T-DATA-001-FUNC-001 |
| F-DATA-004 | 페이지 내용 일치 | ★ | `bakerydemo/base/fixtures/bakerydemo.json`<br>`bakerydemo/base/management/commands/load_initial_data.py`<br>`bakerydemo/base/models.py`<br>`bakerydemo/blog/models.py`<br>`bakerydemo/breads/models.py`<br>`bakerydemo/locations/models.py` | `bakerydemo/locations/choices.py`<br>`bakerydemo/templates/base/include/header-index.html`<br>`bakerydemo/templates/blog/blog_index_page.html` | T-DATA-004-FUNC-001 |
| F-DATA-005 | 마이그레이션 후 데이터 보존 | ★ | `bakerydemo/base/fixtures/bakerydemo.json`<br>`bakerydemo/base/migrations/0001_initial.py`<br>`bakerydemo/base/migrations/0002_auto_20170329_0055.py`<br>`bakerydemo/base/migrations/0003_auto_20170823_1127.py`<br>`bakerydemo/base/migrations/0004_auto_20180522_1856.py`<br>`bakerydemo/base/migrations/0005_formfield_clean_name.py`<br>`bakerydemo/base/migrations/0006_char_field_remove_null.py`<br>`bakerydemo/base/migrations/0007_alter_formfield_choices_and_more.py`<br>`bakerydemo/base/migrations/__init__.py`<br>`bakerydemo/blog/migrations/0001_initial.py`<br>`bakerydemo/blog/migrations/0002_remove_blogindexpage_body.py`<br>`bakerydemo/blog/migrations/0003_auto_20170329_0055.py`<br>`bakerydemo/blog/migrations/0004_alter_blogpage_body_alter_blogpagetag_tag.py`<br>`bakerydemo/blog/migrations/__init__.py`<br>`bakerydemo/breads/migrations/0001_initial.py`<br>`bakerydemo/breads/migrations/0002_remove_breadsindexpage_body.py`<br>`bakerydemo/breads/migrations/0003_auto_20170329_0055.py`<br>`bakerydemo/breads/migrations/0004_alter_breadpage_body.py`<br>`bakerydemo/breads/migrations/__init__.py`<br>`bakerydemo/locations/migrations/0001_initial.py`<br>`bakerydemo/locations/migrations/0002_remove_locationsindexpage_body.py`<br>`bakerydemo/locations/migrations/0003_auto_20170329_0055.py`<br>`bakerydemo/locations/migrations/0004_auto_20190912_1149.py`<br>`bakerydemo/locations/migrations/0005_alter_locationpage_body.py`<br>`bakerydemo/locations/migrations/__init__.py` | — | (예정 `tests/test_data.py`) |

## 3. 코드 → 기능 (역색인)

공용 파일은 여기에 적지 않는다(4절). 간접으로 닿는 기능까지 포함한다.

| 코드 | 기능 |
|---|---|
| `bakerydemo/api.py` | F-API-001, F-API-002, F-API-003, F-API-004, F-API-005, F-API-006, F-PAGE-012 |
| `bakerydemo/base/fixtures/bakerydemo.json` | F-DATA-001, F-DATA-002, F-DATA-003, F-DATA-004, F-DATA-005 |
| `bakerydemo/base/fixtures/media/original_images/Akranes.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Anadama_bread_1.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Appam_served_with_Coconut_Milk_in_Tamil_Nadu.JPG` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Arepa_asada.JPG` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Bagel.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Baguette_de_pain_WikiCheese_Lausanne.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Bammies.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Bazin.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Bean-jam-bunanpankatori-cityjapan.JPG` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Bedouins_making_bread.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Belgische_waffeln.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Bhakri_1.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Bolani_Afghan_bread_01.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Breads_1.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Capture_decran_2017-03-23_a_15.16.46.png` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Hofn.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Olandshvedebrod_6082070226.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/Sourdough_rye_with_walnuts.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/aevar-gudmundsson-selfoss.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/bakingsoda.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/bostoncream.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/bread5.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/bread6.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/breads1.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/breads2.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/breads3.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/breads4.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/hof-cornell-university-filter.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/lightnin_hopkins.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/muddy_waters.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/muddy_waters_hUPkmSW.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/olivia_ava.jpeg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/reykjavik-sverrir-thorolfsson.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/roberta_johnson.jpeg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/sliced.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/soda_bread.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/sprint_crew.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/vik.jpg` | F-DATA-002 |
| `bakerydemo/base/fixtures/media/original_images/yeast.jpg` | F-DATA-002 |
| `bakerydemo/base/management/commands/load_initial_data.py` | F-DATA-001, F-DATA-002, F-DATA-003, F-DATA-004 |
| `bakerydemo/base/migrations/0001_initial.py` | F-DATA-005 |
| `bakerydemo/base/migrations/0002_auto_20170329_0055.py` | F-DATA-005 |
| `bakerydemo/base/migrations/0003_auto_20170823_1127.py` | F-DATA-005 |
| `bakerydemo/base/migrations/0004_auto_20180522_1856.py` | F-DATA-005 |
| `bakerydemo/base/migrations/0005_formfield_clean_name.py` | F-DATA-005 |
| `bakerydemo/base/migrations/0006_char_field_remove_null.py` | F-DATA-005 |
| `bakerydemo/base/migrations/0007_alter_formfield_choices_and_more.py` | F-DATA-005 |
| `bakerydemo/base/migrations/__init__.py` | F-DATA-005 |
| `bakerydemo/base/templatetags/gallery_tags.py` | F-PAGE-005, F-PAGE-010 |
| `bakerydemo/blog/migrations/0001_initial.py` | F-DATA-005 |
| `bakerydemo/blog/migrations/0002_remove_blogindexpage_body.py` | F-DATA-005 |
| `bakerydemo/blog/migrations/0003_auto_20170329_0055.py` | F-DATA-005 |
| `bakerydemo/blog/migrations/0004_alter_blogpage_body_alter_blogpagetag_tag.py` | F-DATA-005 |
| `bakerydemo/blog/migrations/__init__.py` | F-DATA-005 |
| `bakerydemo/blog/models.py` | F-API-004, F-BLOG-001, F-BLOG-002, F-BLOG-003, F-BLOG-004, F-BLOG-005, F-DATA-004, F-PAGE-003, F-PAGE-012, F-SEARCH-001, F-SEARCH-002, F-SEARCH-003, F-SEARCH-004, F-SEARCH-005, F-SEARCH-006 |
| `bakerydemo/breads/migrations/0001_initial.py` | F-DATA-005 |
| `bakerydemo/breads/migrations/0002_remove_breadsindexpage_body.py` | F-DATA-005 |
| `bakerydemo/breads/migrations/0003_auto_20170329_0055.py` | F-DATA-005 |
| `bakerydemo/breads/migrations/0004_alter_breadpage_body.py` | F-DATA-005 |
| `bakerydemo/breads/migrations/__init__.py` | F-DATA-005 |
| `bakerydemo/breads/models.py` | F-API-004, F-BREAD-001, F-BREAD-002, F-BREAD-003, F-DATA-004, F-PAGE-003, F-PAGE-012, F-SEARCH-001, F-SEARCH-002, F-SEARCH-003, F-SEARCH-004, F-SEARCH-005, F-SEARCH-006 |
| `bakerydemo/locations/choices.py` | F-API-004, F-DATA-004, F-LOC-001, F-LOC-002, F-LOC-003, F-LOC-004, F-PAGE-003, F-PAGE-012, F-SEARCH-001, F-SEARCH-002, F-SEARCH-003, F-SEARCH-004, F-SEARCH-005, F-SEARCH-006 |
| `bakerydemo/locations/migrations/0001_initial.py` | F-DATA-005 |
| `bakerydemo/locations/migrations/0002_remove_locationsindexpage_body.py` | F-DATA-005 |
| `bakerydemo/locations/migrations/0003_auto_20170329_0055.py` | F-DATA-005 |
| `bakerydemo/locations/migrations/0004_auto_20190912_1149.py` | F-DATA-005 |
| `bakerydemo/locations/migrations/0005_alter_locationpage_body.py` | F-DATA-005 |
| `bakerydemo/locations/migrations/__init__.py` | F-DATA-005 |
| `bakerydemo/locations/models.py` | F-API-004, F-DATA-004, F-LOC-001, F-LOC-002, F-LOC-003, F-LOC-004, F-PAGE-003, F-PAGE-012, F-SEARCH-001, F-SEARCH-002, F-SEARCH-003, F-SEARCH-004, F-SEARCH-005, F-SEARCH-006 |
| `bakerydemo/search/views.py` | F-PAGE-012, F-SEARCH-001, F-SEARCH-002, F-SEARCH-003, F-SEARCH-004, F-SEARCH-005, F-SEARCH-006 |
| `bakerydemo/static/css/bootstrap.min.css` | F-NAV-005 |
| `bakerydemo/static/css/main.css` | F-NAV-005 |
| `bakerydemo/static/js/bootstrap.min.js` | F-NAV-004, F-NAV-005 |
| `bakerydemo/static/js/html5shiv.min.js` | F-NAV-004, F-NAV-005 |
| `bakerydemo/static/js/jquery-1.12.4.min.js` | F-NAV-004, F-NAV-005 |
| `bakerydemo/static/js/respond.min.js` | F-NAV-004, F-NAV-005 |
| `bakerydemo/static/wagtailfontawesome/css/fontawesome.css` | F-NAV-006, F-PAGE-006 |
| `bakerydemo/static/wagtailfontawesome/fonts/FontAwesome.otf` | F-NAV-006, F-PAGE-006 |
| `bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.eot` | F-NAV-006, F-PAGE-006 |
| `bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.svg` | F-NAV-006, F-PAGE-006 |
| `bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.ttf` | F-NAV-006, F-PAGE-006 |
| `bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.woff` | F-NAV-006, F-PAGE-006 |
| `bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.woff2` | F-NAV-006, F-PAGE-006 |
| `bakerydemo/templates/404.html` | F-PAGE-008 |
| `bakerydemo/templates/500.html` | F-PAGE-008 |
| `bakerydemo/templates/base/form_page.html` | F-CONTACT-001, F-CONTACT-002, F-CONTACT-003 |
| `bakerydemo/templates/base/form_page_landing.html` | F-CONTACT-002 |
| `bakerydemo/templates/base/gallery_page.html` | F-PAGE-005, F-PAGE-010 |
| `bakerydemo/templates/base/home_page.html` | F-PAGE-001, F-PAGE-002, F-PAGE-003, F-PAGE-010 |
| `bakerydemo/templates/base/include/header-hero.html` | F-BLOG-005, F-CONTACT-001, F-CONTACT-002, F-CONTACT-003, F-PAGE-005, F-PAGE-010 |
| `bakerydemo/templates/base/include/header-index.html` | F-API-004, F-BLOG-001, F-BLOG-002, F-BLOG-003, F-BLOG-004, F-BLOG-005, F-DATA-004, F-PAGE-003, F-PAGE-010, F-PAGE-012, F-SEARCH-001, F-SEARCH-002, F-SEARCH-003, F-SEARCH-004, F-SEARCH-005, F-SEARCH-006 |
| `bakerydemo/templates/base/include/header.html` | F-PAGE-004, F-PAGE-010 |
| `bakerydemo/templates/base/standard_page.html` | F-PAGE-004 |
| `bakerydemo/templates/blog/blog_index_page.html` | F-API-004, F-BLOG-001, F-BLOG-002, F-BLOG-003, F-BLOG-004, F-BLOG-005, F-DATA-004, F-PAGE-003, F-PAGE-010, F-PAGE-012, F-SEARCH-001, F-SEARCH-002, F-SEARCH-003, F-SEARCH-004, F-SEARCH-005, F-SEARCH-006 |
| `bakerydemo/templates/blog/blog_page.html` | F-BLOG-005, F-PAGE-010 |
| `bakerydemo/templates/breads/bread_page.html` | F-BREAD-003, F-PAGE-010 |
| `bakerydemo/templates/breads/breads_index_page.html` | F-BREAD-001, F-BREAD-002, F-PAGE-010 |
| `bakerydemo/templates/includes/pagination.html` | F-BREAD-001, F-BREAD-002, F-PAGE-010 |
| `bakerydemo/templates/locations/location_page.html` | F-LOC-002, F-LOC-003, F-LOC-004, F-PAGE-010 |
| `bakerydemo/templates/locations/locations_index_page.html` | F-LOC-001, F-PAGE-010 |
| `bakerydemo/templates/search/search_results.html` | F-PAGE-012, F-SEARCH-001, F-SEARCH-002, F-SEARCH-003, F-SEARCH-004, F-SEARCH-005, F-SEARCH-006 |
| `bakerydemo/templates/tags/gallery.html` | F-PAGE-005, F-PAGE-010 |
| `bakerydemo/urls.py` | F-PAGE-007 |

## 4. 전체 실행 · 영향 없음 규칙

### 4-1. 공용 파일 (바뀌면 전체 실행)

| 파일 | 실행하는 기능 수 |
|---|---|
| `bakerydemo/base/blocks.py` | 39 |
| `bakerydemo/base/models.py` | 39 |
| `bakerydemo/base/templatetags/navigation_tags.py` | 38 |
| `bakerydemo/templates/base.html` | 33 |
| `bakerydemo/templates/base/include/footer_text.html` | 38 |
| `bakerydemo/templates/blocks/blockquote.html` | 39 |
| `bakerydemo/templates/blocks/embed_block.html` | 40 |
| `bakerydemo/templates/blocks/heading_block.html` | 39 |
| `bakerydemo/templates/blocks/image_block.html` | 39 |
| `bakerydemo/templates/blocks/paragraph_block.html` | 40 |
| `bakerydemo/templates/includes/footer.html` | 34 |
| `bakerydemo/templates/includes/head.html` | 34 |
| `bakerydemo/templates/includes/header.html` | 36 |
| `bakerydemo/templates/includes/messages.html` | 33 |
| `bakerydemo/templates/tags/breadcrumbs.html` | 38 |
| `bakerydemo/templates/tags/top_menu.html` | 38 |
| `bakerydemo/templates/tags/top_menu_children.html` | 38 |

### 4-2. 규칙 (위에서 아래로 처음 맞는 것)

| 패턴 | 동작 | 이유 |
|---|---|---|
| `notes/feature_map.json` | 영향 없음 | 매핑 원본. 바뀌면 `featuremap.py check`로 확인한다 |
| `notes/*` | 영향 없음 | 메모 · 보고서 (실행 코드 아님) |
| `.claude/*` | 영향 없음 | 스킬 · 권한 설정 |
| `*.md` | 영향 없음 | 문서 |
| `LICENSE` | 영향 없음 | 문서 |
| `tests/featuremap.py` | 영향 없음 | 매핑 도구. `featuremap.py check`로 확인한다 |
| `tests/check_ids.py` | 영향 없음 | 하네스. 자체 점검으로 확인한다 |
| `tests/check_standard.py` | 영향 없음 | 하네스. 자체 점검으로 확인한다 |
| `tests/cases/*` | 전체 실행 | 사례(입력 · 기대 키)가 바뀌면 모든 테스트가 영향받는다 |
| `tests/capture.py` | 영향 없음 | 원본에서 기대값을 뽑는 도구(일반 테스트에서 돌지 않음) |
| `tests/expected/*` | 전체 실행 | 기대값 파일이 바뀌면 안 된다. 바뀌면 전체 실행하고 사람에게 알린다 |
| `tests/support/*` | 전체 실행 | 테스트 공통 부품(Fixture · Factory · 검증기)이 바뀌면 모든 테스트가 영향받는다 |
| `tests/__init__.py` | 전체 실행 | 테스트 묶음 진입점 |
| `bakerydemo/settings/*` | 전체 실행 | 설정은 모든 화면에 영향 |
| `bakerydemo/urls.py` | 전체 실행 | 주소 설정은 모든 화면에 영향 |
| `bakerydemo/wsgi.py` | 전체 실행 | 서버 진입점 |
| `manage.py` | 전체 실행 | 실행 진입점 |
| `requirements.txt` | 전체 실행 | 의존성 판이 바뀌면 전체 영향 |
| `requirements/*` | 전체 실행 | 의존성 판이 바뀌면 전체 영향 |
| `runtime.txt` | 전체 실행 | Python 판 |
| `setup.cfg` | 전체 실행 | 도구 설정 |
| `bakerydemo/*/migrations/*` | 전체 실행 | DB 구조는 모든 기능이 기댄다 |
| `bakerydemo/base/fixtures/*` | 전체 실행 | 초기 데이터(S1)가 모든 읽기 테스트의 기준 |
| `bakerydemo/base/management/*` | 전체 실행 | 초기 데이터 적재 명령(S1) |
| `bakerydemo/media/.gitignore` | 영향 없음 | 미디어 폴더 무시 설정 |
| `bakerydemo/static/css/*` | 영향 없음 | 서버 응답 테스트가 보지 못하는 정적 자원(화면 비교는 사람 · 브라우저). 단 main.css · bootstrap.min.css는 NAV-005가 직접 코드로 가진다 |
| `bakerydemo/static/fonts/*` | 영향 없음 | 글꼴 파일(서버 응답 테스트가 보지 못함) |
| `bakerydemo/static/img/*` | 영향 없음 | 아이콘 · 파비콘(서버 응답 테스트가 보지 못함) |
| `bakerydemo/wagtail_hooks.py` | 전체 실행 | 편집 화면 설정. 어느 기능에도 묶이지 않으므로 안전하게 전체 |
| `bakerydemo/base/wagtail_hooks.py` | 전체 실행 | 편집 화면 설정(범위 밖)이지만 앱 로딩에 관여하므로 안전하게 전체 |
| `bakerydemo/__init__.py` | 전체 실행 | 패키지 초기화 |
| `bakerydemo/*/__init__.py` | 전체 실행 | 패키지 초기화 |
| `bakerydemo/base/templatetags/__init__.py` | 전체 실행 | 패키지 초기화 |
| `bakerydemo/templates/search/search_box.html` | 영향 없음 | 어디에서도 쓰이지 않는 템플릿(검색에서 `grep`으로 확인). 쓰기 시작하면 기능에 묶는다 |
| `bakerydemo/templates/tags/sidebar_menu.html` | 영향 없음 | 어디에서도 쓰이지 않는 템플릿 |
| `bakerydemo/templates/tags/table_of_contents_menu.html` | 영향 없음 | 어디에서도 쓰이지 않는 템플릿 |
| `Dockerfile` | 영향 없음 | 배포 환경 파일(테스트는 개발 설정으로 돈다). 이관 때 Python 판은 사람이 따로 확인 |
| `Procfile` | 영향 없음 | 배포 환경 파일 |
| `docker-compose.yml` | 영향 없음 | 배포 환경 파일 |
| `docker-entrypoint.sh` | 영향 없음 | 배포 환경 파일 |
| `Vagrantfile` | 영향 없음 | 개발 환경 파일 |
| `vagrant/*` | 영향 없음 | 개발 환경 파일 |
| `app.json` | 영향 없음 | 배포 환경 파일 |
| `stellar.yaml` | 영향 없음 | 개발 도구 설정 |
| `.travis.yml` | 영향 없음 | CI 설정(이 작업에서는 쓰지 않음) |
| `.gitpod.yml` | 영향 없음 | 개발 환경 파일 |
| `.gitpod.dockerfile` | 영향 없음 | 개발 환경 파일 |
| `.dockerignore` | 영향 없음 | 배포 환경 파일 |
| `.gitattributes` | 영향 없음 | git 설정 |
| `.gitignore` | 영향 없음 | git 설정 |

## 5. 규칙으로 분류되지 않은 파일

없음 (모든 추적 파일이 기능 또는 규칙에 속한다)
