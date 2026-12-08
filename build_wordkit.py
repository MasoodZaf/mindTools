#!/usr/bin/env python3
"""
Deterministic Static Site + SEO/AEO Generator for WordKit (wordkitapp.com).
Generates index.html, 12 pre-rendered word tools & games, 5 standalone static
word-list reference table pages, 4 legal/trust pages, 404.html, sitemap.xml,
robots.txt, llms.txt, llms-full.txt, _redirects, and _headers.
"""
import math
import hashlib
import json
import os
import re

from site_common import (COMPANY, FONT_CACHE_HEADERS, FONT_HEAD, MAILTO, ORGANIZATION, ORG_ID,
                         PUBLISHER, copy_fonts, privacy_html, terms_end, terms_intro, write_ads_txt)

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT_DIR, "WordKit")
BASE_URL = "https://wordkitapp.com"
TODAY = "2026-12-08"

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
    "eyebrow": "Unscrambler · Wildcards",
    "cta": "Try: AELRST →",
    "card_desc": "Enter up to 15 jumbled rack letters (plus ? blank tiles) to reveal every legal word ranked by length and Scrabble points.",
    "title": "Word Unscrambler — Unscramble Letters Instantly | WordKit",
    "meta_desc": "Unscramble up to 15 scrambled letters and '?' blank tiles into playable words sorted by length and exact Scrabble score.",
    "sub": "Enter scrambled rack letters (use ? for blank/wildcard tiles) to find every playable English word.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Word Unscrambler</h1>
        <p class="tool-desc">Enter scrambled letters to reveal every valid word sorted by length and point value. Use <code>?</code> for blank wildcard tiles.</p>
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
    "definition": "A word unscrambler tests every multiset subset of your input rack against our %%LEX_COUNT%%-word lexicon, finding all valid words of length 2 through N while accounting for zero-point blank wildcard tiles ('?') and 50-point 7-tile Bingo bonuses.",
    "formula": "Valid Play ⟺ ∀ char c: count(word, c) − count(rack, c) ≤ blanks_available",
    "example": "Worked example: Unscrambling the 6-letter stem A-E-L-R-S-T yields 6-letter Bingos/stems (ALERTS, ALTERS, ARTELS, RATELS, SLATER, STAREL, TALERS) plus dozens of 5-, 4-, 3-, and 2-letter plays.",
    "table_title": "Top 6-Letter Scrabble 'Bingo Stems' Worth Memorizing",
    "table_headers": ["6-Letter Stem", "Sample 6-Letter Words", "Why Pro Players Study It"],
    "table_rows": [
      ["SATINE", "DETAINS (w/ D), RETAINS (w/ R)", "Combines with 20+ letters for 7-letter Bingos"],
      ["RETINA", "RETAIN, RATINE", "Combines with almost every consonant for +50 pts"],
      ["ARSENI", "ARISEN", "High-probability vowel-consonant balance"],
      ["SALINE", "ALIENS, ALINES", "Unloads surplus vowels cleanly"]
    ],
    "faqs": [
      ("How do blank tiles (?) affect the score shown?", "WordKit subtracts the letter value of any character supplied by a '?' blank tile (since blank tiles score 0 points in Scrabble) and adds +50 points whenever all 7 rack tiles are played."),
      ("What is the difference between Word Unscrambler and Anagram Finder?", "Word Unscrambler finds words of ALL lengths (2 letters up to your full rack), whereas Anagram Finder strictly finds words that rearrange 100% of the input letters."),
      ("Are offensive words, brand names, and abbreviations filtered out?", "Yes—WordKit's %%LEX_COUNT%%-word lexicon excludes proper nouns, trademarks, internet abbreviations, and explicit terms."),
      ("Can I link directly to an unscrambled rack?", "Yes! Append ?q=YOURLETTERS (e.g., /unscramble-tool?q=planet) to share a pre-solved rack.")
    ],
    "source": "Multiset Subset Frequency Matching & Official Tile Valuation"
  },
  {
    "id": "anagram", "kind": "tool", "slug": "anagram-tool",
    "h1": "Anagram Finder",
    "eyebrow": "Exact Permutation",
    "cta": "Try: LISTEN →",
    "card_desc": "Find every exact full-length anagram that rearranges all letters of your word—LISTEN → SILENT, ENLIST, TINSEL.",
    "title": "Anagram Finder — Exact Full-Length Anagram Solver | WordKit",
    "meta_desc": "Find all exact anagrams that use every letter of your input word once. Ideal for cryptic crosswords, Scrabble 7-letter Bingos, and word puzzles.",
    "sub": "Discover every valid dictionary word formed by rearranging all letters of your input word.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Anagram Finder</h1>
        <p class="tool-desc">Finds strict anagrams—words of the exact same length using every letter (and optional <code>?</code> wildcard) once.</p>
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
    "definition": "An anagram is a strict letter permutation where every character of the source word is reused exactly once to form a distinct valid word of identical length—a staple of British cryptic crosswords and 7-tile Scrabble Bingos.",
    "formula": "Anagram(A, B) ⟺ length(A) = length(B) ∧ sort(A) = sort(B) ∧ A ≠ B",
    "example": "Worked example: Sorting the letters of LISTEN gives canonical alphagram EILNST, which maps to ENLIST, INLETS, SILENT, and TINSEL.",
    "table_title": "Famous Multi-Word Alphagram Families in English",
    "table_headers": ["Alphagram (Sorted)", "Length", "Valid English Anagrams"],
    "table_rows": [
      ["AEPRS", "5 letters", "APERS, ASPER, PARES, PEARS, RAEPS, REAPS, SPARE, SPEAR"],
      ["ACERT", "5 letters", "CARET, CARTE, CATER, CRATE, REACT, TRACE"],
      ["EILNST", "6 letters", "ENLIST, INLETS, LISTEN, SILENT, TINSEL"],
      ["AEINRST", "7 letters", "ANTSIER, NASTIER, RATINES, RETAINS, RETSINA, STAINER, STEARIN"]
    ],
    "faqs": [
      ("What is an 'alphagram'?", "An alphagram is a word's letters arranged in alphabetical order (e.g., LISTEN → EILNST). Competitive word players study alphagrams so they can spot all anagrams from a single mental key."),
      ("How do cryptic crosswords clue anagrams?", "Cryptic clues pair the fodder letters with an 'anagram indicator' verb or adjective such as 'broken', 'confused', 'wild', 'rearranged', or 'dancing'."),
      ("Does Anagram Finder support a '?' blank tile?", "Yes! Entering 6 letters plus '?' (e.g., LISTEN?) finds all 7-letter words you can form using those 6 letters plus any wildcard letter."),
      ("Why did my word return zero anagrams?", "Many English words have unique letter combinations with no same-length permutation; use Word Unscrambler to find shorter sub-words instead.")
    ],
    "source": "Canonical Alphagram Indexing & Lexicon Permutation Lookup"
  },
  {
    "id": "rhyme", "kind": "tool", "slug": "rhyme-tool",
    "h1": "Rhyme Finder & Songwriting Dictionary",
    "eyebrow": "Phonetic · Slant Rhymes",
    "cta": "Try: NIGHT →",
    "card_desc": "Find phonetic perfect rhymes, near vowel-family rhymes, and slant consonance rhymes for poetry, lyrics, and hip-hop.",
    "title": "Rhyme Finder — Perfect, Near & Slant Rhymes | WordKit",
    "meta_desc": "Find phonetic perfect rhymes, near family rhymes, and slant rhymes for songwriting, poetry, and rap—matching sound, not just spelling.",
    "sub": "Phonetic rhyming dictionary categorizing Perfect, Near (vowel-nucleus), and Slant rhymes.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Rhyme Finder</h1>
        <p class="tool-desc">Finds true phonetic rhymes (matching stressed vowel sounds even when spelled differently, like <em>night / kite</em>) plus near and slant rhymes.</p>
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
    "definition": "A phonetic rhyming dictionary matches words by acoustic pronunciation (stressed vowel nucleus + coda consonants) rather than surface spelling—grouping 'rhyme', 'time', and 'climb' together while separating eye-rhymes like 'cough' and 'bough'.",
    "formula": "Perfect Rhyme ⟺ StressedNucleus(A) = StressedNucleus(B) ∧ Coda(A) = Coda(B) ∧ Onset(A) ≠ Onset(B)",
    "example": "Worked example: 'Night' (/naɪt/) shares its /aɪt/ rime across four distinct English spellings: -ight (light), -ite (write), -yte (byte), and -eight (height).",
    "table_title": "Types of Poetic & Lyric Rhymes Explained",
    "table_headers": ["Rhyme Type", "Phonetic Rule", "Examples", "Best Creative Use"],
    "table_rows": [
      ["Masculine Perfect", "Final stressed syllable matches exactly", "sky / fly,ream / dream", "Punchy pop hooks & couplets"],
      ["Feminine Multi-Syllable", "Stressed + unstressed tail matches", "motion / ocean,inder / cinder", "Hip-hop internals & musical theater"],
      ["Near / Family Rhyme", "Same vowel, phonetic cousin consonant (m/n, p/t/k)", "time / line, heart / dark", "Natural modern songwriting"],
      ["Slant / Consonance", "Matching final consonant, different vowel", "hold / wild, cut / gate", "Subtle indie/literary verse"]
    ],
    "faqs": [
      ("Which English words famously have no exact perfect rhyme?", "Words such as 'orange', 'silver', 'purple', and 'month' lack common everyday single-word perfect rhymes—lyricists pair them with multi-word mosaic rhymes (e.g., 'orange / door hinge') or slant rhymes."),
      ("How does WordKit find rhymes offline vs online?", "Online, WordKit queries CMU Pronouncing Dictionary phonetics via Datamuse and automatically falls back to its built-in vowel-digraph phonetic engine when offline."),
      ("Why do modern songwriters prefer near rhymes over perfect rhymes?", "Perfect rhymes on common words ('love / above', 'fire / desire') can sound predictable; near rhymes ('love / enough', 'time / mind') multiply vocabulary options fivefold."),
      ("What is an eye rhyme?", "Words that look identical in spelling at the end—such as 'move' and 'love' or 'wind' (breeze) and 'find'—but have different vowel sounds when spoken.")
    ],
    "source": "CMU Pronouncing Dictionary Phonetics & English Rime Normalization"
  },
  {
    "id": "wordle", "kind": "tool", "slug": "wordle-tool",
    "h1": "Wordle Helper & Solver",
    "eyebrow": "Tile Constraint Solver",
    "cta": "Solve today →",
    "card_desc": "Enter your 5-letter guesses and click tiles to match Green, Yellow, and Grey clues—handles tricky duplicate letters accurately.",
    "title": "Wordle Helper & Solver — Filter by Tile Colors | WordKit",
    "meta_desc": "Narrow down today's Wordle answer in seconds. Enter your guesses, toggle Grey/Yellow/Green tiles (with exact duplicate-letter logic), and rank likely words.",
    "sub": "Add your guesses and click tiles to cycle Grey → Yellow → Green. Everyday Wordle answers are highlighted first.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Wordle Helper</h1>
        <p class="tool-desc">Type each 5-letter guess you played, then click its tiles to cycle <strong>Grey → Yellow → Green</strong>. Handles repeated letters (like E in SPEED) accurately.</p>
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
    "definition": "A Wordle constraint solver filters 5-letter dictionary candidates against positional inclusion (Green), non-positional inclusion (Yellow), positional exclusion, and exact per-guess duplicate-letter cardinality bounds (Grey).",
    "formula": "If Guess has k Green/Yellow copies of c and ≥1 Grey copy of c ⟹ Answer contains EXACTLY k copies of c",
    "example": "Worked example: If you guess SPEED and the first E is Green while the second E is Grey, naive solvers wrongly ban 'E' completely; WordKit enforces w[2] = 'e', w[3] ≠ 'e', and count(w, 'e') = 1—preserving STEAL/STEEP's single-E cousins like SPEAR or SPEND.",
    "table_title": "Information-Theory Top Wordle Starting Words",
    "table_headers": ["Starter Word", "Letters Tested", "Strategic Strength"],
    "table_rows": [
      ["SLATE", "S, L, A, T, E", "Highest positional hit rate in NYT solutions"],
      ["CRANE", "C, R, A, N, E", "WordleBot's classic minimum-expected-steps opener"],
      ["TRACE / CRATE", "T, R, A, C, E", "Tests the top 3 consonants (R, T, C) + top 2 vowels (E, A)"],
      ["ADIEU / AUDIO", "4 vowels + 1 consonant", "Identifies vowel structure on Turn 1, though leaves consonant traps"]
    ],
    "faqs": [
      ("How does Wordle score duplicate letters in a guess?", "Green matches lock first, then Yellow matches claim remaining unmatched copies left-to-right; any surplus copy of that letter in your guess turns Grey."),
      ("Why are some result chips highlighted in gold?", "Highlighted chips belong to our curated everyday 5-letter vocabulary list (excluding obscure plurals ending in -S), making them far more likely to be official daily answers."),
      ("Does NYT Wordle ever use 4-letter plurals ending in S (like CATS + S)?", "Standard curated Wordle answer lists avoid regular plural nouns ending in -S or -ES (though words naturally ending in -SS like GLASS or BRASS are valid solutions!)."),
      ("What should I do in the '_IGHT' or '_ATCH' rhyme trap?", "Instead of testing one consonant per turn (MIGHT, SIGHT, TIGHT), play an 'eliminator' word like WOMBS or CHUMP that tests 4–5 candidate starting consonants at once!")
    ],
    "source": "Exact Positional & Cardinality Constraint Satisfaction"
  },
  {
    "id": "scrabble", "kind": "tool", "slug": "scrabble-tool",
    "h1": "Scrabble Word Finder & Rack Calculator",
    "eyebrow": "Blank-Aware · +50 Bingo",
    "cta": "Try: QUARTZ? →",
    "card_desc": "Rank your highest-scoring Scrabble plays with accurate 0-pt blank tile math and automatic +50 Bingo detection.",
    "title": "Scrabble Word Finder — Best-Scoring Rack Plays | WordKit",
    "meta_desc": "Find the highest-scoring legal Scrabble words from your rack tiles (including '?' blank tiles and +50 7-letter Bingo bonuses).",
    "sub": "Enter your tile rack (use ? for blank tiles) to rank legal plays by exact Scrabble points or word length.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Scrabble Word Finder</h1>
        <p class="tool-desc">Enter your 7 rack tiles (plus board hook letters or <code>?</code> blanks) to rank every valid play with exact blank-adjusted scoring.</p>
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
    "definition": "A Scrabble rack solver identifies every legal dictionary word constructible from your tiles, summing face tile values (excluding 0-point '?' blanks) and adding the 50-point bonus whenever 7 rack tiles are played in one turn.",
    "formula": "Play Score = Σ FaceValue(non-blank tiles) + (50 if 7 rack tiles used else 0)",
    "example": "Worked example: With rack Q-U-A-R-T-Z-? playing QUARTZY uses the '?' blank as Y (0 pts instead of 4 pts), scoring 10+1+1+1+1+10+0 = 24 base points + 50 Bingo bonus = 74 points before board multipliers!",
    "table_title": "Official 100-Tile English Scrabble Distribution & Point Values",
    "table_headers": ["Points", "Letters (Tile Count in Bag)", "Strategic Role"],
    "table_rows": [
      ["0 pts", "Blank '?' (×2)", "Save for +50 7-letter Bingos (~25–30 pt expected value)"],
      ["1 pt", "E(12), A(9), I(9), O(8), N(6), R(6), T(6), L(4), S(4), U(4)", "Core Bingo & hook glue tiles"],
      ["2–3 pts", "D(4), G(3) = 2pt · B(2), C(2), M(2), P(2) = 3pt", "Mid-weight consonants"],
      ["4–5 pts", "F(2), H(2), V(2), W(2), Y(2) = 4pt · K(1) = 5pt", "Target Double/Triple Letter squares"],
      ["8–10 pts", "J(1), X(1) = 8pt · Q(1), Z(1) = 10pt", "Two-way parallel hooks (ZA, QI, XI, JO, XU)"]
    ],
    "faqs": [
      ("How many total tiles are in an official Scrabble bag?", "Exactly 100 tiles: 98 lettered tiles (42 vowels, 56 consonants) plus 2 zero-point blank tiles."),
      ("Why are 2-letter words like QI, ZA, XI, and XU so important?", "They let you play a 8- or 10-point power tile parallel to an existing word, scoring the power tile TWICE (both Across and Down) in a single turn—often netting 30–62 points from just two tiles!"),
      ("When should I spend a blank tile?", "Tournament players hold a blank unless using it gains at least 25–30 extra points over the next-best play (most commonly to complete a +50 Bingo)."),
      ("Does Scrabble allow proper nouns, hyphens, or apostrophes?", "No—words requiring capitalization, hyphens, apostrophes, or diacritics are illegal in tournament Scrabble.")
    ],
    "source": "ENABLE tournament word list (%%TOURN_COUNT%% words) + the 107 official NWL two-letter words; standard tile values & Bingo rule"
  },
  {
    "id": "spellingbee", "kind": "tool", "slug": "spellingbee-tool",
    "h1": "Spelling Bee Solver & Pangram Finder",
    "eyebrow": "7-Letter Honeycomb",
    "cta": "Find Pangrams →",
    "card_desc": "Enter your 7 honeycomb letters and center letter to find every 4+ letter word, Pangram (+7 bonus), and Genius score threshold.",
    "title": "Spelling Bee Solver — Pangrams & Genius Rank | WordKit",
    "meta_desc": "Enter the 7 Spelling Bee letters and mandatory center letter to find all valid 4+ letter words, +7 bonus Pangrams, and the 70% Genius point target.",
    "sub": "Enter all 7 honeycomb letters and the required center letter (letters may repeat freely).",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Spelling Bee Solver</h1>
        <p class="tool-desc">Finds every 4+ letter word built strictly from your 7 letters that includes the mandatory center letter—highlighting <strong>Pangrams</strong> first.</p>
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
    "definition": "In a 7-letter honeycomb Spelling Bee puzzle, letters may be reused an unlimited number of times per word (unlike Scrabble), provided every word has at least 4 letters, contains the center letter, and uses no outside letters.",
    "formula": "Score(w) = (1 if |w|=4 else |w|) + (7 if unique_chars(w) = 7 else 0)   |   Genius ≈ 0.70 × MaxScore",
    "example": "Worked example: With letters A-E-I-L-N-R-T and center R, RETRAIN uses 6 unique letters (7 pts), while LATRINE / TRILINEAR use all 7 unique letters for a +7 Pangram bonus!",
    "table_title": "Spelling Bee Rank Thresholds (% of Total Available Points)",
    "table_headers": ["Rank Title", "% of Total Points", "Rank Title", "% of Total Points"],
    "table_rows": [
      ["Beginner / Good Start", "0% / 2%", "Solid / Nice", "15% / 25%"],
      ["Moving Up / Good", "5% / 8%", "Great / Amazing", "40% / 50%"],
      ["Genius", "70% of max points", "Queen Bee (100%)", "100% (every valid word)"]
    ],
    "faqs": [
      ("Why doesn't the letter 'S' ever appear in NYT Spelling Bee?", "Puzzle editors exclude the letter S so players cannot trivially pluralize dozens of nouns or conjugate third-person verbs."),
      ("Can a puzzle have more than one Pangram?", "Yes! Many 7-letter honeycombs contain 2 to 5 distinct pangrams (including 8- or 9-letter pangrams that repeat vowels)."),
      ("Can letters be used more than once in the same word?", "Yes—unlike Scrabble or Anagrams, a single honeycomb letter like 'E' or 'N' can appear two or three times in a word (e.g., NINETEEN)."),
      ("Which prefixes and suffixes unlock the fastest points?", "Look for UN-, RE-, IN-, NON-, OUT- prefixes and -ING, -ED, -ER, -TION, -ABLE, -LESS, -NESS suffixes whenever those letters are in the hive.")
    ],
    "source": "ENABLE tournament word list (%%TOURN_COUNT%% words); honeycomb set-membership & pangram scoring"
  },
  {
    "id": "random", "kind": "tool", "slug": "random-tool",
    "h1": "Random Word Generator",
    "eyebrow": "Prompts · Charades",
    "cta": "Generate Words →",
    "card_desc": "Generate unbiased Fisher-Yates random word sets filtered by length, starting letters, or high Scrabble value.",
    "title": "Random Word Generator — Custom Length & Prefix | WordKit",
    "meta_desc": "Generate random English words by count, letter length, starting prefix, or Scrabble value—for Pictionary, writing prompts, and passphrases.",
    "sub": "Sample clean random English words filtered by count, word length, prefix, or Scrabble point tier.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Random Word Generator</h1>
        <p class="tool-desc">Generates uniform Fisher-Yates random samples from our filtered %%LEX_COUNT%%-word dictionary—offensive terms removed, ideal for classrooms, game nights, and creative prompts.</p>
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
          <div class="side-title">Instant Presets</div>
          <div style="display:flex;flex-direction:column;gap:6px">
            <button type="button" class="wk-btn-outline" onclick="setRWPreset(6,5,5,'','any')">Six 5-Letter Wordle Starters</button>
            <button type="button" class="wk-btn-outline" onclick="setRWPreset(10,5,8,'','any')">10 Pictionary / Catchphrase Words</button>
            <button type="button" class="wk-btn-outline" onclick="setRWPreset(4,5,9,'','any')">4-Word Diceware Passphrase</button>
            <button type="button" class="wk-btn-outline" onclick="setRWPreset(8,4,10,'','highscore')">8 High-Value Scrabble Words</button>
          </div>
        </div>
      </aside>
    </div>""",
    "definition": "A random word generator draws uniform, unbiased samples without replacement from a filtered dictionary subset using the Fisher-Yates shuffle—used for creative lateral thinking, party games, and memorable multi-word passphrases.",
    "formula": "Entropy per Word = log₂(|Filtered Pool|) bits   |   4 words from 32,768 pool ≈ 60 bits entropy",
    "example": "Worked example: Drawing 4 random words without replacement from a 45,000-word pool produces 45,000^4 ≈ 4.1 × 10^18 combinations (~61.8 bits of entropy).",
    "table_title": "Best Filter Settings by Activity",
    "table_headers": ["Use Case", "Recommended Count", "Length Filter", "Why It Works"],
    "table_rows": [
      ["Pictionary / Charades", "10 words", "4 – 7 letters", "Concrete everyday vocabulary players can sketch"],
      ["Creative Story Prompt", "3 words", "5 – 10 letters", "Forces surprising narrative bridges between 3 concepts"],
      ["Wordle / Lingo Practice", "5 words", "5 – 5 letters", "Builds 5-letter pattern recognition"],
      ["Scrabble Flashcards", "8 words", "High Score (16+ pts)", "Drills J, Q, X, Z, K vocabulary"]
    ],
    "faqs": [
      ("Why use Fisher-Yates instead of Array.sort(() => Math.random() - 0.5)?", "Sorting with a random comparator introduces severe positional bias in JavaScript engines; Fisher-Yates guarantees every word in the filtered pool has an identical probability of selection."),
      ("Is this word pool family- and classroom-safe?", "Yes—proper names, slurs, adult terms, and web-scrape junk have been stripped from the underlying dictionary."),
      ("Can I copy individual words or the entire list?", "Click any individual word chip to copy just that word, or click 'Copy All Words' for a comma-separated list."),
      ("Should I use Math.random() for cryptographic master keys?", "For casual prompts it is ideal; for high-security cryptographic passphrases, pair random word lists with physical dice (Diceware) or window.crypto.getRandomValues().")
    ],
    "source": "Fisher-Yates Partial Reservoir Sampling Over Curated Lexicon"
  },
  {
    "id": "wordleplay", "kind": "game", "slug": "wordleplay-tool",
    "h1": "Daily 5-Letter Word Game",
    "eyebrow": "Game · Daily + Unlimited",
    "cta": "Play today →",
    "card_desc": "Guess today's shared 5-letter secret word in 6 tries—then switch to Practice Mode for unlimited rounds.",
    "title": "Daily Word Game — Free 5-Letter Puzzle & Practice | WordKit",
    "meta_desc": "Play today's 5-letter Daily Word puzzle in 6 tries with keyboard & touch controls, streak tracking, emoji sharing, and unlimited Practice Mode.",
    "sub": "Guess the 5-letter word in 6 attempts. Play today's shared daily word or unlimited practice rounds!",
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
    "definition": "WordKit's Daily Word Game challenges everyone to deduce the same curated 5-letter English word in six guesses using positional color feedback—plus an instant Practice Unlimited mode for extra rounds.",
    "formula": "Green = Exact Match   |   Yellow = Present Elsewhere   |   Grey = Absent / Surplus Copy",
    "example": "Strategy tip: Pairing SLATE (Turn 1) with CRONY or HUMID (Turn 2) tests 10 distinct high-frequency letters in just two guesses.",
    "table_title": "Two-Turn 10-Letter Opening Pairs",
    "table_headers": ["Guess 1", "Guess 2", "10 Unique Letters Covered", "Vowels Tested"],
    "table_rows": [
      ["SLATE", "CRONY", "S, L, A, T, E, C, R, O, N, Y", "A, E, O + Y"],
      ["CRANE", "TOILS", "C, R, A, N, E, T, O, I, L, S", "A, E, I, O"],
      ["TRACE", "LIONS", "T, R, A, C, E, L, I, O, N, S", "A, E, I, O"],
      ["PARSE", "CLINT", "P, A, R, S, E, C, L, I, N, T", "A, E, I"]
    ],
    "faqs": [
      ("Is my Daily Word progress saved if I refresh the tab?", "Yes—your guesses on today's Daily Word are stored locally for the calendar day so you won't lose your board."),
      ("Can I play more than one puzzle a day?", "Click 'Practice Word ↻' anytime to play unlimited randomized 5-letter puzzles without affecting your daily streak!"),
      ("Are obscure archaic words used as answers?", "No—solutions are drawn strictly from our curated 829-word everyday 5-letter list (while all %%FIVE_COUNT%% valid 5-letter dictionary words are accepted as guesses)."),
      ("Does spoiler-free emoji sharing reveal my letters?", "Never—clicking 'Share Grid' copies only 🟩🟨⬛ emoji squares and your attempt score.")
    ],
    "source": "Mastermind / Lingo Positional Deduction Mechanics"
  },
  {
    "id": "crossword", "kind": "game", "slug": "crossword-tool",
    "h1": "Free Mini Crossword Puzzle",
    "eyebrow": "Game · 5×5 NYT-Mini Style",
    "cta": "Play Mini →",
    "card_desc": "Solve crisp 5×5 mini crosswords where every single Across and Down square interlocks cleanly—works on desktop & mobile.",
    "title": "Free Mini Crossword Puzzle — 5×5 Daily Grids | WordKit",
    "meta_desc": "Play fast, fully interlocked 5×5 Mini Crossword puzzles online for free with keyboard navigation, mobile touch typing, Check, and Reveal.",
    "sub": "Tap any cell or clue to type. Tap an active square again (or press Tab) to toggle Across ↔ Down.",
    "main_html": """<div class="tl-main">
      <div style="display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:1rem;margin-bottom:1.25rem">
        <div>
          <h1 class="tool-title" style="margin-bottom:.25rem">5×5 Mini Crossword</h1>
          <p class="tool-desc" style="margin-bottom:0">Every square is checked both Across and Down. Tap an active square twice to flip direction.</p>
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
    "definition": "A 5×5 American-style Mini Crossword features 180-degree rotational symmetry and 100% checked squares—meaning every white cell belongs to both an Across word and a Down word, giving you two independent clues for every letter.",
    "formula": "5×5 Symmetric Grid = 5 Across Words + 5 Down Words (23–25 Checked Letters)",
    "example": "Solving tip: Fill 4-letter edge entries and fill-in-the-blank clues ('___ firma') first; their crossing letters immediately unlock the central 5-letter spine.",
    "table_title": "Standard Crossword Clue Conventions Every Solver Should Know",
    "table_headers": ["Clue Signal", "What It Tells You About the Answer", "Example"],
    "table_rows": [
      ["Past-tense clue", "Answer is also past tense", "'Raced' → SPED"],
      ["Plural clue", "Answer is plural", "'Barnyard layers' → HENS"],
      ["Fill-in-the-blank (___)", "High-certainty phrase match—solve these first!", "'___ Grey tea' → EARL"],
      ["Question mark (?)", "Wordplay or pun rather than literal definition", "'Flower bed?' → RIVERBANK"]
    ],
    "faqs": [
      ("Does this crossword work on iPhone and Android touchscreens?", "Yes—tapping any cell focuses a dedicated mobile keyboard input so your on-screen keyboard opens immediately."),
      ("How do I switch between Across and Down on the same square?", "Tap the currently highlighted square a second time (or click any clue in the Across / Down tabs)."),
      ("How many Mini Crossword puzzles are included?", "Five handcrafted, 100% intersection-verified 5×5 Mini puzzles rotate via 'Next Puzzle ↻'."),
      ("What does 'Check' do?", "Check highlights any verified correct letters in green and reports how many complete words you've solved without spoiling remaining empty cells.")
    ],
    "source": "American Rotational-Symmetry All-Checked Mini Grid Construction"
  },
  {
    "id": "wordsearch", "kind": "game", "slug": "wordsearch-tool",
    "h1": "Online Word Search Generator",
    "eyebrow": "Game · 5 Themes · Drag/Tap",
    "cta": "Start searching →",
    "card_desc": "Drag or tap across a fresh 12×12 letter grid to find 10 hidden words horizontally, vertically, diagonally, and backward.",
    "title": "Free Word Search Game — Themed 12×12 Puzzles | WordKit",
    "meta_desc": "Play unlimited randomized 12×12 Word Search puzzles across Animals, Countries, Sports, Fruits, and Colors with mouse drag or two-tap touch controls.",
    "sub": "Drag from first to last letter (or click start then end letter) across 8 directions.",
    "main_html": """<div class="tl-main">
      <div style="display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:1rem;margin-bottom:1.25rem">
        <div>
          <h1 class="tool-title" style="margin-bottom:.25rem">Word Search Puzzle</h1>
          <p class="tool-desc" style="margin-bottom:0">Words hide horizontally, vertically, diagonally, and in reverse. Drag across letters or tap start + end.</p>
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
    "definition": "A word search puzzle embeds a themed word list along eight compass vectors (E, W, N, S, NE, NW, SE, SW) inside a 12×12 character matrix before filling remaining cells with uniform random letters.",
    "formula": "8 Search Vectors = {(0,±1), (±1,0), (±1,±1)} across 144 Grid Cells",
    "example": "Scanning tip: Instead of hunting for common vowels, scan row-by-row for a word's rarest consonant (like K in KOALA or Z in BRAZIL) and check its 8 surrounding neighbors!",
    "table_title": "Fastest Visual Scanning Techniques for Word Searches",
    "table_headers": ["Technique", "How It Works", "Speed Boost"],
    "table_rows": [
      ["Rare-Letter Anchor", "Scan only for Q, Z, X, J, K, V, or W first", "Skips 90%+ of decoy grid squares"],
      ["Double-Letter Spotter", "Look for adjacent twin letters (LL, EE, PP, RR)", "Pops out pre-attentively to human vision"],
      ["8-Neighbor Star Check", "Once first letter is found, check ring of 8 neighbors for letter #2", "Finds diagonal & backward words effortlessly"]
    ],
    "faqs": [
      ("Is every 'New Grid' freshly generated?", "Yes—words are randomly re-positioned and rotated across all 8 directions every time you click 'New Grid ↻'."),
      ("Can words overlap and share a letter?", "Yes! Just like newspaper word searches, two crossing words may share a common intersecting letter."),
      ("Can I either drag OR click two endpoints?", "Both work seamlessly—drag straight from start to end, or tap the first letter and then tap the last letter."),
      ("Are backward and diagonal words included?", "Yes—words can run forward, backward, vertically, or diagonally.")
    ],
    "source": "8-Directional Matrix Placement & Collision-Checked Grid Generator"
  },
  {
    "id": "hangman", "kind": "game", "slug": "hangman-tool",
    "h1": "Play Hangman Online",
    "eyebrow": "Game · 5 Categories",
    "cta": "Play Hangman →",
    "card_desc": "Deduce the secret themed word one letter at a time before 6 wrong guesses complete the drawing.",
    "title": "Play Hangman Online — Classic Word-Guessing Game | WordKit",
    "meta_desc": "Play classic Hangman online for free across Animals, Countries, Technology, Food, and Sports with physical or on-screen keyboard controls.",
    "sub": "Guess letters via keyboard or click. Six misses complete the stick figure!",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <div style="display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:1rem;margin-bottom:1.25rem">
          <div>
            <h1 class="tool-title" style="margin-bottom:.25rem">Hangman</h1>
            <p class="tool-desc" style="margin-bottom:0">Pick a category and type or click letters—6 wrong guesses allowed.</p>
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
          <div class="side-title">Optimal Letter Order</div>
          <div class="info-a">English letter frequency ranks <strong>E, T, A, O, I, N, S, H, R</strong> highest. Reveal vowels (E, A, I, O) first to expose syllable skeletons!</div>
        </div>
      </aside>
    </div>""",
    "definition": "Hangman is a classic letter-deduction game of imperfect information where optimal strategy follows conditional letter-frequency probabilities given word length and revealed vowel positions.",
    "formula": "Optimal Next Guess = argmax_c P(c ∈ CandidateWords | Revealed Pattern & Misses)",
    "example": "Strategy example: On a 9-letter word, guessing E, A, I, O, R, S, T, N uncovers an average of 65%+ of all letter slots while costing fewer than 2 misses.",
    "table_title": "Optimal Hangman Vowel & Consonant Priority by Word Length",
    "table_headers": ["Word Length", "Best First 3 Vowels", "Best First 4 Consonants"],
    "table_rows": [
      ["Short (4–5 letters)", "E, A, O", "S, T, R, L"],
      ["Medium (6–8 letters)", "E, A, I", "R, T, N, S"],
      ["Long (9+ letters)", "E, I, A, O", "T, N, R, S, C (for -TION / -ING)"]
    ],
    "faqs": [
      ("Why are long words actually easier to win in Hangman than 3-letter words?", "Long words (8–11 letters) contain almost guaranteed high-frequency vowels and common suffixes (-ING, -TION), whereas 3-letter words like JAZ/BOX/GYM hide rare consonants with minimal vowel clues!"),
      ("Can I type directly on my laptop keyboard?", "Yes—press A–Z on your physical keyboard or tap the on-screen buttons."),
      ("How many misses end the game?", "Six incorrect letters (head, torso, left arm, right arm, left leg, right leg)."),
      ("Are wins saved across sessions?", "Yes—your Wins and Losses tally persists locally in your browser.")
    ],
    "source": "English Conditional Letter-Frequency Strategy"
  },
  {
    "id": "wordladder", "kind": "game", "slug": "wordladder-tool",
    "h1": "Word Ladder Solver & Game",
    "eyebrow": "Game + BFS Solver",
    "cta": "COLD → WARM →",
    "card_desc": "Morph one word into another changing 1 letter at a time—find the shortest mathematical path or play step-by-step.",
    "title": "Word Ladder Solver & Game — Shortest Path | WordKit",
    "meta_desc": "Find the shortest Word Ladder bridge between any two equal-length words (like COLD → WARM or LOVE → HATE) using Breadth-First Search, or play it yourself.",
    "sub": "Find the guaranteed shortest 1-letter-per-step bridge between two words, or play step by step.",
    "main_html": """<div class="tl">
      <div class="tl-main">
        <h1 class="tool-title">Word Ladder Solver &amp; Game</h1>
        <p class="tool-desc">Transform the Start Word into the Target Word changing <strong>one letter per step</strong>, with every intermediate rung a valid dictionary word.</p>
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
    "definition": "Invented by Lewis Carroll ('Doublets', 1877), a Word Ladder models equal-length English words as vertices in an unweighted graph connected whenever their Hamming distance equals 1, solved optimally via Breadth-First Search (BFS).",
    "formula": "Edge(u, v) ⟺ HammingDistance(u, v) = 1   |   Shortest Path = Unweighted BFS(Start, Target)",
    "example": "Worked example: Transforming COLD → WARM takes 4 optimal steps: COLD → CORD → CARD → WARD → WARM.",
    "table_title": "Famous Lewis Carroll Word Ladders & Shortest Solutions",
    "table_headers": ["Puzzle Pair", "Min Steps", "Optimal Dictionary Chain"],
    "table_rows": [
      ["CAT → DOG", "3 steps", "CAT → COT → COG → DOG"],
      ["LOVE → HATE", "3 steps", "LOVE → LAVE → LATE → HATE"],
      ["LEAD → GOLD", "3 steps", "LEAD → LOAD → GOAD → GOLD"],
      ["COLD → WARM", "4 steps", "COLD → CORD → CARD → WARD → WARM"],
      ["HEAD → TAIL", "4 steps", "HEAD → TEAD → TEAL → TEIL → TAIL (5 with everyday words: HEAL, TEAL, TELL, TALL)"]
    ],
    "faqs": [
      ("Who invented Word Ladders?", "Author and mathematician Charles Lutwidge Dodgson (Lewis Carroll) invented the game on Christmas Day 1877 under the name 'Doublets' for Vanity Fair magazine."),
      ("Does Breadth-First Search guarantee the minimum number of steps?", "Yes—because every single-letter substitution has equal cost 1, BFS explores 1-step, 2-step, and k-step neighbors in strict order, guaranteeing a shortest path."),
      ("Can you add, remove, or rearrange letters in a standard Word Ladder?", "No—standard rules keep word length fixed and substitute exactly one character position per turn without rearranging letters."),
      ("Are there English words with zero neighbors ('aloof' words)?", "Yes! Donald Knuth studied 5-letter words like 'ALOOF' and 'KHAKI' that have zero single-letter Hamming neighbors in small dictionaries.")
    ],
    "source": "Hamming-Distance-1 Word Graph & Breadth-First Search (Knuth SGB)"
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

def nav_html(active_slug=""):
    primary = [
      ("unscramble-tool", "Unscramble"),
      ("anagram-tool", "Anagram"),
      ("wordle-tool", "Wordle Helper"),
      ("scrabble-tool", "Scrabble"),
      ("rhyme-tool", "Rhymes"),
      ("spellingbee-tool", "Spelling Bee"),
      ("crossword-tool", "Crossword"),
      ("wordleplay-tool", "Daily Word")
    ]
    links = "\n".join(
      f'    <a href="/{slug}" class="nav-btn{" on" if active_slug==slug else ""}">{label}</a>'
      for slug, label in primary
    )
    drawer_links = "\n".join(
      f'    <a href="/{t["slug"]}">{t["h1"]}</a>' for t in TOOLS
    ) + '\n    <a href="/2-letter-scrabble-words">2-Letter Words</a>\n    <a href="/q-without-u-words">Q Without U</a>'
    return f"""<nav class="top-nav" aria-label="Primary">
  <a class="logo" href="/">WordKit <span class="logo-badge">%%LEX_K%% Lexicon</span></a>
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

FOOTER_HTML = """<footer>
  <div class="footer-inner">
    <div>
      <div class="footer-logo">WordKit</div>
      <div class="footer-desc">Fast, clean word solvers, daily games, and Scrabble/Wordle reference tables powered by a curated %%LEX_COUNT%%-word lexicon.</div>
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
      <h4>Reference Lists</h4>
      <a href="/2-letter-scrabble-words">107 2-Letter Words</a>
      <a href="/q-without-u-words">Q Without U Words</a>
      <a href="/5-letter-wordle-words">5-Letter Wordle Bank</a>
      <a href="/high-scoring-scrabble-words">High-Score J/Q/X/Z</a>
      <a href="/vowel-heavy-words">Vowel-Heavy Words</a>
    </div>
    <div class="footer-col">
      <h4>About &amp; Legal</h4>
      <a href="/about">About &amp; Lexicon</a>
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
          "description": "Suite of 12 free word solvers & browser word games plus tournament Scrabble & Wordle reference lists."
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

    html = f"""{head_meta("WordKit — Word Unscrambler, Wordle Helper & Word Games", "Free, fast word game toolkit: Word Unscrambler, Anagram Finder, Rhyme Dictionary, Wordle Helper, Scrabble Solver, 5×5 Mini Crossword, and Daily Word.", "", schema)}
<body>
{nav_html("")}
<main id="home-view">
  <section class="hero">
    <div class="hero-eyebrow">%%LEX_COUNT%%-Word Clean Lexicon · Zero Signup · Instant Solvers</div>
    <h1>The word<br>toolkit for<br><em>every game</em></h1>
    <p class="hero-sub">Unscramble blank-tile racks, solve tricky duplicate-letter Wordles, find phonetic rhymes, and play crisp 5×5 Mini Crosswords—all in one fast workspace.</p>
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
        <div style="font-family:var(--font-mono);font-size:11px;font-weight:700;color:var(--accent2);text-transform:uppercase;letter-spacing:.1em;margin-bottom:.5rem">Daily Lexicon Trivia</div>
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
        <div class="wk-card-desc">Six tries to deduce today's shared 5-letter word—plus unlimited Practice Mode rounds.</div>
        <div class="wk-card-cta" style="color:var(--accent2)">Play now →</div>
      </a>
      <div class="wk-card" style="cursor:default">
        <div class="wk-card-eyebrow" style="color:var(--accent3)">Daily Trivia</div>
        <div id="ht-wk-daily-q" style="font-size:13.5px;font-weight:700;color:var(--ink);margin-bottom:.65rem"></div>
        <div id="ht-wk-daily-opts" style="display:flex;flex-direction:column;gap:5px"></div>
      </div>
    </div>
  </div>
</main>
{FOOTER_HTML}
<script src="/wk-app.js"></script>
</body>
</html>
"""
    with open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

def build_tool_page(t):
    # Dictionary pages fetch wk-dict.js in the background (wk-app.js reads data-dict-src),
    # so the page renders and becomes interactive before the ~1.2 MB word list arrives.
    needs_dict = t["id"] in DICT_TOOL_IDS
    dict_preload = f'<link rel="preload" href="{DICT_URL}" as="script" fetchpriority="low">\n' if needs_dict else ""
    dict_attr = f' data-dict-src="{DICT_URL}"' if needs_dict else ""
    th_cells = "".join(f"<th>{h}</th>" for h in t["table_headers"])
    tr_rows = "\n".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in t["table_rows"])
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
      <h2>How the {t["h1"]} Works</h2>
      <p>{t["definition"]}</p>
      <div class="formula-callout">
        <div class="formula-callout-label">Core Rule &amp; Logic</div>
        <code>{t["formula"]}</code>
        <div class="formula-example">{t["example"]}</div>
      </div>

      <h2>{t["table_title"]}</h2>
      <div class="aeo-table-wrap">
        <table class="aeo-table">
          <thead><tr>{th_cells}</tr></thead>
          <tbody>
            {tr_rows}
          </tbody>
        </table>
      </div>

      <h2>Frequently Asked Questions</h2>
      <div class="faq-list">
        {faq_html}
      </div>

      <div class="methodology-box">
        <span><strong>Lexicon &amp; Engine:</strong> {t["source"]}</span>
        <span>Last verified: December 2026</span>
      </div>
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

def build_legal_pages():
    pages = [
      ("about", "About WordKit & Our %%LEX_COUNT%%-Word Lexicon | WordKit", "Learn how WordKit curates its family-safe %%LEX_COUNT%%-word lexicon, verified 5×5 Mini Crosswords, and phonetic rhyme engine.",
       """<h1>About WordKit &amp; Our Lexicon</h1>
       <p>WordKit (<strong>wordkitapp.com</strong>) is a fast, distraction-free suite of word solvers, playable daily word games, and tournament cheat sheets built for Scrabble players, Wordle enthusiasts, crossword fans, and songwriters. It is made by <a href="https://oryxenlabs.com">Oryxen Labs</a>, a software company in Pakistan.</p>
       <h2>How Our Lexicon Is Curated</h2>
       <p>Unlike generic word sites that dump unfiltered web-scrape text containing typos, HTML tags, brand names, and explicit terms, WordKit runs on a curated <strong>%%LEX_COUNT%%-word English game lexicon</strong>:</p>
       <ul>
         <li><strong>Two Word Lists, Clearly Separated:</strong> Solvers like the Unscrambler and Anagram Finder use the full lexicon (American and British spellings). The Scrabble Word Finder, Spelling Bee Solver and Scrabble reference pages use only the <strong>%%TOURN_COUNT%% tournament-valid words</strong> from the public-domain ENABLE list plus the 107 official two-letter words. Official NWL and Collins lists differ slightly, so check close calls against your tournament's list.</li>
         <li><strong>Exact 107 2-Letter Tournament Words:</strong> Matches North American Scrabble (NWL / TWL) two-letter hooks from AA to ZA.</li>
         <li><strong>Complete Q-Without-U Coverage:</strong> Includes QI, QAT, QADI, QAID, QOPH, QANAT, TRANQ, UMIAQ, FAQIR, FIQH, NIQAB, SUQ, TALAQ, WAQF, QIGONG, and QINTAR.</li>
         <li><strong>Family- &amp; Classroom-Safe Filtering:</strong> Proper nouns, trademarks, abbreviations, and offensive terms are systematically stripped.</li>
         <li><strong>100% Checked 5×5 Mini Crosswords:</strong> Every single square in our Mini Crosswords is programmatically verified Across and Down.</li>
       </ul>"""),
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
      ("contact", "Contact Us | WordKit", "Contact the WordKit team to suggest missing dictionary words, report a clue, or request new word puzzles.",
       """<h1>Contact WordKit</h1>
       <p>Have a dictionary word nomination, crossword clue suggestion, or feature request? Reach out anytime.</p>
       <ul>
         <li><strong>Email:</strong> """ + MAILTO + """</li>
         <li><strong>Publisher:</strong> """ + COMPANY + """ (<a href="https://oryxenlabs.com">oryxenlabs.com</a>)</li>
       </ul>""")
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
    <p>We couldn't find that URL in our lexicon. Jump straight into a popular solver or word list:</p>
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
      "> WordKit (https://wordkitapp.com) is a free, zero-signup word game toolkit made by Oryxen Labs (https://oryxenlabs.com), powered by a curated %%LEX_COUNT%%-word English lexicon (including all 107 official NWL/TWL 2-letter Scrabble words and 26 Q-without-U words). Solvers support URL query deep-linking (`?q=aelrst`).",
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
    llms.append(f"\n## Full Lexicon Guide & Rules\n- [Complete Word Lists & Rules Compendium]({BASE_URL}/llms-full.txt)")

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
        full.append(f"- **Summary:** {t['definition']}")
        full.append(f"- **Logic:** `{t['formula']}`")
        for q, a in t["faqs"]:
            full.append(f"  - **Q: {q}** — {a}")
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
    build_legal_pages()
    build_404()
    build_seo_and_aeo_files()
    apply_count_tokens()
    print(f"Built WordKit: index + {len(TOOLS)} tools/games + {len(WORD_LIST_PAGES)} word-list pages + 4 legal pages + 404 + sitemap/robots/llms.txt")
