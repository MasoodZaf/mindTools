#!/usr/bin/env python3
"""Store images from the real app screens (run `npm run www` in both apps first).

    python3 mobile/store/make_images.py [out-dir]      default: mobile/store/images

Each poster is a small page that shows an app screen in a frame, photographed by headless Chrome.
iPhone 6.3" (the size Apple requires): 1206x2622. Play phone: 1080x1920. Play feature graphic: 1024x500. Play icon: 512x512.
No screen here may show another company's trademark or an ad. The daily word is left out
because a grid of guesses still reminds people of Wordle.
"""
import functools, http.server, json, pathlib, subprocess, sys, tempfile, threading
from urllib.parse import quote, unquote, urlparse
from PIL import Image

MOBILE = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else MOBILE / 'store/images'
# Playwright's headless shell: full Chrome won't go narrower than 500px. Install: npx playwright install chromium
CHROME = str(sorted(pathlib.Path.home().glob('Library/Caches/ms-playwright/chromium_headless_shell-*/*/*headless*shell'))[-1])
# (file, app screen, caption, script run in the screen)
SHOTS = {
  'wordkit': [
    ('1-unscramble', 'unscramble-tool', 'Find every word in your letters', "quickUnscramble('PLANET'); document.getElementById('unscramble-input').dispatchEvent(new Event('input'))"),
    ('2-crossword', 'crossword-tool', 'Quick 5×5 mini crosswords', ''),
    ('3-rhymes', 'rhyme-tool', 'Rhymes for songs and poems', "quickRhyme('night')"),
    ('4-word-search', 'wordsearch-tool', 'Word searches by theme', ''),
    ('5-word-ladder', 'wordladder-tool', 'Change one letter at a time', "setLadder('COLD','WARM')"),
  ],
  'calchive': [
    ('1-home', 'index', '33 calculators in one app', ''),
    ('2-loan-emi', 'emi-calculator', 'Know your monthly payment', 'calcEMI()'),
    ('3-salary-pakistan', 'pakistan-salary-calculator', 'Take-home pay for 2026-27', 'calcPkSalary()'),
    ('4-bmi', 'bmi-calculator', 'Check your BMI in seconds', 'calcBMI()'),
    ('5-gpa', 'gpa-calculator', 'Work out your GPA', ''),
  ],
}
FEATURE = {'wordkit': ('WordKit', 'Unscramble, rhyme and play'), 'calchive': ('CalcHive', '33 calculators in one app')}
SIZES = {'iphone': (402, 874, 3), 'play': (360, 640, 3)}

POSTER = '''<!doctype html><meta charset=utf-8><link rel=stylesheet href="/fonts/fonts.css"><style>
*{box-sizing:border-box;margin:0}html,body{height:100%%;overflow:hidden;background:#10243A;color:#fff}
body{display:flex;flex-direction:column;align-items:center;background:linear-gradient(170deg,#1C3C5E,#10243A 55%%)}
h1{font:700 %(h)dpx/1.15 "Space Grotesk";letter-spacing:-.02em;text-align:center;text-wrap:balance;display:flex;align-items:center;height:%(top)dpx;padding:%(pad)dpx 24px 0}
.f{width:%(fw)dpx;height:%(fh)dpx;border:6px solid #2E4E70;border-bottom:0;border-radius:34px 34px 0 0;overflow:hidden;background:#10243A;padding-top:12px}
iframe{border:0;width:390px;height:%(ih)dpx;transform:scale(%(s).5f);transform-origin:0 0}</style>
<h1>%(cap)s</h1><div class=f><iframe src="/%(page)s.html"></iframe></div><script>
const fr=document.querySelector('iframe');fr.onload=()=>{const w=fr.contentWindow;setTimeout(()=>{
 w.eval(%(js)s); setTimeout(()=>w.scrollTo(0,0),2500)},1500)}</script>'''
BANNER = '''<!doctype html><meta charset=utf-8><link rel=stylesheet href="/fonts/fonts.css"><style>
*{box-sizing:border-box;margin:0}body{width:1024px;height:500px;overflow:hidden;background:linear-gradient(120deg,#10243A 40%%,#1C3C5E);color:#fff;display:flex;align-items:center;gap:56px;padding:0 96px}
img{width:232px;height:232px;border-radius:52px;box-shadow:0 0 0 2px #2E4E70}h1{font:700 100px/1 "Space Grotesk";letter-spacing:-.03em}p{font:500 37px/1.3 "DM Sans";color:#72CFFF;margin-top:20px;white-space:nowrap}</style>
<img src="/icon.png"><div><h1>%(name)s</h1><p>%(line)s</p></div>'''
PAGES = {}

class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        page = PAGES.get(unquote(urlparse(self.path).path))
        if self.path == '/icon.png': page = (pathlib.Path(self.directory).parent / 'assets/icon-only.png').read_bytes()
        if page is None: return super().do_GET()
        self.send_response(200); self.send_header('Content-Type', 'image/png' if isinstance(page, bytes) else 'text/html; charset=utf-8'); self.end_headers()
        self.wfile.write(page if isinstance(page, bytes) else page.encode())

def shoot(port, path, file, w, h, scale):
    file.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        subprocess.run([CHROME, '--hide-scrollbars', '--no-first-run', f'--user-data-dir={profile}',
                        f'--window-size={w},{h}', f'--force-device-scale-factor={scale}', '--virtual-time-budget=9000',
                        f'--screenshot={file}', f'http://127.0.0.1:{port}{quote(path)}'],
                       check=True, capture_output=True, timeout=90, env={'TZ': 'Asia/Karachi', 'HOME': str(pathlib.Path.home())})
    im = Image.open(file).convert('RGB')                     # the stores refuse transparency
    assert im.size == (w * scale, h * scale), (file, im.size)
    im.save(file, optimize=True)
    print(file.relative_to(OUT), im.size)

for app, shots in SHOTS.items():
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Handler, directory=str(MOBILE / app / 'www')))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    for kind, (w, h, scale) in SIZES.items():
        top = round(h * .17); fw = round(w * .86); s = (fw - 12) / 390; fh = h - top - 8
        for name, page, cap, js in shots:
            path = f'/poster/{app}/{kind}/{name}'
            PAGES[path] = POSTER % dict(app=app, page=page, cap=cap, js=json.dumps(js), h=round(w * .082), top=top,
                                        pad=round(h * .02), fw=fw, fh=fh, s=s, ih=round((fh - 18) / s))
            shoot(srv.server_port, path, OUT / app / kind / f'{name}.png', w, h, scale)
    name, line = FEATURE[app]
    PAGES[f'/banner/{app}'] = BANNER % dict(app=app, name=name, line=line)
    shoot(srv.server_port, f'/banner/{app}', OUT / app / 'feature.png', 1024, 500, 1)
    Image.open(MOBILE / app / 'assets/icon-only.png').convert('RGB').resize((512, 512), Image.LANCZOS).save(OUT / app / 'icon-512.png')
