# 문제 기록 (초안)

`notes/gap.md`의 분석을 문제로 묶은 **초안**이다. 무엇을 올릴지는 사람이 고른다. 이 문서는 코드를 고치지 않는다.
기준: `notes/request.md` · `notes/gap.md` · 지킬 기능은 `FEATURE_CHECKLIST.md`(`notes/keep.md`는 이 저장소에 없다).
작성일: 2026-12-14

- 「올림」 기준: **올리기를 막는 줄**과 **체크리스트의 기능을 깨뜨릴 수 있는 줄**만 문제로 올렸다. 나머지는 맨 아래 「올리지 않은 줄」.
- 근거 표기: 확인(직접 봄) · 문서(검색 요약) · **추측**(직접 확인 못 함). 근거 번호(P- · C- · T- · FE- · DB-)는 `notes/gap.md`의 줄 번호다.
- 「직접 해 볼 확인」은 사람이 지금 판(2.16)이나 새 판에서 돌려 볼 수 있는 방법이다. 새 판에서 돌려야 하는 것은 새 가상환경이 있어야 한다.

## 한눈에 보기

| 문제 | 한 줄 | 막나 / 깨나 | 얽힘 |
|---|---|---|---|
| **PB-1** | 의존성 범위가 목표 판을 거절한다 | 막음 | PB-2 · PB-3 · PB-6과 함께 |
| **PB-2** | 앱이 import 단계에서 못 뜬다(옛 이름 · 옛 패널) | 막음 | PB-1과 함께 |
| **PB-3** | 앱 시작에 걸린 패키지(debug-toolbar · 아이콘 · dotenv) | 막음 | PB-1과 함께 |
| **PB-4** | 본문(StreamField) 저장 형식과 옛 마이그레이션 | 막음 + 데이터 | PB-1 뒤에 |
| **PB-5** | 이미지 변환 결과가 바뀔 수 있다 | 깸 | PB-1(Pillow)과 함께 |
| **PB-6** | 검색 결과가 바뀔 수 있다 | 깸 | PB-1 뒤에 |
| **PB-7** | 템플릿의 `self` 변수 | 깸 | PB-1 뒤에 |
| **PB-8** | 블로그 · 빵 · 매장 화면 메서드 서명 | 깸 | PB-2 뒤에 |
| **PB-9** | API 응답이 달라질 수 있다 | 깸 | PB-1 뒤에 |
| **PB-10** | ☰ 메뉴(옛 JS) | 깸(확인 필요) | 독립 |
| **PB-11** | 아이콘(FontAwesome 글꼴) | 깸 | PB-3과 한 묶음 |
| **PB-12** | 초기 데이터(S1) 적재와 데이터 보존 | 막음 + 데이터 | PB-4와 함께 |

## 함께 풀어야 하는 묶음

| 묶음 | 문제 | 이유 |
|---|---|---|
| **A. 판 올리기** | PB-1 · PB-2 · PB-3 | 한 패키지의 범위가 다른 패키지를 못 올리게 막는다(Wagtail 2.16 ↔ Pillow ↔ Python 3.12). 하나만 올리면 다른 것이 깨진다. 설치 단계와 앱이 뜨는 단계를 따로 풀 수 없다 |
| **B. 데이터** | PB-4 · PB-12 | 옛 마이그레이션이 옛 이름을 import하고, 같은 마이그레이션이 DB를 만든다. 코드(PB-2)를 고치면 마이그레이션도 같이 맞아야 한다 |
| **C. 화면 결과** | PB-5 · PB-6 · PB-7 · PB-8 · PB-9 | 앱이 뜬 뒤(A 이후)에만 보인다. 서로 독립이지만 테스트가 같은 기준점에서 함께 돈다 |

---

## PB-1. 의존성 범위가 목표 판을 거절한다

