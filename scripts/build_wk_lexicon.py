#!/usr/bin/env python3
"""
Re-pack WordKit's lexicon (WordKit/wk-dict.js) with tournament-word flags.

- Adds every word from data/enable1.txt (ENABLE, public domain) that is not offensive,
  so ordinary inflections (arteries, sores, tapers…) are recognised by every tool.
- Flags each word: a trailing '!' marks a word that is NOT tournament-valid. Tournament
  words = ENABLE + the 107 official two-letter words curated in build_wordkit.py.
  Scrabble, Spelling Bee and the Scrabble reference pages use only tournament words.
- Keeps the existing British-spelling markers ('*' = -ise variant, '~' = other UK spelling).

Packed format: '|'-separated entries of <shared-prefix length char 0-9/A-Z><suffix><markers>,
where markers are any of '*', '~', '!' in that order. Safe to run repeatedly.

Run:  python3 scripts/build_wk_lexicon.py && python3 build_wordkit.py
"""
import base64
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DICT_PATH = os.path.join(ROOT, "WordKit", "wk-dict.js")
ENABLE_PATH = os.path.join(ROOT, "data", "enable1.txt")
BUILD_PATH = os.path.join(ROOT, "build_wordkit.py")

# Offensive roots (profanity, slurs, sexual terms), base64-encoded so this file doesn't read
# as a list of slurs. A root only blocks ENABLE additions; words the curated lexicon already
# contains were judged acceptable when it was curated and are kept.
BLOCK_B64 = (
    "ZnVjayBzaGl0IGJpdGNoIGN1bnQgd2hvcmUgc2x1dCBmYWcgZmFnZ290IG5pZ2dlciBuaWdnYSByZXRhcmQgZGlsZG8gcHVzc3kgYXNzaG9sZSBi"
    "YXN0YXJkIGNvY2sgZGljayB0d2F0IHdhbmsgd2Fua2VyIHByaWNrIHBpc3MgdGl0cyB0aXR0eSBib29iIGJvb2JzIGN1bSBqaXp6IHNwaWMgY2hp"
    "bmsgZ29vayBraWtlIHdldGJhY2sgZHlrZSB0cmFubnkgaG9tbyBxdWVlciBjb29uIGphcCBwYWtpIHJhZ2hlYWQgdG93ZWxoZWFkIGJlYW5lciBn"
    "cmluZ28gaG9ua3kgY3JhY2tlciBuZWdybyBtdWxhdHRvIHNwYXogY3JpcHBsZSBtaWRnZXQgaG9va2VyIHNrYW5rIHRyYW1wIHBvcm4gcG9ybm8g"
    "b3JnYXNtIG1hc3R1cmJhdGUgYmxvd2pvYiByaW1qb2IgaGFuZGpvYiBmZWxsYXRpbyBjdW5uaWxpbmd1cyBzb2RvbXkgc29kb21pemUgYnV0dGZ1"
    "Y2sgbW90aGVyZnVja2VyIGNvY2tzdWNrZXIgc2hpdGhlYWQgZHVtYmFzcyBqYWNrYXNzIGRvdWNoZSBkb3VjaGViYWcgYm9sbG9ja3MgYnVnZ2Vy"
    "IGFyc2UgYXJzZWhvbGUgZ29kZGFtbiBkYW1uIGhlbGwgY3JhcCB0dXJkIHNjcm90dW0gdmFnaW5hIHBlbmlzIGNsaXQgY2xpdG9yaXMgYW51cyBh"
    "bmFsIHJhcGUgcmFwaXN0IG1vbGVzdCBwZWRvcGhpbGUgbmF6aQ=="
)
# Slurs removed outright, exact words only, wherever they came from (most were also struck from
# the official North American Scrabble list in 2020).
REMOVE_B64 = (
    "amV3IGpld3MgamV3ZWQgamV3aW5nIGFibyBhYm9zIHdvcCB3b3BzIHdvZyB3b2dzIHlpZCB5aWRzIGxleiBsZXp6ZXMgbGV6emllIGxlenppZXMgbG"
    "V6enkgZ3lwIGd5cHMgZ3lwcGVkIGd5cHBlciBneXBwZXJzIGd5cHBpbmcgZ2lwIGdpcHMgZ2lwcGVkIGdpcHBlciBnaXBwZXJzIGdpcHBpbmcgZGFn"
    "byBkYWdvcyBkYWdvZXMgZ29vayBnb29rcyBzcGlrIHNwaWtzIGRhcmt5IGRhcmtpZSBkYXJraWVzIGRhcmtleSBkYXJrZXlzIGhvbmtpZSBob25raW"
    "VzIGhvbmtleSBob25rZXlzIHJlZHNraW4gcmVkc2tpbnMgc3F1YXcgc3F1YXdzIGNoaW5reSB3ZXRiYWNrIHdldGJhY2tzIHBvbGFjayBwb2xhY2tz"
    "IGppc20gamlzbXMgc2hpa3NhIHNoaWtzYXMgc2hpa3NlIHNoaWtzZXMgc2hpY2tzYSBzaGlja3NhcyBzaGVnZXR6IHNoa290emltIGJvaHVuayBib2"
    "h1bmtzIGJvY2hlIGJvY2hlcyBnb2xsaXdvZyBnb2xsaXdvZ3MgZ29sbGl3b2dnIGdvbGxpd29nZ3Mgd2Vsc2hlZCB3ZWxzaGVyIHdlbHNoZXJzIHdl"
    "bHNoZXMgd2Vsc2hpbmcgZ3JpbmdvIGdyaW5nb3Mgc3Bhc3RpY3MgbWljayBtaWNrcw=="
)
# Names and abbreviations that could come up as the Daily Word answer. Swapped in place, so every
# other day's word stays the same on the website and in installed apps.
COMMON_5_SWAPS = dict(zip(
    "allan ascii barry betty blair blake clark dover kodak larry marco niger singh".split(),
    "acorn bagel crumb igloo jumbo koala llama mango otter squid tulip jelly kayak".split()))
