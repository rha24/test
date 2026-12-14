"""원본(2022 판 + .venv)이 실제로 낸 출력을 기대값 파일로 뽑는다. 처음 한 번만 쓴다.

  $env:CAPTURE_DIR = '<기대값을 둘 폴더>'
  .\.venv\Scripts\python.exe manage.py test tests.capture

CAPTURE_DIR가 없으면 아무 테스트도 만들지 않는다(일반 `manage.py test`에서 돌지 않는다).
뽑은 값을 고쳐 쓰지 않는다. 틀려 보이면 원본에서 다시 뽑는다.
"""
import json
import os
from pathlib import Path

from tests.cases.catalog import ALL
from tests.support.scenes import BakeryDataTestCase, key_of

OUT = os.environ.get('CAPTURE_DIR')


def _build(domain, cases):
    results = {}

    def tearDownClass(cls):
        BakeryDataTestCase.tearDownClass.__func__(cls)
        Path(OUT).mkdir(parents=True, exist_ok=True)
        (Path(OUT) / f'{domain}.json').write_text(
            json.dumps(results, ensure_ascii=False, indent=1, sort_keys=True) + '\n', encoding='utf-8', newline='\n')

    attrs = {'tearDownClass': classmethod(tearDownClass)}
    for case in cases:
        def make(case=case):
            def test(self):
                for item in case.items:
                    for clock in case.clocks:
                        results[key_of(case, item, clock)] = self.run_item(item, case.keys, clock)
            return test
        attrs['test_' + case.test_id.replace('-', '_')] = make()
    return type(f'Capture{domain.title()}', (BakeryDataTestCase,), attrs)


if OUT:
    for _domain, _cases in ALL.items():
        globals()[f'Capture{_domain.title()}'] = _build(_domain, _cases)
