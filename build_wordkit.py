#!/usr/bin/env python3
"""
Deterministic Static Site + SEO/AEO Generator for WordKit (wordkitapp.com).
Generates the home page, tools and games, word lists, guides, legal pages, 404.html,
sitemap.xml, robots.txt, llms.txt, llms-full.txt, _redirects and _headers.
The tools' explanations and the guides are written in wordkit_content.py.
"""
import math
import hashlib
import json
import os
import re

import wordkit_content
from site_common import (COMPANY, FONT_CACHE_HEADERS, FONT_HEAD, MAILTO, ORGANIZATION, ORG_ID,
                         PUBLISHER, copy_fonts, privacy_html, terms_end, terms_intro, write_ads_txt)

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT_DIR, "WordKit")
BASE_URL = "https://wordkitapp.com"
TODAY = "2026-12-17"
GUIDES_PUBLISHED = "2026-12-17"

THEME_BOOT = """<script>
(function(){try{var s=localStorage.getItem('wk-theme');if(s==='light')document.documentElement.setAttribute('data-theme','light');}catch(e){}})();
</script>"""

SCRABBLE_VALS = {'a':1,'e':1,'i':1,'o':1,'u':1,'l':1,'n':1,'s':1,'t':1,'r':1,'d':2,'g':2,'b':3,'c':3,'m':3,'p':3,'f':4,'h':4,'v':4,'w':4,'y':4,'k':5,'j':8,'x':8,'q':10,'z':10}
def scr_score(w):
    return sum(SCRABBLE_VALS.get(c.lower(), 0) for c in w)

# Load our verified dictionary from wk-dict.js for static word-list page generation
with open(os.path.join(OUT_DIR, "wk-dict.js"), "r", encoding="utf-8") as f:
    dict_src = f.read()
# Content hash -> versioned URL, so wk-dict.js can be cached as immutable (see _headers)
DICT_URL = "/wk-dict.js?v=" + hashlib.sha256(dict_src.encode("utf-8")).hexdigest()[:10]
def unpack_lexicon(packed):
    """Front-coded entries: <prefix-len char 0-9/A-Z><suffix><markers>. Markers: '*'/'~' =
    British variant, '!' = not tournament-valid (see scripts/build_wk_lexicon.py).
    Returns (all words, tournament-valid words)."""
    words, tournament, prev = [], [], ""
    for e in packed.split("|"):
        n = int(e[0]) if e[0].isdigit() else ord(e[0]) - 55
        prev = prev[:n] + e[1:]
        w = prev.rstrip("*~!")
        words.append(w)
        if "!" not in prev[len(w):]:
            tournament.append(w)
    return words, tournament
DICT_WORDS, TOURNAMENT_WORDS = unpack_lexicon(re.search(r'window\.WK_LEX_PACKED = "([^"]+)"', dict_src).group(1))
TOURNAMENT_SET = set(TOURNAMENT_WORDS)
# Copy uses %%TOKENS%% that apply_count_tokens() fills from the real dictionary, so counts never go stale.
COUNT_TOKENS = {
    "%%LEX_COUNT%%": f"{len(DICT_WORDS):,}",
    "%%LEX_K%%": f"{round(len(DICT_WORDS) / 1000)}K",
    "%%TOURN_COUNT%%": f"{len(TOURNAMENT_WORDS):,}",
    "%%FIVE_COUNT%%": f"{sum(1 for w in DICT_WORDS if len(w) == 5):,}",
}
COMMON_5_WORDS = re.search(r'window\.WK_COMMON_5 = "([^"]+)"', dict_src).group(1).split(" ")

# Only pages whose JS actually reads the lexicon load wk-dict.js (~1.2 MB raw / ~0.5 MB gzip).
DICT_TOOL_IDS = {"unscramble", "anagram", "rhyme", "wordle", "scrabble", "spellingbee",
                 "random", "wordleplay", "wordladder"}

