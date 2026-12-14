# 단계별 참조 docs · MCP 추천 보고서

대상: bakerydemo를 Wagtail 2.16 → 8.1 · Django 4.0 → 6 · Python 3.10 → 3.12로 안전하게 올리는 작업(`AGENTS.md`).
이 문서는 **추천만** 담았다. 적용 여부는 읽고 정해 주세요. 지시하기 전에는 설치도, `AGENTS.md` 수정도 하지 않는다.

- 작성일: 2026-12-14
- 근거 표기: **확인** = 검색 결과로 내용을 확인함 / **추측** = 확인하지 못함
- 한계: URL은 검색 결과에 나온 주소만 썼다. 페이지를 직접 열어 보지는 않았다. 적용 전 열어서 최종 확인한다.

---

## 먼저 알아 둘 사실

| 사실 | 상태 | 출처 |
|---|---|---|
| Wagtail 8.1은 Django 5.2 · 6.0 · 6.1, Python 3.11~3.15 지원 → 목표(Django 6 · Python 3.12) 가능 | 확인(2차 자료) | [endoflife.date/wagtail](https://endoflife.date/wagtail) |
| Wagtail 8.1 공식 릴리스 노트가 일부 색인에서 「IN DEVELOPMENT」로 남아 있음 | **미확정** — 공식 8.1 노트를 직접 열어 판 조합을 재확인해야 한다 | [Wagtail 8.0 notes](https://docs.wagtail.org/en/latest/releases/8.0.html) |
| Django 6.0은 Python 3.12~3.14 지원 | 확인 | [Django 6.0 release notes](https://docs.djangoproject.com/en/6.0/releases/6.0/) |
| Pillow는 10.1.0부터 Python 3.12 공식 지원 | 확인 | [Pillow 10.1.0](https://pillow.readthedocs.io/en/stable/releasenotes/10.1.0.html) |
| Wagtail 공식 docs용 MCP는 **없다**. 대신 공식 `llms.txt`가 있다 | 확인 | [llms.txt](https://docs.wagtail.org/en/v7.4/llms.txt) · [블로그](https://wagtail.org/blog/llmstxt-preparing-wagtail-docs-for-ai-tools/) |

---

## 한눈에 보기

| # | 단계 | 필수 docs | MCP · 도구 |
|---|---|---|---|
| 1 | 체크리스트 설계 | Wagtail API v2 설정 · Wagtail 문서 | Playwright MCP (선택) |
| 2 | 테스트 구축 기준 설계 | Django Testing · Wagtail Testing | — |
| 3 | 실제 테스트 구축 | Wagtail Testing · Django Advanced testing | Context7 · Playwright MCP (선택) |
| 4 | 기능-코드-테스트 매핑 | Wagtail llms.txt · Wagtail 모델 문서 | 외부 MCP 불필요 |
| 5 | 하네스 구축 후 점검 | Django 업그레이드 howto | `pip-audit` · `django-upgrade`(CLI) |
| 6 | 안전한 이관 수정 워크플로우 | Wagtail Upgrading · 릴리스 노트 · Django 릴리스 노트 | Context7 (선택) · `pip-audit` |
| 7 | 코드 리뷰 설계 | Django · Wagtail 릴리스 노트 | Playwright MCP (선택) |

MCP 라벨: **선택**(있으면 이득, 없어도 진행 가능) · **비추천**(쓰지 않는 편이 안전). 필수 MCP는 없다.

---

## 1. 체크리스트 설계 시 참고 docs & MCP

**참고**: Wagtail API v2 설정 가이드, Wagtail 공식 문서(8.1), Playwright MCP(선택)

- [Wagtail API v2 configuration](https://docs.wagtail.org/en/stable/advanced_topics/api/v2/configuration.html) — `/api/v2/pages/` 응답은 `api_fields`로 정해진다. 「항목 이름과 값이 그대로」 기능을 체크리스트에 정확히 쓰려면 어떤 필드가 공개인지 알아야 한다.
- [Wagtail 문서 홈](https://docs.wagtail.org/en/stable/) — 홈 · 블로그 · 빵 · 매장 · 문의 페이지 유형이 어떤 동작을 하는지 용어를 맞춘다. 요청서 용어와 코드 용어를 잇는 용도다.
- [Playwright MCP](https://playwright.dev/mcp/introduction) (선택) — 지금 사이트에서 ☰ 메뉴 · 태그 필터 같은 화면 동작을 실제로 보고 「정답 데이터셋」을 만들 수 있다. 한계: 공식 문서가 코딩 에이전트에는 CLI 방식도 권한다(확인). 이 단계에서는 `curl`과 Django 테스트 클라이언트만으로도 대부분 충분하다(추측).

## 2. 테스트 구축 기준 설계 시 참고 docs & MCP

**참고**: Django Testing 문서, Wagtail Testing 문서. MCP 없음.

- [Wagtail Testing](https://docs.wagtail.org/en/stable/advanced_topics/testing.html) — 페이지 테스트의 표준 도구(`WagtailPageTestCase`)와 폼 데이터 도우미가 정리돼 있다. 「공통 도우미 한 번만 구현」 원칙의 기준이 된다.
- [Django 6.0 Advanced testing](https://django.readthedocs.io/en/6.0.x/topics/testing/advanced.html) — 요청 팩토리 · 테스트 DB 구성 설명. 「테스트는 별도 DB」 규칙의 근거다.
- 주의(확인): `--parallel`에서 `subTest`는 실패 보고 때 직렬화 문제가 있었던 이력이 있다([Django #36308](https://code.djangoproject.com/ticket/36308), 미재현으로 종료). 파라미터화를 `subTest`로 할 때 병렬 실행 여부를 기준에 적어 둔다.

## 3. 실제 테스트 구축 시 참고 docs & MCP

**참고**: Wagtail Testing 문서, Context7 MCP(선택), Playwright MCP(선택)

- [Wagtail Testing](https://docs.wagtail.org/en/stable/advanced_topics/testing.html) — 문의 폼 제출(`nested_form_data`) · 페이지 생성(`assertCanCreate`)을 쓰는 방법이 있다. 「문의를 보내면 감사 화면」 테스트에 직접 쓴다.
- [Context7 MCP](https://github.com/upstash/context7) (선택) — 라이브러리 문서를 버전 기준으로 즉시 조회한다. 2.16 시절 API와 8.1 API가 다른 곳에서 틀린 코드를 쓸 위험을 줄인다. 한계: Node 18+ 필요, 사용 한도는 확인 못 함(추측).
- Playwright MCP (선택) — 「좁은 화면에서 ☰ 단추로 메뉴가 열린다」는 서버 테스트(Django Client)로는 확인할 수 없다. 이 기능만 브라우저가 필요하다. 이 한 기능 때문에 MCP를 설치할지는 판단 지점이다.

## 4. 체크리스트 기반 기능-코드-테스트 매핑 시 참고 docs & MCP

**참고**: Wagtail `llms.txt`, Wagtail 모델 문서. **외부 MCP는 필요 없다.**

- [Wagtail llms.txt](https://docs.wagtail.org/en/v7.4/llms.txt) — 공식이 AI용으로 만든 문서 색인이다. 기능이 쓰는 Wagtail 클래스(Page · search · 태그)를 문서와 연결하는 데 쓴다.
- 매핑의 핵심은 **이 저장소 코드**(`bakerydemo/*/models.py` · 템플릿)다. 저장소 검색(`Grep`)이 가장 정확하고 외부 도구가 더할 것이 없다.
- 서드파티 [wagtail-mcp](https://pypi.org/project/wagtail-mcp/)는 **비추천** — Wagtail API를 모델이 호출하는 도구 모음이라, 「DB 데이터 그대로」 원칙에 쓰기 위험을 들여온다(확인: 소개 문구 기준. 쓰기 가능 여부는 추측).

## 5. 하네스 구축 완료 후 점검 시 참고 docs & MCP

**참고**: Django 업그레이드 howto. 도구: `pip-audit` · `django-upgrade`(둘 다 CLI, MCP 아님)

- [Django: How to upgrade](https://docs.djangoproject.com/en/stable/howto/upgrade-version/) — 공식 절차는 「경고를 먼저 해결(`-Wa`) → 전체 테스트」다. 이관 전에 지금 판에서 경고를 모아 두면 이관 때 원인이 섞이지 않는다.
- [pip-audit](https://pypi.org/project/pip-audit) — 알려진 취약점을 스캔한다. 현재 100건 이상 → 이관 후 감소를 숫자로 보이는 데 쓴다. 한계: 악성 패키지는 막지 못한다(확인).
- [django-upgrade](https://pypi.org/project/django-upgrade) — 목표 버전을 주면 코드를 자동 변환한다. 이 단계에서는 **변경하지 않고 범위만 본다**(파일을 고치므로 실행 전 확인 필요). 모델이 바뀌면 마이그레이션 점검이 필요하다고 안내한다(확인).

## 6. 안전한 이관을 위한 단계별 수정 워크플로우 시 참고 docs & MCP

**참고**: Wagtail Upgrading · 릴리스 노트, Django 릴리스 노트, Pillow 릴리스 노트, Context7(선택), `pip-audit`

- [Wagtail Upgrading](https://docs.wagtail.org/en/stable/releases/upgrading.html) — 판마다 함께 쓸 수 있는 Django · Python 조합 표가 있다(확인: 6.3 판 문서에서 확인. stable 주소는 직접 못 봄). 조합 표를 근거로 목표 판을 확정한다.
- Wagtail 릴리스 노트 [5.0](https://docs.wagtail.org/en/v7.4/releases/5.0.html.md) · [5.2 LTS](https://docs.wagtail.org/en/v7.4/releases/5.2.html.md) · [6.0](https://docs.wagtail.org/en/v7.4/releases/6.0.html.md) — 2.16 → 8.1 사이 제거 · 변경 목록이다. 5.0 노트는 「3.0에서 deprecated된 것이 많으니 4.1 LTS를 먼저 거치길 권한다」고 한다(확인). **한 번에 올리다 막히면 4.1 → 5.2 → 8.1로 나눠 올리는 근거**다.
- [Django 6.0 release notes](https://docs.djangoproject.com/en/6.0/releases/6.0/) · [Pillow 10.1.0](https://pillow.readthedocs.io/en/stable/releasenotes/10.1.0.html) — 묶인 의존성 풀이용. Pillow를 올려야 3.12가 되고, 그러려면 Wagtail을 올려야 한다는 연쇄를 문서로 설명한다.
- Context7 (선택) · `pip-audit` — 수정 중 API 변경 확인과 취약점 감소 확인.

## 7. 코드 리뷰 설계 시 참고 docs & MCP

**참고**: Django · Wagtail 릴리스 노트(제거 목록 대조), Playwright MCP(선택), 내장 `/code-review`

- Django 6.0 · Wagtail 릴리스 노트의 「제거 · 호환성 깨짐」 절을 리뷰 체크 항목으로 쓴다. 「문서에 제거로 적힌 API를 아직 쓰는가」를 근거 있게 점검한다.
- Playwright MCP (선택) — 원본 화면과 이관 후 화면을 같은 순서로 열어 비교한다. 「화면이 원본과 같다」는 완료 조건에 직접 대응한다. 한계: 시각 비교 자동화는 따로 설계해야 한다(추측).
- 내장 `/code-review` — 별도 설치가 필요 없다. 기준점 태그와의 diff를 보는 데 쓴다.

---

## 판단 포인트 (사람이 정할 것)

| # | 판단 | 추천 |
|---|---|---|
| 1 | Playwright MCP 설치 | 「☰ 메뉴가 열린다」 1건 때문이라면 설치 가치 낮음. 화면 비교(단계 7)까지 쓸 거면 설치 |
| 2 | Context7 MCP 설치 | 이관 중 API 확인이 잦을 것이라 설치 가치 있음. 단, 공식 릴리스 노트로 대체 가능 |
| 3 | wagtail-mcp | 설치하지 않는다 |
| 4 | 판을 한 번에 올릴지 나눌지 | 일단 한 번에 시도 → 막히면 5.2 LTS를 거쳐 나눔(문서 근거 6단계) |
| 5 | 8.1 노트 직접 확인 | 적용 전에 공식 8.1 릴리스 노트를 열어 지원 조합을 재확인 |

## 적용 시 할 일 (지시하면 진행)

1. 고른 MCP 설치(`claude mcp add …`) — 설치 전에 명령을 보여 드리고 확인받는다.
2. `AGENTS.md`에 「단계별 참조 URL」 항목을 추가하고 위 URL의 핵심 내용을 단계에 매핑한다.
3. 이후 설계는 그 URL을 기준으로 진행한다.
