Project: Data Extraction & NLP Analysis

This workspace contains scripts to:

- Read `input/Input.xlsx` with columns `URL_ID` and `URL`.
- Extract article title + body for each URL and save to `output/articles/{URL_ID}.txt`.
- Analyze text files and produce `output/Output Data Structure.xlsx` with required metrics.

How to run (Windows PowerShell):

1. Create a virtual environment (recommended):

   python -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install -U pip

2. Install dependencies:

   pip install -r requirements.txt

3. Extract articles:

   python src\extract_articles.py

4. Analyze texts:

   python src\analyze_texts.py

Notes:

- The extractor uses heuristics and BeautifulSoup; for sites requiring JS rendering you may need Selenium.
- The analyzer uses a small built-in positive/negative lexicon. For higher quality, replace with a comprehensive sentiment wordlist.
- NLTK punkt tokenizer will be downloaded automatically if missing.
