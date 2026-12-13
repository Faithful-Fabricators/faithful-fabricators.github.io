"""Build ff-annual-report.js (a Wix custom element) from index.html in this folder.

Run:  python3 build-element.py
Then commit both files. Wix loads the element; the standalone index.html is a
search-engine-hidden copy that points to the Wix page.
"""
import json, pathlib, re

HERE = pathlib.Path(__file__).parent
BASE = 'https://faithful-fabricators.github.io/annual-report-2026/'
WIX_URL = 'https://www.faithfulfabricators.org/annual-report-2026'
TAG = 'ff-annual-report'

page = (HERE / 'index.html').read_text()

# 1. standalone copy: tell search engines the Wix page is the real one
if 'name="robots"' not in page:
    page = page.replace('<meta charset="utf-8">',
        '<meta charset="utf-8">\n<meta name="robots" content="noindex">\n'
        f'<link rel="canonical" href="{WIX_URL}">', 1)
    (HERE / 'index.html').write_text(page)

css = re.search(r'<style>(.*?)</style>', page, re.S).group(1)
body = re.search(r'<body>(.*?)<script>', page, re.S).group(1)
js = re.search(r'<script>(.*?)</script>', page, re.S).group(1)
fonts = re.search(r'<link href="(https://fonts.googleapis.com/css2[^"]+)"', page).group(1)

# 2. CSS: scope page-wide rules to the element; Wix pages are light only
def sub(pat, rep, s, n=1):
    out, k = re.subn(pat, rep, s)
    assert k >= n, pat
    return out
css = sub(r':root\{color-scheme:light dark;', ':host{display:block;color-scheme:light;', css)
css = sub(r':root\[data-theme=light\]\{color-scheme:light\}:root\[data-theme=dark\]\{color-scheme:dark\}\n?', '', css)
css = sub(r'html\{scroll-padding-top:16px\}\n?', '', css)
css = sub(r'(?m)^body\{', '.ffr{', css)
css = sub(r'html\.js ', '.ffr.js ', css, 2)

# 3. HTML: absolute media URLs; outside links open in the whole window
body = re.sub(r'(src|poster)="((?:img|vid)/[^"]+)"', lambda m: f'{m.group(1)}="{BASE}{m.group(2)}"', body)
body = re.sub(r'<a ([^>]*href="https?://[^"]+")', r'<a target="_top" \1', body)

# 4. script: work inside the element's shadow root
for a, b in [
    ("document.documentElement.classList.add('js')", "wrap.classList.add('js')"),
    ("document.addEventListener('click'", "root.addEventListener('click'"),
    ("document.getElementById(", "root.getElementById("),
    ("document.querySelectorAll(", "root.querySelectorAll("),
    ("document.body.offsetHeight", "wrap.offsetHeight"),
    ("document.body.appendChild(strips)", "wrap.appendChild(strips)"),
    ("observe(document.body)", "observe(wrap)"),
]:
    assert a in js, a
    js = js.replace(a, b)
assert 'document.body' not in js

out = f'''// Faithful Fabricators 2026 annual report, as a Wix custom element.
// Built from index.html by build-element.py; edit index.html, not this file.
// Tag name: {TAG}
(() => {{
const CSS = {json.dumps(css)};
const HTML = {json.dumps(body)};
const FONTS = {json.dumps(fonts)};
function run(root, wrap) {{
  // in-page links (#section) scroll within the element
  root.addEventListener('click', e => {{
    const a = e.target.closest('a[href^="#"]');
    if (!a) return;
    const t = root.getElementById(a.getAttribute('href').slice(1));
    if (t) {{ e.preventDefault(); t.scrollIntoView({{ behavior: 'smooth', block: 'start' }}); }}
  }});
{js}
}}
class FFAnnualReport extends HTMLElement {{
  connectedCallback() {{
    if (this.shadowRoot) return;
    if (!document.querySelector('link[data-ff-fonts]')) {{
      const l = document.createElement('link');
      l.rel = 'stylesheet'; l.href = FONTS; l.dataset.ffFonts = '';
      document.head.appendChild(l);
    }}
    const root = this.attachShadow({{ mode: 'open' }});
    root.innerHTML = '<style>' + CSS + '</style><div class="ffr">' + HTML + '</div>';
    run(root, root.querySelector('.ffr'));
  }}
}}
if (!customElements.get('{TAG}')) customElements.define('{TAG}', FFAnnualReport);
}})();
'''
(HERE / 'ff-annual-report.js').write_text(out)
print('wrote', TAG, len(out), 'bytes')
