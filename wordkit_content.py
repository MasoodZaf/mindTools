"""Explanations for WordKit's tools, and the guide pages.

Figures come from the real word list: build_wordkit.py passes it in and every count below is
worked out at build time, so the text can't drift away from the data. Where the wording leans
on a fact about the list (a word is in it, a chain is valid), check() stops the build if it
stops being true."""
from collections import Counter

VOWELS = "aeiou"


def check(ok, what):
    if not ok:
        raise SystemExit(f"wordkit_content.py: no longer true: {what}")


def table(headers, rows):
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="aeo-table-wrap"><table class="aeo-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def ul(*items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def ol(*items):
    return "<ol>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def p(*paras):
    return "".join(f"<p>{x}</p>" for x in paras)


def can_make(word, rack):
    have = Counter(rack)
    return all(have[c] >= n for c, n in Counter(word).items())


def tiles(guess, answer):
    """Colours for a guess: 2 right place, 1 elsewhere, 0 absent."""
    out, left = [0] * 5, Counter()
    for i in range(5):
        if guess[i] == answer[i]:
            out[i] = 2
        else:
            left[answer[i]] += 1
    for i in range(5):
        if not out[i] and left[guess[i]]:
            out[i] = 1
            left[guess[i]] -= 1
    return tuple(out)


class Facts:
    def __init__(self, words, tournament, common5):
        self.words, self.tournament, self.common = words, tournament, common5
        self.all, self.legal = set(words), set(tournament)
        self.by_key = Counter("".join(sorted(w)) for w in tournament)
        self.sevens = [w for w in tournament if len(w) == 7]
        self.threes = {w for w in tournament if len(w) == 3}
        self.n5 = len(common5)

    def anagrams(self, letters, pool=None):
        key = sorted(letters)
        return sorted(w.upper() for w in (pool or self.tournament) if len(w) == len(key) and sorted(w) == key)

    def rack(self, letters):
        return [w for w in self.words if 2 <= len(w) <= len(letters) and can_make(w, letters)]

    def stem(self, six):
        """Letters that turn these six into seven-letter words, with how many words each makes."""
        got = {c.upper(): self.by_key["".join(sorted(six + c))] for c in "abcdefghijklmnopqrstuvwxyz"}
        return {c: n for c, n in got.items() if n}

    def left_after(self, *guesses):
        """Average number of everyday words still possible after these guesses."""
        groups = Counter(tuple(tiles(g, a) for g in guesses) for a in self.common)
        return sum(n * n for n in groups.values()) / self.n5

    def letter_share(self, pool):
        c = Counter(x for w in pool for x in set(w))
        return [(x.upper(), round(100 * n / len(pool))) for x, n in c.most_common()]

    def ladder(self, text):
        chain = text.lower().split()
        check(all(w in self.all for w in chain), f"{text}: every step is a word")
        check(all(sum(x != y for x, y in zip(a, b)) == 1 for a, b in zip(chain, chain[1:])), f"{text}: one letter at a time")
        return " → ".join(w.upper() for w in chain)

    def lonely(self, n):
        pool = {w for w in self.words if len(w) == n}
        alone = sum(not any(w[:i] + c + w[i + 1:] in pool for i in range(n) for c in "abcdefghijklmnopqrstuvwxyz" if c != w[i]) for w in pool)
        return alone, len(pool)


