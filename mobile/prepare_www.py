#!/usr/bin/env python3
"""
Build the app screens for a Capacitor app: mobile/<app>/www.

The websites stay the source of truth for every tool. This script lifts each tool's working
markup (inputs, results, help text) out of the built website and puts it into app screens:
an app bar, the tool, and a help sheet. The main screen with its bottom tabs is generated here.
Marketing copy, articles, breadcrumbs, footers and web-host files are not part of the app.

Styles and behaviour shared by both apps: mobile/shared/app. Icons: Lucide (ISC), in icons.svg.

Usage: python3 mobile/prepare_www.py wordkit|calchive   (run the site's build script first)
"""
import html as html_lib
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITES = {
    "wordkit": {"src": "WordKit", "origin": "https://wordkitapp.com", "js": "wk-app.js", "css": "wk-style.css", "name": "WordKit"},
    "calchive": {"src": "CalcHive", "origin": "https://thecalchive.com", "js": "app.js", "css": "style.css", "name": "CalcHive"},
}
# AdMob banner slots. Tester builds carry Google's public demo slots, so they can't request a real ad:
# testers tapping real ads counts as invalid traffic and can get the AdMob account suspended.
# Only a public release asks for real ads, per platform: AD_LIVE=android (or ios, or android,ios).
AD_LIVE = [p for p in os.environ.get("AD_LIVE", "").split(",") if p]
assert set(AD_LIVE) <= {"android", "ios"}, f"AD_LIVE={AD_LIVE}"
AD_DEMO_UNITS = {"android": "ca-app-pub-3940256099942544/9214589741", "ios": "ca-app-pub-3940256099942544/2435281174"}
AD_UNITS = {
    "calchive": {"android": "ca-app-pub-5150877943376717/1253721851", "ios": "ca-app-pub-5150877943376717/8857266749"},
    "wordkit": {"android": "ca-app-pub-5150877943376717/4918021735", "ios": "ca-app-pub-5150877943376717/8665695055"},
}
APP_DIR = os.path.join(ROOT, "mobile", "shared", "app")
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