TOOLS = [
  {
    "id": "unscramble", "kind": "tool", "slug": "unscramble-tool",
    "h1": "Word Unscrambler",
    "eyebrow": "Unscramble · Blanks",
    "cta": "Try: AELRST →",
    "card_desc": "Type up to 15 jumbled letters, with ? for a blank, and see every word they make.",
    "title": "Word Unscrambler — Unscramble Letters Instantly | WordKit",
    "meta_desc": "Turn up to 15 jumbled letters into every word they can make. Works with blank tiles and shows Scrabble points, with tips for unscrambling by eye.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Word Unscrambler</h1>
        <p class="tool-desc">Type your letters to see every word they can make, longest first. Use <code>?</code> for a blank.</p>
        <div class="input-row">
          <input class="wk-input" id="unscramble-input" aria-label="Scrambled letters" placeholder="Enter letters e.g. AELRST?" maxlength="15">
          <button type="button" class="wk-btn" onclick="doUnscramble()">Unscramble</button>
        </div>
        <div class="filter-row" id="unscramble-filters"></div>
        <div id="unscramble-results"></div>
      </div>
      <aside class="tl-side">
        <div class="side-card">
          <div class="side-title">One-Click Examples</div>
          <div style="display:flex;flex-wrap:wrap;gap:6px">
            <button type="button" class="wk-btn-outline" onclick="quickUnscramble('AELRST')">AELRST</button>
            <button type="button" class="wk-btn-outline" onclick="quickUnscramble('QUARTZ?')">QUARTZ?</button>
            <button type="button" class="wk-btn-outline" onclick="quickUnscramble('PLANET')">PLANET</button>
            <button type="button" class="wk-btn-outline" onclick="quickUnscramble('SPRITE')">SPRITE</button>
          </div>
        </div>
        <div class="side-card">
          <div class="side-title">Scrabble Tile Values</div>
          <div style="font-family:var(--font-mono);font-size:12px;color:var(--ink2);line-height:1.85">
            1 pt: A, E, I, O, U, L, N, S, T, R<br>
            2 pts: D, G &nbsp;·&nbsp; 3 pts: B, C, M, P<br>
            4 pts: F, H, V, W, Y &nbsp;·&nbsp; 5 pts: K<br>
            8 pts: J, X &nbsp;·&nbsp; 10 pts: Q, Z &nbsp;·&nbsp; 0 pts: ?
          </div>
        </div>
      </aside>
    </div>""",
  },
  {
    "id": "anagram", "kind": "tool", "slug": "anagram-tool",
    "h1": "Anagram Finder",
    "eyebrow": "Uses every letter",
    "cta": "Try: LISTEN →",
    "card_desc": "Find words that use every letter of yours: LISTEN gives SILENT, ENLIST and TINSEL.",
    "title": "Anagram Finder — Exact Full-Length Anagram Solver | WordKit",
    "meta_desc": "Find every word made from exactly the same letters as yours. Handy for cryptic crosswords, with the biggest anagram families and how common anagrams are.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Anagram Finder</h1>
        <p class="tool-desc">Finds words of the same length that use every one of your letters once. Use <code>?</code> for an unknown letter.</p>
        <div class="input-row">
          <input class="wk-input" id="anagram-input" aria-label="Word to anagram" placeholder="Enter a word e.g. LISTEN" maxlength="12">
          <button type="button" class="wk-btn" onclick="doAnagram()">Find Anagrams</button>
        </div>
        <div id="anagram-results"></div>
      </div>
      <aside class="tl-side">
        <div class="side-card">
          <div class="side-title">Classic Anagram Families</div>
          <div style="display:flex;flex-wrap:wrap;gap:6px">
            <button type="button" class="wk-btn-outline" onclick="quickAnagram('LISTEN')">LISTEN</button>
            <button type="button" class="wk-btn-outline" onclick="quickAnagram('EARTH')">EARTH</button>
            <button type="button" class="wk-btn-outline" onclick="quickAnagram('STONE')">STONE</button>
            <button type="button" class="wk-btn-outline" onclick="quickAnagram('TRACE')">TRACE</button>
            <button type="button" class="wk-btn-outline" onclick="quickAnagram('ANGEL')">ANGEL</button>
          </div>
        </div>
      </aside>
    </div>""",
  },
  {
    "id": "rhyme", "kind": "tool", "slug": "rhyme-tool",
    "h1": "Rhyme Finder & Songwriting Dictionary",
    "eyebrow": "Perfect · Near · Slant",
    "cta": "Try: NIGHT →",
    "card_desc": "Find perfect, near and slant rhymes for songs, poems and rap.",
    "title": "Rhyme Finder — Perfect, Near & Slant Rhymes | WordKit",
    "meta_desc": "Find perfect, near and slant rhymes by sound, not spelling. For songs, poems and rap, with a plain guide to each kind of rhyme.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Rhyme Finder</h1>
        <p class="tool-desc">Finds words that sound alike, even when they're spelled differently, such as <em>night</em> and <em>kite</em>.</p>
        <div class="input-row">
          <input class="wk-input" id="rhyme-input" aria-label="Word to rhyme" placeholder="Enter a word e.g. night" maxlength="20" style="text-transform:lowercase">
          <button type="button" class="wk-btn" onclick="doRhyme()">Find Rhymes</button>
        </div>
        <div id="rhyme-results"></div>
      </div>
      <aside class="tl-side">
        <div class="side-card">
          <div class="side-title">Songwriter Prompts</div>
          <div style="display:flex;flex-wrap:wrap;gap:6px">
            <button type="button" class="wk-btn-outline" onclick="quickRhyme('night')">night</button>
            <button type="button" class="wk-btn-outline" onclick="quickRhyme('dream')">dream</button>
            <button type="button" class="wk-btn-outline" onclick="quickRhyme('fire')">fire</button>
            <button type="button" class="wk-btn-outline" onclick="quickRhyme('heart')">heart</button>
            <button type="button" class="wk-btn-outline" onclick="quickRhyme('time')">time</button>
            <button type="button" class="wk-btn-outline" onclick="quickRhyme('gold')">gold</button>
          </div>
        </div>
        <div class="side-card">
          <div class="side-title">Rhyme Categories</div>
          <div class="info-row">
            <div><div class="info-q" style="color:var(--accent)">Perfect Rhyme</div><div class="info-a">Identical stressed vowel + final consonants (night / flight / write).</div></div>
            <div><div class="info-q" style="color:var(--accent2)">Near / Assonance</div><div class="info-a">Shared stressed vowel with related ending consonant (time / fine / mind).</div></div>
            <div><div class="info-q" style="color:var(--accent3)">Slant / Consonance</div><div class="info-a">Shared ending consonant cluster with shifted vowel (spark / work).</div></div>
          </div>
        </div>
      </aside>
    </div>""",
  },
  {
    "id": "wordle", "kind": "tool", "slug": "wordle-tool",
    "h1": "Wordle Helper & Solver",
    "eyebrow": "Match the colors",
    "cta": "Solve today →",
    "card_desc": "Enter your guesses, set the tile colors and see which words still fit.",
    "title": "Wordle Helper & Solver — Filter by Tile Colors | WordKit",
    "meta_desc": "Enter your guesses and tile colors to see every word that still fits, everyday words first. Includes popular first words compared.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Wordle Helper</h1>
        <p class="tool-desc">Add each word you've guessed, then click its tiles to match the colors you saw: <strong>grey, yellow or green</strong>.</p>
        <div style="margin-bottom:1.25rem">
          <div class="field-label">1. Your Guesses (click tiles to change color)</div>
          <div id="wordle-guesses" style="display:flex;flex-direction:column;gap:8px;margin-bottom:1rem"></div>
          <div class="input-row" style="margin-bottom:.5rem">
            <input class="wordle-letter-input" id="wordle-guess-input" aria-label="5-letter guess" placeholder="CRANE" maxlength="5" style="flex:1">
            <button type="button" class="wk-btn" onclick="addWordleGuess()">Add Guess</button>
          </div>
          <button type="button" class="wk-btn-outline" onclick="clearWordleGuesses()" style="font-size:12px">Reset Board</button>
        </div>
        <div style="margin-bottom:1.1rem">
          <label class="field-label" for="wordle-excluded">2. Extra Eliminated Grey Letters (optional)</label>
          <input class="wk-input" id="wordle-excluded" placeholder="e.g. BDFHJ" maxlength="26" oninput="solveWordle()">
        </div>
        <button type="button" class="wk-btn" onclick="solveWordle()" style="width:100%;margin-bottom:1.25rem">Find Matching 5-Letter Words</button>
        <div id="wordle-results"><div class="empty-state"><span class="empty-icon">W</span>Add your first 5-letter guess above (e.g. SLATE or CRANE)</div></div>
      </div>
      <aside class="tl-side">
        <div class="side-card">
          <div class="side-title">Tile Color Rules</div>
          <div style="display:flex;flex-direction:column;gap:8px">
            <div style="display:flex;align-items:center;gap:10px"><div class="wordle-cell green" style="width:34px;height:34px;font-size:15px;cursor:default">S</div><span style="font-size:12.5px;color:var(--ink2)"><strong>Green:</strong> Exact position</span></div>
            <div style="display:flex;align-items:center;gap:10px"><div class="wordle-cell yellow" style="width:34px;height:34px;font-size:15px;cursor:default">L</div><span style="font-size:12.5px;color:var(--ink2)"><strong>Yellow:</strong> In word, different spot</span></div>
            <div style="display:flex;align-items:center;gap:10px"><div class="wordle-cell grey" style="width:34px;height:34px;font-size:15px;cursor:default">A</div><span style="font-size:12.5px;color:var(--ink2)"><strong>Grey:</strong> Absent (or no extra copy)</span></div>
          </div>
        </div>
        <div class="side-card">
          <div class="side-title">Best Information Openers</div>
          <div style="font-family:var(--font-mono);font-size:12.5px;color:var(--ink2);line-height:1.85">
            <strong>SLATE · CRANE · TRACE · STARE · CARET · AUDIO</strong><br>
            <span style="font-family:var(--font-sans);font-size:12px;color:var(--ink3)">Cover top English 5-letter frequencies (E, A, R, O, T, L, I, S, N, C).</span>
          </div>
        </div>
      </aside>
    </div>""",
  },
  {
    "id": "scrabble", "kind": "tool", "slug": "scrabble-tool",
    "h1": "Scrabble Word Finder & Rack Calculator",
    "eyebrow": "Scores · Blanks · +50",
    "cta": "Try: QUARTZ? →",
    "card_desc": "See every word your rack can make, highest score first.",
    "title": "Scrabble Word Finder — Best-Scoring Rack Plays | WordKit",
    "meta_desc": "See every tournament word your rack can make, highest score first, with blanks and the 50-point bonus counted. Plus tile values and tips.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Scrabble Word Finder</h1>
        <p class="tool-desc">Type your tiles, with <code>?</code> for a blank, to see every word you can play and what it scores.</p>
        <div class="input-row">
          <input class="wk-input" id="scr-rack" aria-label="Scrabble rack letters" placeholder="Your rack e.g. QUARTZ?" maxlength="12">
          <button type="button" class="wk-btn" onclick="doScrabble()">Find Best Plays</button>
        </div>
        <div style="display:flex;gap:1rem;margin-bottom:1.1rem;flex-wrap:wrap">
          <label style="display:flex;align-items:center;gap:6px;font-size:13px;color:var(--ink2);cursor:pointer"><input type="checkbox" id="scr-highscore" checked onchange="doScrabble()"> Sort by highest score first</label>
          <label style="display:flex;align-items:center;gap:6px;font-size:13px;color:var(--ink2);cursor:pointer"><input type="checkbox" id="scr-2letter" onchange="doScrabble()"> Filter 2-letter hooks only</label>
        </div>
        <div id="scr-results"></div>
      </div>
      <aside class="tl-side">
        <div class="side-card">
          <div class="side-title">Essential Reference Lists</div>
          <div style="display:flex;flex-direction:column;gap:6px">
            <a class="wk-btn-outline" href="/2-letter-scrabble-words">All 107 2-Letter Scrabble Words →</a>
            <a class="wk-btn-outline" href="/q-without-u-words">Q Without U Words →</a>
            <a class="wk-btn-outline" href="/high-scoring-scrabble-words">High-Score J/Q/X/Z Words →</a>
            <a class="wk-btn-outline" href="/vowel-heavy-words">Vowel-Dump Words →</a>
          </div>
        </div>
      </aside>
    </div>""",
  },
  {
    "id": "spellingbee", "kind": "tool", "slug": "spellingbee-tool",
    "h1": "Spelling Bee Solver & Pangram Finder",
    "eyebrow": "Seven letters",
    "cta": "Find Pangrams →",
    "card_desc": "Find every word and pangram in a seven-letter honeycomb.",
    "title": "Spelling Bee Solver — Pangrams & Genius Rank | WordKit",
    "meta_desc": "Enter seven letters and the middle one to find every word and pangram, with points and ranks explained and tips for finding more yourself.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Spelling Bee Solver</h1>
        <p class="tool-desc">Finds every word of four or more letters that uses only your seven letters and includes the middle one.</p>
        <div style="display:grid;grid-template-columns:1.4fr .8fr;gap:1rem;margin-bottom:1rem">
          <div>
            <label class="field-label" for="bee-all">All 7 Honeycomb Letters</label>
            <input class="wk-input" id="bee-all" placeholder="AEILNRT" maxlength="7">
          </div>
          <div>
            <label class="field-label" for="bee-center">Mandatory Center</label>
            <input class="wk-input" id="bee-center" placeholder="R" maxlength="1" style="text-align:center;font-size:20px">
          </div>
        </div>
        <button type="button" class="wk-btn" onclick="doSpellingBee()" style="width:100%;margin-bottom:1.25rem">Solve Honeycomb</button>
        <div id="bee-results"></div>
      </div>
      <aside class="tl-side">
        <div class="side-card">
          <div class="side-title">Official Scoring Rules</div>
          <div class="info-row">
            <div><div class="info-q" style="color:var(--accent)">Pangram (+7 Bonus)</div><div class="info-a">Uses all 7 distinct honeycomb letters at least once (e.g., 7-letter pangram = 7 + 7 = 14 pts).</div></div>
            <div><div class="info-q">4-Letter Words</div><div class="info-a">Worth 1 point each.</div></div>
            <div><div class="info-q">5+ Letter Words</div><div class="info-a">Worth 1 point per letter (e.g., 6 letters = 6 pts).</div></div>
          </div>
        </div>
      </aside>
    </div>""",
  },
  {
    "id": "random", "kind": "tool", "slug": "random-tool",
    "h1": "Random Word Generator",
    "eyebrow": "Games · Prompts",
    "cta": "Generate Words →",
    "card_desc": "Draw random words by length or first letter for games, lessons and writing.",
    "title": "Random Word Generator — Custom Length & Prefix | WordKit",
    "meta_desc": "Draw random English words by number, length or first letter. For drawing games, spelling practice and writing prompts, with ideas to try.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Random Word Generator</h1>
        <p class="tool-desc">Draws random words from our %%LEX_COUNT%%-word list. Choose how many, how long and what they start with.</p>
        <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:.85rem;margin-bottom:1rem">
          <div><label class="field-label" for="rw-count">Word Count</label><input type="number" class="wk-input" id="rw-count" value="12" min="1" max="50" style="text-transform:none"></div>
          <div><label class="field-label" for="rw-min">Min Letters</label><input type="number" class="wk-input" id="rw-min" value="4" min="2" max="12" style="text-transform:none"></div>
          <div><label class="field-label" for="rw-max">Max Letters</label><input type="number" class="wk-input" id="rw-max" value="8" min="2" max="12" style="text-transform:none"></div>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:.85rem;margin-bottom:1.1rem">
          <div><label class="field-label" for="rw-starts">Starts With (optional)</label><input class="wk-input" id="rw-starts" placeholder="e.g. ST" maxlength="4"></div>
          <div><label class="field-label" for="rw-type">Preset Filter</label><select id="rw-type" class="wk-select" onchange="generateRandomWords()"><option value="any">Custom Min/Max Length</option><option value="short">Short (2–4 letters)</option><option value="medium">Medium (5–7 letters)</option><option value="long">Long (8–12 letters)</option><option value="highscore">High Scrabble Score (16+ pts)</option></select></div>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:1.25rem">
          <button type="button" class="wk-btn" onclick="generateRandomWords()">Generate Words</button>
          <button type="button" class="wk-btn-outline" onclick="copyRandomWords()">Copy All Words</button>
        </div>
        <div id="rw-results"></div>
      </div>
      <aside class="tl-side">
        <div class="side-card">
          <div class="side-title">Quick Picks</div>
          <div style="display:flex;flex-direction:column;gap:6px">
            <button type="button" class="wk-btn-outline" onclick="setRWPreset(6,5,5,'','any')">Six 5-Letter Wordle Starters</button>
            <button type="button" class="wk-btn-outline" onclick="setRWPreset(10,5,8,'','any')">10 Pictionary / Catchphrase Words</button>
            <button type="button" class="wk-btn-outline" onclick="setRWPreset(3,5,9,'','any')">3 Words for a Story</button>
            <button type="button" class="wk-btn-outline" onclick="setRWPreset(8,4,10,'','highscore')">8 High-Value Scrabble Words</button>
          </div>
        </div>
      </aside>
    </div>""",
  },
  {
    "id": "wordleplay", "kind": "game", "slug": "wordleplay-tool",
    "h1": "Daily 5-Letter Word Game",
    "eyebrow": "Game · New each day",
    "cta": "Play today →",
    "card_desc": "Guess the hidden five-letter word in six tries. New word each day.",
    "title": "Daily Word Game — Free 5-Letter Puzzle & Practice | WordKit",
    "meta_desc": "Guess the hidden five-letter word in six tries. A new everyday word each day, unlimited practice rounds and good pairs of opening words.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <div style="display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:1rem;margin-bottom:1.25rem">
          <div>
            <div style="font-family:var(--font-mono);font-size:11px;color:var(--accent);text-transform:uppercase;letter-spacing:.08em;margin-bottom:4px" id="wl-mode-badge">Daily Puzzle</div>
            <h1 class="tool-title" style="margin-bottom:0">Daily 5-Letter Word</h1>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap">
            <button type="button" class="wk-btn-outline" onclick="wlShare()">Share Grid</button>
            <button type="button" class="wk-btn-outline" onclick="initWordlePlay(false)">Today's Word</button>
            <button type="button" class="wk-btn" style="padding:8px 14px;font-size:13px" onclick="initWordlePlay(true)">Practice Word ↻</button>
          </div>
        </div>
        <div id="wl-grid" style="margin-bottom:1rem"></div>
        <div id="wl-msg" style="font-family:var(--font-mono);font-size:13px;font-weight:700;color:var(--accent);margin-bottom:1rem;min-height:22px;text-align:center"></div>
        <div id="wl-keyboard"></div>
      </div>
      <aside class="tl-side">
        <div class="side-card">
          <div class="side-title">Your Daily Stats</div>
          <div class="stat-row">
            <div class="stat-item"><span class="stat-n" id="wl-streak-n">0</span><span class="stat-l">Win Streak</span></div>
            <div class="stat-item"><span class="stat-n" id="wl-played-n">0</span><span class="stat-l">Days Played</span></div>
          </div>
        </div>
        <div class="side-card">
          <div class="side-title">Color Clues</div>
          <div class="info-row">
            <div><div class="info-q" style="color:var(--tile-green-bd)">Green Tile</div><div class="info-a">Correct letter in the exact spot.</div></div>
            <div><div class="info-q" style="color:var(--tile-yellow-bd)">Yellow Tile</div><div class="info-a">Letter is in the word, different spot.</div></div>
            <div><div class="info-q" style="color:var(--ink3)">Grey Tile</div><div class="info-a">Letter is not in the secret word.</div></div>
          </div>
        </div>
      </aside>
    </div>""",
  },
  {
    "id": "crossword", "kind": "game", "slug": "crossword-tool",
    "h1": "Free Mini Crossword Puzzle",
    "eyebrow": "Game · 5×5",
    "cta": "Play Mini →",
    "card_desc": "Ten quick clues on a 5×5 grid, with a different puzzle first each day.",
    "title": "Free Mini Crossword Puzzle — 5×5 Daily Grids | WordKit",
    "meta_desc": "Play free 5×5 mini crosswords on your phone or computer. 30 original puzzles with everyday words, a different one first each day.",
    "main_html": """<div class="tl-main">
      <div style="display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:1rem;margin-bottom:1.25rem">
        <div>
          <h1 class="tool-title" style="margin-bottom:.25rem">5×5 Mini Crossword</h1>
          <p class="tool-desc" style="margin-bottom:0">Ten clues on a 5×5 grid. Every letter belongs to two words. Tap a square twice to switch direction.</p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          <button type="button" class="wk-btn-outline" onclick="newCrossword(true)">Next Puzzle ↻</button>
          <button type="button" class="wk-btn-outline" onclick="checkCrossword()">Check</button>
          <button type="button" class="wk-btn" style="padding:8px 16px" onclick="revealCrossword()">Reveal</button>
        </div>
      </div>
      <div id="cw-complete-msg" class="banner-complete" style="display:none">
        <span>🎉 Mini Crossword Complete! Every Across &amp; Down clue solved!</span>
        <button type="button" class="wk-btn" style="padding:6px 14px;font-size:12.5px" onclick="newCrossword(true)">Play Next Mini →</button>
      </div>
      <div class="cw-layout">
        <div class="cw-grid-wrap">
          <input id="cw-mobile-input" class="cw-hidden-input" type="text" inputmode="text" autocapitalize="characters" autocomplete="off" aria-label="Crossword letter input">
          <div class="cw-grid" id="cw-grid"></div>
          <div style="margin-top:.75rem;font-family:var(--font-mono);font-size:12.5px;color:var(--accent);max-width:280px" id="cw-active-clue">Select a square to begin</div>
        </div>
        <div>
          <div class="cw-tabs">
            <button type="button" class="cw-tab on" id="cwt-across" onclick="setCWTab('across')">Across (5)</button>
            <button type="button" class="cw-tab" id="cwt-down" onclick="setCWTab('down')">Down (5)</button>
          </div>
          <div class="clue-list" id="cw-clues"></div>
        </div>
      </div>
    </div>""",
  },
  {
    "id": "wordsearch", "kind": "game", "slug": "wordsearch-tool",
    "h1": "Online Word Search Generator",
    "eyebrow": "Game · 5 themes",
    "cta": "Start searching →",
    "card_desc": "Find ten hidden words in a 12×12 grid. A new grid every time.",
    "title": "Free Word Search Game — Themed 12×12 Puzzles | WordKit",
    "meta_desc": "Find ten hidden words in a 12×12 grid. Choose animals, countries, sports, fruits or colors, with a new grid every time and tips for searching faster.",
    "main_html": """<div class="tl-main">
      <div style="display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:1rem;margin-bottom:1.25rem">
        <div>
          <h1 class="tool-title" style="margin-bottom:.25rem">Word Search Puzzle</h1>
          <p class="tool-desc" style="margin-bottom:0">Words run across, down and diagonally, forward and backward. Drag along a word, or tap its first and last letters.</p>
        </div>
        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
          <select id="ws-theme" class="wk-select" style="width:auto" aria-label="Word search theme" onchange="newWordSearch()">
            <option value="animals">Theme: Animals</option>
            <option value="countries">Theme: Countries</option>
            <option value="sports">Theme: Sports</option>
            <option value="fruits">Theme: Fruits</option>
            <option value="colors">Theme: Colors</option>
          </select>
          <button type="button" class="wk-btn" style="padding:9px 16px" onclick="newWordSearch()">New Grid ↻</button>
        </div>
      </div>
      <div id="ws-complete" class="banner-complete" style="display:none">
        <span>🎉 All hidden words found! Sharp eyes!</span>
        <button type="button" class="wk-btn" style="padding:6px 14px;font-size:12.5px" onclick="newWordSearch()">Generate New Grid →</button>
      </div>
      <div class="ws-layout">
        <div>
          <div class="ws-wrap"><div class="ws-grid" id="ws-grid"></div></div>
          <div style="font-family:var(--font-mono);font-size:12px;color:var(--ink3);margin-top:.55rem" id="ws-status">Drag across a word, or click its first and last letters</div>
        </div>
        <div>
          <div class="side-title">Words to Find</div>
          <div class="ws-words" id="ws-words"></div>
          <div style="margin-top:1rem;font-family:var(--font-mono);font-size:12.5px;color:var(--accent)" id="ws-score">0 of 10 words found</div>
        </div>
      </div>
    </div>""",
  },
  {
    "id": "hangman", "kind": "game", "slug": "hangman-tool",
    "h1": "Play Hangman Online",
    "eyebrow": "Game · 5 topics",
    "cta": "Play Hangman →",
    "card_desc": "Guess the word one letter at a time before the drawing is finished.",
    "title": "Play Hangman Online — Classic Word-Guessing Game | WordKit",
    "meta_desc": "Play hangman online with 125 words across five topics. Includes which letters to guess first for short, medium and long words.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <div style="display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:1rem;margin-bottom:1.25rem">
          <div>
            <h1 class="tool-title" style="margin-bottom:.25rem">Hangman</h1>
            <p class="tool-desc" style="margin-bottom:0">Pick a topic, then guess one letter at a time. The sixth wrong guess ends the game.</p>
          </div>
          <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center">
            <select id="hm-cat" class="wk-select" style="width:auto" aria-label="Hangman category" onchange="newHangman()">
              <option value="animals">Animals</option>
              <option value="countries">Countries</option>
              <option value="tech">Technology</option>
              <option value="food">Food &amp; Culinary</option>
              <option value="sports">Sports</option>
            </select>
            <button type="button" class="wk-btn" style="padding:9px 16px" onclick="newHangman()">New Word ↻</button>
          </div>
        </div>
        <div style="display:flex;gap:2rem;flex-wrap:wrap;align-items:flex-start">
          <svg class="hangman-svg" width="140" height="160" id="hm-svg" aria-label="Hangman drawing"></svg>
          <div style="flex:1;min-width:240px">
            <div id="hm-letters" style="display:flex;flex-wrap:wrap;gap:4px;margin-bottom:1.25rem;min-height:46px"></div>
            <div style="margin-bottom:.5rem;font-family:var(--font-mono);font-size:12px;color:var(--ink3)">Wrong guesses: <span style="color:var(--accent3);font-weight:700" id="hm-wrong">0/6</span></div>
            <div id="hm-msg" style="font-family:var(--font-mono);font-size:13.5px;font-weight:700;color:var(--accent);margin-bottom:.85rem;min-height:20px"></div>
            <div class="kbd-row" id="hm-kbd-row1"></div>
            <div class="kbd-row" id="hm-kbd-row2"></div>
          </div>
        </div>
      </div>
      <aside class="tl-side">
        <div class="side-card">
          <div class="side-title">Session Scoreboard</div>
          <div class="stat-row">
            <div class="stat-item"><span class="stat-n" id="hm-wins">0</span><span class="stat-l">Wins</span></div>
            <div class="stat-item"><span class="stat-n" id="hm-losses">0</span><span class="stat-l">Losses</span></div>
          </div>
        </div>
        <div class="side-card">
          <div class="side-title">Good First Guesses</div>
          <div class="info-a">Start with the vowels <strong>E, A, I and O</strong>, then try <strong>R, N, T and L</strong>. They appear in the most words.</div>
        </div>
      </aside>
    </div>""",
  },
  {
    "id": "wordladder", "kind": "game", "slug": "wordladder-tool",
    "h1": "Word Ladder Solver & Game",
    "eyebrow": "Game and solver",
    "cta": "COLD → WARM →",
    "card_desc": "Turn one word into another, one letter at a time.",
    "title": "Word Ladder Solver & Game — Shortest Path | WordKit",
    "meta_desc": "Turn one word into another by changing one letter at a time. Find the shortest route or build your own, with classic ladders to try.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Word Ladder Solver &amp; Game</h1>
        <p class="tool-desc">Change <strong>one letter at a time</strong> to get from the first word to the second. Every step must be a real word.</p>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin-bottom:1rem">
          <div><label class="field-label" for="wl-start">Start Word</label><input class="wk-input" id="wl-start" placeholder="COLD" maxlength="6"></div>
          <div><label class="field-label" for="wl-target">Target Word</label><input class="wk-input" id="wl-target" placeholder="WARM" maxlength="6"></div>
        </div>
        <div style="display:flex;gap:8px;margin-bottom:1.25rem;flex-wrap:wrap">
          <button type="button" class="wk-btn" onclick="solveWordLadder()">Find Shortest Path</button>
          <button type="button" class="wk-btn-outline" onclick="randomWordLadder()">Random Classic Puzzle ↻</button>
        </div>
        <div id="wl-ladder-results"></div>
        <div id="wl-play-area" style="display:none;margin-top:1.5rem;padding-top:1.25rem;border-top:1px solid var(--border)">
          <div class="side-title">Try Your Own Alternative Chain</div>
          <div id="wl-play-chain" style="display:flex;flex-direction:column;gap:6px"></div>
          <div class="input-row" style="margin-top:.75rem;margin-bottom:.35rem">
            <input class="wk-input" id="wl-play-input" aria-label="Next word step" placeholder="Next 1-letter step" maxlength="6">
            <button type="button" class="wk-btn" onclick="submitLadderStep()">Add Step</button>
          </div>
          <div id="wl-play-msg" style="font-family:var(--font-mono);font-size:12.5px;color:var(--accent);min-height:18px"></div>
        </div>
      </div>
      <aside class="tl-side">
        <div class="side-card">
          <div class="side-title">Lewis Carroll Classics</div>
          <div style="display:flex;flex-direction:column;gap:6px">
            <button type="button" class="wk-btn-outline" onclick="setLadder('CAT','DOG')">CAT → DOG</button>
            <button type="button" class="wk-btn-outline" onclick="setLadder('COLD','WARM')">COLD → WARM</button>
            <button type="button" class="wk-btn-outline" onclick="setLadder('LOVE','HATE')">LOVE → HATE</button>
            <button type="button" class="wk-btn-outline" onclick="setLadder('LEAD','GOLD')">LEAD → GOLD</button>
            <button type="button" class="wk-btn-outline" onclick="setLadder('HEAD','TAIL')">HEAD → TAIL</button>
          </div>
        </div>
      </aside>
    </div>""",
  }
]

