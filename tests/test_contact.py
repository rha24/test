from tests.cases.catalog import ALL
from tests.support.expectations import add_tests
from tests.support.scenes import BakeryDataTestCase


class ContactTests(BakeryDataTestCase):
    """contact 영역의 기능 중심 테스트(S1 = 원본과 같은 예제 데이터)."""


add_tests(ContactTests, ALL['contact'])
