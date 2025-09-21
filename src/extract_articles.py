"""
extract_articles.py
--------------------
Reads Input.xlsx, extracts article text from URLs, and saves as <URL_ID>.txt in output/articles/.
"""

import pandas as pd
import re
import requests
from bs4 import BeautifulSoup
import os

HERE = os.path.dirname(os.path.abspath(__file__))
INPUT_FILE = os.path.normpath(os.path.join(HERE, "..", "input", "Input.xlsx"))
OUTPUT_DIR = os.path.normpath(os.path.join(HERE, "..", "output", "articles"))

COMMON_ARTICLE_SELECTORS = [
    "article",
    "div[itemprop=articleBody]",
    "div[class*=article]",
    "div[class*=content]",
    "section[class*=article]",
    "div[id*=article]",
]

def extract_article(url):
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    title = ""
    h1 = soup.find("h1")
    if h1 and h1.get_text(strip=True):
        title = h1.get_text(strip=True)
    else:
        og = soup.find("meta", property="og:title")
        if og and og.get("content"):
            title = og.get("content").strip()
        elif soup.title and soup.title.string:
            title = soup.title.string.strip()


    candidate_texts = []
    for sel in COMMON_ARTICLE_SELECTORS:
        for node in soup.select(sel):
            text = " ".join(p.get_text(" ", strip=True) for p in node.find_all(["p", "h2", "h3"]))
            if len(text.split()) > 30:
                candidate_texts.append(text)
    if not candidate_texts:
        paragraphs = [p.get_text(" ", strip=True) for p in soup.find_all("p")]
        article_text = " ".join(paragraphs)
    else:
        article_text = max(candidate_texts, key=lambda t: len(t))
    article_text = "\n".join([line.strip() for line in re.split(r"\n+|\r+", article_text) if line.strip()])

    return title + "\n" + article_text

def main():
    df = pd.read_excel(INPUT_FILE)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for _, row in df.iterrows():
        url_id = row["URL_ID"]
        url = row["URL"]

        try:
            content = extract_article(url)
            with open(os.path.join(OUTPUT_DIR, f"{url_id}.txt"), "w", encoding="utf-8") as f:
                f.write(content)
            print(f"[OK] {url_id} extracted")
        except Exception as e:
            print(f"[ERROR] {url_id}: {e}")

if __name__ == "__main__":
    main()