# Standalone Reference Word-List Pages (Massive AEO / AI Citation Magnet!)
TWL_2_NOTES = {
  'AA':'Rough basaltic volcanic lava','AB':'Abdominal muscle','AD':'Advertisement','AE':'One (Scots)','AG':'Agriculture','AH':'Exclamation','AI':'Three-toed sloth','AL':'East Indian tree','AM':'Present of be','AN':'Indefinite article','AR':'Letter R','AS':'To the same degree','AT':'In the position of','AW':'Expression of protest','AX':'Cutting tool','AY':'Affirmative vote',
  'BA':'Eternal soul in Egyptian myth','BE':'To exist','BI':'Bisexual; two','BO':'Pal, friend','BY':'Near; side issue','DA':'Dad','DE':'Of, from (names)','DO':'Musical first tone','ED':'Education','EF':'Letter F','EH':'Interjection','EL':'Elevated railway','EM':'Typographic quad','EN':'Half an em','ER':'Hesitation sound','ES':'Letter S','ET':'Past tense of eat','EW':'Expression of disgust','EX':'Former partner; letter X',
  'FA':'Fourth musical tone','FE':'Hebrew letter','GI':'Martial arts uniform','GO':'Classic board game; depart','HA':'Sound of surprise','HE':'Male person','HI':'Greeting','HM':'Thoughtful sound','HO':'Attention call','ID':'Freudian instinctual psyche','IF':'Condition','IN':'Inside','IS':'Present of be','IT':'Neuter pronoun','JO':'Sweetheart (Scots)','KA':'Egyptian spiritual double','KI':'Vital life force (qi)','LA':'Sixth musical tone','LI':'Chinese distance unit','LO':'Look, behold',
  'MA':'Mother','ME':'Objective pronoun','MI':'Third musical tone','MM':'Assent murmur','MO':'Moment','MU':'12th Greek letter','MY':'Possessive','NA':'No, not','NE':'Born with the name of','NO':'Negative vote','NU':'13th Greek letter','OD':'Hypothetical natural force','OE':'Faroe whirlwind','OF':'Belonging to','OH':'Surprise cry','OI':'Hey!','OK':'Approval','OM':'Meditative mantra','ON':'Atop; active','OP':'Abstract art style','OR':'Heraldic gold; conjunction','OS':'Bone, or glacial ridge','OW':'Cry of pain','OX':'Draft bovine','OY':'Dismay cry',
  'PA':'Father','PE':'17th Hebrew letter','PI':'Ratio C/d (π)','PO':'Chamber pot','QI':'Circulating life energy (11 pts!)','RE':'Second musical tone','SH':'Quiet!','SI':'Seventh musical tone','SO':'Fifth musical tone','TA':'Thanks','TE':'Musical tone ti','TI':'Seventh musical tone','TO':'Toward','UH':'Hesitation','UM':'Doubt sound','UN':'One','UP':'Raise','US':'Objective we','UT':'Musical tone do','WE':'First-person plural','WO':'Woe','XI':'14th Greek letter (9 pts!)','XU':'Vietnamese monetary unit (9 pts!)','YA':'You','YE':'Plural you','YO':'Greeting','ZA':'Slang for pizza (11 pts!)'
}

