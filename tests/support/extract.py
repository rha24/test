"""HTML에서 유저가 보는 것만 꺼낸다: 글 · 순서 · 링크 (표준 라이브러리만, Django 없음).
태그 모양 · 속성 · 내부 부품이 바뀌어도 글과 링크가 같으면 같은 결과다.
"""
import re
from html.parser import HTMLParser

VOID = {'img', 'br', 'hr', 'input', 'meta', 'link', 'source', 'area', 'base', 'col', 'embed', 'param', 'track', 'wbr'}
SKIP = {'script', 'style', 'noscript', 'template', 'head'}
BLOCK = {'p', 'div', 'li', 'ul', 'ol', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'section', 'article', 'header', 'footer',
         'nav', 'main', 'table', 'tr', 'td', 'th', 'form', 'blockquote', 'figure', 'figcaption', 'label', 'select',
         'option', 'textarea', 'button', 'dl', 'dt', 'dd', 'aside', 'pre', 'br', 'hr', 'body'}
WS = re.compile(r'\s+')
# 변환 이미지 파일 이름 끝에 저장소가 붙이는 무작위 7글자(_sGhZSC8)는 실행마다 달라 유저가 보는 값이 아니다
STORAGE_SUFFIX = re.compile(r'(\.(?:width|height|fill|max|min|scale|original)[-\w]*?)_[A-Za-z0-9]{7}(\.\w+)$')


def norm(s):
    return WS.sub(' ', s).strip()


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.meta = '', ''
        self.lines, self.links, self.images, self.controls, self.forms = [], [], [], [], []
        self._buf, self._stack, self._skip, self._in_title = [], [], 0, False
        self._link = None
        self._form = None

    def _flush(self):
        t = norm(''.join(self._buf))
        if t:
            self.lines.append(t)
        self._buf = []

    def handle_starttag(self, tag, attrs):
        a = {k: (v or '') for k, v in attrs}
        if tag == 'title':
            self._in_title = True
        if tag == 'meta' and a.get('name') == 'description':
            self.meta = norm(a.get('content', ''))
        if tag in SKIP:
            self._skip += 1
        if self._skip:
            if tag not in VOID:
                self._stack.append((tag, a.get('class', '')))
            return
        if tag in BLOCK:
            self._flush()
        if tag == 'a' and 'href' in a:
            active = any('active' in c.split() for t, c in self._stack if t in ('li', 'a')) or 'active' in a.get('class', '').split()
            self._link = {'href': a['href'], 'text': [], 'active': active}
        if tag == 'img':
            self.images.append([norm(a.get('alt', '')), STORAGE_SUFFIX.sub(r'\1\2', a.get('src', ''))])
        if 'data-toggle' in a or 'data-target' in a or a.get('id') == 'main-navigation':
            self.controls.append([tag, a.get('id', ''), a.get('data-toggle', ''), a.get('data-target', ''),
                                  a.get('aria-expanded', '')])
        if tag == 'form':
            self._form = {'action': a.get('action', ''), 'method': a.get('method', 'get').lower(), 'fields': []}
            self.forms.append(self._form)
        if tag in ('input', 'textarea', 'select') and self._form is not None:
            if a.get('name') and a.get('name') != 'csrfmiddlewaretoken':
                self._form['fields'].append([tag, a.get('type', ''), a['name'], 'required' in a])
        if tag not in VOID:
            self._stack.append((tag, a.get('class', '')))

    def handle_endtag(self, tag):
        if tag == 'title':
            self._in_title = False
        if tag in VOID:
            return
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == tag:
                del self._stack[i:]
                break
        if tag in SKIP and self._skip:
            self._skip -= 1
            return
        if self._skip:
            return
        if tag == 'a' and self._link is not None:
            self.links.append([norm(''.join(self._link['text'])), self._link['href'], self._link['active']])
            self._link = None
        if tag == 'form':
            self._form = None
        if tag in BLOCK:
            self._flush()

    def handle_data(self, data):
        if self._in_title:
            self.title += data
            return
        if self._skip:
            return
        self._buf.append(data)
        if self._link is not None:
            self._link['text'].append(data)


def html_snapshot(html):
    p = _Parser()
    p.feed(html)
    p.close()
    p._flush()
    return {'title': norm(p.title), 'meta': p.meta, 'text': p.lines, 'links': p.links, 'images': p.images,
            'controls': p.controls, 'forms': p.forms}
