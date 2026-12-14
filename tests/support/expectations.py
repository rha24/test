"""기대값 읽기와 사례 → 테스트 만들기.

기대값 폴더는 tests/expected/ (환경변수 TEST_EXPECTED_DIR로 바꿀 수 있다: 기대값을 쓰기 전 확인용).
테스트는 기대값을 읽기만 한다. 쓰는 일은 tests/capture.py(원본에서 처음 한 번)뿐이다.
"""
import json
import os
from pathlib import Path

from tests.support.scenes import key_of

_cache = {}


def expected_dir():
    return Path(os.environ.get('TEST_EXPECTED_DIR') or Path(__file__).resolve().parent.parent / 'expected')


def load_expected(domain):
    path = expected_dir() / f'{domain}.json'
    if path not in _cache:
        _cache[path] = json.loads(path.read_text(encoding='utf-8')) if path.exists() else None
    return _cache[path]


def _make(case):
    def test(self):
        exp = load_expected(case.domain)
        self.assertIsNotNone(exp, f'기대값 파일 없음: {expected_dir() / (case.domain + ".json")}')
        for item in case.items:
            for clock in case.clocks:
                key = key_of(case, item, clock)
                with self.subTest(key=key):
                    self.assertIn(key, exp, '기대값에 이 사례가 없다(원본에서 뽑지 않았다)')
                    self.assertEqual(self.run_item(item, case.keys, clock), exp[key])
    test.__doc__ = f'{case.test_id} {"/".join(case.features)} — {case.given}: {case.when} → {case.then}'
    return test


def add_tests(test_class, cases):
    for case in cases:
        setattr(test_class, 'test_' + case.test_id.replace('-', '_'), _make(case))