| 항목 | 내용 |
|---|---|
| 근거 | `requirements/base.txt:1,3,5`가 `Django>=4.0,<4.1` · `wagtail>=2.16,<2.17` · `django-debug-toolbar>=3.2,<4`. Pillow 9.5.0(`setup\lock-2022.txt`)에는 Python 3.12용 설치 파일이 없고(문서: Pillow 10.1.0부터 지원), Wagtail 2.16이 Pillow를 10 아래로 묶는다. (gap P-01 · P-02 · P-03 · P-05 · P-07) |
| 지킬 기능 | 전부(앱이 설치되어야 한다) |
| 완료 상태 | 새 가상환경의 설치된 판 목록에 Wagtail 8.1 · Django 6 · Python 3.12가 있고, 설치가 충돌 없이 끝난다 |
| 직접 해 볼 확인 | 새 가상환경에서 `python --version` · 설치된 판 목록(`pip list`)을 보고 세 값을 대조. 지금 판 확인: `.\.venv\Scripts\python.exe -c "import sys,django,wagtail;print(sys.version,django.__version__,wagtail.__version__)"` → `3.10.22 … 4.0.10 2.16.3` |
| 막힘의 단서 | 공식 「Upgrading Wagtail」 지원 표로 판 조합을 먼저 확정해야 한다(**추측**: Wagtail 8.1은 Django 5.2~6.1 · Python 3.11~3.15) |

## PB-2. 앱이 import 단계에서 못 뜬다

| 항목 | 내용 |
|---|---|
| 근거 | `wagtail.core` import 14곳(`base/models.py:16,17` · `blog/models.py:14,15` · `breads/models.py:10,11` · `locations/models.py:9,11` · `search/views.py:5` · `urls.py:9` · `settings/base.py:60` 외), 편집 패널 import(`edit_handlers`, `StreamFieldPanel` 등 `base/models.py:8-19` 외), `wagtail.contrib.modeladmin`(`base/wagtail_hooks.py:1-2` · `settings/base.py:57`), `InlinePanel(panels=None)`(`blog/models.py:85-87`). 새 판에서 이 이름들이 바뀐 것은 **추측**(gap C-01 · C-02 · C-04 · C-08 · C-09) |
| 지킬 기능 | 전부 |
| 완료 상태 | `manage.py check`가 오류 없이 끝나고 서버가 뜬다 |
| 직접 해 볼 확인 | 새 판에서 `.\.venv\Scripts\python.exe manage.py check` → `System check identified no issues`. 서버: `runserver 8040`을 띄워 `/`가 200 |

## PB-3. 앱 시작에 걸린 패키지

| 항목 | 내용 |
|---|---|
| 근거 | `import debug_toolbar`가 `urls.py:5,24`와 `settings/base.py:66,78`에 있어 이 패키지가 안 맞으면 서버가 안 뜬다. `wagtailfontawesome`는 `pkg_resources`를 쓴다(서버 로그 경고 `wagtailfontawesome\wagtail_hooks.py:2`)고 Python 3.12 가상환경엔 setuptools가 기본으로 없다. `setup\lock-2022.txt:2`에도 「setuptools==81.0.0이 있어야 원본 서버가 뜬다」. 앱 시작은 `dotenv.read_dotenv()`(`manage.py:10`)에도 기댄다(gap P-03 · P-04 · P-06 · P-10 · T-02) |
| 지킬 기능 | 전부 |
| 완료 상태 | 새 가상환경에서 `.env`가 없어도 서버가 뜨고, 어느 화면에서도 ImportError · 템플릿 태그 오류가 없다 |
| 직접 해 볼 확인 | `runserver 8040` 출력에 `Starting development server`가 보이고 `/`가 200. 로그에 `ModuleNotFoundError`가 없다 |

## PB-4. 본문(StreamField) 저장 형식과 옛 마이그레이션

