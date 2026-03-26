from flask import Flask, render_template
import feedparser
import pandas as pd
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import urllib.parse
import os
import requests

app = Flask(__name__)

# -------------------------------
# Extract clean article content
# -------------------------------
def extract_article_context(html):
    soup = BeautifulSoup(html, 'html.parser')

    # Remove unwanted tags
    for tag in soup(['script', 'style', 'noscript', 'svg', 'header', 'footer', 'nav', 'aside', 'form']):
        tag.decompose()

    preferred_selectors = [
        'article',
        'main',
        '[role="main"]',
        '.article-content',
        '.post-content',
        '.entry-content',
        '.story-content'
    ]

    paragraph_texts = []

    # Try structured containers first
    for selector in preferred_selectors:
        blocks = soup.select(selector)
        if blocks:
            for block in blocks:
                for p in block.find_all('p'):
                    txt = p.get_text(" ", strip=True)
                    if len(txt) > 40:
                        paragraph_texts.append(txt)
            break

    # Fallback: all paragraphs
    if not paragraph_texts:
        for p in soup.find_all('p'):
            txt = p.get_text(" ", strip=True)
            if len(txt) > 40:
                paragraph_texts.append(txt)

    return " ".join(paragraph_texts[:20])  # limit size


# -------------------------------
# Get REAL article URL 
# -------------------------------
def get_real_url(google_link):
    try:
        response = requests.get(google_link, allow_redirects=True, timeout=10)
        return response.url
    except:
        return google_link


# -------------------------------
# Main function
# -------------------------------
def get_company_news(company_name):
    query = urllib.parse.quote(f'"{company_name}"')
    rss_url = f'https://news.google.com/rss/search?q={query}&hl=en-IN&gl=IN&ceid=IN:en'

    try:
        feed = feedparser.parse(rss_url)
        news_list = []

        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            context = browser.new_context(user_agent="Mozilla/5.0")

            for entry in feed.entries[:10]:
                page = context.new_page()

                try:
                    # STEP 1: Get REAL article URL
                    real_url = get_real_url(entry.link)

                    # STEP 2: Open actual site
                    page.goto(real_url, timeout=30000)
                    page.wait_for_load_state("networkidle")

                    # wait for content
                    try:
                        page.wait_for_selector("p", timeout=8000)
                    except:
                        pass

                    html = page.content()

                    # STEP 3: Extract article content
                    extracted = extract_article_context(html)

                    if extracted and len(extracted) > 100:
                        summary_text = extracted[:350]
                        clean_content = extracted[:1200]
                    else:
                        raise Exception("Weak content")

                except Exception:
                    # Fallback to RSS summary
                    rss_summary = getattr(entry, 'summary', '') or getattr(entry, 'description', '') or ''
                    rss_summary = BeautifulSoup(rss_summary, 'html.parser').get_text(separator=' ', strip=True)

                    summary_text = rss_summary
                    clean_content = "Could not fetch full article content."

                finally:
                    page.close()

                news_list.append({
                    'company': company_name,
                    'source': getattr(entry, 'source', {}).get('title', 'Google News'),
                    'title': entry.title,
                    'timedate': entry.published,
                    'link': real_url,
                    'summary': summary_text,
                    'content': clean_content
                })

            browser.close()

        return news_list

    except Exception as e:
        print(f"Error: {e}")
        return []


# -------------------------------
# Flask Route
# -------------------------------
@app.route('/')
def index():
    companies = ["Agrasen Sponge","Bhushan Tubes","Munjal Showa Limited"]
    all_data = []

    for company in companies:
        all_data.extend(get_company_news(company))

    if all_data:
        df = pd.DataFrame(all_data)
        output_csv = os.path.join(os.path.dirname(os.path.abspath(__file__)), '1_news_output.csv')
        df.to_csv(output_csv, index=False)

    return render_template('index.html', news=all_data)


# -------------------------------
# Run App
# -------------------------------
if __name__ == '__main__':
    app.run(debug=True)