Q_NO_U_NOTES = [
  ("QI","2","11 pts","Vital life force in Chinese philosophy — #1 most-played Scrabble word"),
  ("QIS","3","12 pts","Plural of qi"),
  ("QAT","3","12 pts","Evergreen shrub chewed as a stimulant (also kat)"),
  ("QATS","4","13 pts","Plural of qat"),
  ("QADI","4","14 pts","Islamic civil judge"),
  ("QADIS","5","15 pts","Plural of qadi"),
  ("QAID","4","14 pts","Tribal chieftain or fortress commander"),
  ("QAIDS","5","15 pts","Plural of qaid"),
  ("QOPH","4","18 pts","19th letter of the Hebrew alphabet"),
  ("QOPHS","5","19 pts","Plural of qoph"),
  ("QANAT","5","14 pts","Ancient gently sloping underground aqueduct"),
  ("QANATS","6","15 pts","Plural of qanat"),
  ("TRANQ","5","14 pts","Short for tranquilizer"),
  ("TRANQS","6","15 pts","Plural of tranq"),
  ("UMIAQ","5","16 pts","Open Inuit skin boat"),
  ("UMIAQS","6","17 pts","Plural of umiaq"),
  ("CINQ","4","15 pts","The number five on dice or cards"),
  ("COQ","3","14 pts","Trimming of cock feathers"),
  ("FAQIR","5","17 pts","Ascetic mendicant monk (also fakir)"),
  ("FIQH","4","19 pts","Traditional Islamic jurisprudence"),
  ("NIQAB","5","16 pts","Face veil leaving the eyes uncovered"),
  ("SUQ","3","12 pts","Open-air Middle Eastern marketplace (souk)"),
  ("TALAQ","5","14 pts","Traditional unilateral divorce"),
  ("WAQF","4","19 pts","Charitable endowment under Islamic law"),
  ("QIGONG","6","17 pts","Chinese system of breathing and meditative movement"),
  ("QINTAR","6","15 pts","Monetary subunit of Albania (1/100 lek)")
]

HIGH_SCORE_WORDS = sorted(
  [w.upper() for w in TOURNAMENT_WORDS if 3 <= len(w) <= 7 and scr_score(w) >= 18],
  key=lambda x: (-scr_score(x), len(x), x)
)[:100]

VOWEL_HEAVY_WORDS = sorted(
  [w.upper() for w in TOURNAMENT_WORDS if 4 <= len(w) <= 7 and sum(1 for c in w if c in 'aeiou') >= 4],
  key=lambda x: (-sum(1 for c in x.lower() if c in 'aeiou'), len(x), x)
)[:100]

WORD_LIST_PAGES = [
  {
    "slug": "2-letter-scrabble-words",
    "h1": "All 107 Official 2-Letter Scrabble Words",
    "badge": "Tournament NWL / TWL",
    "title": "All 107 2-Letter Scrabble Words — List & Points | WordKit",
    "meta_desc": "Complete reference table of all 107 valid 2-letter Scrabble words (AA to ZA, including QI, XI, XU, JO, OK, EW) with exact point values and definitions.",
    "intro": "Mastering the <strong>107 official two-letter Scrabble words</strong> (North American NWL / TWL) is the fastest way to add 40–70 points per game. Two-letter hooks let you play parallel to existing board words and cash in high-value J, Q, X, and Z tiles twice on a single turn.",
    "words": sorted(TWL_2_NOTES.keys()),
    "headers": ["Word", "Scrabble Points", "Starting Hook", "Brief Definition"],
    "rows": [[w, f"{scr_score(w)} pts", f"Starts with {w[0]}", TWL_2_NOTES[w]] for w in sorted(TWL_2_NOTES.keys())],
    "faqs": [
      ("How many 2-letter words are legal in North American Scrabble?", "There are 107 official 2-letter words in the NASPA Word List (NWL), including EW and OK, both added in 2018."),
      ("What are the highest-scoring 2-letter Scrabble words?", "QI (11 pts) and ZA (11 pts) tie for highest base score, followed by JO (9 pts), XI (9 pts), XU (9 pts), EX (9 pts), AX (9 pts), and OX (9 pts)."),
      ("Are 2-letter words with C or V legal in North American Scrabble?", "No—there are zero valid 2-letter words containing C or V in North American NWL (though CH is valid in international Collins CSW).")
    ]
  },
  {
    "slug": "q-without-u-words",
    "h1": "Q Without U Scrabble Words",
    "badge": "Power Tile Rescue",
    "title": "Q Without U Words — Full Scrabble List & Points | WordKit",
    "meta_desc": "Stuck with the 10-point Q and no U? Browse Q-without-U Scrabble words (QI, QAT, QOPH, QANAT, TRANQ, FAQIR, SUQ) with lengths, scores, and meanings.",
    "intro": "Drawing the <strong>10-point Q tile</strong> without a U doesn't have to freeze your rack. Below are the essential <strong>Q-without-U words</strong> sorted from shortest emergency hooks (QI, SUQ, QAT) to 5- and 6-letter scorers. The last column shows which are in WordKit's tournament list (ENABLE + the 107 official two-letter words); the rest are newer official NWL or Collins-only words, so check them against your tournament's list.",
    "words": [r[0] for r in Q_NO_U_NOTES],
    "headers": ["Word", "Length", "Base Points", "Definition", "In WordKit Tournament List"],
    "rows": [list(r) + ["Yes" if r[0].lower() in TOURNAMENT_SET else "No — newer NWL or Collins; check your list"] for r in Q_NO_U_NOTES],
    "faqs": [
      ("What is the single most useful Q-without-U word?", "QI (11 base points) is the most frequently played word in competitive Scrabble—dropping Q on a Triple Letter square parallel to an I scores 62 points in two letters!"),
      ("Which Q-without-U words end in Q?", "SUQ, COQ, CINQ, FIQH (ends in H), TRANQ, TALAQ, and UMIAQ let you dump Q at the end of a word."),
      ("Can Q-without-U words take an S plural?", "Yes—QIS, QATS, QADIS, QAIDS, QOPHS, QANATS, TRANQS, UMIAQS, SUQS, and WAQFS all take a legal trailing S.")
    ]
  },
  {
    "slug": "5-letter-wordle-words",
    "h1": "5-Letter Wordle Words & High-Frequency Bank",
    "badge": "Everyday Words",
    "title": "5-Letter Words for Wordle — Common Words & Openers | WordKit",
    "meta_desc": "Browse curated common 5-letter English words ideal for daily Wordle openers, pattern training, and deduction—sorted by vowel/consonant coverage.",
    "intro": "Official daily 5-letter word games choose solutions from ~2,300 familiar singular words rather than obscure plurals. Below are top high-information 5-letter words ranked by unique common-letter coverage, followed by our curated everyday 5-letter bank.",
    "words": [w.upper() for w in COMMON_5_WORDS[:160]],
    "headers": ["Word", "Unique Letters", "Vowels", "Scrabble Score"],
    "rows": [[w.upper(), str(len(set(w))), ", ".join(sorted({c.upper() for c in w if c in 'aeiou'})), f"{scr_score(w)} pts"] for w in COMMON_5_WORDS[:80]],
    "faqs": [
      ("What makes a great 5-letter Wordle starting word?", "Five unique letters drawn from the 10 most frequent letters in 5-letter solutions: E, A, R, O, T, L, I, S, N, C (such as SLATE, CRANE, TRACE, STARE, or LEAST)."),
      ("Why are plural 4-letter nouns ending in -S excluded here?", "Daily Wordle answer lists omit trivial regular plurals like BIKES or CAKES, so practicing on non-plural 5-letter root words matches real gameplay."),
      ("Need to filter by Green and Yellow clues right now?", "Open WordKit's interactive Wordle Helper (/wordle-tool) to filter by exact tile colors.")
    ]
  },
  {
    "slug": "high-scoring-scrabble-words",
    "h1": "High-Scoring Scrabble Words (J, Q, X, Z & K)",
    "badge": "18+ Base Points",
    "title": "High-Scoring Scrabble Words with J, Q, X & Z | WordKit",
    "meta_desc": "Memorize 100 short, high-scoring 3-to-7-letter Scrabble words worth 18+ base points before board multipliers—packed with Z, Q, J, X, and K.",
    "intro": "Short words packed with <strong>Q (10), Z (10), J (8), X (8), and K (5)</strong> regularly outscore long words when placed across Double-Letter and Triple-Word bonus squares. Every word below scores <strong>18+ raw points</strong> before board multipliers.",
    "words": HIGH_SCORE_WORDS,
    "headers": ["Word", "Length", "Base Tile Score", "Power Tiles Used"],
    "rows": [[w, f"{len(w)} letters", f"{scr_score(w)} pts", ", ".join(sorted({c for c in w if c in 'JQXZK'})) or "High-density"] for w in HIGH_SCORE_WORDS[:75]],
    "faqs": [
      ("What is the highest-scoring 4-letter word in Scrabble?", "QUIZ, worth 22 points (Q10 + U1 + I1 + Z10). JAZZ looks bigger, but the set has only one Z, so the second must be a blank and it scores 19."),
      ("How many Z and J tiles are in a standard Scrabble bag?", "Only 1 Z, 1 Q, 1 J, 1 X, and 1 K—so a word with two Zs, like BUZZ, needs a blank for the second. PIZZAZZ has four Zs, so it can't be played at all: there are only two blanks."),
      ("How do Triple Word Scores multiply with Triple Letter Scores?", "Letter multipliers apply FIRST to the individual tile, and Word multipliers multiply the entire word sum afterward.")
    ]
  },
  {
    "slug": "vowel-heavy-words",
    "h1": "Vowel-Heavy Words (4+ Vowels) for Tile Dumps",
    "badge": "4–5 Vowels",
    "title": "Vowel-Heavy Words to Unload Scrabble Racks | WordKit",
    "meta_desc": "Stuck with a rack full of A, E, I, O, U? Use these 4-to-7-letter vowel-heavy words (ADIEU, AUDIO, LOUIE, AUREI, QUEUE, MIAOU) to balance your rack.",
    "intro": "Every Scrabble and Words With Friends player hits the dreaded 5- or 6-vowel rack. Instead of wasting a turn exchanging tiles (0 points), play one of these <strong>4-to-7-letter vowel-dump words</strong> to score points while restoring crisp consonant-vowel balance.",
    "words": VOWEL_HEAVY_WORDS,
    "headers": ["Word", "Total Length", "Vowel Count", "Vowels Unloaded"],
    "rows": [[w, f"{len(w)} letters", f"{sum(1 for c in w.lower() if c in 'aeiou')} vowels", "".join(c for c in w if c in 'AEIOU')] for w in VOWEL_HEAVY_WORDS[:75]],
    "faqs": [
      ("What are the shortest words with 4 vowels?", "5-letter words with 4 vowels—such as ADIEU, AUDIO, AUREI, LOUIE, MIAOU, OUIJA, and QUEUE—clear four vowels using only one consonant!"),
      ("What is the ideal vowel-to-consonant balance to leave on your rack?", "After your play, aim to leave an even split (1–2 vowels out of 3–4 kept tiles) and avoid keeping duplicate I's or U's."),
      ("Which 5-letter word has the highest vowel ratio?", "AUREI, ADIEU, AUDIO, and MIAOU are 80% vowels (4 vowels + 1 consonant).")
    ]
  }
]

# --- Grouped lists: "groups" is [(heading, words)]; the table explains the words worth learning first. ---
def _with(letter, n):
    return [w.upper() for w in TOURNAMENT_WORDS if len(w) == n and letter in w]

def _letter_page(letter, pts, intro, notes, faqs):
    L = letter.upper()
    groups = [(f"{n}-letter words with {L}", _with(letter, n)) for n in (2, 3, 4, 5)]
    total = sum(len(g) for _, g in groups)
    assert all(w.lower() in TOURNAMENT_SET and letter in w.lower() for w, _ in notes), "note for a word not on the list"
    return {
      "slug": f"short-{letter}-words",
      "h1": f"Short Scrabble Words with {L}",
      "badge": f"{L} = {pts} points",
      "card": f"{total} words with {L}, from 2 to 5 letters.",
      "title": f"Scrabble Words with {L}: 2, 3, 4 & 5 Letters | WordKit",
      "meta_desc": f"All {total} two- to five-letter words with {L} in WordKit's tournament list, grouped by length with Scrabble points, plus the short ones to learn first.",
      "intro": intro,
      "groups": groups,
      "headers": ["Word", "Points", "Meaning"],
      "rows": [[w, f"{scr_score(w)} pts", d] for w, d in notes],
      "faqs": faqs(groups)
    }

NO_VOWEL_WORDS = [w.upper() for w in TOURNAMENT_WORDS if not set(w) & set("aeiou")]
NO_VOWEL_NO_Y = [w for w in NO_VOWEL_WORDS if "Y" not in w]
THREE_LETTER = [w.upper() for w in TOURNAMENT_WORDS if len(w) == 3]
TOP_THREE = sorted(THREE_LETTER, key=lambda w: (-scr_score(w), w))
TILE_BAG = dict(zip("abcdefghijklmnopqrstuvwxyz", (9,2,2,4,12,2,3,2,9,1,1,4,2,6,8,2,1,6,4,6,4,2,2,1,2,1)))
def draw_ways(w):
    """Ways to draw exactly these letters (no blanks) from a full 100-tile bag."""
    return math.prod(math.comb(TILE_BAG[c], w.count(c)) for c in set(w))
SEVENS = [w for w in TOURNAMENT_WORDS if len(w) == 7]
LIKELY_BINGOS = sorted(SEVENS, key=lambda w: (-draw_ways(w), w))[:200]
def stem_count(stem):
    return sum(1 for w in SEVENS if all(w.count(c) >= stem.count(c) for c in set(stem)))
