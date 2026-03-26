# 📰 AI-Powered Company News Scraper (Flask + Playwright)

A professional web application that aggregates real-time news for specific companies. It doesn't just pull headlines; it navigates to the actual news websites, extracts the full article text, cleans the data, and displays it on a web dashboard while saving a backup to CSV.

## 📂 Project Structure
- `app.py`: The main Flask application containing the scraping logic.
- `templates/index.html`: The frontend dashboard to display the news.
- `1_news_output.csv`: The auto-generated spreadsheet containing the latest scraped data.
- `requirements.txt`: List of Python dependencies.

## 🚀 Installation & Local Setup
1. **Create and Activate Virtual Environment**

```bash
# Create venv
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate
```
2. **Install Dependencies**

```bash
pip install -r requirements.txt
```
3. **Install Playwright Chromium**
This installs the specific browser engine needed to visit modern news websites:

```bash
python -m playwright install chromium
```

## 🛠 How the Flow Works (The Pipeline)
This script follows a sophisticated 5-step pipeline to ensure high-quality data extraction:
### Step 1: The RSS Discovery (`feedparser`)
The script generates a Google News RSS URL for each company (e.g., "Agrasen Sponge"). feedparser quickly grabs the top 10 news headlines and their initial Google redirect links.
### Step 2: URL Resolution (`requests`)
Google News links are "tracker" links. The script uses the requests library to follow the redirects and find the Real URL of the news article (e.g., from LiveMint or Reuters).
### Step 3: Browser Automation (`playwright`)
Traditional scrapers often get blocked or see empty pages on modern news sites.
This script launches a Playwright browser with a custom User-Agent to look like a real person.
It navigates to the real URL and waits for the JavaScript to load (`networkidle`).
### Step 4: Intelligent Content Cleaning (`BeautifulSoup`)
Once the page is loaded, the `extract_article_context` function takes over:
- Noise Removal: It deletes scripts, styles, navbars, footers, and ads.
- Selector Priority: It looks for content inside specific tags like `<article>` or `<main>`.
- Text Filtering: It only collects paragraphs (`<p>`) that are longer than 40 characters to avoid grabbing image captions or menu buttons.
### Step 5: Data Storage & Display
The gathered news is:
a. Stored in a Python list.
b. Converted into a Pandas DataFrame.
c. Saved as `1_news_output.csv`.
d. Sent to the Flask `index.html` template to be displayed in the browser.

## 🛡 Anti-Bot & Error Handling
- Disguised Identity: The script sets a User-Agent to prevent news sites from identifying the scraper as a basic Python script.
- Graceful Fallback: If a news site has extreme security (like a hard CAPTCHA), the script catches the error and falls back to using the basic summary provided by the RSS feed instead of leaving the field blank.
- Headless Mode: By default, it runs with `headless=False` so you can watch the browser work. For faster server performance, this can be changed to True.

## 🖥 Usage
To start the news engine:
```bash
python app.py
defaults_to=functions.convert_text_to_markdown  