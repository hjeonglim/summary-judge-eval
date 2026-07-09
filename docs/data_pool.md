## Data

### Source

news_rss_links = [
{"bbc": "https://feeds.bbci.co.uk/news/rss.xml"},
{"npr": "https://feeds.npr.org/1003/rss.xml"},
{"guardian": "https://www.theguardian.com/us-news/rss"},
{"wsj_economy": "https://feeds.content.dowjones.io/public/rss/socialeconomyfeed"},
{"wsj_tech": "https://feeds.content.dowjones.io/public/rss/RSSWSJD"},
{"wsj_politics": "https://feeds.content.dowjones.io/public/rss/socialpoliticsfeed"},
{"techcrunch": "https://techcrunch.com/feed/"},
{"wired_culture": "https://www.wired.com/feed/category/culture/latest/rss"},
{"wired_science": "https://www.wired.com/feed/category/science/latest/rss"}
{"wired_business": "https://www.wired.com/feed/category/business/latest/rss"}
]

### Dataset Target Grid

- 15 articles from 10 different resources
- Within each block of 15, I want 10 short, 10 medium, and 10 long articles

### Data Pool strategy

- Fetch 50 from 10 different sources (Total 500 articles)
- Measure word counts and run basic keyword analysis to categorize their topics
- Then, randomly select articles to meet the dataset target grid