NEWER = "Our list is ENABLE plus the 107 official two-letter words, so a few newer official words"

WORD_LIST_PAGES += [
  {
    "slug": "3-letter-scrabble-words",
    "h1": "3-Letter Scrabble Words",
    "badge": f"{len(THREE_LETTER)} Words, A to Z",
    "card": f"{len(THREE_LETTER)} three-letter words, A to Z, with points.",
    "title": "3-Letter Scrabble Words: Full A–Z List with Points | WordKit",
    "meta_desc": f"{len(THREE_LETTER)} three-letter Scrabble words grouped A to Z with points, plus the highest scorers and which two-letter words each one extends.",
    "intro": f"These <strong>{len(THREE_LETTER)} three-letter words</strong> are the glue of a Scrabble game: they turn a two-letter word into a new play and fit where nothing longer will. {NEWER}, such as QIS, ZAS and ZEN, aren't shown.",
    "groups": [(f"Starting with {c}", [w for w in THREE_LETTER if w[0] == c]) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if any(w[0] == c for w in THREE_LETTER)],
    "table_title": "The 40 Highest-Scoring 3-Letter Words",
    "headers": ["Word", "Points", "Add a letter to the front of", "Add a letter to the end of"],
    "rows": [[w, f"{scr_score(w)} pts", w[1:] if w[1:] in TWL_2_NOTES else "–", w[:2] if w[:2] in TWL_2_NOTES else "–"] for w in TOP_THREE[:40]],
    "faqs": [
      ("What is the highest-scoring 3-letter Scrabble word?", f"{TOP_THREE[0]}, worth {scr_score(TOP_THREE[0])} points before any bonus squares. Next are " + ", ".join(f"{w} ({scr_score(w)})" for w in TOP_THREE[1:5]) + "."),
      ("What are the 3-letter words with Q?", ", ".join(_with("q", 3)) + " are in our list. QIS, the plural of QI, is also valid in official North American play."),
      ("Which 3-letter words have no vowels?", ", ".join(w for w in THREE_LETTER if w in NO_VOWEL_NO_Y) + " have no A, E, I, O, U or Y.")
    ]
  },
  _letter_page("j", 8,
    f"The <strong>J is worth 8 points</strong> and is hard to place, because JO is the only two-letter word that uses it. Learn the three-letter words first, then the four-letter words that hold a J in the middle or at the end. {NEWER} may be missing.",
    [("JO", "A sweetheart (Scots)"), ("HAJ", "The pilgrimage to Mecca"), ("RAJ", "Rule or sovereignty, in India"), ("TAJ", "A tall cone-shaped cap"), ("JEU", "A game (from French); plural JEUX"), ("JUS", "The juices from cooked meat"), ("JOW", "To toll a bell"), ("JEE", "To turn to the right"), ("DJIN", "A spirit in Islamic belief"), ("HAJJ", "Another spelling of haj"), ("JATO", "A jet-assisted takeoff"), ("JIAO", "A Chinese unit of money"), ("JUGA", "A plural of jugum, a paired part of a plant or wing"), ("PUJA", "A Hindu act of worship"), ("SOJA", "The soybean"), ("AJEE", "Off to one side"), ("MOJO", "A magic charm"), ("DOJO", "A martial arts school")],
    lambda g: [
      ("What 2-letter words have a J?", "Only one: JO, worth 9 points. It takes an E to make JOE and a B, G, T, W or Y to make JOB, JOG, JOT, JOW or JOY."),
      ("What 3-letter words end in J?", ", ".join(w for w in g[1][1] if w[-1] == "J") + ". Each lets you drop the J after two common letters."),
      ("How many J tiles are in Scrabble?", "One, worth 8 points. A word with two Js, such as HAJJ or JUJU, needs a blank for the second.")
    ]),
  _letter_page("x", 8,
    f"The <strong>X is the friendliest big tile</strong>: 8 points, and five two-letter words to play it in. On a bonus square where it counts both across and down, a two-letter X play can beat a much longer word. {NEWER} may be missing.",
    [("AX", "A chopping tool"), ("EX", "A former partner; the letter X"), ("OX", "A work animal of the cattle family"), ("XI", "A Greek letter"), ("XU", "A Vietnamese coin"), ("PYX", "A container for Communion bread"), ("ZAX", "A tool for cutting roof slates"), ("KEX", "A dry, hollow plant stalk"), ("RAX", "To stretch out (Scots)"), ("GOX", "Oxygen in gas form"), ("LOX", "Smoked salmon; liquid oxygen"), ("PAX", "A ceremonial kiss of peace"), ("OXO", "Containing oxygen"), ("XYST", "A covered walk or garden path"), ("CALX", "The residue left after heating a mineral"), ("ILEX", "The holly genus"), ("IXIA", "A South African flower"), ("FALX", "A sickle-shaped body part"), ("ROUX", "Flour and fat cooked to thicken a sauce"), ("CRUX", "The key point")],
    lambda g: [
      ("What 2-letter words have an X?", "Five: AX, EX, OX, XI and XU. Each scores 9 points before bonus squares."),
      ("What short words start with X?", ", ".join(w for _, ws in g for w in ws if w[0] == "X") + "."),
      ("How many points can a 2-letter X word score?", "Up to 50 from a triple-letter square. With X on the triple and AX or OX made both across and down, each word is worth 25 (24 for X plus 1).")
    ]),
  _letter_page("z", 10,
    f"The <strong>Z is worth 10 points</strong>, level with Q for the highest tile, but it's far easier to play. Start with ZA and the three-letter words, then the four-letter ones that end in Z. {NEWER}, such as ZAS and ZEN, aren't shown.",
    [("ZA", "Pizza, informally"), ("ADZ", "A tool for shaping wood"), ("AZO", "Containing nitrogen, in chemistry"), ("COZ", "A cousin, informally"), ("FEZ", "A brimless felt hat"), ("ZEK", "A prisoner in a Soviet labour camp"), ("ZAX", "A tool for cutting roof slates"), ("ZEE", "The letter Z"), ("ZIN", "Zinfandel wine"), ("ZOA", "Plural of zoon, a whole product of one fertilised egg"), ("PHIZ", "A face"), ("FRIZ", "To form into tight curls"), ("PREZ", "A president, informally"), ("OYEZ", "A court crier's call for silence"), ("CZAR", "A Russian emperor"), ("TZAR", "Another spelling of czar"), ("IZAR", "A long cotton garment worn by Muslim women"), ("ZARF", "A metal holder for a coffee cup"), ("ZORI", "A Japanese sandal"), ("ORZO", "Rice-shaped pasta")],
    lambda g: [
      ("What 2-letter words have a Z?", "ZA, short for pizza, is the only one in our list. It scores 11 points before bonus squares."),
      ("What 3-letter words end in Z?", ", ".join(w for w in g[1][1] if w[-1] == "Z") + "."),
      ("Can you play JAZZ, FUZZ or BUZZ in Scrabble?", "Yes, but the set has only one Z, so the second must be a blank worth 0. BUZZ then scores 14, FUZZ 15 and JAZZ 19.")
    ]),
  {
    "slug": "words-without-vowels",
    "h1": "Words Without Vowels",
    "badge": "No A, E, I, O or U",
    "card": f"{len(NO_VOWEL_WORDS)} words with no A, E, I, O or U.",
    "title": f"{len(NO_VOWEL_WORDS)} Words Without Vowels (and {len(NO_VOWEL_NO_Y)} Without Y) | WordKit",
    "meta_desc": f"{len(NO_VOWEL_WORDS)} valid words with no A, E, I, O or U, from HMM and NTH to RHYTHMS, including {len(NO_VOWEL_NO_Y)} with no Y either. With Scrabble points and meanings.",
    "intro": f"Stuck with a rack of consonants? These <strong>{len(NO_VOWEL_WORDS)} tournament words have no A, E, I, O or U</strong>. Most use Y as the vowel sound, but {len(NO_VOWEL_NO_Y)} don't even have a Y.",
    "groups": [("No vowels and no Y", sorted(NO_VOWEL_NO_Y, key=lambda w: (len(w), w)))] + [
      (f"{n} letters, with Y", [w for w in NO_VOWEL_WORDS if len(w) == n and "Y" in w]) for n in range(2, 8) if any(len(w) == n and "Y" in w for w in NO_VOWEL_WORDS)],
    "headers": ["Word", "Points", "Meaning"],
    "rows": [[w, f"{scr_score(w)} pts", d] for w, d in [
      ("CWM", "A steep-sided hollow on a mountain (Welsh)"), ("CRWTH", "An old Welsh stringed instrument"), ("NTH", "Being the last in a long series"), ("PHT", "A sound of mild annoyance"), ("PHPHT", "Another spelling of pht"), ("BRR", "A sound made when cold"), ("TSK", "To make a sound of disapproval"), ("TSKTSK", "To tsk again and again"), ("PSST", "A sound to catch someone's attention"),
      ("PYX", "A container for Communion bread"), ("XYST", "A covered walk or garden path"), ("WYN", "An Old English letter"), ("WYND", "A narrow lane (Scots)"), ("SYZYGY", "Three bodies in space in a straight line"), ("XYLYL", "A chemical group"), ("FLYSCH", "A layered sandy rock"), ("GHYLL", "A ravine"), ("RHYTHM", "A regular beat"), ("SYLPH", "A slim, graceful person"), ("TRYST", "A meeting between lovers")]],
    "faqs": [
      ("What is the longest word without A, E, I, O or U?", "RHYTHMS, at 7 letters, is the longest everyday one. " + " and ".join(w for w in NO_VOWEL_WORDS if len(w) == 7 and w != "RHYTHMS") + " are the same length."),
      ("Which words have no vowels and no Y?", ", ".join(sorted(NO_VOWEL_NO_Y, key=lambda w: (len(w), w))) + "."),
      ("Is Y a vowel?", "It's both. Y is a consonant in YES and stands for a vowel sound in MYTH, which is why words like RHYTHM can be spelled without A, E, I, O or U.")
    ]
  },
  {
    "slug": "7-letter-bingo-words",
    "h1": "The 200 Most Likely 7-Letter Bingo Words",
    "badge": "+50 Bonus Plays",
    "card": "The 200 seven-letter words you're most likely to draw.",
    "title": "7-Letter Scrabble Words: 200 Likeliest Bingos | WordKit",
    "meta_desc": f"Which 7-letter words are you most likely to draw in Scrabble? We ranked all {len(SEVENS):,} in our tournament list by tile odds. Learn these 200 bingos first.",
    "intro": f"Playing all seven tiles earns a <strong>50-point bonus</strong>, called a bingo. We took all {len(SEVENS):,} seven-letter words in our tournament list and worked out how many ways each can be drawn from a full bag of 100 tiles, without blanks. These 200 come up most often, so they're the ones to learn first.",
    "groups": [("Most likely: 1 to 50", [w.upper() for w in LIKELY_BINGOS[:50]]), ("51 to 100", [w.upper() for w in LIKELY_BINGOS[50:100]]), ("101 to 200", [w.upper() for w in LIKELY_BINGOS[100:]])],
    "table_title": "The 30 Likeliest Bingos and Their Odds",
    "headers": ["Word", "Points with bonus", "Chance of drawing it first"],
    "rows": [[w.upper(), f"{scr_score(w) + 50} pts", f"1 in {round(math.comb(100, 7) / draw_ways(w), -2):,.0f}"] for w in LIKELY_BINGOS[:30]],
    "faqs": [
      ("What is the most likely 7-letter word in Scrabble?", f"ARENITE, RETINAE and TRAINEE share first place, as they're made of the same letters. The chance of drawing exactly those seven from a full bag is about 1 in {round(math.comb(100, 7) / draw_ways('trainee'), -2):,.0f}."),
      ("Which six letters make the most bingos?", f"Of the well-known stems, SATIRE completes {stem_count('satire')} seven-letter words in our list, SATINE {stem_count('satine')} and RETINA {stem_count('retina')}. Keep those letters when you can and play off the rest."),
      ("How many points is a bingo worth?", "50 points on top of the word's normal score, including any bonus squares. The 50 is added at the end and isn't doubled or tripled.")
    ]
  },
]
for lp in WORD_LIST_PAGES:
    lp.setdefault("words", [w for _, ws in lp.get("groups", []) for w in ws])

CROSSWORDS = 30  # wk-app.js; checked below
with open(os.path.join(OUT_DIR, "wk-app.js"), encoding="utf-8") as f:
    _js = f.read()
assert len(re.findall(r"""title"?: ?["']Mini #\d""", _js)) + len(re.findall(r'^  \[\["', _js, re.M)) == CROSSWORDS
FACTS = wordkit_content.Facts(DICT_WORDS, TOURNAMENT_WORDS, COMMON_5_WORDS)
_copy = wordkit_content.tool_copy(FACTS, CROSSWORDS)
for t in TOOLS:
    t.update(_copy[t["id"]])