def tool_copy(f, crosswords):
    """Per tool: intro, tip, sections [(heading, html)], faqs, source."""
    planet, aelrst = f.rack("planet"), f.rack("aelrst")
    lens = Counter(map(len, aelrst))
    satine, retina = f.stem("satine"), f.stem("retina")
    share = {n: round(100 * sum(f.by_key["".join(sorted(w))] > 1 for w in f.tournament if len(w) == n) / sum(len(w) == n for w in f.tournament)) for n in (5, 6, 7, 8)}
    no_s = [w for w in f.tournament if len(w) >= 4 and "s" not in w and len(set(w)) <= 7]
    pan = [w for w in no_s if len(set(w)) == 7]
    hives = Counter("".join(sorted(set(w))) for w in pan)
    top_hive = hives.most_common(1)[0]
    letters5 = f.letter_share(f.common)
    s7 = round(100 * sum("s" in w for w in f.sevens) / len(f.sevens))
    double5 = round(100 * sum(len(set(w)) < 5 for w in f.common) / f.n5)
    lonely4, all4 = f.lonely(4)
    lonely5, all5 = f.lonely(5)
    bands = {name: f.letter_share([w for w in f.words if lo <= len(w) <= hi]) for name, lo, hi in (("4 to 5 letters", 4, 5), ("6 to 8 letters", 6, 8), ("9 to 12 letters", 9, 12))}
    retrain = set("aeilnrt")
    check({"retrain", "latrine", "trilinear"} <= f.legal and set("latrine") == retrain and len(set("retrain")) == 6, "honeycomb example")
    check(set("jq") <= set("abcdefghijklmnopqrstuvwxyz") - {c.lower() for c in satine}, "SATINE takes no J or Q")
    opener = lambda w: f"{f.left_after(w):.0f}"

    return {
      "unscramble": {
        "intro": "Type the letters you have and the unscrambler checks them against our list of %%LEX_COUNT%% words. It shows every word you can build, from the longest down to two letters. You don't have to use all your letters, and each one can only be used as many times as you typed it.",
        "tip": f"The letters A, E, L, R, S and T make {len(aelrst)} words: {lens[6]} with six letters, {lens[5]} with five, {lens[4]} with four, {lens[3]} with three and {lens[2]} with two. The six-letter ones include ALERTS, ALTERS, SLATER, STALER and TALERS.",
        "sections": [
          ("How to use it", ol(
            "Type up to 15 letters, in any order. Capitals and spaces don't matter.",
            "Add a question mark for a blank tile, such as <strong>QUARTZ?</strong>. It can stand for any letter.",
            "Press Unscramble, then use the length buttons to show only the size you need.",
            "Click a word to copy it. The small number is its Scrabble score, with blanks counted as zero.")),
          ("How to unscramble letters in your head", p(
            f"It helps to have a method, because even a short word hides a lot. PLANET alone contains {len(planet)} words on our list.") + ol(
            "<strong>Pull out common endings.</strong> Put ED, ER, ING, LY or S to one side and see what the other letters make.",
            "<strong>Pair up consonants that go together.</strong> Try CH, SH, TH, ST, TR and PL before testing letters one by one.",
            "<strong>Write the letters in a circle.</strong> In a row, your eye keeps reading the same wrong word. A circle breaks that habit.",
            "<strong>Start from the awkward letter.</strong> A J, V or K fits in far fewer places than an E, so place it first.")),
          ("Six letters worth remembering", p(
            f"Some sets of six letters turn into a seven-letter word with almost anything you add. The best is <strong>SATINE</strong>: {len(satine)} different letters complete it, making {sum(satine.values())} words on our tournament list. Only {', '.join(sorted(set('ABCDEFGHIJKLMNOPQRSTUVWXYZ') - set(satine)))} don't work.") + table(
            ["Your six letters", "Add", "To make"],
            [["SATINE", "R", ", ".join(f.anagrams("satiner"))], ["SATINE", "G", ", ".join(f.anagrams("satineg"))], ["RETINA", "C", ", ".join(f.anagrams("retinac"))], ["RETINA", "L", ", ".join(f.anagrams("retinal"))], ["SALINE", "D", ", ".join(f.anagrams("salined"))]])),
        ],
        "faqs": [
          ("How do blank tiles work?", "Type a question mark for each blank. The tool tries every letter in that spot, and the blank adds nothing to the score, as in Scrabble. Using seven or more tiles adds the 50-point bonus."),
          ("What's the difference between this and the Anagram Finder?", "The unscrambler shows words of every length. The Anagram Finder only shows words that use all your letters."),
          ("Why is a word here that my game won't accept?", "This tool uses our full list, which has American and British spellings and some rare words. For tile games, use the Scrabble Word Finder, which sticks to tournament words."),
          ("Do you leave out offensive words?", "We removed slurs and the strongest swear words. Some milder ones are still there, because tournament word lists accept them."),
          ("Can I share a result?", "Yes. Add ?q= and your letters to the address, for example /unscramble-tool?q=planet."),
        ],
        "source": "Searches our full %%LEX_COUNT%%-word list on your own device. Your letters aren't sent to us.",
        "guide": "how-to-get-better-at-scrabble",
      },
      "anagram": {
        "intro": "An anagram uses every letter of one word to make another. LISTEN and SILENT are anagrams; LISTEN and LENT aren't, because letters are left over. Type a word here to see every word on our list with exactly the same letters.",
        "tip": f"LISTEN rearranges into {', '.join(w for w in f.anagrams('listen') if w != 'LISTEN')}. Put the letters of each in alphabetical order and you get the same thing every time: EILNST. That's how you can check an anagram by hand.",
        "sections": [
          ("How to use it", ol(
            "Type a word or a set of letters, up to 12.",
            "Press Find Anagrams. Only words of the same length appear.",
            "Add a question mark for an unknown letter. <strong>LISTEN?</strong> finds seven-letter words that contain all of LISTEN plus one more letter.")),
          ("How common are anagrams?", p(
            "More common than most people expect, at least for short words. We counted how many words on our tournament list have at least one anagram partner:") + table(
            ["Word length", "Share with an anagram"], [[f"{n} letters", f"{share[n]}%"] for n in (5, 6, 7, 8)]) + p(
            "The longer the word, the less likely it has a partner. So if your eight-letter word finds nothing, that's normal.")),
          ("Some of the biggest anagram families", p("These sets of letters each make at least seven words on our tournament list.") + table(
            ["Letters", "Words they make"], [[k.upper(), ", ".join(f.anagrams(k))] for k in ["aelst"] + [max(sorted(x for x in f.by_key if len(x) == n), key=lambda x: f.by_key[x]) for n in (6, 7, 8)]])),
          ("Anagrams in cryptic crosswords", p(
            "A cryptic clue often hides an anagram behind a word that suggests mixing or damage, such as <em>broken</em>, <em>wild</em>, <em>cooked</em> or <em>confused</em>. In “Wild cat or film performer (5)”, <em>wild</em> tells you to rearrange CAT OR, and <em>film performer</em> is the meaning: ACTOR. Our <a href=\"/how-to-solve-cryptic-anagrams\">guide to cryptic anagrams</a> goes through more examples.")),
        ],
        "faqs": [
          ("Does an anagram have to be a real word?", "For games and crosswords, yes. This tool only shows words that are on our list."),
          ("Can it find anagrams of a phrase?", "It finds single words only. You can type a phrase without spaces, up to 12 letters, and it looks for one word that uses them all."),
          ("Why did my word return nothing?", "Many words simply have no partner. Try the Word Unscrambler to see shorter words made from the same letters."),
          ("What is an alphagram?", "It's a word's letters in alphabetical order. The alphagram of TRACE is ACERT. Two words are anagrams when their alphagrams match."),
        ],
        "source": "Compares your letters with our full %%LEX_COUNT%%-word list. The counts above use the %%TOURN_COUNT%%-word tournament list.",
        "guide": "how-to-solve-cryptic-anagrams",
      },
      "rhyme": {
        "intro": "Rhymes depend on sound, not spelling. NIGHT rhymes with KITE though they share few letters, and COUGH doesn't rhyme with BOUGH though they end the same way. This tool looks words up by how they're pronounced and sorts the results into perfect, near and slant rhymes.",
        "tip": "Start with the word that's hardest to rhyme, then write the line before it. Choosing “orange” first and hunting for a rhyme afterwards is how songs get stuck.",
        "sections": [
          ("How to use it", ol(
            "Type one word and press Find Rhymes.",
            "Look at the perfect rhymes first, then the near ones if those feel too predictable.",
            "Click a word to copy it.")),
          ("Rhyming words with more than one syllable", p(
            "A perfect rhyme matches everything from the <strong>last stressed vowel</strong> onward. MOTION is stressed on MO, so it needs a match for the whole “-otion” sound: OCEAN and POTION work, but NATION doesn't. If a long word gives few results, try a shorter one with the same ending.")),
        ],
        "table_title": "The main kinds of rhyme",
        "table_headers": ["Kind", "What matches", "Examples"],
        "table_rows": [
          ["Perfect, one syllable", "The stressed vowel and everything after it", "sky / fly, stream / dream"],
          ["Perfect, two syllables", "The stressed vowel and the weaker syllable after it", "motion / ocean, tinder / cinder"],
          ["Near rhyme", "The same vowel, with a similar consonant after it", "time / line, heart / dark"],
          ["Slant rhyme", "The last consonant, with a different vowel", "hold / wild, cut / gate"],
          ["Eye rhyme", "The spelling only, not the sound", "love / move, cough / bough"],
        ],
        "faqs": [
          ("Which words have no rhyme?", "ORANGE, SILVER, PURPLE and MONTH have no perfect rhyme in everyday English. Songwriters use near rhymes or split the sound over two words, as in “orange” and “door hinge”."),
          ("Where do the rhymes come from?", "On the website, the word you look up is sent to Datamuse, a free word service that uses a pronouncing dictionary. If it can't be reached, the tool works out likely rhymes from the spelling."),
          ("Are near rhymes cheating?", "No. Most modern songs use them, because they give you many more words to choose from and sound less predictable."),
          ("Does accent matter?", "Yes. The pronunciations are American. In some British accents, for example, CAUGHT and COURT rhyme, but you won't see them paired here."),
        ],
        "source": "Pronunciation data from Datamuse, with our own spelling-based matching as a backup.",
        "guide": "how-to-find-better-rhymes",
      },
      "wordle": {
        "intro": "Enter the words you've guessed, set each tile to the color the game showed you, and the helper lists every five-letter word that still fits. Everyday words come first, because they're the likeliest answers.",
        "tip": "A letter can be green or yellow and grey in the same guess. If you play SPEED and the first E is green but the second is grey, the answer has exactly one E. The helper knows this rule, so set the tiles just as you see them.",
        "sections": [
          ("How to use it", ol(
            "Type a five-letter guess and press Add Guess.",
            "Click each tile to change it from grey to yellow to green.",
            "Add your other guesses the same way. The list gets shorter each time.",
            "Highlighted words are on our list of everyday words. Look at those first.")),
          ("Which first word is best?", p(
            f"We tested popular first words against the {f.n5} everyday five-letter words we use for our own daily game. The table shows how many of them are still possible, on average, after that one guess. Lower is better.") + table(
            ["First word", "Words left on average"], [[w.upper(), opener(w)] for w in sorted(("raise", "crate", "trace", "crane", "stare", "slate", "adieu", "audio"), key=f.left_after)]) + p(
            "AUDIO and ADIEU test four vowels, but they leave far more words in play than CRATE or RAISE. Common consonants such as R, T and L tell you more than a fourth vowel does.")),
          ("The letters that turn up most", p(
            f"In the same {f.n5} words, {letters5[0][0]} appears in {letters5[0][1]}%, {letters5[1][0]} in {letters5[1][1]}% and {letters5[2][0]} in {letters5[2][1]}%. Next come {', '.join(x for x, _ in letters5[3:8])}. About {double5}% of the words repeat a letter, so don't rule out a double too early.")),
        ],
        "faqs": [
          ("How are repeated letters colored?", "Greens are set first. Yellows are then given out from left to right, until every copy in the answer is used up. Any extra copy in your guess turns grey."),
          ("Why are some words highlighted?", "They're on our list of everyday words, so they're more likely to be the answer than rare ones."),
          ("Do you know today's answer?", "No. The helper only works from the colors you enter. It has no link to the official game."),
          ("What if several words differ by one letter?", "Don't try them one at a time. If you're stuck between FIGHT, LIGHT, SIGHT and MIGHT, play a word such as SHELF that tests S, L and F together."),
        ],
        "source": "Filters our five-letter words by position, color and number of copies.",
        "guide": "wordle-strategy-guide",
      },
      "scrabble": {
        "intro": "Type the tiles on your rack and the finder lists every word you can play, with the highest score first. It uses a list of %%TOURN_COUNT%% tournament words instead of our full dictionary, so you won't be shown a word that gets challenged off the board.",
        "tip": "With R, E, T, I, N, A and a blank, use the blank as S and play RETAINS. The six letters are worth 6 points, the blank adds nothing, and using all seven tiles earns 50 more: 56 points before any bonus squares.",
        "sections": [
          ("How to use it", ol(
            "Type your tiles, with a question mark for each blank.",
            "To build on a letter that's already on the board, add it to your rack.",
            "Choose whether to sort by score or by length, or show only two-letter words.")),
          ("The highest score isn't always the best play", p(
            "The list ranks words by points alone. Before you take the top one, ask three questions:") + ul(
            "<strong>What's left on my rack?</strong> Keeping a mix such as E, R, S is worth more than a few extra points now.",
            "<strong>What am I opening up?</strong> A vowel next to a triple-word square is a gift to the other player.",
            f"<strong>Am I wasting an S or a blank?</strong> About {s7}% of the seven-letter words on our list contain an S, so it's your best helper for a 50-point bonus.")),
        ],
        "table_title": "The 100 tiles in an English set",
        "table_headers": ["Points", "Letters, with how many of each", "Worth knowing"],
        "table_rows": [
          ["0", "Blank ×2", "Save it for a seven-tile play or a very high score"],
          ["1", "E ×12, A ×9, I ×9, O ×8, N ×6, R ×6, T ×6, L ×4, S ×4, U ×4", "These make up most seven-letter words"],
          ["2", "D ×4, G ×3", "Part of the useful endings ED and ING"],
          ["3", "B ×2, C ×2, M ×2, P ×2", "C has no two-letter words, so it's awkward late on"],
          ["4 and 5", "F ×2, H ×2, V ×2, W ×2, Y ×2 (4 points), K ×1 (5 points)", "V has no two-letter words either. H and Y have plenty"],
          ["8", "J ×1, X ×1", "X fits into AX, EX, OX, XI and XU"],
          ["10", "Q ×1, Z ×1", "QI and ZA let you play them without a long word"],
        ],
        "faqs": [
          ("Which word list does it use?", "ENABLE, a public list of tournament words, plus the 107 official two-letter words. The official North American and Collins lists differ slightly, so check close calls against the list you play with."),
          ("Why are QI, ZA and XI so useful?", "Played beside another word, they can score their big tile twice in one turn. A Q on a triple-letter square that counts in two words is worth 62 points with just QI."),
          ("When should I use a blank?", "Usually only when it gains you 25 to 30 points more than your next-best play. That often means holding it for a seven-tile word."),
          ("Can I swap tiles I don't want?", "Yes, but you lose your turn, and there must be at least seven tiles left in the bag."),
        ],
        "source": "ENABLE tournament list (%%TOURN_COUNT%% words) with the 107 official two-letter words and standard tile values.",
        "guide": "how-to-get-better-at-scrabble",
      },
      "spellingbee": {
        "intro": "Enter the seven letters of the puzzle and the one in the middle. The solver finds every word of four or more letters that uses only those letters and includes the middle one. Letters can be used more than once.",
        "tip": "With A, E, I, L, N, R, T and R in the middle, LATRINE uses all seven letters, so it's a pangram. RETRAIN also has seven letters, but it uses R twice and has no L, so it isn't.",
        "sections": [
          ("How to use it", ol(
            "Type all seven letters, then the middle letter.",
            "Press Solve Honeycomb. Pangrams are shown first, then the other words by length.",
            "If you only want a nudge, look at how many words there are of each length and stop there.")),
          ("Why our list is longer than the puzzle's", p(
            "Newspaper puzzles leave out words their editor finds too rare. We show every tournament word that fits, so expect extra words here that the puzzle won't accept. For the same reason, our estimate for the Genius rank will usually be higher than the real one.")),
          ("Where pangrams come from", p(
            f"Without an S, {len(hives):,} different sets of seven letters have at least one pangram on our list, and {round(100 * sum(n > 1 for n in hives.values()) / len(hives))}% have more than one. The richest set is {', '.join(top_hive[0].upper())}, with {top_hive[1]}. The endings to look for are clear: {round(100 * sum(w.endswith('ed') for w in pan) / len(pan))}% of these pangrams end in ED and {round(100 * sum(w.endswith('ing') for w in pan) / len(pan))}% end in ING.")),
        ],
        "table_title": "Ranks by share of the points",
        "table_headers": ["Rank", "Share of all points", "Rank", "Share of all points"],
        "table_rows": [["Good Start", "2%", "Nice", "25%"], ["Moving Up", "5%", "Great", "40%"], ["Good", "8%", "Amazing", "50%"], ["Solid", "15%", "Genius", "70%"]],
        "faqs": [
          ("How is it scored?", "A four-letter word is worth 1 point. Longer words score 1 point per letter, and a pangram earns 7 extra."),
          ("Can I use a letter twice?", "Yes, as often as you like. That's the main difference from Scrabble."),
          ("Why is there never an S?", "It would be too easy: almost every noun and verb could be found twice, with and without the S."),
          ("Can there be more than one pangram?", "Yes. Plenty of puzzles have two or three."),
        ],
        "source": "ENABLE tournament list (%%TOURN_COUNT%% words). Not connected to any newspaper's puzzle.",
        "guide": "spelling-bee-tips",
      },
      "random": {
        "intro": "Choose how many words you want, how long they should be and, if you like, the first letter. The generator picks them at random from our %%LEX_COUNT%%-word list. Use it for drawing games, writing prompts, spelling practice or naming things.",
        "tip": "For a writing warm-up, draw three words and give yourself five minutes to write a paragraph that uses all of them. The stranger the mix, the better it works.",
        "sections": [
          ("How to use it", ol(
            "Set the number of words and the shortest and longest length.",
            "Add a starting letter, or pick one of the ready-made filters.",
            "Press Generate Words. Click one word to copy it, or use Copy All Words.")),
          ("Ideas for games and lessons", ul(
            "<strong>Drawing or acting games:</strong> deal each player three words and let them choose one. The full dictionary includes rare words, so a choice keeps the game moving.",
            "<strong>Story chain:</strong> draw one word per player. Each person adds a sentence that uses theirs.",
            "<strong>Spelling practice:</strong> set the length to match the learner, such as 4 to 5 letters, and read the words aloud.",
            "<strong>Bluffing game:</strong> draw long words until you find one nobody knows. Everyone writes a fake meaning, and the group votes for the real one.")),
        ],
        "table_title": "Settings to try",
        "table_headers": ["Use", "Words", "Length", "Why"],
        "table_rows": [
          ["Drawing and acting games", "10", "4 to 7", "Short words are more often things you can draw"],
          ["Story prompts", "3", "5 to 10", "Three unrelated words are enough to spark an idea"],
          ["Five-letter puzzle practice", "5", "5 to 5", "Gets you used to spotting letter patterns"],
          ["Learning high-scoring words", "8", "High Scrabble Score filter", "Brings up words with J, Q, X, Z and K"],
        ],
        "faqs": [
          ("Is it safe for a classroom?", "Look at the words before you show them. We removed slurs and the strongest swear words, but some mild swear words and adult terms are still in the dictionary."),
          ("Is every word equally likely?", "Yes. Every word that fits your settings has the same chance, and a draw never repeats a word."),
          ("Can I use the words as a password?", "Not for anything important. Your browser's ordinary random numbers aren't meant for security, so use a password manager for that."),
          ("Why do I get words I've never seen?", "Most words in a full dictionary are rare. Shorter lengths bring up more familiar ones."),
        ],
        "source": "Random draw without repeats from our full %%LEX_COUNT%%-word list.",
        "guide": None,
      },
      "wordleplay": {
        "intro": f"Find the hidden five-letter word in six guesses. Everyone gets the same word each day, taken from a list of {f.n5} everyday words, so you'll never lose to something obscure. When you've finished, practice mode gives you as many extra rounds as you like.",
        "tip": "Green means the right letter in the right place. Yellow means the letter is in the word but somewhere else. Grey means it isn't in the word, or you've used more copies of it than the word has.",
        "sections": [
          ("How to play", ol(
            "Type any five-letter word and press Enter. It has to be a real word.",
            "Use the colors to choose your next guess.",
            "Solve it in six or fewer to keep your streak going.",
            "Press Share Grid to copy your colors without giving away the word.")),
          ("Good pairs for your first two guesses", p(
            f"Two opening words that share no letters test ten letters at once. We measured how many of our {f.n5} answer words are still possible after each pair.") + table(
            ["First guess", "Second guess", "Words left on average"],
            [[a.upper(), b.upper(), f"{f.left_after(a, b):.1f}"] for a, b in sorted((("slate", "corny"), ("crane", "moist"), ("trace", "lions"), ("raise", "clout"), ("stare", "could")), key=lambda x: f.left_after(*x))]) + p(
            "All of them leave only two or three words on average, so pick the pair you find easiest to remember. If your first guess already gives you two or three colored letters, skip the second word and use what you know.")),
        ],
        "faqs": [
          ("When does the word change?", "Once a day, at midnight UTC. That's 5 a.m. in Pakistan and 7 p.m. in New York during winter."),
          ("Is my game saved?", "Yes, on your device. If you close the page, today's guesses will still be there when you come back."),
          ("Do practice rounds affect my streak?", "No. Only the daily word counts."),
          ("Is this the official Wordle?", "No. It's our own game with our own list of words, so the answers are different."),
        ],
        "source": f"{f.n5} everyday answer words. Any of our %%FIVE_COUNT%% five-letter words is accepted as a guess.",
        "guide": "wordle-strategy-guide",
      },
      "crossword": {
        "intro": f"A mini crossword is a small puzzle you can finish in a few minutes. Ours have ten clues on a 5×5 grid, and every letter belongs to two words, so a clue you can't answer gets filled in by the ones you can. There are {crosswords} puzzles, with a different one first each day.",
        "tip": "Read all the clues once and fill in only the ones you're sure of. In a grid this small, three sure answers give you at least one letter in most of the others.",
        "sections": [
          ("How to play", ol(
            "Tap a square and type. The cursor moves along the word for you.",
            "Tap the same square again to switch between across and down.",
            "Use Check to see which letters are right, or Reveal to show the answers.",
            "Press Next Puzzle for another one.")),
          ("How we make them", p(
            "We stick to words most people know and leave out names and obscure abbreviations. Each grid looks the same if you turn it upside down, which is the tradition for crosswords. Before a puzzle is added, a script checks that every answer, across and down, is on our word list.")),
        ],
        "table_title": "What the clue is telling you",
        "table_headers": ["In the clue", "What it means", "Example"],
        "table_rows": [
          ["Past tense", "The answer is in the past tense too", "Went very fast → SPED"],
          ["Plural", "The answer is plural too", "Birds that lay eggs → HENS"],
          ["A gap", "Fill in a well-known phrase", "___ Grey tea → EARL"],
          ["For short", "The answer is a shortened word", "Large African river animal, for short → HIPPO"],
          ["Two meanings", "One answer fits both halves", "Finished; above → OVER"],
        ],
        "faqs": [
          ("Is there a new puzzle every day?", f"A different puzzle comes first each day. The set has {crosswords} puzzles, so they come round again after {crosswords} days. You can play any of them at any time with Next Puzzle."),
          ("Does it work on a phone?", "Yes. Tapping a square opens your keyboard."),
          ("Are the spellings American?", "Yes, as in COLOR. Clues and answers both use American spelling."),
          ("Found a clue that's wrong?", "Please tell us. Our address is on the contact page, and we fix mistakes."),
        ],
        "source": f"{crosswords} original 5×5 puzzles written for WordKit.",
        "guide": "mini-crossword-tips",
      },
      "wordsearch": {
        "intro": "Pick a theme and find ten hidden words in a 12×12 grid of letters. They can run across, down or diagonally, forward or backward. Each theme has 30 words and every grid uses ten of them, placed at random, so you get a different puzzle each time.",
        "tip": "Look for a word's rarest letter, not its first. In KOALA, search for the K. In BRAZIL, search for the Z. There'll be only a few of them in the grid.",
        "sections": [
          ("How to play", ol(
            "Choose animals, countries, sports, fruits or colors.",
            "Drag from the first letter to the last. On a phone you can also tap the two ends.",
            "Found words are crossed off the list. Press New Grid to start again.")),
          ("Ways to search faster", ul(
            "<strong>Read line by line.</strong> Go along each row looking for one letter, instead of letting your eyes wander.",
            "<strong>Then check all eight directions.</strong> Once you've found the first letter, look around it for the second.",
            "<strong>Look for doubles.</strong> The PP in APPLE or the RR in CHERRY stands out.",
            "<strong>Leave short words until last.</strong> Long words are easier to see, and finding them leaves less to search.")),
          ("Where word searches come from", p(
            "The first one is usually credited to Norman E. Gibat, who printed it in his free newspaper in Norman, Oklahoma, in 1968. Local teachers asked for copies to use in class, and the idea spread from there. They're still popular in schools, because looking closely at a word helps you remember how it's spelled.")),
        ],
        "faqs": [
          ("Can words overlap?", "Yes. Two words can cross and share a letter."),
          ("Do words run backward?", "Yes, in all eight directions."),
          ("Can I print it?", "You can use your browser's print option, though the page is designed for playing on screen."),
          ("Is there a time limit?", "No. Take as long as you like."),
        ],
        "source": "Grids are made on your device each time, from 150 theme words.",
        "guide": None,
      },
      "hangman": {
        "intro": "Guess the hidden word one letter at a time. You can make five mistakes and still win; the sixth ends the game. Choose from five topics with 25 words each: animals, countries, technology, food and sports.",
        "tip": "Begin with vowels. Once you can see where A, E, I and O fall, you can often guess the rest from the shape of the word.",
        "sections": [
          ("How to play", ol(
            "Pick a topic and press New Word.",
            "Click a letter, or type it on your keyboard.",
            "Fill in the whole word before the drawing is finished.")),
          ("Which letters to guess first", p("The best order depends on how long the word is. We counted how many words on our full list contain each letter:") + table(
            ["Word length", "Letters found in the most words"],
            [[name, ", ".join(f"{x} ({n}%)" for x, n in row[:7])] for name, row in bands.items()]) + p(
            "S scores well because the list includes plurals. Our game doesn't use plurals for most topics, so guess R, N and T before S here.")),
          ("Choosing a hard word for someone else", p(
            "Short words are harder than long ones. A long word almost always contains some common letters, and each one you find gives away more of the pattern. A three-letter word such as GYM or FEZ can use up all your guesses before you find a single letter. Words with no A, E, I, O or U work well too; we have a <a href=\"/words-without-vowels\">list of them</a>.")),
        ],
        "faqs": [
          ("How many wrong guesses do I get?", "Six. The game ends on the sixth one."),
          ("Can I use my keyboard?", "Yes. Just press the letters."),
          ("Are my wins saved?", "Yes, on this device only."),
          ("Does a repeated letter count once?", "Yes. One correct guess fills in every copy of that letter."),
        ],
        "source": "125 words across five topics. Letter counts use our full %%LEX_COUNT%%-word list.",
        "guide": None,
      },
      "wordladder": {
        "intro": "A word ladder turns one word into another by changing one letter at a time, and every step has to be a real word. Enter two words of the same length and the solver finds the shortest way between them. You can also try to build your own route.",
        "tip": f"COLD becomes WARM in four steps: {f.ladder('cold cord card ward warm')}. All four letters are different, so four steps is the fewest possible.",
        "sections": [
          ("How to use it", ol(
            "Type a start word and a target word of the same length.",
            "Press Find Shortest Path to see one of the shortest solutions.",
            "To build your own route, add one word at a time in the box below the solution.")),
          ("How to solve one yourself", ul(
            "<strong>Count the different letters.</strong> That's the fewest steps it can take.",
            "<strong>Work from both ends.</strong> List words one step from the start and one step from the target, and look for a meeting point.",
            "<strong>Move the vowel early.</strong> Words such as CARE or BATS have many neighbors. A word with an unusual vowel has few.",
            "<strong>Accept a detour.</strong> Sometimes you have to change a letter that was already right, then change it back.")),
          ("Some words can't be reached", p(
            f"Not every pair has a solution. On our list, {lonely4} of the {all4:,} four-letter words have no neighbor at all: change any letter and you don't get a word. With five letters it's {lonely5} of {all5:,}. That's why three- and four-letter ladders are the most fun to play.")),
          ("Lewis Carroll's invention", p(
            "Lewis Carroll, who wrote <em>Alice's Adventures in Wonderland</em>, came up with the game at Christmas in 1877 and called it Doublets. The magazine <em>Vanity Fair</em> began printing the puzzles in 1879. One of his first challenges was to turn HEAD into TAIL.")),
        ],
        "table_title": "Classic ladders",
        "table_headers": ["From and to", "Steps", "One solution"],
        "table_rows": [[c.split()[0].upper() + " → " + c.split()[-1].upper(), str(len(c.split()) - 1), f.ladder(c)] for c in
                       ("cat cot cog dog", "lead load goad gold", "love lave late hate", "door boor book look lock", "head heal teal tell tall tail", "poor boor book rook rock rick rich", "flour floor flood blood brood broad bread")],
        "faqs": [
          ("Can I add, remove or swap letters?", "No. You change one letter per step, and the others stay where they are."),
          ("Is the answer always the shortest?", "Yes, using the words on our list. A different dictionary could have a shorter route."),
          ("Why does it use words I don't know?", "The solver counts every word equally, including rare ones. Often there's a slightly longer route with familiar words, like the HEAD to TAIL solution above."),
          ("Do both words need the same length?", "Yes. The length never changes."),
        ],
        "source": "Searches every word of the same length on our full list, one step at a time, until it reaches the target.",
        "guide": None,
      },
    }


