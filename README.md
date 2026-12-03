# Utility Gamble

Two lightweight, zero-dependency, static multi-page web applications optimized for Core Web Vitals, SEO, and Answer Engine Optimization (AEO).

## Applications

1. **[CalcHive](CalcHive/index.html)** (`https://thecalchive.com`)
   31 verified calculators across Finance (EMI, FY 2025-26 India Income Tax, Salary, SIP, Compound Interest, Mortgage, ROI, Debt Payoff, Net Worth), Health (BMI, TDEE Calories, Macros, Ideal Weight, Hydration, Sleep Cycles, Pregnancy Due Date, Running Pace), Student (GPA, CGPA to Percentage, Percentage, Number to Words), Utility (Age, Date Duration, Currency, Unit Converter, Tip Splitter, Discount), and Fun.
2. **[WordKit](WordKit/index.html)** (`https://wordkitapp.com`)
   12 word solvers & playable browser games (Word Unscrambler, Anagram Finder, Phonetic Rhyme Finder, Wordle Helper, Scrabble Word Finder, Spelling Bee Solver, Random Word Generator, Daily 5-Letter Word, 5×5 Mini Crossword, Word Search, Hangman, Word Ladder) plus 5 standalone tournament Scrabble & Wordle reference word-list pages, powered by a clean 240,257-word lexicon.

## Static Build & Local Preview

Regenerate all pre-rendered HTML pages, JSON-LD `@graph` schemas, `sitemap.xml`, `robots.txt`, and `llms.txt` files deterministically:

```bash
python3 build_calchive.py
python3 build_wordkit.py
```

Serve either site locally (with clean URL resolution):

```bash
npx serve CalcHive -l 8080
npx serve WordKit -l 8081
```