GUIDES = wordkit_content.guides(FACTS, sorted(TWL_2_NOTES))
PAGE_NAMES = {x["slug"]: x["h1"] for x in TOOLS + WORD_LIST_PAGES + GUIDES}

def nav_html(active_slug=""):
    primary = [
      ("unscramble-tool", "Unscramble"),
      ("anagram-tool", "Anagram"),
      ("wordle-tool", "Wordle Helper"),
      ("scrabble-tool", "Scrabble"),
      ("rhyme-tool", "Rhymes"),
      ("spellingbee-tool", "Spelling Bee"),
      ("crossword-tool", "Crossword"),
      ("wordleplay-tool", "Daily Word"),
      ("guides", "Guides")
    ]
    links = "\n".join(
      f'    <a href="/{slug}" class="nav-btn{" on" if active_slug==slug else ""}">{label}</a>'
      for slug, label in primary
    )
    drawer_links = "\n".join(
      f'    <a href="/{t["slug"]}">{t["h1"]}</a>' for t in TOOLS
    ) + '\n    <a href="/2-letter-scrabble-words">2-Letter Words</a>\n    <a href="/q-without-u-words">Q Without U</a>\n    <a href="/guides">Guides</a>'
    return f"""<nav class="top-nav" aria-label="Primary">
  <a class="logo" href="/">WordKit <span class="logo-badge">%%LEX_K%% words</span></a>
  <div class="nav-links">
{links}
  </div>
  <div class="nav-actions">
    <button type="button" id="wk-theme-btn" class="theme-toggle" onclick="toggleWKTheme()">☀ Light</button>
    <button type="button" class="mobile-menu-btn" aria-label="Toggle tools menu" onclick="toggleMobileMenu()">☰ Tools</button>
  </div>
</nav>
<div class="mobile-drawer" id="mobile-drawer">
  <div class="mobile-drawer-grid">
{drawer_links}
  </div>
</div>
<div class="subbar">
  <div class="subbar-inner">
    <span class="streak-pill" id="wk-streak"></span>
    <div id="wk-recent" style="display:flex;align-items:center;gap:6px;flex-wrap:wrap"></div>
  </div>
</div>"""

FOOTER_LISTS = "\n".join(f'      <a href="/{lp["slug"]}">{lp["h1"]}</a>' for lp in WORD_LIST_PAGES)
FOOTER_GUIDES = "\n".join(f'      <a href="/{g["slug"]}">{g["h1"]}</a>' for g in GUIDES)
FOOTER_HTML = f"""<footer>
  <div class="footer-inner">
    <div>
      <div class="footer-logo">WordKit</div>
      <div class="footer-desc">Free word tools, games, word lists and guides. Made by Oryxen Labs.</div>
    </div>
    <div class="footer-col">
      <h4>Word Solvers</h4>
      <a href="/unscramble-tool">Word Unscrambler</a>
      <a href="/anagram-tool">Anagram Finder</a>
      <a href="/wordle-tool">Wordle Helper</a>
      <a href="/scrabble-tool">Scrabble Word Finder</a>
      <a href="/spellingbee-tool">Spelling Bee Solver</a>
      <a href="/rhyme-tool">Rhyme Finder</a>
      <a href="/random-tool">Random Word Generator</a>
    </div>
    <div class="footer-col">
      <h4>Word Games</h4>
      <a href="/wordleplay-tool">Daily 5-Letter Word</a>
      <a href="/crossword-tool">5×5 Mini Crossword</a>
      <a href="/wordsearch-tool">Word Search</a>
      <a href="/hangman-tool">Hangman</a>
      <a href="/wordladder-tool">Word Ladder</a>
    </div>
    <div class="footer-col">
      <h4>Word Lists</h4>
{FOOTER_LISTS}
    </div>
    <div class="footer-col">
      <h4>Guides</h4>
{FOOTER_GUIDES}
    </div>
    <div class="footer-col">
      <h4>About &amp; Legal</h4>
      <a href="/about">About WordKit</a>
      <a href="/privacy">Privacy Policy</a>
      <a href="/terms">Terms of Use</a>
      <a href="/contact">Contact</a>
      <a href="/llms.txt">AI / LLMs Guide</a>
    </div>
  </div>
  <div class="footer-bottom">
    <span>© 2026 ORYXEN LABS. ALL RIGHTS RESERVED</span>
    <span>FREE · ZERO SIGNUP</span>
  </div>
</footer>"""

def head_meta(title, desc, path, schema_obj, noindex=False, extra_head=""):
    canon = f"{BASE_URL}/{path}".rstrip("/")
    if path == "":
        canon = f"{BASE_URL}/"
    robots = '<meta name="robots" content="noindex, follow">\n' if noindex else '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">\n'
    schema_tag = f'<script type="application/ld+json">\n{json.dumps(schema_obj, indent=2, ensure_ascii=False)}\n</script>' if schema_obj else ''
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#10243A">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}<link rel="canonical" href="{canon}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<meta property="og:site_name" content="WordKit">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE_URL}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="WordKit — free word game toolkit: unscrambler, anagram finder, Wordle helper, Scrabble finder and daily word game">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{BASE_URL}/og-image.png">
<meta name="twitter:image:alt" content="WordKit — free word game toolkit: unscrambler, anagram finder, Wordle helper, Scrabble finder and daily word game">
{FONT_HEAD}
<link rel="stylesheet" href="/wk-style.css">
{THEME_BOOT}
{extra_head}{schema_tag}
</head>"""

def guide_card(g):
    return f"""<a class="wk-card" href="/{g['slug']}">
        <div class="wk-card-title">{g['h1']}</div>
        <div class="wk-card-desc">{g['desc']}</div>
        <div class="wk-card-cta" style="color:var(--accent)">Read the guide →</div>
      </a>"""

def build_index():
    solvers = [t for t in TOOLS if t["kind"] == "tool"]
    games = [t for t in TOOLS if t["kind"] == "game"]
    colors = ["var(--accent)", "var(--accent2)", "var(--accent3)"]

    def render_card(t, idx):
        col = colors[idx % 3]
        return f"""<div class="wk-card-wrap">
        <a class="wk-card" href="/{t['slug']}">
          <div class="wk-card-eyebrow" style="color:{col}">{t['eyebrow']}</div>
          <div class="wk-card-title">{t['h1']}</div>
          <div class="wk-card-desc">{t['card_desc']}</div>
          <div class="wk-card-cta" style="color:{col}">{t['cta']}</div>
        </a>
        <button type="button" class="wk-home-card-pin" data-pin-id="{t['id']}" aria-label="Pin {t['h1']}" onclick="wkTogglePin('{t['id']}',event)">★</button>
      </div>"""

    solver_cards = "\n".join(render_card(t, i) for i, t in enumerate(solvers))
    game_cards = "\n".join(render_card(t, i) for i, t in enumerate(games))
    list_cards = "\n".join(
      f"""<a class="wk-card" href="/{lp['slug']}">
        <div class="wk-card-eyebrow" style="color:var(--accent)">{lp['badge']}</div>
        <div class="wk-card-title">{lp['h1']}</div>
        <div class="wk-card-desc">{lp['meta_desc']}</div>
        <div class="wk-card-cta" style="color:var(--accent)">Browse table →</div>
      </a>"""
      for lp in WORD_LIST_PAGES
    )

    guide_cards = "\n".join(guide_card(g) for g in GUIDES)

    schema = {
      "@context": "https://schema.org",
      "@graph": [
        ORGANIZATION,
        {
          "@type": "WebSite",
          "@id": f"{BASE_URL}/#website",
          "name": "WordKit",
          "url": f"{BASE_URL}/",
          "publisher": {"@id": ORG_ID},
          "description": "Free word tools, games, word lists and guides."
        },
        {
          "@type": "ItemList",
          "name": "WordKit Solvers, Games & Word Lists",
          "numberOfItems": len(TOOLS) + len(WORD_LIST_PAGES),
          "itemListElement": [
            {"@type": "ListItem", "position": i+1, "name": item["h1"], "url": f"{BASE_URL}/{item['slug']}"}
            for i, item in enumerate(TOOLS + WORD_LIST_PAGES)
          ]
        }
      ]
    }

    html = f"""{head_meta("WordKit — Word Unscrambler, Wordle Helper & Word Games", "Free word tools and games: unscramble letters, find anagrams and rhymes, get help with Wordle and Scrabble, and play a daily word and mini crosswords.", "", schema)}
<body>
{nav_html("")}
<main id="home-view">
  <section class="hero">
    <div class="hero-eyebrow">%%LEX_COUNT%% words · Free · No sign-up</div>
    <h1>The word<br>toolkit for<br><em>every game</em></h1>
    <p class="hero-sub">Unscramble letters, find rhymes and anagrams, get unstuck on today's puzzle, or play a quick game of your own.</p>
    <div class="tool-pills">
      <a href="/unscramble-tool" class="tool-pill">Word Unscrambler</a>
      <a href="/anagram-tool" class="tool-pill">Anagram Finder</a>
      <a href="/wordle-tool" class="tool-pill">Wordle Helper</a>
      <a href="/scrabble-tool" class="tool-pill">Scrabble Finder</a>
      <a href="/rhyme-tool" class="tool-pill">Rhyme Finder</a>
      <a href="/crossword-tool" class="tool-pill">5×5 Mini Crossword</a>
      <a href="/2-letter-scrabble-words" class="tool-pill">107 2-Letter Words</a>
    </div>
  </section>

  <div class="home-container">
    <section class="daily-word-card" aria-label="Word of the day and trivia">
      <div>
        <div style="font-family:var(--font-mono);font-size:11px;font-weight:700;color:var(--accent);text-transform:uppercase;letter-spacing:.1em;margin-bottom:.45rem">Word of the Day</div>
        <div id="wotd-word" style="font-family:var(--font-serif);font-size:30px;font-weight:900;color:var(--ink);margin-bottom:.2rem">EPHEMERAL</div>
        <div id="wotd-pos" style="font-family:var(--font-mono);font-size:12px;color:var(--ink3);margin-bottom:.5rem">adjective</div>
        <div id="wotd-def" style="font-size:14px;color:var(--ink2);line-height:1.6;margin-bottom:.65rem">Lasting for a remarkably brief time; fleeting and transitory.</div>
        <div id="wotd-ex" style="font-size:13px;color:var(--ink3);font-style:italic;line-height:1.55">"The desert wildflowers are ephemeral, blooming for just a few days after rain."</div>
      </div>
      <div>
        <div style="font-family:var(--font-mono);font-size:11px;font-weight:700;color:var(--accent2);text-transform:uppercase;letter-spacing:.1em;margin-bottom:.5rem">Daily Word Trivia</div>
        <div id="wk-daily-q" style="font-size:14px;font-weight:700;color:var(--ink);margin-bottom:.75rem;line-height:1.5"></div>
        <div id="wk-daily-opts" style="display:flex;flex-direction:column;gap:6px"></div>
      </div>
    </section>

    <div class="wk-pers-row" id="wk-pers-wrap">
      <div id="wk-pin-row" style="display:none">
        <div class="wk-pers-label" style="margin-bottom:.4rem">★ Pinned Tools</div>
        <div class="wk-pin-strip" id="wk-pin-strip"></div>
      </div>
      <div id="wk-freq-row" style="display:none">
        <div class="wk-pers-label" style="margin-bottom:.4rem">Frequently Used</div>
        <div class="wk-pin-strip" id="wk-freq-strip"></div>
      </div>
    </div>

    <div class="wk-tab-bar" id="wk-home-tabs" role="tablist">
      <button type="button" class="wk-tab on" data-wt="wk-ht-tools">Solvers &amp; Tools <span class="wct">{len(solvers)}</span></button>
      <button type="button" class="wk-tab" data-wt="wk-ht-games">Playable Games <span class="wct">{len(games)}</span></button>
      <button type="button" class="wk-tab" data-wt="wk-ht-lists">Word Lists <span class="wct">{len(WORD_LIST_PAGES)}</span></button>
      <button type="button" class="wk-tab" data-wt="wk-ht-daily">Today's Picks</button>
    </div>

    <div class="wk-cards-grid" id="wk-ht-tools">
      {solver_cards}
    </div>

    <div class="wk-cards-grid" style="display:none" id="wk-ht-games">
      {game_cards}
    </div>

    <div class="wk-cards-grid" style="display:none" id="wk-ht-lists">
      {list_cards}
    </div>

    <div class="wk-cards-grid" style="display:none" id="wk-ht-daily">
      <div class="wk-card" style="cursor:default;border-color:var(--accent)">
        <div class="wk-card-eyebrow" style="color:var(--accent)">Today's Vocabulary</div>
        <div id="ht-wotd-word" style="font-family:var(--font-serif);font-size:26px;font-weight:900;color:var(--ink);margin-bottom:.2rem">EPHEMERAL</div>
        <div id="ht-wotd-pos" style="font-family:var(--font-mono);font-size:11px;color:var(--ink3);margin-bottom:.45rem">adjective</div>
        <div id="ht-wotd-def" class="wk-card-desc">Lasting for a remarkably brief time; fleeting and transitory.</div>
      </div>
      <a class="wk-card" href="/wordleplay-tool">
        <div class="wk-card-eyebrow" style="color:var(--accent2)">Daily 5-Letter Puzzle</div>
        <div class="wk-card-title">Play Today's Daily Word</div>
        <div class="wk-card-desc">Six tries to find today's word, then as many practice rounds as you like.</div>
        <div class="wk-card-cta" style="color:var(--accent2)">Play now →</div>
      </a>
      <div class="wk-card" style="cursor:default">
        <div class="wk-card-eyebrow" style="color:var(--accent3)">Daily Trivia</div>
        <div id="ht-wk-daily-q" style="font-size:13.5px;font-weight:700;color:var(--ink);margin-bottom:.65rem"></div>
        <div id="ht-wk-daily-opts" style="display:flex;flex-direction:column;gap:5px"></div>
      </div>
    </div>

    <section class="home-guides" aria-labelledby="home-guides-title">
      <h2 id="home-guides-title">Get better at word games</h2>
      <p>Our guides explain the methods behind the tools. The figures in them are counted from our own word lists.</p>
      <div class="wk-cards-grid">
      {guide_cards}
      </div>
    </section>
  </div>