| 항목 | 내용 |
|---|---|
| 근거 | StreamField 7곳에 `use_json_field` 없음(`base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142`). 옛 마이그레이션 8개 파일이 `wagtail.core.blocks`를 170곳 import(`base/migrations/0001,0002` · `blog/migrations/0001,0003` · `breads/migrations/0001,0003` · `locations/migrations/0001,0003`). `wagtail.core`가 없어지면 `migrate`가 멈춘다. 저장 형식 변경 · 중간 판 필요 여부는 **추측**(gap C-03 · DB-01 · DB-02 · DB-03) |
| 지킬 기능 | 본문이 있는 페이지 전부(F-BLOG-005 · F-BREAD-003 · F-PAGE-004 · 009 · F-LOC-002 · F-CONTACT-001) · F-DATA-001~005 |
| 완료 상태 | 기준점 DB의 **복사본**에 `migrate`가 성공하고, 본문이 있는 모든 페이지의 본문 글이 이관 전과 같다. 마이그레이션 파일을 바꿨다면 바꾼 이유와 데이터 보존 증거가 남아 있다 |
| 직접 해 볼 확인 | 복사본 DB로 `migrate` 후, 이관 전에 저장한 스냅샷과 비교(F-DATA-004). 지금 판의 본문 확인: `/blog/wild-yeast/` 화면에서 소제목 · 이미지가 보임 |
| 주의 | 원본 `bakerydemodb`에는 `migrate`를 하지 않는다. 복사본으로만 시험한다 |

## PB-5. 이미지 변환 결과가 바뀔 수 있다

| 항목 | 내용 |
|---|---|
| 근거 | 화면이 이미지를 `{% image … fill-200x200-c100 %}` 등으로 변환해 보여 준다(`templates/base/home_page.html:6` 외 14곳). Pillow · Willow 판이 바뀌면 변환 파일 이름 · 크기가 달라질 수 있다(**추측**). 이미지 없는 페이지 처리도 미확인(S-12). 지금 변환 파일 예: `/media/images/Breads_1.2e16d0ba.fill-200x200-c100.jpg`(확인) (gap T-03 · P-05) |
| 지킬 기능 | F-PAGE-010 ★ · 이미지 있는 모든 화면 · F-API-005 |
| 완료 상태 | 이관 전과 같은 화면의 이미지가 모두 보이고(깨진 이미지 없음), 이미지 API의 폭 · 높이 값이 같다 |
| 직접 해 볼 확인 | `/`, `/breads/`, `/blog/` 화면에서 이미지가 보이는지 눈으로 확인. `/api/v2/images/8/`의 `width`=300 · `height`=282(확인) |
| 얽힘 | PB-1(Pillow 판)과 함께 |

## PB-6. 검색 결과가 바뀔 수 있다

| 항목 | 내용 |
|---|---|
| 근거 | 검색이 데이터베이스 검색 백엔드에 기댄다(`search/views.py:17-37` · `settings/base.py:179-184`). 지금 동작: `bre`는 결과 없음, `a`는 글 5개, `bread`는 6개(확인). 새 판의 SQLite 검색 방식 변화는 **추측**(gap C-07 · DB-05) |
| 지킬 기능 | F-SEARCH-001~006 (특히 002 · 003 ★) |
| 완료 상태 | 같은 검색어에서 같은 결과(개수 · 이름 · 순서)가 나온다. 다르면 사람이 「고정」 또는 「허용」을 정한다 |
| 직접 해 볼 확인 | 브라우저에서 `/search/?q=bread` 6개(Bread Bagel · Bread Black bread · 글 4개), `/search/?q=Iceland` 7개, `/search/?q=bre` 결과 없음 |

## PB-7. 템플릿의 `self` 변수

| 항목 | 내용 |
|---|---|
| 근거 | `self`를 쓰는 곳: `templates/base.html:7,12` · `includes/head.html:16,17,19,23` · `blog/blog_page.html:6` · `locations/location_page.html:14` · `base/gallery_page.html:5`. 새 Wagtail에서 이 변수가 사라졌는지는 **추측**(gap T-01) |
| 지킬 기능 | F-NAV-003(메뉴 강조) · F-NAV-006(브레드크럼) · F-PAGE-011(제목) · F-BLOG-005 · F-LOC-002 · 거의 모든 화면 |
| 완료 상태 | 홈의 제목이 「Wagtail demo bakery Home」, `/breads/bagel/`의 브레드크럼이 「Home → Breads → Bagel」, `/blog/`에서 Blog 메뉴 강조가 이관 전과 같다 |
| 직접 해 볼 확인 | 브라우저 탭 제목 · `/breads/bagel/` 상단 경로 · `/blog/`의 메뉴 강조를 원본과 눈으로 비교 |

## PB-8. 블로그 · 빵 · 매장 화면 메서드 서명