def guides(f, twos):
    """The guide pages: slug, title, h1, desc (also the card text), html, related tools."""
    satine = f.stem("satine")
    best_letters = sorted(satine, key=lambda c: -satine[c])[:6]
    s7 = round(100 * sum("s" in w for w in f.sevens) / len(f.sevens))
    ends7 = {e: round(100 * sum(w.endswith(e) for w in f.sevens) / len(f.sevens)) for e in ("ed", "er", "ing", "s")}
    fronts = {w: "".join(c.upper() for c in "abcdefghijklmnopqrstuvwxyz" if c + w.lower() in f.threes) for w in twos}
    backs = {w: "".join(c.upper() for c in "abcdefghijklmnopqrstuvwxyz" if w.lower() + c in f.threes) for w in twos}
    show = lambda s: " ".join(s) or "none"
    letters5 = f.letter_share(f.common)
    place = lambda i: ", ".join(f"{c.upper()} ({round(100 * n / f.n5)}%)" for c, n in Counter(w[i] for w in f.common).most_common(4))
    ight = [w for w in f.common if w.endswith("ight")]
    groups = Counter(tiles("shelf", w) for w in ight)
    check(len(ight) == 8 and len(groups) == 5 and max(groups.values()) == 4, "SHELF splits the IGHT words into five groups")
    no_s = [w for w in f.tournament if len(w) >= 4 and "s" not in w and len(set(w)) <= 7]
    pan = [w for w in no_s if len(set(w)) == 7]
    pct = lambda pool, test: f"{100 * sum(map(test, pool)) / len(pool):.0f}%"
    for fodder, word in (("listen", "silent"), ("cator", "actor"), ("dirtyroom", "dormitory"), ("stale", "least"), ("thing", "night"), ("earth", "heart")):
        check(sorted(fodder) == sorted(word) and word in f.all, f"{fodder} is an anagram of {word}")
    opener = lambda w: f"{f.left_after(w):.0f}"

    check({"retains"} <= f.legal and sum(any(x in w for x in "aeo") for w in f.common) / f.n5 > .86, "RETAINS; share of words with A, E or O")

    return [
      {
        "slug": "how-to-get-better-at-scrabble", "h1": "How to Get Better at Scrabble",
        "title": "How to Get Better at Scrabble: 7 Habits | WordKit",
        "desc": "Seven habits that raise your Scrabble score, in the order worth learning them, with the hooks and letter sets that come up most.",
        "tools": ["scrabble", "unscramble"], "lists": ["2-letter-scrabble-words", "3-letter-scrabble-words", "7-letter-bingo-words"],
        "html": p(
          "You don't need a huge vocabulary to win at Scrabble. Most points at a kitchen table are lost in three ways: leaving tiles on your rack that don't work together, missing short words that fit beside long ones, and spending an S or a blank too cheaply. Here's what to work on, starting with what pays off soonest.")
        + "<h2>1. Learn the two-letter words</h2>" + p(
          "There are 107 of them in North American play, and they matter more than any long word. They let you lay a whole word alongside another, so you score in both directions. Learn the odd ones first, because you already know words like AT and SO: AA, AE, AI, OE, QI, XI, XU and ZA get rid of tiles that otherwise sit on your rack.",
          "Our <a href=\"/2-letter-scrabble-words\">two-letter word list</a> gives a short meaning for each, which makes them easier to remember.")
        + "<h2>2. Learn what goes in front and behind</h2>" + p(
          "Adding one letter to a word on the board is called a hook. It lets you play a new word across the end of an old one and score both. These two-letter words take the most letters:") + table(
          ["Word", "Letters that fit in front", "Letters that fit behind"],
          [[w, show(fronts[w]), show(backs[w])] for w in sorted(twos, key=lambda w: -len(fronts[w]) - len(backs[w]))[:8]])
        + "<h2>3. Look after the tiles you keep</h2>" + p(
          "Every turn has two parts: the word you play and the tiles you leave yourself. A 20-point play that leaves you with E, R and S is usually better than a 24-point play that leaves U, U and V.") + ul(
          "Aim for a balance, with about as many vowels as consonants.",
          "Avoid keeping two of the same letter, unless it's E.",
          "If you're stuck with vowels, our <a href=\"/vowel-heavy-words\">vowel-heavy words</a> clear three or four at once.")
        + "<h2>4. Watch for seven-letter words</h2>" + p(
          f"Using all seven tiles earns 50 extra points, which is often more than the word itself. Set common endings aside and see what the rest makes. On our list, {ends7['s']}% of seven-letter words end in S, {ends7['ed']}% in ED, {ends7['ing']}% in ING and {ends7['er']}% in ER.",
          f"If you hold S, A, T, I, N and E, you're one good tile away: {len(satine)} of the 26 letters complete a word. The best ones to draw are:") + table(
          ["Draw", "Words you can make"], [[c, ", ".join(f.anagrams("satine" + c.lower()))] for c in best_letters])
        + "<h2>5. Put a price on S and the blanks</h2>" + p(
          f"There are only four S tiles and two blanks. About {s7}% of seven-letter words contain an S, so each one you waste makes a bonus less likely. A common rule of thumb is to use an S only if it earns you 8 to 10 points more than your best play without it, and a blank only for 25 to 30 more.")
        + "<h2>6. Place the big tiles on bonus squares</h2>" + p(
          "J, Q, X and Z are worth most in short words on the right square. Put the Q of QI on a triple-letter square where it counts both across and down, and two tiles score 62 points. If you're holding the Q with no U, look at our <a href=\"/q-without-u-words\">Q without U words</a> before you swap it.")
        + "<h2>7. Look back at one turn per game</h2>" + p(
          "After a game, take one rack that annoyed you and put it into the <a href=\"/scrabble-tool\">Scrabble word finder</a>. Don't try to learn the whole list. Pick one word you wish you'd seen and play it next time. A word you needed is much easier to remember than one from a list.")
        + "<h2>A simple plan for your first month</h2>" + table(
          ["Week", "Learn", "While you play"],
          [["1", "The 107 two-letter words", "Try one play beside another word in every game"],
           ["2", "Three-letter words with J, Q, X and Z", "Never hold a big tile for more than two turns"],
           ["3", "SATINE and the words it makes", "Look at what you're leaving before you play"],
           ["4", "Words to escape too many vowels", "Keep an S until it earns its price"]]),
      },
      {
        "slug": "wordle-strategy-guide", "h1": "Wordle Strategy: What the Numbers Say",
        "title": "Wordle Strategy: Best First Words, Tested | WordKit",
        "desc": f"We tested popular first words on {f.n5} everyday words. See which ones work, which letters go where, and how to escape the _IGHT trap.",
        "tools": ["wordle", "wordleplay"], "lists": ["5-letter-wordle-words"],
        "html": p(
          f"Everyone has a favorite first word. To find out how much it matters, we tested some popular ones on the {f.n5} everyday five-letter words that our own daily game uses. This isn't the official answer list, so treat the figures as a comparison between words, not a prediction.")
        + "<h2>First words compared</h2>" + p("For each word, we worked out how many answers are still possible, on average, once you've seen the colors.") + table(
          ["First word", "Answers left on average", "Vowels tested"],
          [[w.upper(), opener(w), " ".join(sorted({c.upper() for c in w if c in VOWELS}))] for w in sorted(("raise", "crate", "trace", "arise", "crane", "stare", "slate", "least", "adieu", "audio"), key=f.left_after)]) + p(
          f"AUDIO leaves about {f.left_after('audio') / f.left_after('raise'):.0f} times as many words as RAISE. Vowels feel useful, but nearly nine in ten words have an A, E or O, so finding one rules out little. Where the R, T, L or S goes tells you more.")
        + "<h2>Which letters go where</h2>" + p("Position matters as much as the letter. These are the most common letters in each place:") + table(
          ["Position", "Most common letters"], [[n, place(i)] for i, n in enumerate(("First", "Second", "Third", "Fourth", "Fifth"))]) + p(
          f"If your first guess gives you a yellow E, try it last. If you have a yellow S, try it first: only {sum(w[-1] == 's' for w in f.common)} of these {f.n5} words end in S, because simple plurals are left out.")
        + "<h2>Use your second guess to learn, not to win</h2>" + p(
          "After one guess you almost never know enough to solve it. Unless you already have three letters, choose a second word with five new ones. CRANE then MOIST, or SLATE then CORNY, covers ten common letters. On our list, pairs like these leave two or three words on average.")
        + "<h2>Escape the one-letter trap</h2>" + p(
          f"Say you know the word ends in IGHT. Our list has {len(ight)} of those: {', '.join(w.upper() for w in ight)}. Guess them one at a time and you could lose with four green tiles every turn.",
          "Play a word that tests several first letters together, even though it can't be the answer. SHELF is a good one:") + ul(
          "S green: it's SIGHT.", "L yellow: it's LIGHT.", "F yellow: it's FIGHT.", "E yellow: it's EIGHT.", "Only the H yellow: it's MIGHT, NIGHT, RIGHT or TIGHT, and one more guess such as MINER narrows those down.") + p(
          "This doesn't work in hard mode, where every guess must use the clues you have. There, avoid the trap by testing common first letters before you settle on an ending.")
        + "<h2>Remember double letters</h2>" + p(
          f"About {pct(f.common, lambda w: len(set(w)) < 5)} of everyday words repeat a letter, such as SPEED, HAPPY or LEVEL. If nothing seems to fit, try using a letter you already know twice.")
        + "<h2>When you're stuck</h2>" + p(
          "Enter your guesses in the <a href=\"/wordle-tool\">Wordle helper</a> and look only at how many words are left. If it's more than about five, play a word that tests new letters. If it's two or three, choose the most familiar one. For practice, our <a href=\"/wordleplay-tool\">daily word game</a> has unlimited extra rounds."),
      },
      {
        "slug": "spelling-bee-tips", "h1": "Spelling Bee Tips: How to Find More Words",
        "title": "Spelling Bee Tips: Find Pangrams and More Words | WordKit",
        "desc": "How to find more words in a seven-letter honeycomb puzzle: the endings behind most pangrams, words that use a letter twice, and a method to follow.",
        "tools": ["spellingbee", "unscramble"], "lists": ["vowel-heavy-words"],
        "html": p(
          "In a honeycomb puzzle you get seven letters, one of them compulsory, and look for as many words as you can. Most people find the first twenty quickly and then stare at the same letters. The way out is to have a method, so you aren't waiting for words to jump out.")
        + "<h2>Find the ending first</h2>" + p(
          f"A pangram uses all seven letters. We looked at the {len(pan):,} pangrams on our tournament list that could appear in a puzzle with no S, and checked how they begin and end:") + table(
          ["Ending", "Share of pangrams", "Beginning", "Share of pangrams"],
          [[f"-{e.upper()}", pct(pan, lambda w: w.endswith(e)), f"{b.upper()}-", pct(pan, lambda w: w.startswith(b))] for e, b in (("ed", "re"), ("ing", "un"), ("er", "in"), ("ly", "de"), ("al", "non"), ("tion", "out"))]) + p(
          "So if you can see I, N and G, or E and D, set them aside. You only need four or five more letters, and that's a much easier puzzle.")
        + "<h2>Follow the same steps each time</h2>" + ol(
          "<strong>Check for endings:</strong> ING, ED, ER, LY, AL, TION and ABLE.",
          "<strong>Check for beginnings:</strong> RE, UN, IN, DE, NON and OUT.",
          "<strong>Go through the letters as first letters.</strong> Give each one a minute, including the vowels.",
          "<strong>Build on every word you've found.</strong> If TRAIN works, try TRAINER, RETRAIN and TRAINED.",
          "<strong>Shuffle the letters</strong> and start again. A new order shows you new pairs.")
        + "<h2>Use letters twice</h2>" + p(
          f"This is what people forget, especially if they also play Scrabble. Of the words that fit a puzzle without an S, {pct(no_s, lambda w: len(set(w)) < len(w))} use at least one letter more than once. Look for double letters such as LL, EE and TT, and for words that repeat a sound: COCOA, MAMMAL, NINETEEN.")
        + "<h2>Which words count most</h2>" + p(
          "Four-letter words are worth 1 point each. A five-letter word is worth 5, so one longer word beats four short ones. A seven-letter pangram is worth 14. If you want a higher rank, stop collecting four-letter words and stretch the ones you have.")
        + "<h2>Learn the puzzle's favorites</h2>" + p(
          "With only seven letters, some words come back again and again. Short words full of vowels are typical: ALOE, IDEA, OLIO, and others from our <a href=\"/vowel-heavy-words\">vowel-heavy list</a>. Keep a note of any answer you missed. You'll probably need it again.")
        + "<h2>Taking a hint without spoiling it</h2>" + p(
          "In our <a href=\"/spellingbee-tool\">Spelling Bee solver</a>, look at the number of words of each length before you read the words. Knowing there are two eight-letter words left is often enough to find them. Our list accepts more rare words than a newspaper does, so don't worry if you can't find them all."),
      },
      {
        "slug": "how-to-solve-cryptic-anagrams", "h1": "How to Solve Anagram Clues in Cryptic Crosswords",
        "title": "Cryptic Crossword Anagrams: How to Spot and Solve Them | WordKit",
        "desc": "A beginner's guide to anagram clues in cryptic crosswords: how to spot them, where the letters hide, and six clues solved step by step.",
        "tools": ["anagram", "crossword"], "lists": [],
        "html": p(
          "Cryptic crosswords look impossible until someone shows you how the clues are built. Anagrams are the best place to start. They're common, and all the letters you need are printed in front of you.")
        + "<h2>Every clue has two halves</h2>" + p(
          "A cryptic clue gives you the answer twice. One half is a plain <strong>definition</strong>, and it's always at the start or the end. The other half is <strong>wordplay</strong>, a recipe for building the answer. The sentence they make together is there to mislead you, so ignore what it seems to say.",
          "In an anagram clue, the wordplay has two parts: the letters to rearrange, and a word telling you to rearrange them. That word is called the indicator.")
        + "<h2>Six clues, step by step</h2>" + p("We wrote these for practice. The number in brackets is the length of the answer.") + table(
          ["Clue", "Rearrange", "Told by", "Definition", "Answer"],
          [["Confused, listen without a sound (6)", "LISTEN", "confused", "without a sound", "SILENT"],
           ["Wild cat or film performer (5)", "CAT OR", "wild", "film performer", "ACTOR"],
           ["Messy dirty room where students sleep (9)", "DIRTY ROOM", "messy", "where students sleep", "DORMITORY"],
           ["Stale mixture is the smallest amount (5)", "STALE", "mixture", "the smallest amount", "LEAST"],
           ["Thing spun after dark (5)", "THING", "spun", "after dark", "NIGHT"],
           ["Earth moved, center found (5)", "EARTH", "moved", "center", "HEART"]]) + p(
          "Notice how the second one hides its letters over two words, CAT and OR. The spaces and punctuation in a clue mean nothing.")
        + "<h2>Words that signal an anagram</h2>" + p("Anything that suggests change, disorder or damage can be an indicator. You'll soon recognize them.") + table(
          ["Idea", "Words to look for"],
          [["Broken or damaged", "broken, smashed, crushed, ruined, in pieces"],
           ["Moving about", "dancing, shaken, stirred, spinning, moved"],
           ["Confused or odd", "confused, strange, odd, mad, wild, drunk"],
           ["Repaired or arranged", "fixed, sorted, arranged, designed, reformed"],
           ["Cooked or mixed", "cooked, scrambled, stewed, mixture, cocktail"]])
        + "<h2>How to solve one</h2>" + ol(
          "Find a word that could be an indicator.",
          "Look at the words beside it and count letters. If they add up to the number in brackets, you've probably found an anagram.",
          "Whatever is left at the other end of the clue is the definition.",
          "Write the letters in a circle, and cross off any you already have in the grid.",
          "Try common endings such as ING, ED, ER and TION, and think about the definition while you do it.")
        + "<h2>Things that catch people out</h2>" + ul(
          "<strong>The indicator can come before or after the letters.</strong>",
          "<strong>Short linking words</strong> such as “is”, “for” or “from” may belong to neither half.",
          "<strong>Not every odd word is an indicator.</strong> If the letter count doesn't fit, look for another kind of clue, such as a word hidden inside the others.")
        + p("If you have the letters but can't see the word, put them into the <a href=\"/anagram-tool\">anagram finder</a>. Then go back and work out why the clue gives that answer. That's the part that makes you better."),
      },
      {
        "slug": "mini-crossword-tips", "h1": "How to Solve Mini Crosswords Faster",
        "title": "Mini Crossword Tips: How to Solve Them Faster | WordKit",
        "desc": "Practical tips for 5×5 mini crosswords: which clues to answer first, how clues give away tense and number, and how to get faster.",
        "tools": ["crossword", "anagram"], "lists": [],
        "html": p(
          "A mini crossword has about ten clues and takes most people a few minutes. It's a different skill from a full-size crossword. The vocabulary is easy, so speed comes from moving around the grid well and reading clues exactly.")
        + "<h2>Take the sure things first</h2>" + p(
          "Go through every across clue once and answer only the ones you know at once. Don't stop to think. Then read the down clues with those letters in place. In a 5×5 grid every square belongs to two words, so each answer gives you a letter in four or five others.",
          "Clues with a gap are usually the quickest. “___ upon a time” can only be ONCE.")
        + "<h2>Let the grammar help you</h2>" + p("A fair clue always matches its answer. You can use that before you know the word.") + table(
          ["If the clue is", "The answer", "For example"],
          [["In the past tense", "Is in the past tense, so it may end in ED", "Finished sleeping → AWOKE"],
           ["Plural", "Is plural, so it may end in S", "Birds that lay eggs → HENS"],
           ["A comparison", "Often ends in ER or EST", "Less good than before → WORSE"],
           ["An -ing word", "Often ends in ING too, or is a noun for the action", "Running event → RACE"],
           ["Marked “for short”", "Is a shortened word", "Fellow, informally → CHAP"]])
        + "<h2>Read clues with two meanings twice</h2>" + p(
          "Short words tend to have several meanings, and clue writers enjoy that. BOLT is lightning, a fastening and what a frightened horse does. If your first idea doesn't fit the crossing letters, the clue probably means something else. Ask what other kind of word it could be: a thing, an action or a description.")
        + "<h2>Use the crossing letters</h2>" + ul(
          "<strong>Look at the hardest square.</strong> A V, K or W narrows the word down far more than an E.",
          "<strong>Think in patterns.</strong> With _ O _ E N, run through the words that fit: WOVEN, TOKEN, WOKEN.",
          "<strong>Be ready to rub out.</strong> If two crossing words both look impossible, the letter they share is wrong.")
        + "<h2>How to get faster</h2>" + ol(
          "Learn to move with the keyboard or a double tap, so your hands don't slow you down.",
          "Read the next clue while you're still typing the last answer.",
          "Solve without the Check button. Finding your own mistake teaches you more.",
          "Play at about the same time every day. A few minutes daily helps more than an hour once a week.")
        + "<h2>A little history</h2>" + p(
          "The first crossword was made by Arthur Wynne, a journalist from Liverpool. It appeared in the <em>New York World</em> on 21 December 1913, was shaped like a diamond and was called a “Word-Cross”. Small daily puzzles became popular much later, when people began to solve them on their phones.")
        + p("Ready to try it? Our <a href=\"/crossword-tool\">mini crossword</a> has a different puzzle first each day."),
      },
      {
        "slug": "how-to-find-better-rhymes", "h1": "How to Find Better Rhymes for Songs and Poems",
        "title": "How to Find Better Rhymes for Songs and Poems | WordKit",
        "desc": "Why perfect rhymes can sound flat, how near rhymes work, which consonants belong together, and a way to write lines that don't feel forced.",
        "tools": ["rhyme", "random"], "lists": [],
        "html": p(
          "A forced rhyme is easy to hear. The writer needed something to go with “heart”, so “apart” turned up, and the line was bent to make room for it. Better rhyming mostly means giving yourself more choices before you commit to a line.")
        + "<h2>What makes a rhyme perfect</h2>" + p(
          "Two words rhyme perfectly when they share the last stressed vowel and every sound after it, and the sound before it is different. LIGHT and NIGHT do. So do MOTION and OCEAN, because both are stressed on the “oh” and match from there to the end.",
          "NATION and OCEAN end in the same syllable, but the stressed vowels differ, so your ear hears only an echo. Spelling is no guide at all: LOVE and MOVE look alike and don't rhyme, while KITE and HEIGHT look nothing alike and do.")
        + "<h2>Why near rhymes are worth using</h2>" + p(
          "Some important words have very few perfect rhymes. LOVE has GLOVE, SHOVE, ABOVE and DOVE, and every listener has heard them all. A near rhyme keeps the vowel and swaps the consonant for a similar one, so you can use ENOUGH, RUN or BLOOD as well.",
          "It works best when the consonants are made in the same way. These belong together:") + table(
          ["Group", "Consonants", "Near rhymes"],
          [["Stopped sounds", "P, T, K and B, D, G", "back / cat, heart / dark, road / hope"],
           ["Humming sounds", "M, N, NG", "time / line, home / stone"],
           ["Breathy sounds", "F, S, SH, TH and V, Z", "love / buzz, breath / mess"]])
        + "<h2>Match the rhyme to the feeling</h2>" + ul(
          "<strong>Perfect rhyme</strong> sounds finished. Use it for a punchline, a chorus or the last line of a verse.",
          "<strong>Near rhyme</strong> sounds natural, like speech. It suits verses and quiet songs.",
          "<strong>Slant rhyme</strong>, such as HOLD and WILD, sounds unsettled. It's good for doubt or tension.",
          "<strong>No rhyme at all</strong>, where the listener expects one, is the strongest effect. Save it.")
        + "<h2>Write the second line first</h2>" + p("Here's a method that avoids most forced rhymes:") + ol(
          "Write in plain words what the two lines need to say.",
          "Choose the more important line and find its strongest last word.",
          "Look that word up and note eight or ten rhymes, including near ones.",
          "Cross out any that only fit if you change your meaning.",
          "Write the less important line to lead up to the word you've chosen, so the strong line comes second.")
        + "<h2>Hide rhymes inside the line</h2>" + p(
          "Rhymes don't have to come at the end. Putting one in the middle of a line makes it move faster: “I took the <em>late</em> train, had to <em>wait</em> in the rain.” Rappers do this with strings of near rhymes across several words, matching the vowels and letting the consonants go.")
        + "<h2>Words that never rhyme</h2>" + p(
          "ORANGE, SILVER, PURPLE and MONTH have no common perfect rhyme. You have three ways out. Use a near rhyme, split the sound over two words (“orange” and “door hinge”), or move the word to the middle of the line, where it doesn't need one. The last is usually best.")
        + p("To build your own list, try the <a href=\"/rhyme-tool\">rhyme finder</a>. It keeps perfect, near and slant rhymes apart, so you can choose the effect you want."),
      },
    ]