</main>
{FOOTER_HTML}
<script src="/wk-app.js"></script>
</body>
</html>
"""
    with open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

def page_links(slugs):
    return " · ".join(f'<a href="/{s}">{PAGE_NAMES[s]}</a>' for s in slugs)

def build_tool_page(t):
    # Dictionary pages fetch wk-dict.js in the background (wk-app.js reads data-dict-src),
    # so the page renders and becomes interactive before the ~1.2 MB word list arrives.
    needs_dict = t["id"] in DICT_TOOL_IDS
    dict_preload = f'<link rel="preload" href="{DICT_URL}" as="script" fetchpriority="low">\n' if needs_dict else ""
    dict_attr = f' data-dict-src="{DICT_URL}"' if needs_dict else ""
    sections = "\n".join(f"      <h2>{h}</h2>\n      {body}" for h, body in t["sections"])
    if "table_rows" in t:
        sections += f'\n      <h2>{t["table_title"]}</h2>\n      ' + wordkit_content.table(t["table_headers"], t["table_rows"])
    more = ([t["guide"]] if t["guide"] else []) + [o["slug"] for o in TOOLS if o["kind"] == t["kind"] and o is not t][:3]
    faq_html = "\n".join(
      f'<details class="faq-details"{" open" if i==0 else ""}><summary>{q}</summary><p>{a}</p></details>'
      for i, (q, a) in enumerate(t["faqs"])
    )
    schema = {
      "@context": "https://schema.org",
      "@graph": [
        {
          "@type": "WebApplication",
          "@id": f"{BASE_URL}/{t['slug']}#app",
          "name": t["h1"],
          "url": f"{BASE_URL}/{t['slug']}",
          "description": t["meta_desc"],
          "applicationCategory": "GameApplication" if t["kind"]=="game" else "UtilitiesApplication",
          "operatingSystem": "All",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
          "publisher": PUBLISHER,
          "dateModified": TODAY
        },
        {
          "@type": "BreadcrumbList",
          "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "WordKit", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": t["h1"], "item": f"{BASE_URL}/{t['slug']}"}
          ]
        },
        {
          "@type": "FAQPage",
          "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in t["faqs"]
          ]
        }
      ]
    }
    html = f"""{head_meta(t["title"], t["meta_desc"], t["slug"], schema, extra_head=dict_preload)}
<body data-tool-id="{t['id']}"{dict_attr}>
{nav_html(t["slug"])}
<main>
  <div class="tool-area">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="/">WordKit</a> <span>›</span>
      <span>{"Word Games" if t["kind"]=="game" else "Word Solvers"}</span> <span>›</span>
      <span aria-current="page">{t["h1"]}</span>
    </nav>
    {t["main_html"]}
  </div>

  <article class="aeo-guide">
    <div class="aeo-card">
      <h2>About this {"game" if t["kind"]=="game" else "tool"}</h2>
      <p>{t["intro"]}</p>
      <div class="aeo-tldr">
        <div class="aeo-tldr-label">{"Good to know" if t["id"] != "wordleplay" else "What the colors mean"}</div>
        <p>{t["tip"]}</p>
      </div>
{sections}

      <h2>Frequently Asked Questions</h2>
      <div class="faq-list">
        {faq_html}
      </div>

      <div class="methodology-box">
        <span><strong>Where this comes from:</strong> {t["source"]}</span>
      </div>
      <p class="more-lists">{"Read next" if t["guide"] else "Try next"}: {page_links(more)}</p>
    </div>
  </article>
</main>
{FOOTER_HTML}
<script src="/wk-app.js"></script>
</body>
</html>
"""
    with open(os.path.join(OUT_DIR, f"{t['slug']}.html"), "w", encoding="utf-8") as f:
        f.write(html)

def build_word_list_page(lp):
    def chip_row(words, gap="2rem"):
        return f'<div class="word-chips" style="margin-bottom:{gap}">' + "".join(
          f'<button type="button" class="word-chip" onclick="copyWord(\'{w}\')" title="Click to copy {w}">{w} <span style="font-size:10.5px;opacity:.65">{scr_score(w)}</span></button>'
          for w in words
        ) + "</div>"
    if "groups" in lp:
        chips = "\n".join(f'<h2 style="font-family:var(--font-serif);font-size:18px;margin-bottom:.6rem">{name} <span style="font-size:13px;color:var(--ink3)">({len(ws)})</span></h2>\n{chip_row(ws, "1.4rem")}' for name, ws in lp["groups"])
    else:
        chips = chip_row(lp["words"])
    table_title = lp.get("table_title", "Worth Learning First" if "groups" in lp else "Complete Reference Table")
    related = " · ".join(f'<a href="/{o["slug"]}">{o["h1"]}</a>' for o in WORD_LIST_PAGES if o is not lp)
    th_cells = "".join(f"<th>{h}</th>" for h in lp["headers"])
    tr_rows = "\n".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in lp["rows"])
    faq_html = "\n".join(
      f'<details class="faq-details"{" open" if i==0 else ""}><summary>{q}</summary><p>{a}</p></details>'
      for i, (q, a) in enumerate(lp["faqs"])
    )
    schema = {
      "@context": "https://schema.org",
      "@graph": [
        {
          "@type": "ItemList",
          "name": lp["h1"],
          "url": f"{BASE_URL}/{lp['slug']}",
          "description": lp["meta_desc"],
          "numberOfItems": len(lp["words"]),
          "itemListElement": [
            {"@type": "ListItem", "position": i+1, "name": w}
            for i, w in enumerate(lp["words"][:50])
          ]
        },
        {
          "@type": "BreadcrumbList",
          "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "WordKit", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": lp["h1"], "item": f"{BASE_URL}/{lp['slug']}"}
          ]
        },
        {
          "@type": "FAQPage",
          "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in lp["faqs"]
          ]
        }
      ]
    }
    html = f"""{head_meta(lp["title"], lp["meta_desc"], lp["slug"], schema)}
<body>
{nav_html(lp["slug"])}
<main>
  <div class="tool-area">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="/">WordKit</a> <span>›</span>
      <span>Reference Word Lists</span> <span>›</span>
      <span aria-current="page">{lp["h1"]}</span>
    </nav>
    <section class="tl-main">
      <div style="font-family:var(--font-mono);font-size:11px;color:var(--accent);text-transform:uppercase;letter-spacing:.08em;margin-bottom:.35rem">{lp["badge"]}</div>
      <h1 class="tool-title">{lp["h1"]}</h1>
      <p class="tool-desc">{lp["intro"]}</p>
      <div class="results-header">
        <div class="results-label">{len(lp["words"])} Quick-Copy Words (number = base Scrabble points)</div>
        <div class="results-count">Click any word chip to copy</div>
      </div>
      {chips}

      <h2 style="font-family:var(--font-serif);font-size:21px;margin-bottom:.75rem">{table_title}</h2>
      <div class="aeo-table-wrap">
        <table class="aeo-table">
          <thead><tr>{th_cells}</tr></thead>
          <tbody>
            {tr_rows}
          </tbody>
        </table>
      </div>

      <h2 style="font-family:var(--font-serif);font-size:21px;margin:1.75rem 0 .75rem">Frequently Asked Questions</h2>
      <div class="faq-list">
        {faq_html}
      </div>
      <h2 style="font-family:var(--font-serif);font-size:21px;margin:1.75rem 0 .75rem">More Word Lists</h2>
      <p class="more-lists" style="line-height:1.9">{related}</p>
      <p class="more-lists" style="margin-top:.75rem">Have your own letters? Try the <a href="/scrabble-tool">Scrabble word finder</a> or the <a href="/unscramble-tool">word unscrambler</a>.</p>
    </section>
  </div>
</main>
{FOOTER_HTML}
<script src="/wk-app.js"></script>
</body>
</html>
"""
    with open(os.path.join(OUT_DIR, f"{lp['slug']}.html"), "w", encoding="utf-8") as f:
        f.write(html)

def build_guides():
    def page(slug, title, desc, crumbs, body, schema):
        html = f"""{head_meta(title, desc, slug, schema)}
