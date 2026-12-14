"""요청 한 번으로 안 되는 시나리오(여러 단계 · DB에 남는 결과). 결과는 JSON으로 바뀔 수 있는 값만 돌려준다.
Case.items에 `action:함수이름`으로 쓴다. 기대값은 원본이 낸 값이다.
"""
import json

from django.apps import apps

from tests.support.compat import Collection, Document, FormSubmission, Image, Page, Query, Site, Tag

CONTACT_OK = {'subject': 'Hello', 'your_name': 'Kim', 'your_email': 'kim@example.com',
              'purpose': 'Question', 'body': 'Do you have bread?'}


def _texts(snap):
    return snap.get('text', [])


def draft_hidden(tc):
    """공개를 끈 페이지가 화면 · 검색 · API · 목록에서 모두 빠진다."""
    page = Page.objects.get(slug='wild-yeast')

    def look():
        out = {}
        out['detail_status'] = tc.client.get('/blog/wild-yeast/').status_code
        out['blog_index_links'] = [lk[0] for lk in tc.snapshot_response(tc.client.get('/blog/'))['links']
                                   if 'yeast' in lk[1]]
        out['search_links'] = [lk[0] for lk in tc.snapshot_response(tc.client.get('/search/?q=yeast'))['links']
                               if 'yeast' in lk[1]]
        out['api_total'] = tc.client.get('/api/v2/pages/').json()['meta']['total_count']
        out['api_detail_status'] = tc.client.get('/api/v2/pages/%d/' % page.id).status_code
        return out

    before = look()
    page.unpublish()
    return {'before': before, 'after': look()}


def contact_valid(tc):
    n = FormSubmission.objects.count()
    resp = tc.client.post('/contact-us/', CONTACT_OK)
    snap = tc.snapshot_response(resp)
    subs = list(FormSubmission.objects.order_by('id'))
    data = subs[-1].form_data if subs else {}
    if isinstance(data, str):
        data = json.loads(data)
    return {'status': snap['status'], 'title': snap['title'], 'text': snap['text'],
            'submissions_before': n, 'submissions_after': len(subs), 'saved': dict(sorted(data.items()))}


def contact_invalid(tc):
    n = FormSubmission.objects.count()
    out = {}
    for name, data in (('empty', {}),
                       ('bad_email', dict(CONTACT_OK, your_email='nope')),
                       ('no_body', {k: v for k, v in CONTACT_OK.items() if k != 'body'})):
        snap = tc.snapshot_response(tc.client.post('/contact-us/', data))
        out[name] = {'status': snap['status'], 'title': snap['title'], 'text': snap['text']}
    out['submissions_added'] = FormSubmission.objects.count() - n
    return out


def search_history(tc):
    """검색하면 검색어와 횟수가 쌓인다."""
    before = {q.query_string: q.hits for q in Query.objects.all()}
    for q in ('bread', 'bread', 'Bread', 'zzzz-nothing', ''):
        tc.client.get('/search/', {'q': q} if q else {})
    after = {q.query_string: q.hits for q in Query.objects.all()}
    return {'before': dict(sorted(before.items())), 'after': dict(sorted(after.items()))}


def data_counts(tc):
    """DB의 페이지 · 이미지 · 참조 데이터가 그대로다."""
    def n(app, model):
        return apps.get_model(app, model).objects.count()

    pages = [[p.url_path, p.title, p.content_type.model, p.live]
             for p in Page.objects.select_related('content_type').order_by('path')]
    return {
        'pages': n('wagtailcore', 'page'), 'pages_live': Page.objects.filter(live=True).count(),
        'images': Image.objects.count(), 'documents': Document.objects.count(),
        'collections': {c.name: Image.objects.filter(collection=c).count() for c in Collection.objects.order_by('name')},
        'sites': [[s.hostname, s.port, s.is_default_site, s.root_page_id] for s in Site.objects.all()],
        'blog_pages': n('blog', 'BlogPage'), 'bread_pages': n('breads', 'BreadPage'),
        'location_pages': n('locations', 'LocationPage'), 'tags': Tag.objects.count(),
        'countries': n('breads', 'Country'), 'bread_types': n('breads', 'BreadType'),
        'ingredients': n('breads', 'BreadIngredient'), 'people': n('base', 'People'),
        'footer_text': n('base', 'FooterText'), 'form_submissions': FormSubmission.objects.count(),
        'search_queries': Query.objects.count(), 'page_list': pages,
    }


def reading_data(tc):
    """빵마다 원산지 · 종류 · 재료, 블로그 글의 태그 · 저자, 매장 영업시간을 DB에서 읽은 값."""
    breads = apps.get_model('breads', 'BreadPage').objects.order_by('slug')
    blogs = apps.get_model('blog', 'BlogPage').objects.order_by('slug')
    locs = apps.get_model('locations', 'LocationPage').objects.order_by('slug')
    return {
        'breads': [[b.slug, b.origin.title if b.origin else None, b.bread_type.title if b.bread_type else None,
                    sorted(i.name for i in b.ingredients.all())] for b in breads],
        'blogs': [[b.slug, str(b.date_published), sorted(t.name for t in b.tags.all()),
                   sorted(str(r.people) for r in b.blog_person_relationship.all())] for b in blogs],
        'locations': [[x.slug, x.address, x.lat_long,
                       [[h.day, str(h.opening_time), str(h.closing_time)] for h in x.hours_of_operation.all()]]
                      for x in locs],
    }
