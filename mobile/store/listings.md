# Store listings

Google Play: both apps (1.0.0, versionCode 7, 177 countries and regions plus rest of world) sent for public review on 8 December 2026; store pictures not labelled as AI (owner's decision).
WordKit was published on 15 December 2026. CalcHive was rejected that day over its Financial features answer (see declarations.md) and sent again the same day, with no new build.
App Store: saved as drafts, not sent for review.
Play contact details (support@oryxenlabs.com and each website, no phone) were published on 2026-12-08.

| Category | Apple | Play |
|---|---|---|
| WordKit | Reference, then Games (Word) | Game, Word |
| CalcHive | Utilities, then Finance | App, Tools |

Apple searches the name, subtitle and keyword field; the description doesn't count. Google Play
searches the title, short description and full description. Scrabble, Wordle and Words With
Friends are other companies' trademarks, so they stay out of every field here.

## WordKit

| Field | Limit | Text |
|---|---|---|
| Apple name | 30 | WordKit: Word Game Solver |
| Apple subtitle | 30 | Unscramble, Anagrams & Rhymes |
| Apple keywords | 100 | unscrambler,finder,letters,jumble,crossword,hangman,puzzle,ladder,guess,helper,dictionary,tiles,five |
| Play title | 30 | WordKit: Word Unscrambler |
| Play short description | 80 | Unscramble letters, find anagrams and rhymes, and play a new word puzzle daily. |

Full description:

> Stuck on a rack of letters? Type them in and WordKit shows every word you can make, sorted by length and score.
>
> SOLVE: word unscrambler with blank tiles, anagram finder, tile-game word finder, five-letter word helper, seven-letter puzzle solver and rhyme finder.
>
> PLAY: a daily five-letter word, mini crosswords, word search, guess the word and word ladder.
>
> More than 329,000 words, with rude words filtered out. The solvers and games work offline. No account needed.

## CalcHive

| Field | Limit | Text |
|---|---|---|
| Apple name | 30 | CalcHive |
| Apple subtitle | 30 | Loan, BMI, Age, GPA Calculator |
| Apple keywords | 100 | emi,mortgage,percentage,calorie,tdee,discount,tip,interest,unit,converter,date,pregnancy,pace,salary |
| Play title | 30 | CalcHive: Loan, BMI, Age & GPA |
| Play short description | 80 | 33 calculators for loans, health, study and daily maths, in 91 currencies. |

Full description:

> 33 calculators in one app, with clear answers and the formula behind each one.
>
> MONEY: loan EMI, mortgage, compound interest, investment return, debt payoff, net worth, discount and tip. Shown in 91 currencies, starting with yours.
>
> HEALTH: BMI, calories, macros, ideal weight, water, sleep, due date and running pace.
>
> STUDY AND EVERYDAY: GPA, percentage, age, dates, units and numbers to words. Income tax and salary for India and Pakistan. CGPA follows Indian rules.
>
> Your numbers stay on your device. Works offline. No account needed. Results are estimates, not financial or medical advice.

## Images

`python3 mobile/store/make_images.py` photographs the real app screens into `mobile/store/images/`:
five iPhone 6.3-inch and five Play phone screenshots per app, the Play feature graphic and the icon.
The apps are iPhone-only, so no iPad set. The daily word stays out of the pictures because a
grid of guesses still reminds people of Wordle. `prepare_www.py` keeps other companies' trademarks
out of the app itself, apart from the legal notice in Terms.
