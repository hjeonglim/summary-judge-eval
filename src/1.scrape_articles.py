from datetime import datetime, timezone
from trafilatura import fetch_url, extract
import json
import hashlib
import feedparser
import time

NEWS_RSS_LINKS = {
"bbc": "https://feeds.bbci.co.uk/news/rss.xml",
"bbc_world": "https://feeds.bbci.co.uk/news/world/rss.xml",
"bbc_business": "https://feeds.bbci.co.uk/news/business/rss.xml",
"bbc_tech": "https://feeds.bbci.co.uk/news/technology/rss.xml",
"bbc_science": "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml",
"bbc_politics": "https://feeds.bbci.co.uk/news/politics/rss.xml",
"guardian": "https://www.theguardian.com/us-news/rss",
"guardian_world": "https://www.theguardian.com/world/rss",
"guardian_business": "https://www.theguardian.com/uk/business/rss",
"guardian_tech": "https://www.theguardian.com/uk/technology/rss",
"guardian_science": "https://www.theguardian.com/science/rss",
"wired_culture": "https://www.wired.com/feed/category/culture/latest/rss",
"wired_science": "https://www.wired.com/feed/category/science/latest/rss",
"wired_business": "https://www.wired.com/feed/category/business/latest/rss",
"wired_ai": "https://www.wired.com/feed/tag/ai/latest/rss",
"wired_ideas": "https://www.wired.com/feed/category/ideas/latest/rss",
"wired_gear": "https://www.wired.com/feed/category/gear/latest/rss",
"npr": "https://feeds.npr.org/1003/rss.xml",
"npr_world": "https://feeds.npr.org/1004/rss.xml",
"npr_politics": "https://feeds.npr.org/1014/rss.xml",
"npr_business": "https://feeds.npr.org/1006/rss.xml",
"npr_health": "https://feeds.npr.org/1128/rss.xml",
"npr_science": "https://feeds.npr.org/1007/rss.xml",
"techcrunch": "https://techcrunch.com/feed/",
}

OUTPUT_FILE = "../data/private/raw_eval_data_articles.jsonl"
FAILURE_LOG = "../data/private/fetch_failures.jsonl"
seen_ids = set()

def handleFailed(url):
    with open(FAILURE_LOG, "a", encoding="utf-8") as f_out:
        f_out.write(json.dumps({"url": url, "logged_at": datetime.now(timezone.utc).isoformat()}) + "\n")

for source_name in NEWS_RSS_LINKS:
    feed = feedparser.parse(NEWS_RSS_LINKS[source_name])
    
    for entry in feed.entries:
        try:
            link = entry.get("link")
            if not link:
                print("missing link")
                handleFailed(link)
                continue

            html = fetch_url(link)
            if not html:
                print("fetch failed")
                handleFailed(html)
                continue

            text = extract(html)   
            if not text:
                print("extract failed")
                handleFailed(html)
                continue
             
            publshed_parsed = entry.get("published_parsed", "")
            if not publshed_parsed:
                handleFailed(link)
                continue

            article_id = hashlib.md5(link.encode("utf-8")).hexdigest()
            if article_id in seen_ids:
                continue
            seen_ids.add(article_id)
            article = {
                "id": article_id,
                "title": entry.get("title", ""),
                "source": source_name,
                "url": entry["link"],
                "pub_date": datetime(*publshed_parsed[:6], tzinfo=timezone.utc).isoformat(),
                "fetched_date": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                "text": text,
                "word_count": len(text.split())  
            }
            with open(OUTPUT_FILE, "a", encoding="utf-8") as f_article:
                f_article.write(json.dumps(article, ensure_ascii=False) + "\n")
        except Exception as e:
            handleFailed(link)
            print(f"error on {link}: {e}")
            continue

        time.sleep(1) 

