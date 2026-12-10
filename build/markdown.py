"""Markdown projection of this site's controlled HTML (not a general converter)."""
from html.parser import HTMLParser
import re
from urllib.parse import urljoin

ORIGIN = 'https://eznest.jeezlabs.io/'
HEADINGS = frozenset({'h1', 'h2', 'h3', 'h4', 'h5', 'h6'})
BLOCKS = frozenset({'p', 'summary', 'figcaption'})
SKIP_TAGS = frozenset({'script', 'style', 'noscript', 'template', 'svg'})
WS_RE = re.compile(r'\s+')
MULTI_SPACE_RE = re.compile(r'[ \t]{2,}')
LINE_WS_RE = re.compile(r'[ \t]*\n[ \t]*')
BLANK_LINES_RE = re.compile(r'\n{3,}')


class Markdown(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.skip_depth = 0
        self.output = []
        self.href = None

    def handle_starttag(self, tag, attrs):
        if tag == 'main':
            self.active = True
            return
        if not self.active:
            return
        if tag in SKIP_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        if tag in HEADINGS:
            self.output.append('\n\n' + '#' * int(tag[1]) + ' ')
        elif tag in BLOCKS:
            self.output.append('\n\n')
        elif tag in ('li', 'dt'):
            self.output.append('\n\n- ')
        elif tag == 'dd':
            self.output.append(': ')
        elif tag == 'br':
            self.output.append(' ')
        elif tag == 'a':
            href = dict(attrs).get('href', '').strip()
            if href:
                self.href = urljoin(ORIGIN, href)
                self.output.append('[')

    def handle_endtag(self, tag):
        if tag == 'main':
            self.active = False
            return
        if not self.active:
            return
        if tag in SKIP_TAGS:
            if self.skip_depth:
                self.skip_depth -= 1
            return
        if self.skip_depth:
            return
        if tag == 'a' and self.href is not None:
            self.output.append(f']({self.href})')
            self.href = None
        elif tag in HEADINGS or tag in BLOCKS or tag in ('li', 'dd'):
            self.output.append('\n\n')

    def handle_data(self, data):
        if not self.active or self.skip_depth:
            return
        collapsed = WS_RE.sub(' ', data)
        if collapsed == ' ':
            if self.output and not self.output[-1].endswith((' ', '\t', '\n', '[')):
                self.output.append(' ')
            return
        self.output.append(collapsed)

    def render(self):
        text = MULTI_SPACE_RE.sub(' ', ''.join(self.output))
        text = LINE_WS_RE.sub('\n', text)
        text = BLANK_LINES_RE.sub('\n\n', text).strip()
        return text + '\n' if text else ''
