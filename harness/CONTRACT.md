# 검증 기준 (CONTRACT) — bakerydemo 현행화

- 이 문서는 올리기 전에 정해 두는 약속이다. 고치는 중에 바꾸지 않는다(바꾸려면 사람이 승인).
- 요청 원문: `notes/request.md` · 규칙: `CLAUDE.md` · 상세: `AGENTS.md` · 지킬 기능: `FEATURE_CHECKLIST.md`(50개) · 매핑: `notes/feature_map.json`
- 기대값은 **업무 규칙이 아니라 2022년 원본(태그 `legacy-start` + `.venv`)이 실제로 낸 출력**이다. 원본의 버그도 지키고 표시만 한다.

## 1. 목표

| 항목 | 지금 | 목표 |
|---|---|---|
| Python | 3.10.22 | 3.12 |
| Django | 4.0.10 | 6 |
| Wagtail | 2.16.3 | 8.1 |

- 새 가상환경(`.venv-target` 등 `.venv*/` 이름)에 목표 판을 설치한다. 원본 `.venv`는 건드리지 않는다.
- 유저가 쓰는 기능 · API 응답 · DB 데이터는 그대로다.

## 2. 유지할 기능

범위는 `FEATURE_CHECKLIST.md`의 50개(NAV 6 · PAGE 12 · BLOG 5 · BREAD 3 · LOC 4 · SEARCH 6 · CONTACT 3 · API 6 · DATA 5). 편집 화면(`/admin/` · `/django-admin/`)은 범위 밖이다.

| 영역 | 지킬 것 | 비교 기준 |
|---|---|---|
| 화면 | 유저가 보는 글 · 순서 · 링크 | 원본 출력에서 꺼낸 값(HTML 세부 · 내부 부품은 안 본다) |
| API | `/api/v2/pages\|images\|documents/`의 항목 이름 · 값 · 총수 · 오류 문구 | 원본 JSON |
| 데이터 | 페이지 31(공개 30) · 이미지 37 · 검색 색인 72 · 검색 기록 3 · 문의 제출 1 | 원본 DB를 읽기 전용으로 센 값 |
| 원본의 버그 | 화·목 「closed」(S-01), 태그 페이지 빈 제목 등(S-01~S-20) | 그대로 지키고 테스트에 「원본 버그」 표시 |

## 3. 완료 기준 (넷 모두 참이어야 한다)

| # | 조건 | 확인 방법(명령 출력으로) |
|---|---|---|
| 1 | Wagtail 8.1 · Django 6 · Python 3.12로 돈다 | 새 가상환경에서 `python --version`과 `pip list`의 세 줄 |
| 2 | 기능이 그대로다 | `manage.py test` 요약 줄이 `OK`(실패 0 · 오류 0), `manage.py check` 오류 없음 |
| 3 | API 응답과 DB 데이터가 그대로다 | 같은 테스트(F-API-* · F-DATA-*), 이관 후 페이지 31 · 이미지 37 대조 |
| 4 | 기준점과 이관 결과가 커밋돼 있다 | `git log`(기준점 커밋 + 이관 커밋) · `git status`(깨끗) · 커밋은 사람이 한다 |

- 「됐다」는 말은 위 출력 줄을 붙일 때만 쓴다. 출력이 없으면 「추측」이라고 쓴다.
- 병합 전에는 전체 테스트를 돌린다(선별 실행만으로 끝내지 않는다).

## 4. 변경 범위

| 구분 | 경로 | 비고 |
|---|---|---|
| **고칠 파일** | `bakerydemo/**/*.py` · `bakerydemo/templates/**` · `bakerydemo/*/migrations/*` | 올림에 필요한 것만. 마이그레이션은 데이터 보존 증거를 남긴다 |
| | `requirements/*` | 고칠 때마다 사람에게 묻는다 |
| | `tests/support/compat.py` | 판에 따라 달라지는 import만 (TEST_STANDARD D-1, 승인 대기) |
| **써도 되는 곳** | `notes/**` · `harness/**`(이 문서 제외) | 묻지 않고 쓴다. `notes/request.md`는 제외 |
| **고치지 않을 파일** | `tests/expected/**` | 원본이 낸 기대값. 처음 한 번 쓴 뒤 잠근다 |
| | `tests/cases/**` · `tests/test_*.py` | 올리는 동안 테스트는 고치지 않는다(실패하면 멈추고 알린다) |
| | `notes/request.md` · `harness/CONTRACT.md` | 사람이 쓴 원문 · 약속 |
| | `bakerydemodb` · `bakerydemo/base/fixtures/**` | 데이터는 그대로. 시험은 복사본으로 |
| | 원본 `.venv/` | 원본 서버 기준점 |
| | `.claude/**` | 고칠 때마다 묻는다 |
| **하지 않을 것** | 요청하지 않은 리팩터링 · 기능 추가 · 테스트 데이터에 맞춘 분기 | |

## 5. 하네스 점검 (구멍 · 근거 · 막을 규칙)

구멍은 **고치지 않았다**. 아래 규칙은 사람이 승인한 뒤 `.claude/`에 넣는다.

