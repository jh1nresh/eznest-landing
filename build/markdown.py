"""Markdown projection of this site's controlled HTML (not a general converter)."""
from html.parser import HTMLParser
import re
from urllib.parse import urljoin

ORIGIN = 'https://eznest.jeezlabs.io/'


class Markdown(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.output = []
        self.href = None

    def handle_starttag(self, tag, attrs):
        if tag == 'main':
            self.active = True
        if not self.active:
            return
        attrs = dict(attrs)
        if tag in ('h1', 'h2', 'h3'):
            self.output.append('\n\n' + '#' * int(tag[1]) + ' ')
        elif tag in ('p', 'summary', 'figcaption'):
            self.output.append('\n\n')
        elif tag in ('li', 'dt'):
            self.output.append('\n\n- ')
        elif tag == 'dd':
            self.output.append(': ')
        elif tag == 'br':
            self.output.append(' ')
        elif tag == 'a':
            self.href = urljoin(ORIGIN, attrs['href'])
            self.output.append('[')

    def handle_endtag(self, tag):
        if tag == 'main':
            self.active = False
        if not self.active:
            return
        if tag == 'a' and self.href:
            self.output.append(f']({self.href}) ')
            self.href = None
        elif tag in ('h1', 'h2', 'h3', 'p', 'li', 'dd', 'summary', 'figcaption'):
            self.output.append('\n\n')

    def handle_data(self, data):
        if self.active and data.strip():
            self.output.append(re.sub(r'\s+', ' ', data))

    def render(self):
        text = re.sub(r'[ \t]*\n[ \t]*', '\n', ''.join(self.output))
        return re.sub(r'\n{3,}', '\n\n', text).strip() + '\n'
