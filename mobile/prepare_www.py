#!/usr/bin/env python3
"""
Copy a built website (CalcHive/ or WordKit/) into its Capacitor app as mobile/<app>/www.

The websites stay the source of truth. The app copy differs only where an app has to:
- Clean URLs (/emi-calculator) become file URLs (/emi-calculator.html): there is no web host
  inside the app to map them.
- Google Fonts are bundled (mobile/shared/fonts) so the app looks right offline.
- Share buttons share the public website URL, not the app's capacitor:// address.
- Web-host files (_headers, _redirects, robots.txt, sitemap.xml) are left out.

Usage: python3 mobile/prepare_www.py wordkit|calchive   (run the site's build script first)
"""
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITES = {
    "wordkit": {"src": "WordKit", "origin": "https://wordkitapp.com", "js": "wk-app.js"},
    "calchive": {"src": "CalcHive", "origin": "https://thecalchive.com", "js": "app.js"},
}
SKIP = {"_headers", "_redirects", "robots.txt", "sitemap.xml", ".DS_Store"}
FONT_DIR = os.path.join(ROOT, "mobile", "shared", "fonts")
FONT_CSS_URL = ("https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700"
                "&family=Space+Grotesk:wght@400;500;600;700&display=swap")
# A current browser user agent makes Google Fonts return woff2.
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Safari/605.1.15"


def fetch(url):
    # curl uses the system certificate store (python.org builds of Python may not have one).
    return subprocess.run(["curl", "-sSfL", "--max-time", "30", "-A", UA, url],
                          check=True, capture_output=True).stdout


def ensure_fonts():
    """Download the two font families once into mobile/shared/fonts (kept in git)."""
    css_path = os.path.join(FONT_DIR, "fonts.css")
    if os.path.exists(css_path):
        return
    os.makedirs(FONT_DIR, exist_ok=True)
    css = fetch(FONT_CSS_URL).decode("utf-8")
    # Keep only latin and latin-ext subsets: the sites are English.
    blocks = re.findall(r"/\* ([a-z-]+) \*/\s*(@font-face \{.*?\})", css, re.S)
    kept = []
    for subset, block in blocks:
        if subset not in ("latin", "latin-ext"):
            continue
        url = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+\.woff2)\)", block).group(1)
        name = url.rsplit("/", 1)[1]
        dest = os.path.join(FONT_DIR, name)
        if not os.path.exists(dest):
            data = fetch(url)
            assert data[:4] == b"wOF2", f"not a woff2 file: {url}"
            open(dest, "wb").write(data)
        kept.append(f"/* {subset} */\n" + block.replace(url, name))
    assert kept, "no font faces found"
    open(css_path, "w", encoding="utf-8").write("\n".join(kept) + "\n")


def rewrite_href(m):
    path, rest = m.group(1), m.group(2) or ""
    if path == "":
        return f'href="/index.html{rest}"'
    last = path.rsplit("/", 1)[-1]
    if "." in last:
        return m.group(0)
    return f'href="/{path}.html{rest}"'


def replace_exact(text, old, new, name, expected_min=1):
    n = text.count(old)
    if n < expected_min:
        raise SystemExit(f"{name}: expected '{old}' at least {expected_min}x, found {n} — the site JS changed; update prepare_www.py")
    return text.replace(old, new)


def main(app):
    site = SITES[app]
    src = os.path.join(ROOT, site["src"])
    www = os.path.join(ROOT, "mobile", app, "www")
    ensure_fonts()
    if os.path.exists(www):
        shutil.rmtree(www)
    shutil.copytree(src, www, ignore=lambda d, names: [n for n in names if n in SKIP])
    shutil.copytree(FONT_DIR, os.path.join(www, "fonts"))

    shim = ('<script>window.__PUBLIC_ORIGIN="%s";window.__publicURL=function(){var p=location.pathname'
            '.replace(/\\/index\\.html$/,"/").replace(/\\.html$/,"");return window.__PUBLIC_ORIGIN+p+location.search;};</script>'
            % site["origin"])
    font_links = re.compile(
        r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\s*'
        r'<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\s*'
        r'<link href="https://fonts\.googleapis\.com/css2\?[^"]+" rel="stylesheet">')

    pages = 0
    for dirpath, _, files in os.walk(www):
        for f in files:
            if not f.endswith(".html"):
                continue
            p = os.path.join(dirpath, f)
            html = open(p, encoding="utf-8").read()
            html, n_fonts = font_links.subn('<link rel="stylesheet" href="/fonts/fonts.css">', html)
            if n_fonts != 1:
                raise SystemExit(f"{p}: expected one Google Fonts block, found {n_fonts}")
            html = re.sub(r'href="/(?!/)([^"?#]*)([?#][^"]*)?"', rewrite_href, html)
            html = html.replace("</title>", "</title>\n" + shim, 1)
            open(p, "w", encoding="utf-8").write(html)
            pages += 1

    js_path = os.path.join(www, site["js"])
    js = open(js_path, encoding="utf-8").read()
    js, n = re.subn(r"(/\$\{[^}]+\}-(?:tool|calculator))(?!\.html)", r"\1.html", js)
    if n < 1:
        raise SystemExit(f"{site['js']}: no generated tool links found")
    js = replace_exact(js, "new URL(window.location.href)", "new URL(window.__publicURL())", site["js"])
    if app == "wordkit":
        js = replace_exact(js, "/unscramble-tool?q=", "/unscramble-tool.html?q=", site["js"])
    else:
        js = replace_exact(js, "'/?cat='", "'/index.html?cat='", site["js"])
        js = replace_exact(js, "cat === 'all' ? '/' :", "cat === 'all' ? '/index.html' :", site["js"])
        # Cross-origin replaceState throws inside the app (capacitor:// vs https://).
        js = replace_exact(js, "  history.replaceState(null, '', link);\n", "", site["js"])
    open(js_path, "w", encoding="utf-8").write(js)

    leftover = []
    for dirpath, _, files in os.walk(www):
        for f in files:
            if f.endswith(".html"):
                for href in re.findall(r'href="(/[^"]*)"', open(os.path.join(dirpath, f), encoding="utf-8").read()):
                    target = href.split("?")[0].split("#")[0]
                    if not os.path.exists(os.path.join(www, target.lstrip("/"))):
                        leftover.append((f, href))
    if leftover:
        raise SystemExit(f"broken internal links in app copy: {sorted(set(leftover))[:10]}")
    print(f"mobile/{app}/www: {pages} pages, {n} generated links rewritten, all internal links resolve")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in SITES:
        raise SystemExit("usage: prepare_www.py wordkit|calchive")
    main(sys.argv[1])
