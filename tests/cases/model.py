"""사례(Case) 정의. Django를 import하지 않는다 (TEST_STANDARD).

items: '/'로 시작하면 GET 요청(쿼리 포함), 'follow:/…'는 이동을 따라간 최종 화면, 'action:이름'은 support/actions.py의 함수.
keys:  비교할 것. 기본은 화면 글 · 링크. 기대값은 원본(2022 판)이 실제로 낸 출력이다.
note:  원본의 버그를 지키는 사례는 note에 「원본 버그」라고 적는다.
"""
from dataclasses import dataclass, field
from typing import Tuple

DEFAULT_CLOCK = '2022-04-13T12:00:00'  # 수요일. 시각에 따라 바뀌는 값(영업 상태)을 고정한다
PAGE_KEYS = ('status', 'redirect', 'title', 'meta', 'text', 'links')


@dataclass(frozen=True)
class Case:
    test_id: str
    features: Tuple[str, ...]
    kind: str               # NORMAL · BELOW · EDGE · ABOVE · INVALID · MISSING · STATE
    given: str
    when: str
    then: str
    items: Tuple[str, ...]
    keys: Tuple[str, ...] = PAGE_KEYS
    clocks: Tuple[str, ...] = (DEFAULT_CLOCK,)
    evidence: str = '확인'  # 확인 · 코드 · 의심
    note: str = ''

    @property
    def domain(self):
        return self.test_id.split('-')[1].lower()