TWO_LETTER = dict(x.split(":") for x in """AA:rough volcanic rock|AB:a stomach muscle|AD:an advertisement|AE:one (Scots)|AG:farming, for short|AH:a sound of delight or relief|AI:a three-toed sloth|AL:an East Indian tree|AM:form of “to be”|AN:a word used before a vowel sound|AR:the letter R|AS:to the same degree|AT:in a place|AW:a sound of sympathy or protest|AX:a chopping tool|AY:a vote for yes
BA:the soul, in ancient Egyptian belief|BE:to exist|BI:bisexual, for short|BO:a friend|BY:next to|DA:dad|DE:of or from, in names|DO:to carry out; a note of the scale|ED:education, for short|EF:the letter F|EH:used to ask “what?”|EL:an elevated railway|EM:a unit of width in printing|EN:half an em|ER:a sound of hesitation|ES:the letter S|ET:ate (dialect)|EW:a sound of disgust|EX:a former partner
FA:a note of the scale|FE:a Hebrew letter|GI:a martial arts uniform|GO:to leave; a board game|HA:a sound of surprise|HE:that man or boy|HI:hello|HM:a sound of thinking|HO:a shout to get attention|ID:part of the mind, in psychology|IF:on condition that|IN:inside|IS:form of “to be”|IT:that thing|JO:a sweetheart (Scots)|KA:the spirit, in ancient Egyptian belief|KI:life energy; another spelling of qi
LA:a note of the scale|LI:a Chinese unit of distance|LO:look!|MA:mother|ME:the person speaking|MI:a note of the scale|MM:a sound of enjoyment|MO:a moment|MU:a Greek letter|MY:belonging to me|NA:no|NE:born with the name of|NO:the opposite of yes|NU:a Greek letter|OD:a force once thought to run through nature|OE:a whirlwind near the Faeroe Islands|OF:belonging to|OH:a sound of surprise|OI:a shout to get attention|OK:approval|OM:a sound repeated in meditation|ON:on top of|OP:a style of abstract art|OR:a word for a choice|OS:a bone|OW:a cry of pain|OX:a working animal|OY:a sound of dismay
PA:father|PE:a Hebrew letter|PI:a Greek letter; about 3.14|PO:a chamber pot|QI:life energy, in Chinese thought|RE:a note of the scale|SH:be quiet|SI:a note of the scale|SO:therefore; a note of the scale|TA:thanks|TE:a note of the scale|TI:a note of the scale|TO:toward|UH:a sound of hesitation|UM:a sound of hesitation|UN:one (dialect)|UP:to a higher place|US:you and me|UT:an old name for the note do|WE:you and I|WO:another spelling of woe|XI:a Greek letter|XU:a Vietnamese coin|YA:you, informally|YE:you, in old English|YO:a greeting|ZA:pizza, for short""".replace("\n", "|").split("|"))