| # | 점검 | 결과 | 근거 | 막을 규칙(제안) |
|---|---|---|---|---|
| H-1 | 기대값 파일을 고칠 길이 남았나 | **남았다.** `Edit(tests/expected/**)` deny는 Edit · Write 도구만 막는다. 명령으로 쓰는 길(`>` 리다이렉트 · `Set-Content` · `Out-File` · `cp` · `Move-Item` · `python -c`/스크립트가 파일 쓰기 · `sed -i`)은 열려 있다 | `.claude/settings.json` deny 목록에 `Edit(tests/expected/**)` 한 줄뿐 | ① deny에 `Bash(*tests/expected*)` · `PowerShell(*tests/expected*)`는 읽기(`cat` · `git diff`)도 막으니 쓰기 동사만: `*>*tests/expected*` · `*Set-Content*tests/expected*` · `*Out-File*tests/expected*` · `*cp *tests/expected*` · `*mv *tests/expected*` · `*Remove-Item*tests/expected*`. 패턴은 우회가 쉬워(변수 · 스크립트 안에서 쓰기) **한계**가 있다. ② 그래서 PreToolUse 훅으로 명령 문자열에 `tests/expected`가 들어 있으면 거절. ③ 마지막 보루: 검사 단계에서 `git diff --stat <기준점> -- tests/expected`가 비어 있어야 통과(차이가 있으면 멈춤) |
| H-2 | 처음 한 번 기대값을 쓸 길이 막혀 있나 | **막혀 있다(충돌).** 이번에 `tests/expected/`에 써야 하는데 deny가 Edit · Write를 막는다. 이 폴더는 아직 없다 | 사용자 요청(「이번에만 tests/expected/에 써 줘」) · 같은 deny | 쓰기 직전 deny 한 줄을 사람이 잠깐 풀고, 쓴 뒤 다시 넣고 `git diff`로 확인. 임의로 풀지 않는다 |
| H-3 | 원본 `.venv`를 바꿀 길이 남았나 | **남았다.** `.venv` 쓰기를 막는 규칙이 없다. `pip install`은 ask이고 `*pip install*` 패턴이지만 `pip uninstall` · `pip download` 후 수동 복사 · `Remove-Item .venv` · `python -m ensurepip --upgrade`는 열려 있다 | `.claude/settings.json`(ask에 `*pip install*` · `*-m venv*`만) | deny에 `Edit(.venv/**)` · `*pip uninstall*` · `*Remove-Item*.venv*` · `*rm -rf*.venv*`. 새 가상환경은 `.venv-target`처럼 **다른 이름**으로 만들고(`.gitignore`의 `.venv*/`가 이미 무시함), 이관 명령은 그 파이썬만 부른다 |
| H-4 | 실제 DB(`bakerydemodb`)를 바꿀 길이 남았나 | **남았다.** 개발 설정의 DB 파일이 저장소 루트(`settings/base.py:119`). `manage.py migrate` · `flush` · `loaddata` · `load_initial_data` · `createsuperuser`가 이 파일을 바꾼다. **`runserver`로 검색 화면을 열어도 검색 기록이 쌓인다**(`search/views.py`의 `add_hit`) — 검색 기록 3이 늘어난다. 이 점검 중에도 복사본에서 13으로 늘어난 적이 있다 | `settings/base.py:119` · `search/views.py` · 원본 DB 검색 기록 3(확인) | ① 이관 시험은 `bakerydemodb`를 복사한 파일로만(복사본 경로를 환경에서 지정하는 설정은 앱 코드 변경이므로 사람이 결정). ② ask에 `*manage.py migrate*` · `*flush*` · `*loaddata*` · `*load_initial_data*` · `*createsuperuser*`. ③ `Edit(bakerydemodb)` deny. ④ 이관 전후 `bakerydemodb`의 해시(`Get-FileHash`)를 비교해 바뀌었는지 확인. `manage.py test`는 별도 테스트 DB를 쓰므로 안전 |
| H-5 | 「됐다」를 무엇으로 확인하나 | **정해 두었다(3절).** 단 지금은 테스트가 0개라 2 · 3번을 확인할 수 없다 | 이 문서 3절 · `tests/` 비어 있음 | 요약 줄을 그대로 옮길 때만 「됐다」. 테스트 수가 0이면 `OK`여도 통과로 보지 않는다(`Ran 0 tests`는 실패로 취급). 기능 50개 대비 테스트가 없는 기능을 `featuremap.py check`의 `[G-03]`으로 센다 |
| H-6 | 커밋에 셋업 파일이 끼나 | **현재는 안 낀다.** 셋업 폴더(`..\setup`)는 저장소 밖이다. `.gitignore`가 `.venv*/` · `bakerydemodb` · `.claude/settings.local.json` · `__pycache__`를 무시한다(`git check-ignore -v`로 확인). 남는 위험: `bakerydemo/media`의 변환 이미지, `bakerydemo/collect_static/`(무시됨), 이 키트가 만든 임시 파일(복사한 DB · 스크래치) | `.gitignore:15,23,26` · `git status --short --ignored` | 커밋 전 `git status --short`로 이름을 눈으로 확인하고 `git add`는 경로를 지정한다(`git add -A` 금지). `*.sqlite3` · `db_copy*` · `*.bak`을 `.gitignore`에 더할지는 사람이 정한다. `.claude/settings.json`은 커밋 대상이다(공유 규칙). deny에 `git commit` · `tag` · `push`가 이미 있다 |

## 6. 사람이 정할 것

1. H-1의 ①②③ 중 무엇을 넣을지(최소: ③ 검사 단계의 `git diff`와 ①).
2. H-2: 기대값을 처음 쓰는 순간 deny를 잠깐 푸는 방식으로 할지.
3. H-4: 이관 시험용 DB를 복사본으로 가리키는 방법(앱 설정을 바꾸지 않고 환경변수 `DATABASE_URL`은 이 앱이 읽지 않는다 → 추측: 복사본을 같은 이름으로 별도 폴더에 두고 그 폴더에서 돌리는 방식이 필요).
4. `.gitignore`에 임시 파일 패턴을 더할지.
