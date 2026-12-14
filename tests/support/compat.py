"""판에 따라 달라지는 import는 여기에만 둔다 (TEST_STANDARD I-규칙).
올리는 동안 고쳐도 되는 테스트 파일은 이 파일뿐이다(D-1 승인 시)."""
try:  # Wagtail 3.0 이상
    from wagtail.models import Collection, Page, Site
except ImportError:  # Wagtail 2.x
    from wagtail.core.models import Collection, Page, Site

from wagtail.contrib.forms.models import FormSubmission
from wagtail.documents.models import Document
from wagtail.images.models import Image
try:  # Wagtail 6 이상: 검색 기록이 search_promotions 앱으로 옮겨짐
    from wagtail.contrib.search_promotions.models import Query
except ImportError:
    from wagtail.search.models import Query
from taggit.models import Tag

__all__ = ['Collection', 'Page', 'Site', 'FormSubmission', 'Document', 'Image', 'Query', 'Tag']