Q_WORDS = {
  "QI": "Life energy, in Chinese thought", "QAT": "A shrub whose leaves are chewed", "QAID": "A leader in North Africa", "QOPH": "A Hebrew letter",
  "FAQIR": "A Muslim or Hindu holy man who lives on gifts", "QANAT": "An underground channel that carries water", "TRANQ": "A drug that calms",
  "QINDAR": "A small unit of Albanian money", "QINTAR": "Another spelling of qindar", "QINDARKA": "A plural of qindar", "QWERTY": "The usual keyboard layout",
  "SHEQEL": "Money used in Israel; also spelled shekel", "SHEQALIM": "The plural of sheqel",
  "SUQ": "A Middle Eastern market; also spelled souk", "UMIAQ": "A large open Inuit boat", "BUQSHA": "Money once used in Yemen", "QIVIUT": "The soft underwool of a musk ox",
}
Q_NEWER = {"QIS": "The plural of qi", "QADI": "An Islamic judge", "QADIS": "The plural of qadi", "NIQAB": "A veil that leaves the eyes uncovered",
           "QIGONG": "Chinese breathing and movement exercises", "TALAQ": "A form of divorce in Islamic law", "WAQF": "A gift to charity under Islamic law",
           "FIQH": "The study of Islamic law", "CINQ": "The number five, on dice or cards", "COQ": "Feathers used to trim a hat"}

