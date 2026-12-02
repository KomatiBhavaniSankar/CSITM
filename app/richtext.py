"""Rich text (HTML from the admin editor): an allow-list sanitizer and helpers.

Only a small set of formatting tags survives; every attribute except a few
checked ones (href, src, alt) is dropped, and anything executable (script,
style, event handlers, javascript: URLs, iframes, forms ...) is removed.
Run on save and again on render, so hand-edited content.json is safe too.
"""
from __future__ import annotations

import html
import re
from html.parser import HTMLParser

ALLOWED = {"p", "br", "strong", "em", "u", "s", "h2", "h3", "h4", "ul", "ol", "li",
           "a", "blockquote", "hr", "img", "figure", "figcaption", "sub", "sup", "code", "pre"}
RENAME = {"b": "strong", "i": "em", "strike": "s", "del": "s", "ins": "u", "div": "p", "h1": "h2",
          "h5": "h4", "h6": "h4", "section": "p", "article": "p"}
VOID = {"br", "hr", "img"}
DROP_WITH_CONTENT = {"script", "style", "iframe", "object", "embed", "noscript", "template", "svg",
                     "math", "head", "title", "textarea", "select", "button", "form"}
BLOCK = {"p", "h2", "h3", "h4", "ul", "ol", "li", "blockquote", "figure", "pre"}
SAFE_HREF = re.compile(r"^(https?://|mailto:|tel:|/(?!/)|#)", re.I)
SAFE_SRC = re.compile(r"^(https://|http://|/uploads/)", re.I)


class _Cleaner(HTMLParser):
    def __init__(self, normalize_src=None):
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.stack: list[str] = []
        self.skip = 0                       # inside a dropped element
        self.normalize_src = normalize_src or (lambda s: s)

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in DROP_WITH_CONTENT:
            self.skip += 1
            return
        if self.skip:
            return
        tag = RENAME.get(tag, tag)
        if tag not in ALLOWED:
            return                          # unwrap: keep the text, drop the tag (span, font, ...)
        a = dict((k.lower(), (v or "").strip()) for k, v in attrs)
        attr = ""
        if tag == "a":
            href = a.get("href", "")
            if not SAFE_HREF.match(href):
                return
            attr = f' href="{html.escape(href, quote=True)}"'
            if href.lower().startswith("http"):
                attr += ' target="_blank" rel="noopener noreferrer"'
        elif tag == "img":
            src = self.normalize_src(a.get("src", ""))
            if not SAFE_SRC.match(src):
                return
            attr = f' src="{html.escape(src, quote=True)}" alt="{html.escape(a.get("alt", ""), quote=True)}" loading="lazy"'
        if tag in ("p", "h2", "h3", "h4", "ul", "ol", "blockquote", "figure", "pre") and self.stack and self.stack[-1] in ("p", "h2", "h3", "h4"):
            self._close_top()               # a block can't sit inside a paragraph/heading: end it first
        if tag == "p" and self.stack and self.stack[-1] == "li":
            return                          # paragraphs inside list items: keep the text, skip the <p>
        if tag == "li":
            lists = [i for i, t in enumerate(self.stack) if t in ("ul", "ol", "li")]
            if lists and self.stack[lists[-1]] == "li":   # <li>a<li>b : close the previous item
                while self.stack and self.stack[-1] != "li":
                    self._close_top()
                self._close_top()
            elif not lists:
                self.out.append("<ul>")
                self.stack.append("ul")
        self.out.append(f"<{tag}{attr}>")
        if tag not in VOID:
            self.stack.append(tag)

    def _close_top(self):
        self.out.append(f"</{self.stack.pop()}>")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        t = RENAME.get(tag.lower(), tag.lower())
        if t not in VOID and self.stack and self.stack[-1] == t:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in DROP_WITH_CONTENT:
            self.skip = max(self.skip - 1, 0)
            return
        if self.skip:
            return
        tag = RENAME.get(tag, tag)
        if tag not in self.stack:
            return
        while self.stack:                   # close anything left open inside it
            t = self.stack.pop()
            self.out.append(f"</{t}>")
            if t == tag:
                break

    def handle_data(self, data):
        if not self.skip:
            self.out.append(html.escape(data, quote=False))

    def result(self) -> str:
        while self.stack:
            self.out.append(f"</{self.stack.pop()}>")
        s = "".join(self.out)
        s = re.sub(r"<(p|h2|h3|h4|li|blockquote|strong|em|u|s)>(\s|&nbsp;|\xa0|<br>)*</\1>", "", s)  # empty blocks
        s = re.sub(r"(<br>\s*){3,}", "<br><br>", s)
        return s.strip()


def sanitize(value: str, normalize_src=None) -> str:
    if not value:
        return ""
    c = _Cleaner(normalize_src)
    c.feed(value)
    c.close()
    return c.result()


def plain_to_html(text: str) -> str:
    """Older plain-text content: blank-line/new-line paragraphs, '- ' lines as bullet lists."""
    if not text:
        return ""
    if re.search(r"</?(p|ul|ol|h2|h3|strong|em|br)\b", text):
        return text
    out, items = [], []
    for line in text.replace("\r", "").split("\n"):
        s = line.strip()
        if s.startswith(("- ", "• ", "* ")):
            items.append(f"<li>{html.escape(s[2:].strip())}</li>")
            continue
        if items:
            out.append("<ul>" + "".join(items) + "</ul>")
            items = []
        if s:
            out.append(f"<p>{html.escape(s)}</p>")
    if items:
        out.append("<ul>" + "".join(items) + "</ul>")
    return "".join(out)


def to_text(value: str) -> str:
    """HTML -> plain text (search index, meta descriptions, .ics)."""
    if not value:
        return ""
    s = re.sub(r"<(br|/p|/li|/h[2-4]|/blockquote)\s*/?>", "\n", value, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    return re.sub(r"[ \t]+", " ", re.sub(r"\n\s*\n+", "\n", s)).strip()


IMG_SRC = re.compile(r'(<img\b[^>]*\bsrc=")(/uploads/[^"]+)(")', re.I)


def rewrite_srcs(value: str, resolve) -> str:
    """Stored '/uploads/x' image sources -> the URL the browser loads (local or S3)."""
    return IMG_SRC.sub(lambda m: m.group(1) + html.escape(resolve(html.unescape(m.group(2))), quote=True) + m.group(3), value or "")


def remove_image(value: str, ref: str) -> str:
    """Drop <img> tags (and an empty <figure> around them) that point at a deleted image."""
    pat = re.compile(r'<img\b[^>]*\bsrc="' + re.escape(html.escape(ref, quote=True)) + r'"[^>]*>', re.I)
    s = pat.sub("", value or "")
    return re.sub(r"<figure>\s*(<figcaption>.*?</figcaption>)?\s*</figure>", "", s, flags=re.S)
