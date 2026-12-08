# Utility Gamble

Two lightweight, zero-dependency, static multi-page web applications optimized for Core Web Vitals, SEO, and Answer Engine Optimization (AEO). Both use the Oryxen Labs look: navy `#10243A`, orange `#FFAB70` actions, cyan `#72CFFF` highlights, Space Grotesk + DM Sans.

## Applications

1. **[CalcHive](CalcHive/index.html)** (`https://thecalchive.com`)
   33 verified calculators across Finance (EMI, FY 2025-26 India Income Tax and Salary, 2026-27 Pakistan Income Tax and Salary, SIP, Compound Interest, Mortgage, ROI, Debt Payoff, Net Worth), Health (BMI, TDEE Calories, Macros, Ideal Weight, Hydration, Sleep Cycles, Pregnancy Due Date, Running Pace), Student (GPA, CGPA to Percentage, Percentage, Number to Words), Utility (Age, Date Duration, Currency, Unit Converter, Tip Splitter, Discount), and Fun — plus guides in `CalcHive/blog/`.
2. **[WordKit](WordKit/index.html)** (`https://wordkitapp.com`)
   12 word solvers & playable browser games (Word Unscrambler, Anagram Finder, Phonetic Rhyme Finder, Wordle Helper, Scrabble Word Finder, Spelling Bee Solver, Random Word Generator, Daily 5-Letter Word, 5×5 Mini Crossword, Word Search, Hangman, Word Ladder) plus 11 Scrabble & Wordle reference word-list pages. The lexicon has 329,598 family-safe words; Scrabble, Spelling Bee and the Scrabble reference pages use only its 172,646 tournament-valid words (ENABLE + the 107 official two-letter words).

## Static Build & Local Preview

Regenerate all pre-rendered HTML pages, JSON-LD schemas, `sitemap.xml`, `robots.txt`, and `llms.txt` files deterministically:

```bash
python3 build_calchive.py
python3 build_wordkit.py
```

- **CalcHive blog:** drop a post into `CalcHive/blog/<slug>.html` (it needs an `<article class="seo-post">`, a `<title>` and a meta description). The build re-wraps it in the current site design and adds it to the sitemap and `llms.txt`.
- **WordKit lexicon:** `WordKit/wk-dict.js` is generated. After changing the word data, run `python3 scripts/build_wk_lexicon.py` (it merges `data/enable1.txt`, filters offensive words and flags tournament words), then `python3 build_wordkit.py`. Word counts in the site copy are filled in by the build.

Serve either site locally (with clean URL resolution):

```bash
npx serve CalcHive -l 8080
npx serve WordKit -l 8081
```