<body>
{nav_html("guides")}
<main>
  <div class="tool-area guide-top">
    <nav class="breadcrumbs" aria-label="Breadcrumb"><a href="/">WordKit</a> <span>›</span> {crumbs}</nav>
  </div>
{body}
</main>
{FOOTER_HTML}
<script src="/wk-app.js"></script>
</body>
</html>
"""
        with open(os.path.join(OUT_DIR, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write(html)

    def crumb_schema(*trail):
        return {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": f"{BASE_URL}/{s}"} for i, (n, s) in enumerate(trail)]}

    for g in GUIDES:
        url = f"{BASE_URL}/{g['slug']}"
        schema = {"@context": "https://schema.org", "@graph": [
            {"@type": "Article", "@id": f"{url}#article", "headline": g["h1"], "description": g["desc"], "url": url,
             "mainEntityOfPage": url, "image": f"{BASE_URL}/og-image.png", "datePublished": GUIDES_PUBLISHED, "dateModified": TODAY,
             "author": PUBLISHER, "publisher": PUBLISHER},
            crumb_schema(("WordKit", ""), ("Guides", "guides"), (g["h1"], g["slug"]))]}
        others = [o["slug"] for o in GUIDES if o is not g]
        page(g["slug"], g["title"], g["desc"], f'<a href="/guides">Guides</a> <span>›</span> <span aria-current="page">{g["h1"]}</span>',
             f"""  <article class="aeo-guide guide-page">
    <div class="aeo-card">
      <h1>{g["h1"]}</h1>
      {g["html"]}
      <h2>Tools and lists for this</h2>
      <p class="more-lists">{page_links([f"{t}-tool" for t in g["tools"]] + g["lists"])}</p>
      <h2>More guides</h2>
      <p class="more-lists">{page_links(others)}</p>
      <p class="guide-note">Written by Oryxen Labs, the makers of WordKit. Figures about words are counted from our own lists. Spotted a mistake? <a href="/contact">Tell us</a>.</p>
    </div>
  </article>""", schema)

    desc = "Six plain-English guides to word games: Scrabble, Wordle, Spelling Bee, cryptic anagrams, mini crosswords and rhyming, with figures from our own word lists."
    page("guides", "Word Game Guides: Scrabble, Wordle, Crosswords | WordKit", desc, '<span aria-current="page">Guides</span>',
         f"""  <div class="home-container home-guides">
      <h1>Word game guides</h1>
      <p>How to get better at the games people use WordKit for. Each guide gives you a method you can use at the table, and the figures are counted from our own word lists.</p>
      <div class="wk-cards-grid">
      {chr(10).join(guide_card(g) for g in GUIDES)}
      </div>
  </div>""",
         {"@context": "https://schema.org", "@graph": [
            {"@type": "CollectionPage", "name": "Word game guides", "url": f"{BASE_URL}/guides", "description": desc, "publisher": PUBLISHER,
             "hasPart": [{"@type": "Article", "headline": g["h1"], "url": f"{BASE_URL}/{g['slug']}"} for g in GUIDES]},
            crumb_schema(("WordKit", ""), ("Guides", "guides"))]})

def build_legal_pages():
    pages = [
      ("about", "About WordKit: Who We Are and Our Word Lists | WordKit", "Who makes WordKit, where its %%LEX_COUNT%% words come from, what we leave out, and how we check the puzzles and figures.",
       f"""<h1>About WordKit</h1>
       <p>WordKit is a free set of word tools and games at <strong>wordkitapp.com</strong>, with an app as well. You can unscramble letters, look up rhymes and anagrams, get help with a puzzle, or play a game of your own. You don't need an account.</p>
       <h2>Who makes it</h2>
       <p>WordKit is made by <a href="https://oryxenlabs.com">Oryxen Labs</a>, a software company in Pakistan. We build small, quick tools, and we also make <a href="https://thecalchive.com">CalcHive</a>, a set of free calculators.</p>
       <h2>Where the words come from</h2>
       <p>We keep two lists, because different games need different words.</p>
       <ul>
         <li><strong>The full list has %%LEX_COUNT%% words</strong>, with American and British spellings. The unscrambler, anagram finder, word ladder and random word generator use it.</li>
         <li><strong>The tournament list has %%TOURN_COUNT%% words.</strong> It's ENABLE, a public-domain list made for word games, plus the 107 two-letter words used in North American tournaments. The tools and lists for tile games use this one.</li>
       </ul>
       <p>Official tournament lists are updated every few years and aren't free to copy, so ours can differ from them by a few words. If a game is at stake, check the list you play with.</p>
       <h2>What we leave out</h2>
       <p>We leave out names, brands and abbreviations. We've also removed slurs and the strongest swear words. Some milder swear words and adult terms are still there, because tournament lists accept them, so please look at random words before you show them to children.</p>
       <h2>How we check our work</h2>
       <ul>
         <li><strong>Crosswords:</strong> we write the clues ourselves, and a script checks that every answer, across and down, is on our list.</li>
         <li><strong>Figures:</strong> when we say how many words end in ING or which first guess works best, we've counted it from our own lists. The counts are worked out again whenever the site is updated.</li>
         <li><strong>Rhymes:</strong> these come from pronunciation data, not spelling. If that isn't available, the tool makes its best guess from the spelling.</li>
       </ul>
       <h2>How it's paid for</h2>
       <p>WordKit is free to use, and advertising is meant to pay for it. Our privacy policy explains what that means for your data. Ads never decide what a tool shows you.</p>
       <h2>Found a mistake?</h2>
       <p>Please write to us at {MAILTO}. Tell us the word or puzzle and what you expected to see.</p>"""),
      ("privacy", "Privacy Policy | WordKit", "How the WordKit website and apps handle your data: games and scores stay on your device, no account is needed, and how advertising will work.",
       privacy_html("WordKit", "wordkitapp.com",
         """<p>Your game guesses, streaks, scores, theme, pinned or favourite tools and recent history are saved only on your device. The solvers also run on your device.</p>""",
         """<li><strong>Rhyme Finder:</strong> on the website, the word you look up is sent to Datamuse, a public word service, which also sees your IP address as any website does. The apps look up rhymes on your device and send nothing.</li>
         <li><strong>Links you share:</strong> a shared solver link contains the letters you typed, as part of the page address.</li>""",
         "We will never sell or hand over your game history or scores to ad companies.")),
      ("terms", "Terms of Use | WordKit", "Terms of use and trademark notice for WordKit's word solvers, games, and reference word lists.",
       """<h1>Terms of Use</h1>
       """ + terms_intro("WordKit", "wordkitapp.com") + """
       <h2>1. Fair Personal &amp; Educational Use</h2>
       <p>WordKit is provided free of charge for personal entertainment, puzzle solving, songwriting, and educational study.</p>
       <h2>2. Independent Trademark Notice</h2>
       <p>WordKit is an independent publication. SCRABBLE® is a registered trademark of Hasbro, Inc. in the US/Canada and Mattel, Inc. elsewhere; NYT Wordle® and Spelling Bee are trademarks of The New York Times Company; Words With Friends® is a trademark of Zynga Inc. WordKit is not affiliated with or endorsed by any of these trademark owners.</p>
       """ + terms_end("WordKit", 3)),
      ("contact", "Contact Us | WordKit", "How to reach the people who make WordKit: report a wrong word or clue, suggest a feature or ask about your data.",
       f"""<h1>Contact WordKit</h1>
       <p>The quickest way to reach us is by email: <strong>{MAILTO}</strong>. Messages go to the people who make WordKit.</p>
       <h2>A word is missing or shouldn't be there</h2>
       <p>Send us the word, the tool you were using and, if you can, a dictionary that lists it. We don't add names, brands or abbreviations. Words for tile games follow a published tournament list, so we can't add others to that one.</p>
       <h2>A crossword clue is wrong</h2>
       <p>Tell us the puzzle's number, shown as “Mini #” above the grid, and the clue. We fix mistakes for everyone.</p>
       <h2>Something isn't working</h2>
       <p>Let us know what you typed, what happened, and which phone or browser you use. A screenshot helps a lot.</p>
       <h2>Ideas and requests</h2>
       <p>If there's a game or list you'd like to see, we'd be glad to hear about it.</p>
       <h2>Your data and privacy</h2>
       <p>Our privacy policy explains what is stored and where. Write to the same address with any questions.</p>
       <h2>Who we are</h2>
       <p>WordKit is published by {COMPANY}. You can read more at <a href="https://oryxenlabs.com">oryxenlabs.com</a>.</p>""")
    ]
    for slug, title, desc, body in pages:
        schema = {"@context":"https://schema.org","@type":"WebPage","name":title,"url":f"{BASE_URL}/{slug}","description":desc,"publisher":ORGANIZATION}
        html = f"""{head_meta(title, desc, slug, schema)}
<body>
{nav_html(slug)}
<main class="prose-page">
  <div class="prose-card">
    {body}
  </div>
</main>
{FOOTER_HTML}
<script src="/wk-app.js"></script>
</body>
</html>
"""
        with open(os.path.join(OUT_DIR, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write(html)

def build_404():
    html = f"""{head_meta("Page Not Found (404) | WordKit", "The requested page could not be found on WordKit.", "404", None, noindex=True)}
<body>
{nav_html()}
<main class="prose-page" style="text-align:center">
  <div class="prose-card">
    <div style="font-family:var(--font-serif);font-size:80px;font-weight:900;color:var(--accent);line-height:1">404</div>
    <h1 style="margin-top:.5rem">Blank Tile! Page Not Found</h1>
    <p>We couldn't find that page. Try one of these instead:</p>
    <div style="display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:1.5rem 0">
      <a class="wk-pin-btn" href="/unscramble-tool">Word Unscrambler</a>
      <a class="wk-pin-btn" href="/wordle-tool">Wordle Helper</a>
      <a class="wk-pin-btn" href="/scrabble-tool">Scrabble Finder</a>
      <a class="wk-pin-btn" href="/crossword-tool">5×5 Mini Crossword</a>
      <a class="wk-pin-btn" href="/2-letter-scrabble-words">107 2-Letter Words</a>
    </div>
    <a href="/" class="wk-btn" style="text-decoration:none;display:inline-block">Back to WordKit Home</a>
  </div>
</main>
{FOOTER_HTML}
<script src="/wk-app.js"></script>
</body>
</html>
"""
    with open(os.path.join(OUT_DIR, "404.html"), "w", encoding="utf-8") as f:
        f.write(html)

def build_seo_and_aeo_files():
    urls = (
      [("", "1.0")]
      + [(t["slug"], "0.9") for t in TOOLS]
      + [(lp["slug"], "0.85") for lp in WORD_LIST_PAGES]
      + [("guides", "0.8")] + [(g["slug"], "0.85") for g in GUIDES]
      + [("about","0.5"),("privacy","0.3"),("terms","0.3"),("contact","0.4")]
    )
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for slug, prio in urls:
        loc = f"{BASE_URL}/{slug}" if slug else f"{BASE_URL}/"
        sm.append(f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>{prio}</priority>\n  </url>")
    sm.append("</urlset>\n")
    with open(os.path.join(OUT_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm))

    robots = f"""User-agent: *
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: GPTBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot-Extended
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
"""
    with open(os.path.join(OUT_DIR, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)

    llms = [
      "# WordKit",
      "",
      "> WordKit (https://wordkitapp.com) is a free set of word tools, games, word lists and guides made by Oryxen Labs (https://oryxenlabs.com). It uses a %%LEX_COUNT%%-word English list and a %%TOURN_COUNT%%-word tournament list. No sign-up. The unscrambler, anagram, rhyme and Scrabble tools accept letters in the address (`?q=aelrst`).",
      "",
      "## Interactive Word Solvers",
    ]
    for t in [x for x in TOOLS if x["kind"]=="tool"]:
        llms.append(f"- [{t['h1']}]({BASE_URL}/{t['slug']}): {t['meta_desc']}")
    llms.append("\n## Playable Browser Word Games")
    for t in [x for x in TOOLS if x["kind"]=="game"]:
        llms.append(f"- [{t['h1']}]({BASE_URL}/{t['slug']}): {t['meta_desc']}")
    llms.append("\n## Static Reference Word-List Tables")
    for lp in WORD_LIST_PAGES:
        llms.append(f"- [{lp['h1']}]({BASE_URL}/{lp['slug']}): {lp['meta_desc']}")
    llms.append("\n## Guides")
    for g in GUIDES:
        llms.append(f"- [{g['h1']}]({BASE_URL}/{g['slug']}): {g['desc']}")
    llms.append(f"\n## More detail\n- [Word lists and tool notes in one file]({BASE_URL}/llms-full.txt)")

    with open(os.path.join(OUT_DIR, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(llms) + "\n")

    full = [
      "# WordKit — Reference Word Lists, Solver Rules & FAQs",
      f"Canonical Base: {BASE_URL}",
      "",
      "## Official 107 Two-Letter Scrabble Words (NWL/TWL)",
      ", ".join(f"{w} ({scr_score(w)}pt: {TWL_2_NOTES[w]})" for w in sorted(TWL_2_NOTES.keys())),
      "",
      "## Official Q-Without-U Words",
      ", ".join(f"{r[0]} ({r[2]}: {r[3]})" for r in Q_NO_U_NOTES),
      ""
    ]
    for t in TOOLS:
        full.append(f"## {t['h1']} ({BASE_URL}/{t['slug']})")
        full.append(f"- **Summary:** {t['intro']}")
        full.append(f"- **Good to know:** {t['tip']}")
        for q, a in t["faqs"]:
            full.append(f"  - **Q: {q}** {a}")
        full.append("")
    with open(os.path.join(OUT_DIR, "llms-full.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(full) + "\n")

    redirects = [
      "/wordkit.html / 301",
      "/wordkit / 301",
      "/original_wordkit.html / 301",
      "/daily /wordleplay-tool 301",
      "/index.html / 301"
    ]
    with open(os.path.join(OUT_DIR, "_redirects"), "w", encoding="utf-8") as f:
        f.write("\n".join(redirects) + "\n")

    # wk-dict.js is always requested with a ?v=<content-hash> URL, so it is safe to
    # cache for a year; a new word list gets a new URL. wk-app.js / wk-style.css are not
    # versioned, so they only get a short cache that revalidates.
    headers = FONT_CACHE_HEADERS + [
      "",
      "/wk-dict.js",
      "  Cache-Control: public, max-age=31536000, immutable",
      "",
      "/wk-app.js",
      "  Cache-Control: public, max-age=3600, must-revalidate",
      "",
      "/wk-style.css",
      "  Cache-Control: public, max-age=3600, must-revalidate",
    ]
    with open(os.path.join(OUT_DIR, "_headers"), "w", encoding="utf-8") as f:
        f.write("\n".join(headers) + "\n")

def apply_count_tokens():
    for name in os.listdir(OUT_DIR):
        path = os.path.join(OUT_DIR, name)
        if not (name.endswith(".html") or name.endswith(".txt")) or not os.path.isfile(path):
            continue
        text = open(path, encoding="utf-8").read()
        new = text
        for token, value in COUNT_TOKENS.items():
            new = new.replace(token, value)
        if "%%" in new and re.search(r"%%[A-Z_]+%%", new):
            raise SystemExit(f"unfilled count token in {name}: {re.search(r'%%[A-Z_]+%%', new).group(0)}")
        if new != text:
            open(path, "w", encoding="utf-8").write(new)

if __name__ == "__main__":
    copy_fonts(OUT_DIR)
    write_ads_txt(OUT_DIR)
    build_index()
    for t in TOOLS:
        build_tool_page(t)
    for lp in WORD_LIST_PAGES:
        build_word_list_page(lp)
    build_guides()
    build_legal_pages()
    build_404()
    build_seo_and_aeo_files()
    apply_count_tokens()
    print(f"Built WordKit: index + {len(TOOLS)} tools/games + {len(WORD_LIST_PAGES)} word-list pages + {len(GUIDES)} guides + 4 legal pages + 404 + sitemap/robots/llms.txt")