BIG_WORDS = {
  "ZAX": "A tool for cutting roof slates", "PYX": "A container for Communion bread", "FEZ": "A brimless felt hat", "COZ": "A cousin, informally",
  "QUIZ": "A short test", "FOZY": "Spongy or soft (Scots)", "WHIZ": "To move fast; an expert", "JEUX": "Games (from French)", "PHIZ": "A face", "ZYME": "An enzyme",
  "JIFFY": "A very short time", "QUAKY": "Shaking", "ZINKY": "Like zinc", "HAFIZ": "A Muslim who knows the Quran by heart", "WOOZY": "Dizzy", "KUDZU": "A fast-growing climbing plant",
  "MUZJIK": "A Russian peasant", "QUEAZY": "Another spelling of queasy", "EXEQUY": "A funeral ceremony", "QUEZAL": "A bright green tropical bird", "BIJOUX": "Jewels", "KLUTZY": "Clumsy",
  "JUKEBOX": "A machine that plays chosen songs", "BEZIQUE": "A card game", "MEZQUIT": "A desert tree; also spelled mesquite", "ZYMURGY": "The science of brewing",
}

VOWEL_WORDS = {
  "EAU": "Water (from French)", "ETUI": "A small case for needles", "ILIA": "Bones of the pelvis", "JIAO": "A tenth of a Chinese yuan", "LUAU": "A Hawaiian feast", "OHIA": "A Hawaiian tree",
  "OLIO": "A mixture", "ROUE": "A man of loose morals", "TOEA": "Money used in Papua New Guinea", "UNAU": "A two-toed sloth", "UVEA": "Part of the eye",
  "AALII": "A tropical tree", "ADIEU": "Goodbye", "AERIE": "An eagle's nest", "AIOLI": "Garlic mayonnaise", "AUREI": "Gold coins of ancient Rome", "COOEE": "A call to get attention",
  "LOUIE": "A lieutenant, informally", "MIAOU": "The sound a cat makes", "OURIE": "Shabby (Scots)", "URAEI": "Snake emblems on ancient Egyptian crowns", "ZOEAE": "Young crabs",
  "AUREOLE": "A ring of light; a halo", "EVACUEE": "Someone moved away from danger", "ROULEAU": "A roll of coins in paper", "SEQUOIA": "A giant tree", "COUTEAU": "A knife",
}