LUCIDE = "1.89.0"
# id: (name in the app, icon)
CALCS = {
    "emi": ("Loan EMI", "landmark"), "salary": ("Salary", "wallet"), "tax": ("Income tax", "receipt-text"),
    "pakistan-salary": ("Salary", "wallet"), "pakistan-income-tax": ("Income tax", "receipt-text"),
    "sip": ("SIP", "trending-up"), "compound": ("Compound interest", "chart-column"), "mortgage": ("Mortgage", "house"),
    "roi": ("ROI", "target"), "debt": ("Debt payoff", "credit-card"), "networth": ("Net worth", "scale"),
    "bmi": ("BMI", "activity"), "calorie": ("Calories", "flame"), "pregnancy": ("Due date", "baby"),
    "sleep": ("Sleep", "moon"), "ideal": ("Ideal weight", "weight"), "water": ("Water intake", "droplets"),
    "macro": ("Macros", "utensils"), "pace": ("Running pace", "timer"), "gpa": ("GPA", "graduation-cap"),
    "cgpa": ("CGPA to %", "school"), "percent": ("Percentage", "percent"), "num2words": ("Number to words", "text-cursor-input"),
    "love": ("Love match", "heart"), "lucky": ("Life path", "sparkles"), "zodiac": ("Zodiac", "star"),
    "wyr": ("Couple quiz", "users"), "age": ("Age", "cake"), "date": ("Dates", "calendar-days"),
    "tip": ("Tip and split", "hand-coins"), "discount": ("Discount", "tag"), "currency": ("Currency", "arrow-left-right"),
    "unit": ("Units", "ruler"),
}
REGION_NOTES = {"India": "Uses Indian tax rules and rupees.", "Pakistan": "Uses Pakistani tax rules for 1 July 2026 to 30 June 2027, in Pakistani rupees."}
HEALTH_NOTE = "An estimate for general information, not medical advice. Ask a doctor about your health."
CURRENCY_NOTE = "These rates are fixed estimates, not live. Check with your bank before you exchange money."
CATS = [("finance", "Finance"), ("health", "Health"), ("student", "Study"), ("utility", "Everyday"), ("fun", "Fun")]
# No single headline number, or a deliberate button press: inputs first, then the result.
INPUTS_FIRST = {"debt", "sleep", "unit", "love", "wyr"}
MANUAL = {"love"}
TOOLS = {
    "unscramble": ("Unscramble", "shuffle", "Every word in your letters"), "scrabble": ("Tile word finder", "grid-3x3", "Best plays for your rack"),
    "wordle": ("Five-letter helper", "list-filter", "Narrow down the answer"), "anagram": ("Anagrams", "repeat", "Same letters, new word"),
    "spellingbee": ("Seven letters", "hexagon", "All words and pangrams"), "rhyme": ("Rhymes", "music", "Perfect and near rhymes"),
    "random": ("Random words", "dices", "For games and prompts"),
    "wordleplay": ("Daily word", "calendar-days", "Guess it in six tries"), "crossword": ("Mini crossword", "puzzle", "A quick 5×5 grid"),
    "wordsearch": ("Word search", "search", "Find the hidden words"), "hangman": ("Guess the word", "flower-2", "Six wrong guesses allowed"),
    "wordladder": ("Word ladder", "chevrons-up", "Change one letter at a time"),
}
# Landing screens, most searched first.
POPULAR_CALCS = ["emi", "percent", "age", "bmi", "currency", "gpa", "calorie", "discount"]
POPULAR_TOOLS = ["scrabble", "wordle", "anagram", "spellingbee"]   # unscramble is the box above them
SOLVE = ["unscramble", "scrabble", "wordle", "anagram", "spellingbee", "rhyme", "random"]
PLAY = ["wordleplay", "crossword", "wordsearch", "hangman", "wordladder"]
FULLSCREEN = {"wordleplay", "hangman"}
WORD_LISTS = {"2-letter-scrabble-words": "Two-letter words", "q-without-u-words": "Q without U", "5-letter-wordle-words": "Five-letter words",
              "high-scoring-scrabble-words": "High-scoring words", "vowel-heavy-words": "Vowel-heavy words",
              "3-letter-scrabble-words": "Three-letter words", "short-j-words": "Short J words", "short-x-words": "Short X words",
              "short-z-words": "Short Z words", "words-without-vowels": "Words without vowels", "7-letter-bingo-words": "Likeliest bingos"}
PROSE = {"about": ("About", "info"), "contact": ("Contact", "mail"), "privacy": ("Privacy policy", "shield"), "terms": ("Terms of use", "file-text")}
UI_ICONS = ["chevron-left", "chevron-right", "star", "share-2", "info", "x", "search", "house", "layout-grid", "settings", "sun-moon",
            "coins", "arrow-right", "calendar-days", "wand-sparkles", "gamepad-2", "list"]


def icon(name):
    return f'<svg class="ic" aria-hidden="true"><use href="#i-{name}"/></svg>'


def sprite():
    """One inline SVG sprite, downloaded once and kept in git."""
    path = os.path.join(APP_DIR, "icons.svg")
    names = sorted(set(UI_ICONS) | {v[1] for v in CALCS.values()} | {v[1] for v in TOOLS.values()} | {v[1] for v in PROSE.values()})
    have = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    if all(f'id="i-{n}"' in have for n in names):
        return have
    symbols = []
    for n in names:
        svg = fetch(f"https://unpkg.com/lucide-static@{LUCIDE}/icons/{n}.svg").decode("utf-8")
        inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
        assert "<script" not in inner
        symbols.append(f'<symbol id="i-{n}" viewBox="0 0 24 24">{re.sub(chr(10) + " *", "", inner)}</symbol>')
    out = f'<svg style="position:absolute;width:0;height:0" aria-hidden="true" xmlns="http://www.w3.org/2000/svg"><!-- Lucide {LUCIDE}, ISC License -->{"".join(symbols)}</svg>'
    open(path, "w", encoding="utf-8").write(out)
    return out


