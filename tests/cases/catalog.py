"""기능 중심 테스트 사례 전부. 기대값은 2022 원본이 실제로 낸 출력(tests/expected/)이다.

기능 ID는 FEATURE_CHECKLIST.md · notes/feature_map.json과 같다. 한 사례가 여러 기능을 지킬 수 있다(다대다).
"""
from tests.cases.model import Case, PAGE_KEYS

BREADS = ['anadama-bread', 'anpan', 'appam-hoppers', 'arepa', 'bagel', 'baguette-french-stick-french-bread',
          'bammy', 'bazin', 'bhakri', 'black-bread', 'bolani']
POSTS = ['wild-yeast', 'bread-circuses', 'icelandic-baking', 'joy-baking-soda', 'sliced-bread', 'desserts-benefits']
LOCATIONS = ['new-york', 'reykjavik', 'london', 'wellington', 'hofn', 'akranes']
TAGS = ['pineapple', 'bike', 'yeast', 'fermentation', 'economics', 'europe', 'baking', 'grain', 'soda',
        'sandwich', 'dessert', 'pie', 'fire']
MENU_PAGES = ['/', '/breads/', '/blog/', '/locations/', '/about/', '/gallery/', '/contact-us/']
IMG_KEYS = ('status', 'images')
JSON_KEYS = ('status', 'json')


def _c(test_id, features, kind, given, when, then, items, **kw):
    return Case(test_id, tuple(features), kind, given, when, then, tuple(items), **kw)


NAV = [
    _c('T-NAV-001-FUNC-001', ['F-NAV-001'], 'NORMAL', '홈과 글 상세', '로고 링크를 본다', '모든 화면의 로고 링크가 같다',
       ['/', '/blog/wild-yeast/']),
    _c('T-NAV-002-FUNC-001', ['F-NAV-002', 'F-NAV-003', 'F-NAV-006'], 'NORMAL', '메뉴가 있는 모든 공개 화면',
       '화면을 연다', '메뉴 · 현재 위치 강조 · 브레드크럼 글과 링크가 같다', MENU_PAGES + ['/breads/bagel/', '/locations/reykjavik/']),
    _c('T-NAV-004-FUNC-001', ['F-NAV-004'], 'NORMAL', '좁은 화면용 ☰ 단추', '서버가 내보내는 ☰ 마크업을 본다',
       '단추의 data-toggle · data-target과 메뉴 id가 같다', ['/', '/blog/'], keys=('status', 'controls'),
       note='동작(열림 · 닫힘)은 브라우저에서만 보인다. F-NAV-005는 서버 테스트로 지키지 못한다'),
    _c('T-NAV-006-FUNC-001', ['F-NAV-006'], 'EDGE', '홈 · 깊은 화면', '브레드크럼을 본다', '홈에는 없고 깊은 화면에는 경로가 같다',
       ['/', '/breads/bagel/', '/blog/wild-yeast/', '/blog/tags/yeast/']),
]