| 항목 | 내용 |
|---|---|
| 근거 | `get_context(self, request)`(`blog/models.py:170` · `breads/models.py:208` · `locations/models.py:114,201`)와 `serve_preview(self, request, mode_name)`(`blog/models.py:200`), `RoutablePageMixin` 태그 라우트(`blog/models.py:181-182`). 새 판이 인자를 더 넘기면 `TypeError`가 날 수 있다(**추측**) (gap C-05 · C-06) |
| 지킬 기능 | F-BLOG-001 · 003 · 004 · F-BREAD-001 · 002 · F-LOC-001 · 002 |
| 완료 상태 | `/blog/`, `/blog/tags/yeast/`, `/blog/tags/nope/`(안내 + `/blog/`로 이동), `/breads/`, `/locations/` 모두 이관 전과 같은 결과 |
| 직접 해 볼 확인 | 위 주소를 브라우저로 열어 글 3개(yeast) · 안내 문구 · 이동을 확인 |

## PB-9. API 응답이 달라질 수 있다

| 항목 | 내용 |
|---|---|
| 근거 | `api.py`는 Wagtail 기본 API를 그대로 등록(`bakerydemo/api.py:1-15`). 지금 응답은 항목 키가 `id` · `meta` · `title`, 총수 30, 한 번에 20개, 오류 문구도 고정(체크리스트 F-API-001~006). 새 판이 키를 더하거나 문구를 바꾸면 「항목 이름과 값이 그대로」를 깬다(**추측**) (gap C-15) |
| 지킬 기능 | F-API-001 ~ 006 ★ · F-DATA-* |
| 완료 상태 | 같은 요청의 JSON이 이관 전과 같다(키 이름 · 값 · 총수 · 오류 문구). 주소에 들어가는 호스트(`127.0.0.1:8000`, S-14)도 같다 |
| 직접 해 볼 확인 | `/api/v2/pages/`를 열어 `meta.total_count`=30, 첫 항목 `id` 60. `/api/v2/pages/?fields=nope` → 400 `unknown fields: nope` |

## PB-10. ☰ 메뉴(옛 JS)

| 항목 | 내용 |
|---|---|
| 근거 | ☰ 단추가 `data-toggle="collapse"` · `data-target="#main-navigation"`(`templates/includes/header.html:8,23`)로 jQuery 1.12.4(`templates/base.html:42`) · bootstrap.js 3.3.7(`:43`)에 기댄다. 이 JS는 저장소 안(`static/js`)에 있어 Wagtail을 올려도 사라지지 않는다. 지원이 끝난 JS라서 바꿀 일이 생기면 이 약속이 깨질 수 있다. 실제 열림 동작은 브라우저에서 못 봤다(U-01) (gap FE-01 · FE-02) |
| 지킬 기능 | F-NAV-004 · F-NAV-005 ★ |
| 완료 상태 | 좁은 화면(너비 767px 이하)에서 ☰를 누르면 메뉴 6개가 열리고 다시 누르면 닫힌다 |
| 직접 해 볼 확인 | 브라우저 창을 좁혀(약 375px) ☰를 눌러 본다 → 메뉴 열림 → 다시 눌러 닫힘. 서버 응답 확인: 화면 소스에 `id="main-navigation"`과 `data-target="#main-navigation"` |

## PB-11. 아이콘(FontAwesome 글꼴)

| 항목 | 내용 |
|---|---|
| 근거 | 푸터의 `fa-github` · `fa-twitter` · `fa-link`(`templates/includes/footer.html`), 브레드크럼의 `fa-home`(`templates/tags/breadcrumbs.html:11`)이 글꼴 아이콘이고, 그 CSS를 `wagtailfontawesome`가 준다(`templates/includes/head.html:30-31`). 패키지를 바꾸면 클래스 이름이 달라질 수 있다(**추측**) (gap FE-03 · T-02) |
| 지킬 기능 | F-PAGE-006 · F-NAV-006 |
| 완료 상태 | 푸터 아이콘 3개와 브레드크럼 집 모양이 이관 전과 같이 보인다 |
| 직접 해 볼 확인 | 아무 화면 맨 아래 동그라미 아이콘 3개, `/breads/bagel/` 맨 위 집 아이콘을 눈으로 확인 |
| 얽힘 | PB-3(같은 패키지) |

