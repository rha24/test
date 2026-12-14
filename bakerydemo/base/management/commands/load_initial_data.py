import json
import os
import tempfile

from django.conf import settings
from django.core.files.storage import default_storage, FileSystemStorage
from django.core.management.base import BaseCommand
from django.core.management import call_command

from wagtail.models import Locale, Page, Site


class Command(BaseCommand):
    def _copy_files(self, local_storage, path):
        """
        Recursively copy files from local_storage to default_storage. Used
        to automatically bootstrap the media directory (both locally and on
        cloud providers) with the images linked from the initial data (and
        included in MEDIA_ROOT).
        """
        directories, file_names = local_storage.listdir(path)
        for directory in directories:
            self._copy_files(local_storage, path + directory + '/')
        for file_name in file_names:
            with local_storage.open(path + file_name) as file_:
                default_storage.save(path + file_name, file_)

    def handle(self, **options):
        fixtures_dir = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')
        fixture_file = os.path.join(fixtures_dir, 'bakerydemo.json')

        print("Copying media files to configured storage...")
        local_storage = FileSystemStorage(os.path.join(fixtures_dir, 'media'))
        self._copy_files(local_storage, '')  # file storage paths are relative

        # Wagtail creates default Site and Page instances during install, but we already have
        # them in the data load. Remove the auto-generated ones.
        if Site.objects.filter(hostname='localhost').exists():
            Site.objects.get(hostname='localhost').delete()
        if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
            Page.objects.get(title='Welcome to your new Wagtail site!').delete()

        # Wagtail 6부터 검색 기록 모델이 wagtailsearch에서 wagtailsearchpromotions로 옮겨졌다.
        # 초기 데이터 파일은 그대로 두고, 읽을 때만 모델 이름을 바꿔서 적재한다.
        with open(fixture_file, encoding='utf-8') as f:
            records = json.load(f)
        renamed = {'wagtailsearch.query': 'wagtailsearchpromotions.query',
                   'wagtailsearch.querydailyhits': 'wagtailsearchpromotions.querydailyhits'}
        # 페이지 권한은 permission_type(문자열) 대신 Django 권한(permission)을 가리킨다. Wagtail의 이전 마이그레이션과 같은 대응.
        permission_codenames = {'add': 'add_page', 'edit': 'change_page', 'publish': 'publish_page',
                                'bulk_delete': 'bulk_delete_page', 'lock': 'lock_page', 'unlock': 'unlock_page'}
        # 페이지는 언어(locale)를 가져야 한다. 초기 데이터 파일에는 없으므로 기본 언어를 붙인다.
        default_locale_pk = Locale.get_default().pk
        for record in records:
            if record['model'] == 'wagtailcore.page':
                record['fields'].setdefault('locale', default_locale_pk)
            record['model'] = renamed.get(record['model'], record['model'])
            if record['model'] == 'wagtailcore.grouppagepermission':
                permission_type = record['fields'].pop('permission_type')
                record['fields']['permission'] = [permission_codenames[permission_type], 'wagtailcore', 'page']
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_fixture = os.path.join(tmp_dir, 'bakerydemo.json')
            with open(tmp_fixture, 'w', encoding='utf-8') as f:
                json.dump(records, f)
            call_command('loaddata', tmp_fixture, verbosity=0)
        call_command('update_index', verbosity=0)

        print("Awesome. Your data is loaded! The bakery's doors are almost ready to open...")