PAGE = [
    _c('T-PAGE-001-FUNC-001', ['F-PAGE-001', 'F-PAGE-002', 'F-PAGE-003'], 'NORMAL', '홈', '홈을 연다',
       '히어로 · 소개 · 추천 섹션 3개의 글과 링크가 같다', ['/']),
    _c('T-PAGE-004-FUNC-001', ['F-PAGE-004', 'F-PAGE-009', 'F-PAGE-011'], 'NORMAL', '소개 페이지', '연다',
       '제목 · 본문 블록 글이 같다', ['/about/']),
    _c('T-PAGE-005-FUNC-001', ['F-PAGE-005', 'F-PAGE-010'], 'NORMAL', '갤러리', '연다', '이미지 목록이 같다',
       ['/gallery/'], keys=PAGE_KEYS + ('images',)),
    _c('T-PAGE-006-FUNC-001', ['F-PAGE-006'], 'NORMAL', '푸터', '여러 화면의 푸터를 본다', '푸터 글과 링크가 같다',
       ['/', '/about/', '/breads/bagel/']),
    _c('T-PAGE-007-FUNC-001', ['F-PAGE-007'], 'NORMAL', '사이트맵', '/sitemap.xml을 연다', '주소 목록이 같다',
       ['/sitemap.xml'], keys=('status', 'lines')),
    _c('T-PAGE-008-FUNC-001', ['F-PAGE-008'], 'MISSING', '없는 주소', '연다', '404 화면의 글이 같다',
       ['/no-such-page/', '/breads/no-such-bread/']),
    _c('T-PAGE-010-FUNC-001', ['F-PAGE-010'], 'NORMAL', '이미지가 있는 화면', '이미지를 본다',
       '변환된 이미지 파일 이름(alt · src)이 같다', ['/', '/breads/', '/blog/', '/locations/', '/gallery/', '/breads/bagel/',
                                              '/blog/wild-yeast/', '/locations/reykjavik/'], keys=IMG_KEYS),
    _c('T-PAGE-012-STATE-001', ['F-PAGE-012', 'F-SEARCH-002', 'F-API-001'], 'STATE', '글 하나를 비공개로 바꾼다',
       '화면 · 검색 · API를 본다', '모두에서 빠진다', ['action:draft_hidden']),
]

BLOG = [
    _c('T-BLOG-001-FUNC-001', ['F-BLOG-001', 'F-BLOG-002'], 'NORMAL', '블로그 목록', '연다', '글 순서와 태그 모음이 같다',
       ['/blog/'], note='순서는 원본이 낸 그대로(트리 순서)'),
    _c('T-BLOG-002-FUNC-001', ['F-BLOG-002'], 'NORMAL', '태그 모음', '/blog/tags/를 연다', '태그 목록이 같다', ['/blog/tags/']),
    _c('T-BLOG-003-FUNC-001', ['F-BLOG-003'], 'NORMAL', '태그 13개', '각 태그 주소를 연다', '그 태그의 글만 같은 순서로 나온다',
       [f'/blog/tags/{t}/' for t in TAGS], note='빈 제목 · 브레드크럼 없음 · 트리 순서는 원본 그대로(S-계열 의심)', evidence='의심'),
    _c('T-BLOG-004-MISSING-001', ['F-BLOG-004'], 'MISSING', '없는 태그 · 잘못된 태그', '연다', '안내와 이동이 같다',
       ['/blog/tags/nope/', 'follow:/blog/tags/nope/', '/blog/tags/Yeast/', '/blog/tags/yeast%20x/']),
    _c('T-BLOG-005-FUNC-001', ['F-BLOG-005', 'F-PAGE-009'], 'NORMAL', '글 6개', '상세를 연다', '제목 · 날짜 · 저자 · 본문 · 태그가 같다',
       [f'/blog/{s}/' for s in POSTS]),
]

BREAD = [
    _c('T-BREAD-001-FUNC-001', ['F-BREAD-001'], 'NORMAL', '빵 목록', '연다', '목록 순서와 글이 같다', ['/breads/']),
    _c('T-BREAD-002-EDGE-001', ['F-BREAD-002'], 'EDGE', '빵 목록 쪽 번호', '쪽 번호를 바꿔 연다',
       '쪽 이동 링크와 쪽 밖 번호의 처리가 같다', ['/breads/?page=1', '/breads/?page=2', '/breads/?page=99', '/breads/?page=abc', '/breads/?page=0'],
       note='한 쪽뿐이어도 쪽 이동이 보이는 것은 원본 그대로'),
    _c('T-BREAD-003-FUNC-001', ['F-BREAD-003', 'F-DATA-003'], 'NORMAL', '빵 11개', '상세를 연다', '원산지 · 종류 · 재료 · 본문이 같다',
       [f'/breads/{s}/' for s in BREADS]),
]