## PB-12. 초기 데이터(S1) 적재와 데이터 보존

| 항목 | 내용 |
|---|---|
| 근거 | 테스트의 실데이터 준비는 `load_initial_data`에 기댄다. 이 명령은 기본 「Welcome」 페이지와 `localhost` 사이트를 이름으로 찾아 지운다(`base/management/commands/load_initial_data.py:34-40`). 새 판의 기본 페이지가 다르면 충돌할 수 있다(**추측**). 초기 데이터 파일에는 `wagtailcore.grouppagepermission` 6 · `wagtailsearch.query` 3 · `wagtailforms.formsubmission` 1 등이 있어 모델 필드가 바뀌면 로드가 실패할 수 있다(확인: 파일의 모델 목록 · **추측**: 호환) (gap C-14 · DB-04 · DB-05 · DB-06) |
| 지킬 기능 | F-DATA-001 ~ 005 · 모든 S1 테스트 |
| 완료 상태 | 이관 후에도 페이지 31(공개 30) · 이미지 37 · 컬렉션별 수(Root 6 · Bakeries 11 · BreadPage Images 13 · Other 7) · 태그 13 · 원산지 25 · 빵 종류 18 · 재료 5 · People 4 · 검색 색인 72가 같다 |
| 직접 해 볼 확인 | 지금 판에서 위 수를 `/api/v2/pages/`의 `total_count`(30)와 `/api/v2/images/`의 `total_count`(37)로 대조 |

---

## 올리지 않은 줄

| 줄 | 이유 |
|---|---|
| gap P-08: 루트 `requirements.txt`가 production 목록을 포함 | 개발 · 테스트 설치는 `requirements/base.txt`로 하면 닿지 않는다. 배포 환경은 이번 이관 범위 밖. (루트 파일로 설치할 계획이면 문제로 올린다) |
| gap P-09: `runtime.txt`(Python 3.10.2) | 배포 환경 표기. 이번 개발 · 테스트와 무관 |
| gap C-10: `USE_L10N = True` | Django 5.0에서 사라진 설정이지만 이미 켜진 것과 같은 동작이라 기능을 깨뜨릴 근거가 없다(**추측**) |
| gap C-11 · C-12: production의 `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` · `elasticsearch5` | production 설정에만 있어 개발 · 테스트에 닿지 않는다 |
| gap C-13: 영업 상태의 시각 계산 | 판과 무관한 동작이라 올림이 깨뜨릴 근거가 없다. 화 · 목요일 버그(S-01)는 이관 목적상 그대로 지킨다 |
| gap T-04: 문의 폼 직접 렌더링 | 필드를 하나씩 그려 Django 폼 출력 변경의 영향이 작아 보인다(**추측**). 문의 기능(F-CONTACT-*)은 테스트가 지킨다 |
| gap FE-04: Google 지도 키가 소스에 있음 | 올림과 무관한 기존 보안 사항. 외부 호출이라 테스트 제외 |
| 배포 · 개발 환경 파일(`Dockerfile` · `Procfile` · `docker-compose.yml` · `app.json` · `vagrant/` · `.travis.yml` 등) | 이번 이관의 테스트는 개발 설정으로 돈다 |
| 어디에도 쓰이지 않는 템플릿 3개(`search_box.html` · `sidebar_menu.html` · `table_of_contents_menu.html`) | 화면에 나오지 않는다(`grep` 확인) |
| 편집 화면(`/admin/`) | 사람이 범위 밖으로 정했다. 다만 앱 시작에 걸린 부분은 PB-2로 올렸다 |

## 사람이 고를 것

1. 어느 문제를 이번에 올릴지. 묶음 A(PB-1 · 2 · 3)는 따로 못 푼다. 하나라도 고르면 셋을 함께 보게 된다.
2. 「올리지 않은 줄」 중 올릴 것이 있는지(특히 P-08).
3. 판 조합(Wagtail 8.1이 Django 6.0 · 6.1 중 무엇을 지원하는지)은 공식 「Upgrading Wagtail」로 먼저 확인할지.