COMMON_5_SWAPS.update(zip(
    ("burke chevy chile china cisco colin costa donna harry henry honda japan jenny jerry jimmy kelly kerry laura "
     "maria nancy peter perry ralph randy roger sally terry tommy welsh yahoo swiss dutch billy bobby monte slave").split(),
    ("crane crate slate stare toast spoon stool towel scarf skate zebra peach pasta roast juicy curly chalk cheer "
     "chill cloak crisp dough ditch fetch flock foggy glove hurry lunar quake shrub spicy swamp vivid waist snail").split()))
INFLECTIONS = ("", "s", "es", "ed", "d", "ing", "er", "ers", "y", "ies", "ier", "iest", "ted", "ting", "tings")


def unpack(packed):
    out, prev = [], ""
    for e in packed.split("|"):
        n = int(e[0]) if e[0].isdigit() else ord(e[0]) - 55
        prev = prev[:n] + e[1:]
        out.append(prev)
    return out


def pack(words):
    out, prev = [], ""
    for w in words:
        n = 0
        limit = min(len(prev), len(w), 35)
        while n < limit and prev[n] == w[n]:
            n += 1
        out.append((str(n) if n < 10 else chr(55 + n)) + w[n:])
        prev = w
    return "|".join(out)


def main():
    src = open(DICT_PATH, encoding="utf-8").read()
    m = re.search(r'window\.WK_LEX_PACKED = "([^"]+)"', src)
    entries = unpack(m.group(1))

    uk_marker = {}            # word -> '*' or '~'
    base = set()
    for e in entries:
        w = e.rstrip("*~!")
        tail = e[len(w):]
        base.add(w)
        if "*" in tail:
            uk_marker[w] = "*"
        elif "~" in tail:
            uk_marker[w] = "~"

    enable = set(open(ENABLE_PATH, encoding="ascii").read().split())
    assert all(re.fullmatch(r"[a-z]+", w) for w in enable), "unexpected characters in ENABLE"
    two_letter = {w.lower() for w in re.findall(r"'([A-Z]{2})':", open(BUILD_PATH, encoding="utf-8").read())}
    assert len(two_letter) == 107, f"expected 107 curated two-letter words, found {len(two_letter)}"

    roots = base64.b64decode(BLOCK_B64).decode().split()
    blocked = {r + suf for r in roots if r not in base for suf in INFLECTIONS}
    removed = set(base64.b64decode(REMOVE_B64).decode().split())
    base -= removed
    blocked |= removed
    additions = {w for w in enable - base if w not in blocked}
    words = sorted(base | additions)
    tournament = (enable | two_letter) & set(words)

    packed_words = [w + uk_marker.get(w, "") + ("" if w in tournament else "!") for w in words]
    new_packed = pack(packed_words)
    assert [e.rstrip("*~!") for e in unpack(new_packed)] == words, "pack/unpack round trip failed"

    header = (
        f"/* WordKit Lexicon — {len(words):,} English words ({len(tournament):,} tournament-valid)\n"
        "   Curated base lexicon (American + British/Commonwealth) merged with ENABLE (public domain).\n"
        "   Generated by scripts/build_wk_lexicon.py — do not edit by hand. */\n"
    )
    def swap_names(c):
        pool = [COMMON_5_SWAPS.get(w, w) for w in c.group(1).split(" ")]
        assert len(pool) == len(set(pool)) and set(pool) <= set(words), "bad everyday-word pool"
        return f'window.WK_COMMON_5 = "{" ".join(pool)}"'
    rest = re.sub(r'window\.WK_COMMON_5 = "([^"]+)"', swap_names, src[m.end():])
    out = header + f'window.WK_LEX_PACKED = "{new_packed}"' + rest
    open(DICT_PATH, "w", encoding="utf-8").write(out)
    print(f"wk-dict.js: {len(words):,} words ({len(additions):,} added from ENABLE, "
          f"{len(enable - base - additions):,} ENABLE words blocked), {len(tournament):,} tournament-valid")


if __name__ == "__main__":
    main()