CLOCK_KEYS = ('status', 'text')
LOC = [
    _c('T-LOC-001-FUNC-001', ['F-LOC-001'], 'NORMAL', '매장 목록', '연다', '매장 순서(이름순)와 글이 같다', ['/locations/']),
    _c('T-LOC-002-FUNC-001', ['F-LOC-002', 'F-LOC-003'], 'NORMAL', '매장 6개', '상세를 연다', '주소 · 영업시간 표가 같다',
       [f'/locations/{s}/' for s in LOCATIONS]),
    _c('T-LOC-004-STATE-001', ['F-LOC-004'], 'STATE', '시각을 고정한 매장 상세', '월~일 · 영업 전후 시각에 연다',
       '영업 상태 문구가 같다', [f'/locations/{s}/' for s in LOCATIONS],
       clocks=('2022-04-11T10:00:00', '2022-04-12T10:00:00', '2022-04-13T10:00:00', '2022-04-14T10:00:00',
               '2022-04-15T10:00:00', '2022-04-16T10:00:00', '2022-04-17T10:00:00', '2022-04-13T03:00:00',
               '2022-04-13T23:59:00'),
       keys=CLOCK_KEYS, note='원본 버그 S-01: 화·목은 코드의 TUES/THUR와 strftime의 TUE/THU가 달라 늘 닫힘으로 나온다',
       evidence='의심'),
    _c('T-LOC-004-STATE-002', ['F-LOC-001', 'F-LOC-004'], 'STATE', '시각을 고정한 매장 목록', '목록을 연다',
       '목록의 영업 상태가 같다', ['/locations/'], clocks=('2022-04-13T10:00:00', '2022-04-12T10:00:00')),
]

SEARCH = [
    _c('T-SEARCH-001-FUNC-001', ['F-SEARCH-001'], 'NORMAL', '검색 입력', '화면의 검색 폼을 본다', '폼 주소 · 칸 이름이 같다',
       ['/', '/blog/'], keys=('status', 'forms')),
    _c('T-SEARCH-002-FUNC-001', ['F-SEARCH-002', 'F-SEARCH-003'], 'NORMAL', '검색어', '검색한다', '맞는 글 · 빵 · 매장과 순서가 같다',
       ['/search/?q=bread', '/search/?q=Bread', '/search/?q=BREAD', '/search/?q=Iceland', '/search/?q=baking', '/search/?q=yeast',
        '/search/?q=Hof', '/search/?q=wellington']),
    _c('T-SEARCH-003-EDGE-001', ['F-SEARCH-003'], 'EDGE', '일부만 쓴 검색어', '검색한다', '부분 일치 여부가 원본과 같다',
       ['/search/?q=bre', '/search/?q=brea', '/search/?q=a', '/search/?q=ba', '/search/?q=breads', '/search/?q=the'],
       note='원본: bre는 결과 없음(부분 일치 안 함)', evidence='의심'),
    _c('T-SEARCH-004-MISSING-001', ['F-SEARCH-004'], 'MISSING', '결과 없음 · 빈 검색', '검색한다', '안내 문구가 같다',
       ['/search/?q=zzzz-nothing', '/search/', '/search/?q=', '/search/?q=%20', '/search/?q=%3Cb%3E']),
    _c('T-SEARCH-005-EDGE-001', ['F-SEARCH-005'], 'EDGE', '결과가 많은 검색어', '쪽 번호를 바꾼다', '쪽 나눔과 쪽 밖 번호 처리가 같다',
       ['/search/?q=a&page=1', '/search/?q=a&page=2', '/search/?q=a&page=3', '/search/?q=a&page=99', '/search/?q=a&page=abc']),
    _c('T-SEARCH-006-STATE-001', ['F-SEARCH-006'], 'STATE', '검색어 몇 개', '검색한다', '검색어와 횟수가 쌓인다',
       ['action:search_history']),
]

