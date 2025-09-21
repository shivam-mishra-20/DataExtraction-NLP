"""
utils.py
--------
Helper functions (e.g. text cleaning, syllable counting, etc.).
"""

import re

def count_syllables(word):
    word = word.lower()
    word = re.sub(r"[^a-z]", "", word)
    if not word:
        return 0
    vowels = "aeiouy"
    count = 0
    prev_was_vowel = False
    for ch in word:
        is_vowel = ch in vowels
        if is_vowel and not prev_was_vowel:
            count += 1
        prev_was_vowel = is_vowel

    # silent 'e' handling
    if word.endswith("e") and count > 1:
        count -= 1
    count = max(1, count)
    return count

def is_complex_word(word):
    # Complex word = more than 2 syllables
    return count_syllables(word) > 2

def tokenize_sentences(text):
    import nltk
    try:
        return nltk.sent_tokenize(text)
    except Exception:
        return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]

def tokenize_words(text):
    return [w for w in re.findall(r"\b[\w']+\b", text)]