def word_lists(f, score):
    """The five original word-list pages. score() counts only tiles that are in the set."""
    S = f.legal
    twos = sorted(TWO_LETTER)
    check(len(twos) == 107 and {w.upper() for w in S if len(w) == 2} == set(twos), "the 107 two-letter words")
    fronts = {w: " ".join(c.upper() for c in "abcdefghijklmnopqrstuvwxyz" if c + w.lower() in f.threes) or "–" for w in twos}
    backs = {w: " ".join(c.upper() for c in "abcdefghijklmnopqrstuvwxyz" if w.lower() + c in f.threes) or "–" for w in twos}
    vowel_twos = [w for w in twos if set(w.lower()) <= set(VOWELS)]
    flat_twos = [w for w in twos if not set(w.lower()) & set(VOWELS)]

    q_all = {w.upper() for w in S if any(c == "q" and w[i + 1:i + 2] != "u" for i, c in enumerate(w))}
    q_pure = sorted((w for w in q_all if "U" not in w), key=lambda w: (len(w), w))
    q_with_u = sorted(q_all - set(q_pure), key=lambda w: (len(w), w))
    check(set(Q_WORDS) <= q_all and not {w.lower() for w in Q_NEWER} & S and all(w in Q_WORDS or (w[-1] == "S" and w[:-1] in Q_WORDS) for w in q_all), "every Q word has a meaning")

    # No blank needed: each letter at most as often as the set has it, which score() shows by not dropping points.
    skip = {"nazify"}
    plain = [w for w in f.tournament if 3 <= len(w) <= 7 and w not in skip and score(w) == score(w, every=True)]
    big = {n: sorted((w.upper() for w in plain if len(w) == n and score(w) >= least), key=lambda w: (-score(w), w)) for n, least in ((3, 13), (4, 16), (5, 18), (6, 21), (7, 24))}
    best = {n: f"{ws[0]} ({score(ws[0])})" for n, ws in big.items()}
    check({w for w in BIG_WORDS} <= {w for ws in big.values() for w in ws}, "BIG_WORDS are in the groups")

    vowels = lambda w: sum(c in VOWELS for c in w.lower())
    v3 = sorted(w.upper() for w in S if len(w) == 3 and vowels(w) == 3)
    v4 = sorted(w.upper() for w in S if len(w) == 4 and vowels(w) == 3)
    v5 = sorted(w.upper() for w in S if len(w) == 5 and vowels(w) == 4)
    v6 = sorted(w.upper() for w in S if len(w) == 6 and vowels(w) == 4 and "i" in w and "u" in w)
    v7 = sorted(w.upper() for w in S if len(w) == 7 and vowels(w) == 5)
    check(set(VOWEL_WORDS) <= set(v3 + v4 + v5 + v7), "VOWEL_WORDS are in the groups")

    pool = sorted(f.common)
    openers = sorted(pool, key=f.left_after)[:30]
    many = [w for w in pool if len(set(w) & set(VOWELS)) >= 3]
    top = lambda test, n: ", ".join(f"{k.upper()} ({v})" for k, v in Counter(map(test, pool)).most_common(n))

    return [
      {
        "slug": "2-letter-scrabble-words", "h1": "2-Letter Scrabble Words", "badge": "All 107 words",
        "card": "All 107 two-letter words with points, meanings and the letters that fit at each end.",
        "title": "All 107 Two-Letter Scrabble Words with Meanings | WordKit",
        "meta_desc": "All 107 two-letter Scrabble words for North American play, with points, plain meanings and the letters you can add to the front or back of each.",
        "intro": "These are the <strong>107 two-letter words</strong> allowed in North American tournaments. They're the most useful words to learn, because they let you place a whole word alongside another and score in both directions.",
        "words": twos,
        "tips": "<h2>Where to start</h2>" + ul(
            "<strong>Big tiles:</strong> JO, AX, EX, OX, XI, XU, QI and ZA. Each lets you play a J, X, Q or Z without a long word.",
            f"<strong>Too many vowels:</strong> {', '.join(vowel_twos)} use two at once.",
            f"<strong>No vowels:</strong> {', '.join(flat_twos)}."),
        "table_title": "Every word, with meanings and extra letters",
        "headers": ["Word", "Points", "Meaning", "Fits in front", "Fits behind"],
        "rows": [[w, score(w), TWO_LETTER[w][0].upper() + TWO_LETTER[w][1:], fronts[w], backs[w]] for w in twos],
        "faqs": [
          ("Which two-letter words score the most?", "QI and ZA, with 11 points each. AX, EX, JO, OX, XI and XU score 9."),
          ("Are there two-letter words with C or V?", "Not in North American play. The Collins list, used in most other countries, allows CH."),
          ("Which words were added last?", "EW and OK, both in 2018. Older lists and some older games don't accept them."),
          ("What do “fits in front” and “fits behind” mean?", "They show which single letters turn the word into a three-letter word. For example, B and F fit in front of OX, to make BOX and FOX. We use our tournament list, so a few newer words may be missing."),
        ],
      },
      {
        "slug": "q-without-u-words", "h1": "Q Without U Words", "badge": "For when you draw the Q",
        "card": "Words that let you play the Q without a U after it, with meanings and points.",
        "title": "Q Without U Words: List, Points and Meanings | WordKit",
        "meta_desc": f"{len(q_pure)} words with a Q and no U, from QI and QAT to QWERTY, with Scrabble points and meanings. Plus newer words that some lists accept.",
        "intro": f"The Q is worth 10 points, but it can sit on your rack for half the game waiting for a U. These <strong>{len(q_pure)} tournament words have no U at all</strong>. Below them are a few that have a U somewhere else, and some newer words that not every list accepts.",
        "groups": [("No U needed", q_pure), ("With a U, but not after the Q", q_with_u), ("Newer or British words: check your list first", list(Q_NEWER))],
        "tips": "<h2>What to do with a Q</h2>" + ol(
            "<strong>Look for QI first.</strong> All it needs is an I, and it can be played beside another word.",
            "<strong>Then QAT.</strong> A and T are easy to come by, and it takes an S.",
            "<strong>Don't hold it for long.</strong> If nothing fits after two or three turns, play or swap it. Being caught with the Q at the end costs you its 10 points.",
            "<strong>Near the end, know who has it.</strong> There's only one Q, so if you haven't seen it, the other player may be stuck with it."),
        "table_title": "What they mean", "headers": ["Word", "Points", "Meaning", "On our list"],
        "rows": [[w, score(w), m, "Yes"] for w, m in Q_WORDS.items()] + [[w, score(w), m, "No"] for w, m in Q_NEWER.items()],
        "faqs": [
          ("What is the most useful word with a Q and no U?", "QI. It needs only one common letter. With the Q on a triple-letter square that counts in two words, it scores 62 points."),
          ("Which of these words end in Q?", f"{', '.join(w for w in q_pure + q_with_u if w[-1] == 'Q')} on our list. Some other lists also allow CINQ, COQ and TALAQ."),
          ("Is QIS allowed?", "Yes in official play, as the plural of QI. Our own list is older and doesn't include it, so our word finder won't suggest it."),
          ("Can I play QWERTY?", f"Yes. It's worth {score('qwerty')} points, and QWERTYS is also valid."),
        ],
      },
      {
        "slug": "5-letter-wordle-words", "h1": "5-Letter Words for Wordle", "badge": f"{len(pool)} everyday words",
        "card": f"{len(pool)} everyday five-letter words, with the 30 best first guesses.",
        "title": "5-Letter Words for Wordle: Best First Guesses | WordKit",
        "meta_desc": f"{len(pool)} everyday five-letter words, A to Z, with the 30 best first guesses, words with three vowels and the most common beginnings and endings.",
        "intro": f"These are <strong>{len(pool)} everyday five-letter words</strong>, the kind that word puzzles use as answers. The first group holds the 30 best first guesses. We tested every word in the list against all the others to find them.",
        "words": [w.upper() for w in pool],
        "groups": [("The 30 best first guesses", [w.upper() for w in openers]), ("Three or more different vowels", [w.upper() for w in many])]
                  + [(f"Starting with {c.upper()}", [w.upper() for w in pool if w[0] == c]) for c in "abcdefghijklmnopqrstuvwxyz" if any(w[0] == c for w in pool)],
        "tips": "<h2>Common beginnings and endings</h2>" + p(
            f"The most common first two letters in this list are {top(lambda w: w[:2], 6)}. The most common last two are {top(lambda w: w[-2:], 6)}. The number shows how many words have them.",
            "Keep these in mind when you know one end of a word. If you have a green H in second place, for example, try S, C and T in front of it first."),
        "table_title": "How good are the best first guesses?", "headers": ["First guess", "Words left on average", "Vowels"],
        "rows": [[w.upper(), f"{f.left_after(w):.1f}", " ".join(sorted({c.upper() for c in w if c in VOWELS}))] for w in openers[:20]],
        "faqs": [
          ("What does “words left on average” mean?", f"After you play the word and see the colors, it's how many of the {len(pool)} words could still be the answer, on average. Lower is better."),
          ("Is this the official Wordle answer list?", "No. It's our own list of everyday words. The official answers are chosen by The New York Times."),
          ("Why are there so few words ending in S?", "Puzzles of this kind usually leave out simple plurals such as CAKES and BIKES, so we have too."),
          ("Can I filter by the colors I've got?", "Yes, with our Wordle Helper. Enter your guesses and set the tile colors to see what still fits."),
        ],
      },
      {
        "slug": "high-scoring-scrabble-words", "h1": "High-Scoring Scrabble Words", "badge": "J, K, Q, X and Z",
        "card": "The best-scoring words of three to seven letters that you can play without a blank.",
        "title": "High-Scoring Scrabble Words, 3 to 7 Letters | WordKit",
        "meta_desc": "The highest-scoring Scrabble words of three to seven letters, with points and meanings. Every one can be played without using a blank tile.",
        "intro": "These words score the most for their length <strong>before any bonus squares</strong>. We've left out words such as PIZAZZ that need a blank, because a blank is worth nothing and the real score is much lower than it looks.",
        "groups": [(f"{n} letters, {min(score(w) for w in ws)} points or more", ws) for n, ws in big.items()],
        "tips": "<h2>Getting the most from a big tile</h2>" + ul(
            "<strong>Short often beats long.</strong> You'll get to play a word such as FEZ or QUIZ far more often than a seven-letter one.",
            "<strong>Put the big tile on a letter bonus.</strong> A Z on a triple-letter square is worth 30 points by itself.",
            f"<strong>Then look for a word bonus.</strong> QUIZ scores {score('quiz')}, so it's worth {score('quiz') * 2} on a double-word square and {score('quiz') * 3} on a triple.",
            "<strong>Don't wait for the perfect square.</strong> Holding a big tile for several turns usually costs more than it earns."),
        "table_title": "Some to remember", "headers": ["Word", "Points", "Meaning"],
        "rows": [[w, score(w), m] for w, m in BIG_WORDS.items()],
        "faqs": [
          ("What's the highest-scoring word of each length?", f"Without a blank: {best[3]}, {best[4]}, {best[5]}, {best[6]} and {best[7]}. Some lengths have several words with the same score."),
          ("Why isn't JAZZ higher?", f"The set has only one Z. The second has to be a blank, so JAZZ scores {score('jazz')}, not 29."),
          ("Can you play PIZZAZZ?", "No. It needs four Zs. The set has one Z and two blanks, so you can only ever make three."),
          ("Which bonus is counted first?", "Letter bonuses, then word bonuses. If the Z is on a double-letter square and the word is on a double-word square, the Z counts for 40."),
        ],
      },
      {
        "slug": "vowel-heavy-words", "h1": "Vowel-Heavy Words", "badge": "For racks full of vowels",
        "card": "Short words that use up three, four or five vowels at once.",
        "title": "Vowel-Heavy Words for Scrabble, 3 to 7 Letters | WordKit",
        "meta_desc": "Too many vowels? These short words use up three, four or five at once, from EAU and LUAU to ADIEU and SEQUOIA, with points and meanings.",
        "intro": "A rack like A, E, I, I, O, U, R feels hopeless, but there's usually a way out. <strong>These words use up several vowels at once</strong>, so you score something now and draw better tiles for the next turn.",
        "groups": [("3 letters, all vowels", v3), ("4 letters, 3 vowels", v4), ("5 letters, 4 vowels", v5), ("6 letters, with both I and U", v6), ("7 letters, 5 vowels", v7)],
        "tips": "<h2>How to use them</h2>" + ul(
            "<strong>Get rid of U and I first.</strong> They're harder to use than A and E, and two of either is worse.",
            "<strong>Learn the four-letter words.</strong> They come up far more often than the long ones and fit in more places.",
            "<strong>Look at what's left.</strong> Try to end up with about as many vowels as consonants.",
            "<strong>Swap if you must.</strong> If your best play scores under about 10 points and still leaves three or four vowels, exchanging tiles can be the better move."),
        "table_title": "Some to remember", "headers": ["Word", "Points", "Vowels", "Meaning"],
        "rows": [[w, score(w), vowels(w), m] for w, m in VOWEL_WORDS.items()],
        "faqs": [
          ("Which five-letter words have four vowels?", f"There are {len(v5)} on our list: {', '.join(v5)}."),
          ("Is there a word made only of vowels?", f"Yes: {', '.join(v3)} is the only three-letter one on our list, and {', '.join(vowel_twos)} have two letters. Newer lists may have others."),
          ("How many vowels are in the bag?", "42 of the 100 tiles: twelve Es, nine As, nine Is, eight Os and four Us. Two more are blanks."),
        ],
      },
    ]