CONTACT = [
    _c('T-CONTACT-001-FUNC-001', ['F-CONTACT-001'], 'NORMAL', '문의 화면', '연다', '문의 칸과 안내가 같다',
       ['/contact-us/'], keys=PAGE_KEYS + ('forms',)),
    _c('T-CONTACT-002-FUNC-001', ['F-CONTACT-002'], 'NORMAL', '올바른 문의', '보낸다', '감사 화면이 뜨고 문의가 저장된다',
       ['action:contact_valid']),
    _c('T-CONTACT-003-INVALID-001', ['F-CONTACT-003'], 'INVALID', '빈 · 잘못된 문의', '보낸다', '오류 문구가 같고 저장되지 않는다',
       ['action:contact_invalid']),
]

API = [
    _c('T-API-001-FUNC-001', ['F-API-001'], 'NORMAL', '페이지 목록', '/api/v2/pages/를 연다', '항목 이름 · 값 · 총수가 같다',
       ['/api/v2/pages/'], keys=JSON_KEYS),
    _c('T-API-002-FUNC-001', ['F-API-002'], 'NORMAL', '목록 질의', '필터 · 정렬 · 쪽수 · 검색을 건다', '응답이 같다',
       ['/api/v2/pages/?limit=5', '/api/v2/pages/?limit=5&offset=5', '/api/v2/pages/?limit=5&offset=100',
        '/api/v2/pages/?type=blog.BlogPage', '/api/v2/pages/?type=breads.BreadPage&order=-title',
        '/api/v2/pages/?type=locations.LocationPage', '/api/v2/pages/?search=bread', '/api/v2/pages/?order=title&limit=3',
        '/api/v2/pages/?child_of=61', '/api/v2/pages/?slug=bagel', '/api/v2/pages/?fields=title,slug&limit=2'],
       keys=JSON_KEYS),
    _c('T-API-003-FUNC-001', ['F-API-003'], 'NORMAL', '페이지 상세', '상세를 연다', '항목 이름 · 값이 같다',
       ['/api/v2/pages/60/', '/api/v2/pages/62/', '/api/v2/pages/39/', '/api/v2/pages/64/', '/api/v2/pages/69/'], keys=JSON_KEYS),
    _c('T-API-004-INVALID-001', ['F-API-004'], 'INVALID', '잘못된 요청', '연다', '오류 상태와 문구가 같다',
       ['/api/v2/pages/?fields=nope', '/api/v2/pages/?limit=abc', '/api/v2/pages/?limit=9999', '/api/v2/pages/?order=nope',
        '/api/v2/pages/?nofield=1', '/api/v2/pages/9999/', '/api/v2/pages/abc/', '/api/v2/pages/?type=x.Y',
        '/api/v2/pages/?offset=-1'], keys=JSON_KEYS),
    _c('T-API-005-FUNC-001', ['F-API-005'], 'NORMAL', '이미지 API', '연다', '이미지 항목 · 총수 · 크기가 같다',
       ['/api/v2/images/', '/api/v2/images/8/', '/api/v2/images/?limit=3', '/api/v2/images/9999/'], keys=JSON_KEYS),
    _c('T-API-006-FUNC-001', ['F-API-006'], 'NORMAL', '문서 API', '연다', '응답이 같다',
       ['/api/v2/documents/', '/api/v2/documents/1/'], keys=JSON_KEYS),
]

DATA = [
    _c('T-DATA-001-FUNC-001', ['F-DATA-001', 'F-DATA-002', 'F-DATA-003'], 'STATE', '예제 데이터가 들어 있는 DB', '수를 센다',
       '페이지 · 이미지 · 참조 데이터 수와 페이지 목록이 같다', ['action:data_counts']),
    _c('T-DATA-004-FUNC-001', ['F-DATA-004', 'F-BREAD-003', 'F-BLOG-005', 'F-LOC-003'], 'STATE', '예제 데이터', '읽는다',
       '빵 · 글 · 매장 데이터 값이 같다', ['action:reading_data']),
]

ALL = {'nav': NAV, 'page': PAGE, 'blog': BLOG, 'bread': BREAD, 'loc': LOC, 'search': SEARCH, 'contact': CONTACT,
       'api': API, 'data': DATA}