def between(text, start, end, where):
    i = text.find(start)
    j = text.find(end, i + len(start))
    if i < 0 or j < 0:
        raise SystemExit(f"{where}: can't find {start!r} — the website markup changed; update prepare_www.py")
    return text[i + len(start):j]


def rewrite_href(m):
    path, rest = m.group(1), m.group(2) or ""
    if path == "":
        return f'href="/index.html{rest}"'
    return m.group(0) if "." in path.rsplit("/", 1)[-1] else f'href="/{path}.html{rest}"'


class App:
    def __init__(self, key):
        self.key, self.site = key, SITES[key]
        self.src = os.path.join(ROOT, self.site["src"])
        self.www = os.path.join(ROOT, "mobile", key, "www")
        self.sprite = sprite()
        css = open(os.path.join(FONT_DIR, "fonts.css"), encoding="utf-8").read()
        latin = sorted(set(re.findall(r"/\* latin \*/.*?url\(([^)]+)\)", css, re.S)))
        self.preload = "".join(f'<link rel="preload" href="/fonts/{f}" as="font" type="font/woff2" crossorigin>\n' for f in latin)
        theme = ("JSON.parse(localStorage.getItem('ch-theme'))" if key == "calchive" else "localStorage.getItem('wk-theme')")
        self.boot = (f"<script>(function(){{var t;try{{t={theme}}}catch(e){{}}document.documentElement.setAttribute('data-theme',t==='light'?'light':'dark')}})();"
                     f"window.__publicURL=function(){{return '{self.site['origin']}'+location.pathname.replace(/\\/index\\.html$/,'/').replace(/\\.html$/,'')+location.search}};"
                     f"window.AD_CONFIG={json.dumps({p: (AD_UNITS[key] if p in AD_LIVE else AD_DEMO_UNITS)[p] for p in AD_DEMO_UNITS})};"
                     # Slide direction has to be known before the new screen first paints.
                     "addEventListener('pagereveal',function(e){if(!e.viewTransition)return;var a=window.navigation&&navigation.activation;"
                     "e.viewTransition.types.add(a&&a.navigationType==='traverse'?'back':'fwd')});"
                     "addEventListener('pageswap',function(e){if(!e.viewTransition)return;"
                     "e.viewTransition.types.add(e.activation&&e.activation.navigationType==='traverse'?'back':'fwd')});</script>")

    def read(self, name):
        return open(os.path.join(self.src, name), encoding="utf-8").read()

    def write(self, name, title, body, cls="", attrs="", script=""):
        body = re.sub(r'href="/(?!/)([^"?#]*)([?#][^"]*)?"', rewrite_href, body)
        open(os.path.join(self.www, name), "w", encoding="utf-8").write(f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, viewport-fit=cover">
<meta name="format-detection" content="telephone=no">
<title>{html_lib.escape(title)}</title>
{self.boot}
{self.preload}<link rel="stylesheet" href="/fonts/fonts.css">
<link rel="stylesheet" href="/{self.site['css']}">
<link rel="stylesheet" href="/app/app.css">
</head>
<body class="app {cls}" data-app="{self.key}"{attrs}>
{self.sprite}
{body}
{script}<script src="/{self.site['js']}"></script>
<script src="/app/app.js"></script>
</body>
</html>
""")

    def screen(self, name, title, main, sheet="", actions="", info_in_bar=True, **kw):
        info = f'<button class="ib" id="info" aria-label="How it works">{icon("info")}</button>' if sheet and info_in_bar else ""
        dialog = (f'<dialog class="sheet" id="sheet" aria-label="How it works"><div class="sheet-top"><h2>How it works</h2>'
                  f'<button class="ib sheet-x" aria-label="Close">{icon("x")}</button></div><div class="sheet-body">{sheet}</div></dialog>') if sheet else ""
        self.write(name, title, f"""<header class="bar"><button class="ib" id="back" aria-label="Back">{icon("chevron-left")}</button>
<h1>{html_lib.escape(title)}</h1><div class="bar-acts">{actions}{info}</div></header>
{main}
{dialog}""", **kw)

    def home(self, tabs, panels, script=""):
        bar = "".join(f'<button role="tab" data-tab="{t}" aria-selected="{str(i == 0).lower()}">{icon(ic)}{label}</button>'
                      for i, (t, label, ic) in enumerate(tabs))
        body = "".join(f'<section class="panel" id="p-{t}" role="tabpanel"{"" if i == 0 else " hidden"}>{panels[t]}</section>'
                       for i, (t, _, _) in enumerate(tabs))
        self.write("index.html", self.site["name"], f'<main>{body}</main><nav class="tabs" role="tablist">{bar}</nav>', cls="home", script=script)

    def row(self, href, name, ic, sub="", region=""):
        tag = f'<span class="tag">{region}</span>' if region else ""
        sub = f"<small>{html_lib.escape(sub)}</small>" if sub else ""
        return f'<a class="row" href="{href}"><span class="bx">{icon(ic)}</span><span>{html_lib.escape(name)}{tag}{sub}</span>{icon("chevron-right")}</a>'

    def tile(self, href, name, ic):
        return f'<a class="tile" href="{href}"><span class="bx">{icon(ic)}</span><span>{name}</span></a>'

    def settings(self, extra=""):
        version = json.load(open(os.path.join(ROOT, "mobile", self.key, "package.json")))["version"]
        links = "".join(self.row(f"/{k}.html", n, ic) for k, (n, ic) in PROSE.items())
        return (f'<h1>Settings</h1><div class="list"><label class="row"><span class="bx">{icon("sun-moon")}</span><span>Appearance</span>'
                f'<select id="set-theme"><option value="dark">Dark</option><option value="light">Light</option></select></label>{extra}</div>'
                f'<h2 class="sec">About</h2><div class="list">{links}<button class="row" id="ad-privacy" hidden><span class="bx">{icon("shield")}</span><span>Ad privacy choices</span>{icon("chevron-right")}</button></div><p class="note">{self.site["name"]} {version}. Made by Oryxen Labs.</p>')

    def prose(self):
        for k, (name, _) in PROSE.items():
            self.screen(f"{k}.html", name, f'<main class="tool">{between(self.read(f"{k}.html"), """<main class="prose-page">""", "</main>", k)}</main>')


def calchive(app):
    js = app.read("app.js")
    meta = {m[0]: m[1:] for m in re.findall(r"\{id:'([\w-]+)',(?:region:'(\w+)',)?cat:'(\w+)',title:'[^']*',desc:'([^']*)',tags:\[([^\]]*)\]", js)}
    if set(meta) != set(CALCS):
        raise SystemExit(f"calculator list changed: {set(meta) ^ set(CALCS)}")
    tools = []
    for cid, (name, ic) in CALCS.items():
        region, cat, desc, tags = meta[cid]
        page = app.read(f"{cid}-calculator.html")
        widget = between(page, '<section class="cv-main" id="calc-widget" aria-labelledby="page-h1">', "</section>", cid)
        desc_html = between(widget, '<p class="cv-desc">', "</p>", cid)
        widget = widget[widget.index("</p>", widget.index('<p class="cv-desc">')) + 4:]
        cut = widget.index('<div class="result-panel')
        inputs, result = widget[:cut].strip(), widget[cut:].strip()
        result = re.sub(r'<div class="share-actions">.*?</div>', "", result, flags=re.S)
        grid = ""
        if cid not in INPUTS_FIRST:
            g = result.find('<div class="rp-grid"')
            if g >= 0:                                   # the breakdown moves below the inputs
                grid, result = result[g:result.rindex("</div>")], result[:g] + "</div>"
        plain = " plain" if 'class="rp-main"' not in result else ""
        ans = f'<div class="ans{plain}" aria-live="polite">{result}</div>'
        fields = f'<div class="fields">{inputs}</div>'
        rules = "Uses Indian university formulas." if cid == "cgpa" else REGION_NOTES.get(region, "")
        rules = rules or (HEALTH_NOTE if cat == "health" else CURRENCY_NOTE if cid == "currency" else "")
        rules = f'<p class="note">{rules}</p>' if rules else ""
        order = f'{fields}<div style="height:12px"></div>{ans}' if cid in INPUTS_FIRST else f'{ans}{fields}<div class="more">{grid}</div>'
        info = between(page, '<div class="cv-info" id="calc-info">', '<div class="related-panel">', cid).strip()
        info = info[:info.rindex("</div>")]
        formula = re.search(r"<code>(.*?)</code>", page[page.index('<div class="formula-callout">'):], re.S).group(1)
        app.screen(f"{cid}-calculator.html", name + (f" ({region})" if region else ""),
                   f'<main class="tool{" manual" if cid in MANUAL else ""}" id="calc-widget">{order}{rules}<div class="duo"><button id="share">{icon("share-2")}Share</button><button id="info">{icon("info")}How it works</button></div></main>',
                   sheet=f"<p>{desc_html}</p><h4>Formula</h4><code>{formula}</code>{info}",
                   actions=f'<button class="ib" id="fav" aria-label="Favourite">{icon("star")}</button>', info_in_bar=False,
                   attrs=f' data-calc-id="{cid}" data-ads')
        tag_list = re.findall(r"'([^']*)'", tags)
        tools.append({"id": cid, "name": name, "icon": ic, "region": region, "cat": cat, "tags": desc + " " + " ".join(tag_list),
                      "sub": ", ".join(tag_list).capitalize() if tag_list else "", "href": f"/{cid}-calculator.html"})
    browse = "".join(f'<h2 class="sec">{label}</h2><div class="list">' +
                     "".join(app.row(t["href"], t["name"], t["icon"], t["sub"], t["region"]) for t in tools if t["cat"] == cat) + "</div>" for cat, label in CATS)
    app.home([("home", "Home", "house"), ("browse", "Browse", "layout-grid"), ("saved", "Saved", "star"), ("settings", "Settings", "settings")], {
        "home": f'<h1>CalcHive</h1><button class="search" data-go="browse" style="width:100%;border:0;font:400 16px var(--font-sans)">{icon("search")}Search {len(tools)} calculators</button>'
                f'<h2 class="sec">Popular</h2><div class="tiles">{"".join(app.tile(f"/{c}-calculator.html", *CALCS[c]) for c in POPULAR_CALCS)}</div>'
                '<div id="favs" hidden><h2 class="sec">Favourites</h2><div class="list" id="fav-list"></div></div>'
                '<div id="recent" hidden><h2 class="sec">Recent</h2><div class="list" id="recent-list"></div></div>',
        "browse": f'<h1>Browse</h1><div class="search">{icon("search")}<input id="q" type="search" enterkeyhint="search" autocomplete="off" placeholder="Search calculators" aria-label="Search calculators"></div><div id="all-list">{browse}</div>',
        "saved": '<h1>Saved</h1><div id="saved-list"></div>',
        "settings": app.settings(f'<label class="row"><span class="bx">{icon("coins")}</span><span>Currency</span><b id="cur-now"></b>{icon("chevron-right")}<select id="set-cur" aria-label="Currency"></select></label>'),
    }, script=f"<script>const APP_TOOLS={json.dumps(tools, ensure_ascii=False)};</script>\n")
    js = replace_exact(js, "new URL(window.location.href)", "new URL(window.__publicURL())", "app.js")
    return js


def wordkit(app):
    header = re.compile(r'<div style="display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:1rem;margin-bottom:1\.25rem">\s*<div>(.*?)</div>\s*<div style="display:flex[^"]*">(.*?)</div>\s*</div>', re.S)
    for tid, (name, _, _) in TOOLS.items():
        page = app.read(f"{tid}-tool.html")
        area = page[page.index("</nav>", page.index('<nav class="breadcrumbs"')) + 6:page.index('<article class="aeo-guide">')]
        desc = re.search(r'<p class="tool-desc"[^>]*>(.*?)</p>', area, re.S)
        side = ""
        if "<aside" in area:
            i, j = area.index("<aside"), area.index("</aside>") + 8
            side = re.sub(r"</?aside[^>]*>", "", area[i:j])
            area = area[:i] + area[j:]
        area = re.sub(r'<h1 class="tool-title">.*?</h1>', "", area, flags=re.S)
        area = re.sub(r'<p class="tool-desc"[^>]*>.*?</p>', "", area, flags=re.S)
        badge = '<span id="wl-mode-badge" hidden></span>' if 'id="wl-mode-badge"' in area else ""
        area = header.sub(lambda m: f'{badge}<div class="gh">{m.group(2)}</div>', area)
        if tid in ("unscramble", "anagram", "scrabble"):
            area, n = re.subn(r'(<div class="input-row">\s*)(<input[^>]*>)', r'\1<span class="rack">\2<div aria-hidden="true"></div></span>', area, count=1)
            assert n == 1, tid
        area = re.sub(r'<button type="button" class="wk-btn" onclick="(do(?:Unscramble|Anagram|Scrabble|Rhyme)\(\))">([^<]*)</button>',
                      lambda m: f'<button type="button" class="wk-btn go" aria-label="{m.group(2)}" onclick="{m.group(1)}">{icon("arrow-right")}</button>', area)
        area = re.sub(r"\bclick\b(?=[^<>]*<)", "tap", area).replace(" ↻", "").replace(">Share Grid<", ">Share<").replace(">Today's Word<", ">Today<").replace(">Practice Word<", ">Practice<").replace(">Next Puzzle<", ">Next<").replace(">Random Classic Puzzle<", ">Random<").replace(">Find Shortest Path<", ">Solve<")
        area = re.sub(r'(<div class="kbd-row" id="hm-kbd-row1"></div>\s*<div class="kbd-row" id="hm-kbd-row2"></div>)', r'<div class="hkb">\1</div>', area)
        src = re.search(r'data-dict-src="([^"]+)"', page)
        # The website wraps the tool in one extra <div>; balance what was cut out of it.
        area = area.strip()
        area += "</div>" * max(0, len(re.findall(r"<div\b", area)) - area.count("</div>"))
        while area.count("</div>") > len(re.findall(r"<div\b", area)):
            k = area.rindex("</div>")
            area = area[:k] + area[k + 6:]
        area = area.replace("<main>", "").replace("</main>", "")
        if tid == "wordleplay":                          # round blue and orange tiles, see app.css
            for old, new in (("--tile-green-bd", "--dw-right-ink"), ("Green Tile", "Blue"), ("--tile-yellow-bd", "--dw-near-ink"), ("Yellow Tile", "Orange"), ("Grey Tile", "Grey")):
                side = replace_exact(side, old, new, tid)
        if tid == "hangman":
            area = replace_exact(replace_exact(area, "Hangman category", "Word category", tid), "Hangman drawing", "A flower that loses a petal for each wrong guess", tid)
            area = replace_exact(area, 'width="140" height="160" id="hm-svg"', 'viewBox="20 6 100 148" id="hm-svg"', tid)
        app.screen(f"{tid}-tool.html", name, f'<main class="tool {"hang" if tid == "hangman" else ""}">{area}</main>',
                   sheet=(f"<p>{desc.group(1)}</p>" if desc else "") + side, cls="game" if tid in FULLSCREEN else "",
                   attrs=f' data-tool-id="{tid}"' + (' data-ads' if tid in SOLVE else '') + (f' data-dict-src="{src.group(1)}"' if src else ""),
                   script='<script src="/wk-rhymes.js"></script>\n' if tid == "rhyme" else "")
    for slug, name in WORD_LISTS.items():
        sec = between(app.read(f"{slug}.html"), '<section class="tl-main">', "</section>", slug)
        intro = re.search(r'<p class="tool-desc">(.*?)</p>', sec, re.S).group(1)
        # Each group of words, with its heading when the list has more than one.
        chips = "".join((f'<h2 class="sec">{h.strip()}</h2>' if h else "") + c for h, c in
                        re.findall(r'(?:<h2[^>]*>([^<]*)<span[^>]*>\(\d+\)</span></h2>\s*)?(<div class="word-chips".*?</div>)', sec, re.S))
        app.screen(f"{slug}.html", name, f'<main class="tool">{chips}</main>', sheet=f"<p>{intro}</p>")
    rows = lambda ids: '<div class="list">' + "".join(app.row(f"/{t}-tool.html", *TOOLS[t]) for t in ids) + "</div>"
    lists = "".join(app.row(f"/{s}.html", n, "list") for s, n in WORD_LISTS.items())
    app.home([("today", "Home", "house"), ("solve", "Solve", "wand-sparkles"), ("play", "Play", "gamepad-2"), ("settings", "Settings", "settings")], {
        "today": f'<h1>WordKit</h1><form class="card" id="quick"><h2>Unscramble letters</h2><div class="quick"><input id="quick-in" class="wk-input" maxlength="15" enterkeyhint="search" aria-label="Your letters" placeholder="Type your letters"><button aria-label="Solve">{icon("arrow-right")}</button></div></form>'
                 f'<h2 class="sec">Popular</h2><div class="tiles compact">{"".join(app.tile(f"/{t}-tool.html", *TOOLS[t][:2]) for t in POPULAR_TOOLS)}</div>'
                 '<h2 class="sec">Today</h2><a class="hero-card" href="/wordleplay-tool.html">Daily word<b id="dw-title">Six tries. One word.</b><div id="dw-cells" aria-hidden="true"></div></a>'
                 '<div class="card"><h2>Word of the day</h2><strong id="wd"></strong><p id="wd-def"></p></div>',
        "solve": f'<h1>Solve</h1>{rows(SOLVE)}<h2 class="sec">Word lists</h2><div class="list">{lists}</div>',
        "play": f"<h1>Play</h1>{rows(PLAY)}",
        "settings": app.settings(),
    })
    js = app.read("wk-app.js")
    js = replace_exact(js, "new URL(window.location.href)", "new URL(window.__publicURL())", "wk-app.js")
    js = replace_exact(js, "/unscramble-tool?q=", "/unscramble-tool.html?q=", "wk-app.js")
    js = replace_exact(js, "Type on your keyboard or tap the letters below", "Tap the letters below", "wk-app.js")
    js = replace_exact(js, "tournament-valid plays (ENABLE list + official 2-letter words · blank tiles = 0 pts · 7-tile Bingo = +50)", "tournament-valid plays · tap to copy", "wk-app.js")
    js = replace_exact(js, "s==='correct'?'🟩':s==='present'?'🟨':'⬛'", "s==='correct'?'🔵':s==='present'?'🟠':'⚪'", "wk-app.js")
    # Rhymes come from the bundled list: the app never sends the word anywhere.
    online = between(js, "  let result = null;\n  try {", "  if(!result) result = getOfflineRhymes(w);", "wk-app.js")
    js = replace_exact(js, "let result = null;\n  try {" + online, "let result = wkRhymes(w);\n", "wk-app.js")
    # A flower that loses its petals instead of the hanged figure.
    figure = between(js, "const HM_DRAW = [", "\n];", "wk-app.js")
    js = replace_exact(js, figure, "\n  ...Array(6).fill(s => s.querySelector('ellipse').remove())", "wk-app.js")
    gallows = between(js, "getElementById('hm-svg').innerHTML = '", "';", "wk-app.js")
    petals = "".join(f'<ellipse cx="70" cy="30" rx="13" ry="20" transform="rotate({a} 70 58)"/>' for a in range(0, 360, 60))
    js = replace_exact(js, gallows, f'<path d="M70 70V152M70 128Q48 126 42 106Q64 106 70 128M70 138Q92 136 98 116Q76 116 70 138"/>{petals}<circle cx="70" cy="58" r="11"/>', "wk-app.js")
    js = replace_exact(js, "hangman:'Hangman'", "hangman:'Guess the Word'", "wk-app.js")
    if "datamuse" in js:
        raise SystemExit("wk-app.js: the app must not call Datamuse")
    js = js.replace("then click tiles", "then tap tiles")
    return js.replace("(click any word to copy)", "· tap to copy").replace("or click its first", "or tap its first")


# Other companies' trademarks stay out of the app (the website and the legal notice in Terms keep them).
NEUTRAL = [("Scrabble Word Finder", "Tile Word Finder"), ("Wordle Helper", "Five-Letter Helper"), ("scrabble:'Scrabble'", "scrabble:'Tile Words'"),
           ("Scrabble players, Wordle enthusiasts", "tile-game players, five-letter puzzle fans"), ("North American Scrabble", "North American tournament"),
           ("Scrabble and Words With Friends player", "tile-game player"), ("High Scrabble Score", "High Tile Score"), ("a Scrabble game", "a tile game"),
           ("Scrabble rack letters", "Your rack letters"), ("In Scrabble,", "In tile games,"), ("Tournament Scrabble", "Tournament Play"),
           ("Spelling Bee", "Seven-Letter")]


def neutral(text, name):
    for old, new in NEUTRAL:
        text = text.replace(old, new)
    text = re.sub(r"\b(?:Scrabble|Wordle) ", "", text)
    left = re.search(r".{0,40}(?:\b(?:Scrabble|Wordle)\b|Words With Friends|Spelling [Bb]ee).{0,40}", text)
    if left:
        raise SystemExit(f"{name}: trademark left in the app text: {left.group(0)!r}; add it to NEUTRAL")
    return text


def replace_exact(text, old, new, name):
    if old not in text:
        raise SystemExit(f"{name}: can't find {old!r} — the site JS changed; update prepare_www.py")
    return text.replace(old, new)


def main(key):
    ensure_fonts()
    app = App(key)
    shutil.rmtree(app.www, ignore_errors=True)
    os.makedirs(app.www)
    shutil.copytree(FONT_DIR, os.path.join(app.www, "fonts"))
    os.makedirs(os.path.join(app.www, "app"))
    for f in ("app.css", "app.js"):
        shutil.copy(os.path.join(APP_DIR, f), os.path.join(app.www, "app", f))
    for f in [app.site["css"]] + (["wk-dict.js"] if key == "wordkit" else []):
        shutil.copy(os.path.join(app.src, f), app.www)
    if key == "wordkit":
        shutil.copy(os.path.join(ROOT, "mobile", "shared", "wk-rhymes.js"), app.www)
    fonts = os.path.join(app.www, "fonts", "fonts.css")
    css = open(fonts, encoding="utf-8").read().replace("font-display: swap", "font-display: block")
    open(fonts, "w", encoding="utf-8").write(css)
    js = (calchive if key == "calchive" else wordkit)(app)
    open(os.path.join(app.www, app.site["js"]), "w", encoding="utf-8").write(js)
    app.prose()

    pages = [f for f in os.listdir(app.www) if f.endswith(".html")]
    if key == "wordkit":
        for f in pages + ["wk-app.js"]:
            if f != "terms.html":
                path = os.path.join(app.www, f)
                text = neutral(open(path, encoding="utf-8").read(), f)
                open(path, "w", encoding="utf-8").write(text)
    broken = set()
    for f in pages:
        text = open(os.path.join(app.www, f), encoding="utf-8").read()
        for href in re.findall(r'(?:href|src)="(/[^"#?]*)', text):
            if not os.path.exists(os.path.join(app.www, href.lstrip("/"))):
                broken.add((f, href))
    if broken:
        raise SystemExit(f"broken links: {sorted(broken)[:12]}")
    print(f"mobile/{key}/www: {len(pages)} app screens, all links resolve")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in SITES:
        raise SystemExit("usage: prepare_www.py wordkit|calchive")
    main(sys.argv[1])
