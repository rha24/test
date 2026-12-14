"""테스트 장면(Fixture 기반 클래스)과 사례 실행기.

S1 = 원본 서버와 같은 예제 데이터(`load_initial_data`)가 들어 있는 테스트 DB.
미디어 파일은 임시 폴더로 보내 저장소의 bakerydemo/media를 건드리지 않는다.
시각은 고정한다(영업 상태가 지금 시각에 따라 바뀌므로).
"""
import contextlib
import datetime
import io
import json
import shutil
import tempfile
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings

from tests.support.extract import html_snapshot


@contextlib.contextmanager
def frozen(iso):
    real = datetime.datetime
    fixed = real.fromisoformat(iso)

    class FakeDateTime(real):
        @classmethod
        def now(cls, tz=None):
            return fixed

    with mock.patch('bakerydemo.locations.models.datetime', FakeDateTime):
        yield


class BakeryDataTestCase(TestCase):
    """S1: 실제 예제 데이터가 들어 있는 테스트 DB."""

    @classmethod
    def setUpClass(cls):
        cls._media_dir = tempfile.mkdtemp(prefix='bakery-media-')
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()
        try:
            super().setUpClass()
        except BaseException:
            cls._media_override.disable()
            shutil.rmtree(cls._media_dir, ignore_errors=True)
            raise

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            call_command('load_initial_data')

    def setUp(self):
        super().setUp()
        # 서버 오류(500)도 유저가 보는 결과다. 원본이 내는 오류까지 그대로 지키려고 예외를 던지지 않고 받는다
        self.client.raise_request_exception = False

    # ---- 요청 한 번을 유저가 보는 값으로 바꾼다
    def snapshot_response(self, resp):
        snap = {'status': resp.status_code}
        if 300 <= resp.status_code < 400:
            snap['redirect'] = resp['Location']
        ctype = resp.get('Content-Type', '')
        body = resp.content.decode('utf-8') if resp.content else ''
        if 'json' in ctype:
            snap['json'] = json.loads(body)
        elif 'html' in ctype:
            snap.update(html_snapshot(body))
        else:
            snap['lines'] = [line for line in body.splitlines() if line.strip()]
        return snap

    def run_item(self, item, keys, clock):
        from tests.support import actions
        with frozen(clock):
            if item.startswith('action:'):
                return getattr(actions, item[len('action:'):])(self)
            follow = item.startswith('follow:')
            resp = self.client.get(item[len('follow:'):] if follow else item, follow=follow)
            snap = self.snapshot_response(resp)
        return {k: v for k, v in snap.items() if k == 'status' or k in keys}


def key_of(case, item, clock):
    return f'{case.test_id}|{item}' + (f'|{clock}' if len(case.clocks) > 1 else '')
