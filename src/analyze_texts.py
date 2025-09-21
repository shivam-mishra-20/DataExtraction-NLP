"""
analyze_texts.py
----------------
Performs NLP analysis on extracted article text files and saves results to Output.xlsx.
"""

import os
import pandas as pd
import re
import nltk
from collections import Counter
try:
    from .utils import (
        count_syllables,
        is_complex_word,
        tokenize_sentences,
        tokenize_words,
    )
except Exception:
    from utils import (
        count_syllables,
        is_complex_word,
        tokenize_sentences,
        tokenize_words,
    )
try:
    nltk.data.find("tokenizers/punkt")
except Exception:
    nltk.download("punkt")

HERE = os.path.dirname(os.path.abspath(__file__))
INPUT_FILE = os.path.normpath(os.path.join(HERE, "..", "input", "Input.xlsx"))
ARTICLES_DIR = os.path.normpath(os.path.join(HERE, "..", "output", "articles"))
OUTPUT_FILE = os.path.normpath(os.path.join(HERE, "..", "output", "Output Data Structure.xlsx"))
POSITIVE_WORDS = set(["good","great","excellent","positive","fortunate","correct","superior","happy","beneficial","success"])
NEGATIVE_WORDS = set(["bad","worse","worst","negative","unfortunate","wrong","inferior","sad","harmful","failure"])

def analyze_text(text):
    if not text or not text.strip():
        return {k: 0 for k in [
            "POSITIVE SCORE","NEGATIVE SCORE","POLARITY SCORE","SUBJECTIVITY SCORE",
            "AVG SENTENCE LENGTH","PERCENTAGE OF COMPLEX WORDS","FOG INDEX",
            "AVG NUMBER OF WORDS PER SENTENCE","COMPLEX WORD COUNT","WORD COUNT",
            "SYLLABLE PER WORD","PERSONAL PRONOUNS","AVG WORD LENGTH",
        ]}
    # split title (first line) and body
    parts = text.split("\n", 1)
    if len(parts) == 2:
        title, body = parts[0].strip(), parts[1].strip()
    else:
        title = ""
        body = text.strip()

    full_text = (title + " " + body).strip()

    sentences = tokenize_sentences(full_text)
    words = tokenize_words(full_text)
    words_lower = [w.lower() for w in words]

    word_count = len(words)
    sentence_count = len(sentences) if sentences else 1

    # Positive / Negative scoring using small lexicons (exact match)
    pos_score = sum(1 for w in words_lower if w in POSITIVE_WORDS)
    neg_score = sum(1 for w in words_lower if w in NEGATIVE_WORDS)

    polarity_score = 0
    if pos_score + neg_score != 0:
        polarity_score = (pos_score - neg_score) / (pos_score + neg_score)

    # Subjectivity: simple proxy = (pos+neg)/word_count
    subjectivity = (pos_score + neg_score) / word_count if word_count else 0

    # Average sentence length (in words)
    avg_sentence_length = word_count / sentence_count

    # Complex words (syllables > 2)
    complex_words = [w for w in words if is_complex_word(w)]
    complex_word_count = len(complex_words)
    pct_complex_words = (complex_word_count / word_count) * 100 if word_count else 0

    # Fog index = 0.4 * (avg sentence length + pct complex words)
    fog_index = 0.4 * (avg_sentence_length + pct_complex_words)

    # Avg number of words per sentence (same as avg_sentence_length but keep both)
    avg_num_words_per_sentence = avg_sentence_length

    # Syllables per word
    syllable_counts = [count_syllables(w) for w in words]
    syllables_per_word = sum(syllable_counts) / word_count if word_count else 0

    # Personal pronouns (I, we, my, ours, us, me)
    personal_pronouns = sum(1 for w in re.findall(r"\b(I|we|We|WE|my|My|ours|Ours|us|Us|me|Me)\b", full_text))

    # Average word length
    avg_word_length = (sum(len(w) for w in words) / word_count) if word_count else 0

    result = {
        "POSITIVE SCORE": pos_score,
        "NEGATIVE SCORE": neg_score,
        "POLARITY SCORE": round(polarity_score, 3),
        "SUBJECTIVITY SCORE": round(subjectivity, 3),
        "AVG SENTENCE LENGTH": round(avg_sentence_length, 2),
        "PERCENTAGE OF COMPLEX WORDS": round(pct_complex_words, 2),
        "FOG INDEX": round(fog_index, 2),
        "AVG NUMBER OF WORDS PER SENTENCE": round(avg_num_words_per_sentence, 2),
        "COMPLEX WORD COUNT": complex_word_count,
        "WORD COUNT": word_count,
        "SYLLABLE PER WORD": round(syllables_per_word, 2),
        "PERSONAL PRONOUNS": personal_pronouns,
        "AVG WORD LENGTH": round(avg_word_length, 2),
    }

    return result

def main():
    df_input = pd.read_excel(INPUT_FILE)
    results = []

    for _, row in df_input.iterrows():
        url_id = row["URL_ID"]
        filepath = os.path.join(ARTICLES_DIR, f"{url_id}.txt")

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()

            metrics = analyze_text(text)
        
            row_data = {**row.to_dict(), **metrics}
            results.append(row_data)
            print(f"[OK] Analyzed {url_id}")

        except Exception as e:
            print(f"[ERROR] {url_id}: {e}")

    # Write to Excel
    if results:
        out_df = pd.DataFrame(results)
        metric_cols = [
            "POSITIVE SCORE","NEGATIVE SCORE","POLARITY SCORE","SUBJECTIVITY SCORE",
            "AVG SENTENCE LENGTH","PERCENTAGE OF COMPLEX WORDS","FOG INDEX",
            "AVG NUMBER OF WORDS PER SENTENCE","COMPLEX WORD COUNT","WORD COUNT",
            "SYLLABLE PER WORD","PERSONAL PRONOUNS","AVG WORD LENGTH",
        ]
        # Reorder: input columns then metrics
        input_cols = [c for c in df_input.columns]
        cols = input_cols + metric_cols
        # Some metric columns might be missing if analysis returned none; intersect
        cols = [c for c in cols if c in out_df.columns]
        out_df.to_excel(OUTPUT_FILE, index=False, columns=cols)
        print(f"Results saved to {OUTPUT_FILE}")
    else:
        pd.DataFrame(results).to_excel(OUTPUT_FILE, index=False)
        

if __name__ == "__main__":
    main()
