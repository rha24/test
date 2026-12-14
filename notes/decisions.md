# 사람이 내린 판단 기록 (decisions)

대화에서 **사람이 직접 정한 것**만 적는다. 에이전트의 추천 · 추측은 적지 않는다. 새 판단이 생기면 번호를 이어 붙이고 지우지 않는다(바뀌면 새 줄로 「D-xx를 뒤집음」이라 적는다).

## 결정

| ID | 정한 것 | 이유 · 맥락 | 반영 |
|---|---|---|---|
| D-01 | **테스트를 먼저 만든다**(계획의 A안). 그다음 새 판으로 올린다 | 올린 뒤 「기능이 그대로」임을 원본 기준 값으로 증명하기 위해 | `ec19d5f` |
| D-02 | 지킬 것은 「옳은 동작」이 아니라 **「지금 동작」**이다. 원본의 버그도 지키고 표시만 한다 | 이 일의 목적이 「그대로 유지」 | `tests/expected/`, `FEATURE_CHECKLIST.md` 13-1 |
| D-03 | 관리자 화면(`/admin/`, `/django-admin/`)은 범위에 넣지 않는다 | 유저가 쓰는 기능이 아니다 | `FEATURE_CHECKLIST.md` 범위 |
| D-04 | 새 가상환경 `.venv312`를 만들고 목표 판을 설치한다. 원본 `.venv` · 태그 `legacy-start`는 건드리지 않는다 | 되돌릴 기준 보존 | `.venv312` |
| D-05 | `wagtail-modeladmin` · `setuptools`를 설치한다 | Wagtail 8에서 modeladmin이 별도 패키지로 분리됨 · `pkg_resources` 필요 | `requirements/base.txt` |
| D-06 | `wagtailfontawesome`이 새 판에서 안 돌아, **아이콘 CSS · 글꼴 파일을 저장소 안으로 복사**한다(옵션 1) | 패키지가 `wagtail.core.hooks`를 import해서 설치만으로 해결 불가 | `static/wagtailfontawesome/`, `templates/includes/head.html` |
| D-07 | 초기 데이터 불러오기(`load_initial_data`)에서 **옛 모델 이름 · 필드를 새 판 이름으로 바꿔 읽는다**(옵션 1). 픽스처 파일 `bakerydemo.json`은 그대로 둔다 | 새 판에 `wagtailsearch.query` 등이 없어 로드 실패 | `load_initial_data.py` |
| D-08 | **새 판의 검색 결과를 받아들이고 기대값 6건을 갱신한다**(검색 5 · API 1). 갱신은 사람이 직접 복사했다 | 원본의 이미지 번호 섞임 버그가 새 판에서 사라짐 | `05a9b28`, `notes/keep.md` 2절 |
| D-09 | `requirements/base.txt`를 목표 판으로 고치고 `setuptools==81.0.0` 줄도 넣는다 | 사람이 지정 | `5fd6511` |
| D-10 | 이관은 **Wagtail 5.2 · Django 4.2를 거치는 2단계**로 한다. 복사본으로 먼저 시험한다 | 한 번에 올리면 검색 기록이 사라지고 권한 이름 변경 오류가 남 | `notes/migration_procedure.md` |
| D-11 | 2단계에서 만든 **마이그레이션 4개를 저장소에 반영**한다(`base.0007` · `blog.0004` · `breads.0004` · `locations.0005`) | 이관 절차를 다시 쓸 수 있게 | `3728d09` |
| D-12 | **실제 DB(`bakerydemodb`)를 올린다** | 복사본 시험 통과 뒤 | `3728d09`(DB 파일은 git 밖) |
| D-13 | 옛 권한 `*_pagerevision` 4개를 지우고, `WAGTAILADMIN_BASE_URL` 경고를 해소한다 | 그룹 · 사용자 연결 0건 확인 후 | `4f48b22`(설정), DB |
| D-14 | 실제 DB의 **검색 색인만 다시 만든다**(`update_index`) | 이관 후 색인 정리 | DB(git 밖) |
| D-15 | **커밋 · 태그 · push는 사람이 한다.** 에이전트는 `!` 명령을 안내만 한다. 커밋 메시지는 한국어, `Co-Authored-By` 없음 | `CLAUDE.md` · 설정의 deny 규칙 | 모든 커밋 |
| D-16 | 이관 확인 보고는 `notes/report.md` 한 파일에만 쓴다. 받아들일지는 사람이 정한다 | — | `f2d1a0e` |
| D-17 | ☰ 메뉴 동작은 사람이 브라우저에서 직접 확인했다 | 서버 테스트로 지킬 수 없음 | `notes/report.md` 7절(실행은 사람) |
| D-18 | `.claude/settings.json`에 쓰기 차단 규칙을 더한다: 기대값 · 원본 `.venv` · `bakerydemodb`를 명령(리다이렉트 · `Set-Content` · `cp` · `rm` · `pip` 등)으로 바꾸는 길을 deny, DB를 바꾸는 `manage.py` 명령은 ask | `harness/CONTRACT.md` H-1 · H-3 · H-4 | `.claude/settings.json`(deny 50 · ask 22) |

## 아직 정하지 않은 것

| 항목 | 상태 |
|---|---|
| 검색 6건 차이를 「새 동작」으로 최종 수용할지(`notes/report.md` 판단 1) | D-08에서 기대값은 갱신했으나, 유저 영향 관점에서 다시 정하겠다는 보고가 열려 있음 |
| API `search=bread`(6 → 5건) 변화를 외부 소비처에 알릴지 | 미정 |
| `sync-map` 스킬을 만들지 | 미정 |
| 저장소 밖 DB 백업 3개를 언제까지 둘지 | 미정 |
| `git push`(원격 `origin/main`보다 앞선 커밋이 있음) | 에이전트는 하지 않는다. 사람이 직접 |
| `production.txt` · 루트 `requirements.txt`의 옛 핀 | 이관 범위 밖. 새 판에서 설치되는지 확인하지 않음 |
